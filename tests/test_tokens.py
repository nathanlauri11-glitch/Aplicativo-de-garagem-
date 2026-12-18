from datetime import datetime, timedelta, timezone

import pytest

from app.security.tokens import (
    InMemoryTokenRepository,
    TokenAction,
    TokenAlreadyUsed,
    TokenExpired,
    TokenInvalid,
    TokenMismatch,
    TokenService,
)


class FakeClock:
    def __init__(self):
        self.now = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)

    def __call__(self):
        return self.now


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def service(clock):
    return TokenService(
        InMemoryTokenRepository(), secret=b"segredo-de-teste", clock=clock
    )


def test_token_valido_e_consumido(service):
    raw = service.issue(1, 10, TokenAction.PICKUP)
    token = service.consume(raw, 10, TokenAction.PICKUP)
    assert token.user_id == 1


def test_uso_unico(service):
    raw = service.issue(1, 10, TokenAction.PICKUP)
    service.consume(raw, 10, TokenAction.PICKUP)
    with pytest.raises(TokenAlreadyUsed):
        service.consume(raw, 10, TokenAction.PICKUP)


def test_expiracao(service, clock):
    raw = service.issue(1, 10, TokenAction.PICKUP)
    clock.now += timedelta(minutes=6)
    with pytest.raises(TokenExpired):
        service.consume(raw, 10, TokenAction.PICKUP)


def test_token_inexistente(service):
    with pytest.raises(TokenInvalid):
        service.consume("lixo", 10, TokenAction.PICKUP)


def test_veiculo_ou_acao_diferente(service):
    raw = service.issue(1, 10, TokenAction.PICKUP)
    with pytest.raises(TokenMismatch):
        service.consume(raw, 11, TokenAction.PICKUP)
    with pytest.raises(TokenMismatch):
        service.consume(raw, 10, TokenAction.RETURN)


def test_token_errado_nao_e_queimado(service):
    """Uma tentativa com veículo errado não deve invalidar o token."""
    raw = service.issue(1, 10, TokenAction.PICKUP)
    with pytest.raises(TokenMismatch):
        service.consume(raw, 11, TokenAction.PICKUP)
    assert service.consume(raw, 10, TokenAction.PICKUP).user_id == 1
