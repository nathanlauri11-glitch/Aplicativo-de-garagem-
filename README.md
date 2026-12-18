# Garagem Compartilhada

Plataforma para listar e alugar veículos guardados em um galpão. A retirada e a
devolução usam tokens seguros de uso único, após cadastro com verificação de
identidade (CPF, data de nascimento, reconhecimento facial e liveness).

## Estrutura

- `app/validators/cpf.py`: validação de CPF
- `app/kyc/provider.py`: interface de KYC + provedor simulado
- `app/security/tokens.py`: tokens de acesso (HMAC, expiração, uso único)
- `tests/`: testes unitários

## Rodando os testes

    pip install -r requirements.txt
    pytest

## Decisões de segurança e LGPD

- Imagens do rosto não são armazenadas; guardamos só o resultado e a referência do provedor.
- Tokens são armazenados apenas como HMAC.
- CPF deve ser guardado com hash/criptografia.
