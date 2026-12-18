from datetime import date

from app.kyc.provider import MockVerificationProvider, age_on


def test_idade():
    assert age_on(date(2000, 6, 15), date(2026, 6, 14)) == 25
    assert age_on(date(2000, 6, 15), date(2026, 6, 15)) == 26


def test_kyc_aprovado():
    r = MockVerificationProvider().verify("52998224725", date(1995, 1, 1), "ok-123")
    assert r.passed and r.liveness_passed


def test_kyc_reprova_cpf_menor_e_liveness():
    p = MockVerificationProvider()
    assert not p.verify("11111111111", date(1995, 1, 1), "ok").passed
    assert not p.verify("52998224725", date(2015, 1, 1), "ok").passed
    assert not p.verify("52998224725", date(1995, 1, 1), "fail-1").passed
