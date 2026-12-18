"""Tokens de acesso de uso único para retirada/devolução de veículos.

Decisões de segurança:
- O token é aleatório (secrets) e opaco; nada sensível vai dentro dele.
- Só o HMAC do token é armazenado: um vazamento do banco não revela tokens.
- Cada token vale para um usuário, um veículo e uma ação.
- Expira em poucos minutos e só pode ser usado uma vez.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
import threading
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Callable, Protocol


class TokenAction(str, Enum):
    PICKUP = "PICKUP"
    RETURN = "RETURN"


class TokenError(Exception):
    pass


class TokenInvalid(TokenError):
    pass


class TokenExpired(TokenError):
    pass


class TokenAlreadyUsed(TokenError):
    pass


class TokenMismatch(TokenError):
    pass


@dataclass
class AccessToken:
    token_hash: str
    user_id: int
    vehicle_id: int
    action: TokenAction
    expires_at: datetime
    used_at: datetime | None = None


class TokenRepository(Protocol):
    def add(self, token: AccessToken) -> None: ...
    def get_by_hash(self, token_hash: str) -> AccessToken | None: ...
    def mark_used(self, token_hash: str, when: datetime) -> bool:
        """Marca como usado de forma atômica. False se já estava usado."""
        ...


class InMemoryTokenRepository:
    def __init__(self) -> None:
        self._items: dict[str, AccessToken] = {}
        self._lock = threading.Lock()

    def add(self, token: AccessToken) -> None:
        self._items[token.token_hash] = token

    def get_by_hash(self, token_hash: str) -> AccessToken | None:
        return self._items.get(token_hash)

    def mark_used(self, token_hash: str, when: datetime) -> bool:
        with self._lock:
            token = self._items[token_hash]
            if token.used_at is not None:
                return False
            token.used_at = when
            return True


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class TokenService:
    def __init__(
        self,
        repo: TokenRepository,
        secret: bytes,
        ttl: timedelta = timedelta(minutes=5),
        clock: Callable[[], datetime] = _utcnow,
    ) -> None:
        self._repo = repo
        self._secret = secret
        self._ttl = ttl
        self._clock = clock

    def _hash(self, raw_token: str) -> str:
        return hmac.new(self._secret, raw_token.encode(), hashlib.sha256).hexdigest()

    def issue(self, user_id: int, vehicle_id: int, action: TokenAction) -> str:
        """Gera o token. O valor bruto é devolvido uma única vez (vira QR code)."""
        raw = secrets.token_urlsafe(32)
        self._repo.add(
            AccessToken(
                token_hash=self._hash(raw),
                user_id=user_id,
                vehicle_id=vehicle_id,
                action=action,
                expires_at=self._clock() + self._ttl,
            )
        )
        return raw

    def consume(
        self, raw_token: str, vehicle_id: int, action: TokenAction
    ) -> AccessToken:
        """Valida e consome o token na portaria do galpão."""
        token = self._repo.get_by_hash(self._hash(raw_token))
        if token is None:
            raise TokenInvalid("Token inválido")

        now = self._clock()
        if token.used_at is not None:
            raise TokenAlreadyUsed("Token já utilizado")
        if now >= token.expires_at:
            raise TokenExpired("Token expirado")
        if token.vehicle_id != vehicle_id or token.action != action:
            raise TokenMismatch("Token não corresponde a este veículo/ação")

        if not self._repo.mark_used(token.token_hash, now):
            raise TokenAlreadyUsed("Token já utilizado")
        return token
