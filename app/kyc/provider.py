"""Verificação de identidade (KYC).

O resto do sistema depende apenas de IdentityVerificationProvider.
Em produção, troque o mock por um provedor real (ex.: AWS Rekognition
Face Liveness ou um fornecedor brasileiro de KYC).
"""
from dataclasses import dataclass
from datetime import date
from typing import Protocol

from app.validators.cpf import is_valid_cpf


@dataclass(frozen=True)
class VerificationResult:
    passed: bool
    liveness_passed: bool
    reason: str | None
    provider_ref: str  # guardamos só a referência, nunca a imagem do rosto


class IdentityVerificationProvider(Protocol):
    def verify(
        self, cpf: str, birth_date: date, liveness_session_id: str
    ) -> VerificationResult: ...


def age_on(birth_date: date, today: date) -> int:
    had_birthday = (today.month, today.day) >= (birth_date.month, birth_date.day)
    return today.year - birth_date.year - (0 if had_birthday else 1)


class MockVerificationProvider:
    """Para desenvolvimento e demonstração. Não processa biometria."""

    def verify(
        self, cpf: str, birth_date: date, liveness_session_id: str
    ) -> VerificationResult:
        if not is_valid_cpf(cpf):
            return VerificationResult(False, False, "CPF inválido", "mock-0")
        if age_on(birth_date, date.today()) < 18:
            return VerificationResult(False, False, "Menor de 18 anos", "mock-0")
        # No mock, qualquer sessão que não comece com "fail" passa no liveness.
        live = not liveness_session_id.startswith("fail")
        return VerificationResult(
            live, live, None if live else "Liveness reprovado", "mock-1"
        )
