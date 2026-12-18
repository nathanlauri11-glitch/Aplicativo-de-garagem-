from app.validators.cpf import is_valid_cpf


def test_cpf_valido_com_e_sem_mascara():
    assert is_valid_cpf("529.982.247-25")
    assert is_valid_cpf("52998224725")


def test_cpf_invalido():
    assert not is_valid_cpf("529.982.247-24")  # dígito errado
    assert not is_valid_cpf("111.111.111-11")  # todos iguais
    assert not is_valid_cpf("123")             # tamanho errado
    assert not is_valid_cpf("")
