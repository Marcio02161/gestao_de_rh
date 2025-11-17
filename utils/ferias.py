python
# ferias.py
# Módulo responsável pela lógica de negócios específica para o cálculo e gerenciamento
# de férias (ferias) de funcionários no projeto RH Control, seguindo a lógica CLT.

from datetime import date, timedelta
from typing import Tuple, Optional

# Importa o modelo Employee para usar seus dados (data de contratação)
try:
    from init_db import Employee
except ImportError:
    print("Aviso: init_db.py não encontrado. Usando classe mock para Employee.")
    class Employee:
        def __init__(self, hire_date):
            self.hire_date = hire_date
            self.id = 999
            self.name = "Mock Employee"


class FeriasService:
    """
    Classe de Serviço para gerenciar o cálculo de férias de acordo com a CLT.
    """
    
    # Constantes
    DAYS_IN_AQUISITIVE_PERIOD = 365
    MAX_VACATION_DAYS = 30

    def calculate_aquisitive_period(self, hire_date: date, reference_date: date = date.today()) -> Tuple[date, date]:
        """
        Calcula o período aquisitivo atual do funcionário com base na data de contratação.
        O período aquisitivo é de 12 meses a partir da data de contratação.
        """
        # Calcula o número de anos completos desde a contratação
        years_worked = (reference_date - hire_date).days // self.DAYS_IN_AQUISITIVE_PERIOD
        
        # Início do período aquisitivo atual
        aquisitive_start = hire_date.replace(year=hire_date.year + years_worked)
        
        # Se a data de referência for anterior ao início do período atual,
        # significa que o período aquisitivo ainda não começou ou está no anterior.
        if aquisitive_start > reference_date:
            aquisitive_start = hire_date.replace(year=hire_date.year + years_worked - 1)
            
        # Fim do período aquisitivo atual (12 meses após o início)
        aquisitive_end = aquisitive_start + timedelta(days=self.DAYS_IN_AQUISITIVE_PERIOD) - timedelta(days=1)
        
        return aquisitive_start, aquisitive_end

    def is_eligible(self, employee: Employee, reference_date: date = date.today()) -> bool:
        """
        Verifica se o funcionário completou o período aquisitivo de 12 meses.
        """
        if not employee.hire_date:
            return False
            
        # O funcionário é elegível se a data de referência for maior que o fim do primeiro período aquisitivo
        first_aquisitive_end = employee.hire_date + timedelta(days=self.DAYS_IN_AQUISITIVE_PERIOD)
        
        return reference_date >= first_aquisitive_end

    def get_available_days(self, employee: Employee) -> int:
        """
        Retorna o número de dias de férias disponíveis para o funcionário.
        
        NOTA: Em um sistema real, esta função precisaria interagir com o banco de dados
        para subtrair dias já gozados e faltas não justificadas.
        Aqui, para simplificar, retorna o máximo se for elegível.
        """
        if not self.is_eligible(employee):
            return 0
            
        # Lógica simplificada: Se elegível, tem 30 dias.
        # A lógica real envolveria:
        # 1. Calcular o período aquisitivo mais recente completo.
        # 2. Consultar a tabela de Afastamentos (Leave) para ver quantos dias foram gozados
        #    dentro do período concessivo.
        # 3. Consultar faltas não justificadas para reduzir os dias (CLT).
        
        # Para fins de demonstração, assumimos que o funcionário tem o máximo de dias
        # se o período aquisitivo mais recente estiver completo.
        
        return self.MAX_VACATION_DAYS

    def get_concessive_period(self, employee: Employee) -> Tuple[date, date]:
        """
        Calcula o período concessivo (12 meses após o fim do aquisitivo)
        """
        aquisitive_start, aquisitive_end = self.calculate_aquisitive_period(employee.hire_date)
        
        concessive_start = aquisitive_end + timedelta(days=1)
        concessive_end = concessive_start + timedelta(days=self.DAYS_IN_AQUISITIVE_PERIOD) - timedelta(days=1)
        
        return concessive_start, concessive_end

# Exemplo de uso (opcional, para testes)
if __name__ == '__main__':
    print("--- Testando FeriasService (Lógica CLT) ---")
    service = FeriasService()
    
    # Funcionário 1: Contratado há mais de 1 ano (Elegível)
    hire_date_eligible = date(2023, 1, 1)
    employee_eligible = Employee(hire_date=hire_date_eligible)
    
    # Funcionário 2: Contratado recentemente (Não Elegível)
    hire_date_not_eligible = date.today() - timedelta(days=100)
    employee_not_eligible = Employee(hire_date=hire_date_not_eligible)
    
    print("\n--- Funcionário Elegível (Contratado em 01/01/2023) ---")
    
    # Período Aquisitivo
    aquisitive_start, aquisitive_end = service.calculate_aquisitive_period(hire_date_eligible)
    print(f"Data de Contratação: {hire_date_eligible}")
    print(f"Período Aquisitivo Atual: {aquisitive_start} a {aquisitive_end}")
    
    # Elegibilidade
    is_eligible = service.is_eligible(employee_eligible)
    print(f"É elegível para férias? {is_eligible}")
    
    # Dias Disponíveis
    available_days = service.get_available_days(employee_eligible)
    print(f"Dias de Férias Disponíveis: {available_days}")
    
    # Período Concessivo
    concessive_start, concessive_end = service.get_concessive_period(employee_eligible)
    print(f"Período Concessivo: {concessive_start} a {concessive_end}")
    
    print("\n--- Funcionário Não Elegível (Contratado recentemente) ---")
    
    # Período Aquisitivo
    aquisitive_start, aquisitive_end = service.calculate_aquisitive_period(hire_date_not_eligible)
    print(f"Data de Contratação: {hire_date_not_eligible}")
    print(f"Período Aquisitivo Atual: {aquisitive_start} a {aquisitive_end}")
    
    # Elegibilidade
    is_eligible = service.is_eligible(employee_not_eligible)
    print(f"É elegível para férias? {is_eligible}")
    
    # Dias Disponíveis
    available_days = service.get_available_days(employee_not_eligible)
    print(f"Dias de Férias Disponíveis: {available_days}")