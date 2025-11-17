python
# utils/validators.py
# Módulo de funções utilitárias para validação de dados no projeto RH Control.

import re
from datetime import date

# Regex simples para validação de e-mail
EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")

def is_valid_email(email: str) -> bool:
    """Verifica se a string fornecida é um endereço de e-mail válido."""
    if not email or not isinstance(email, str):
        return False
    return bool(EMAIL_REGEX.fullmatch(email))

def is_valid_date_range(start_date: date, end_date: date) -> bool:
    """
    Verifica se o intervalo de datas é válido.
    A data de início deve ser menor ou igual à data de fim.
    """
    if not isinstance(start_date, date) or not isinstance(end_date, date):
        return False
    return start_date <= end_date

def is_valid_salary(salary: int) -> bool:
    """
    Verifica se o salário (armazenado em centavos) é um valor positivo.
    Assume que o salário deve ser um inteiro (centavos) e maior que zero.
    """
    if not isinstance(salary, int):
        return False
    return salary > 0

def is_valid_string(value: str, min_length: int = 1, max_length: int = 255) -> bool:
    """
    Verifica se a string não é vazia e está dentro do limite de tamanho.
    """
    if not isinstance(value, str):
        return False
    
    length = len(value.strip())
    return min_length <= length <= max_length

def is_valid_employee_id(employee_id: int) -> bool:
    """
    Verifica se o ID do funcionário é um inteiro positivo.
    """
    if not isinstance(employee_id, int):
        return False
    return employee_id > 0

# Exemplo de uso (opcional, para testes)
if __name__ == '__main__':
    print("--- Testando Validações ---")
    
    # Teste de E-mail
    print(f"teste@dominio.com é válido? {is_valid_email('teste@dominio.com')}") # True
    print(f"invalido@.com é válido? {is_valid_email('invalido@.com')}") # False
    
    # Teste de Intervalo de Datas
    hoje = date.today()
    amanha = hoje + timedelta(days=1)
    ontem = hoje - timedelta(days=1)
    
    print(f"Hoje a Amanhã é válido? {is_valid_date_range(hoje, amanha)}") # True
    print(f"Amanhã a Hoje é válido? {is_valid_date_range(amanha, hoje)}") # False
    
    # Teste de Salário
    print(f"Salário 500000 é válido? {is_valid_salary(500000)}") # True
    print(f"Salário 0 é válido? {is_valid_salary(0)}") # False
    
    # Teste de String
    print(f"'Nome' é válido? {is_valid_string('Nome', min_length=3)}") # True
    print(f"'' é válido? {is_valid_string('', min_length=1)}") # False