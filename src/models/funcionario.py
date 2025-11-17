python
# funcionario.py
# Módulo responsável pela lógica de negócios e persistência de dados
# relacionados aos Funcionários no projeto RH Control.

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import date
from typing import List, Optional

# Importa os modelos definidos no init_db.py para reutilização
# Em um projeto real, esses modelos estariam em um arquivo separado (ex: models.py)
# Para este exemplo, assumimos que os modelos Employee e Leave estão disponíveis.
try:
    from init_db import Employee, Leave, DATABASE_URL
except ImportError:
    # Se init_db não estiver disponível, define um mock para o exemplo
    print("Aviso: init_db.py não encontrado. Usando classes mock para Employee e Leave.")
    class MockBase:
        def __init__(self, **kwargs):
            for key, value in kwargs.items():
                setattr(self, key, value)
    
    class Employee(MockBase):
        pass
    
    class Leave(MockBase):
        pass
    
    DATABASE_URL = 'sqlite:///rh_control.db'


class FuncionarioService:
    """
    Classe de Serviço para gerenciar operações CRUD e lógicas de negócio
    relacionadas aos Funcionários.
    """
    
    def __init__(self):
        """Inicializa o motor do banco de dados e a sessão."""
        self.engine = create_engine(DATABASE_URL)
        self.Session = sessionmaker(bind=self.engine)

    def _get_session(self):
        """Retorna uma nova sessão de banco de dados."""
        return self.Session()

    def create_employee(self, name: str, position: str, department: str, hire_date: date, salary: int) -> Employee:
        """Cria um novo funcionário no banco de dados."""
        session = self._get_session()
        try:
            new_employee = Employee(
                name=name,
                position=position,
                department=department,
                hire_date=hire_date,
                salary=salary
            )
            session.add(new_employee)
            session.commit()
            return new_employee
        except Exception as e:
            session.rollback()
            print(f"Erro ao criar funcionário: {e}")
            raise
        finally:
            session.close()

    def get_employee_by_id(self, employee_id: int) -> Optional[Employee]:
        """Busca um funcionário pelo ID."""
        session = self._get_session()
        try:
            employee = session.query(Employee).filter_by(id=employee_id).first()
            return employee
        finally:
            session.close()

    def get_all_employees(self) -> List[Employee]:
        """Retorna a lista de todos os funcionários."""
        session = self._get_session()
        try:
            employees = session.query(Employee).all()
            return employees
        finally:
            session.close()

    def update_employee(self, employee_id: int, **kwargs) -> Optional[Employee]:
        """Atualiza os dados de um funcionário existente."""
        session = self._get_session()
        try:
            employee = session.query(Employee).filter_by(id=employee_id).first()
            if employee:
                for key, value in kwargs.items():
                    if hasattr(employee, key):
                        setattr(employee, key, value)
                session.commit()
                return employee
            return None
        except Exception as e:
            session.rollback()
            print(f"Erro ao atualizar funcionário: {e}")
            raise
        finally:
            session.close()

    def delete_employee(self, employee_id: int) -> bool:
        """Deleta um funcionário pelo ID."""
        session = self._get_session()
        try:
            employee = session.query(Employee).filter_by(id=employee_id).first()
            if employee:
                # Opcional: Deletar afastamentos relacionados (depende da configuração do DB)
                # Neste exemplo, assumimos que o CASCADE não está configurado
                session.query(Leave).filter_by(employee_id=employee_id).delete()
                
                session.delete(employee)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            print(f"Erro ao deletar funcionário: {e}")
            raise
        finally:
            session.close()

    def get_employee_leaves(self, employee_id: int) -> List[Leave]:
        """Retorna todos os afastamentos de um funcionário específico."""
        session = self._get_session()
        try:
            leaves = session.query(Leave).filter_by(employee_id=employee_id).all()
            return leaves
        finally:
            session.close()

# Exemplo de uso (opcional, para testes)
if __name__ == '__main__':
    # Nota: Para este exemplo funcionar, você precisa ter executado o init_db.py primeiro
    # para criar o banco de dados e as tabelas.
    
    print("--- Testando FuncionarioService ---")
    service = FuncionarioService()
    
    # 1. Listar todos os funcionários
    all_employees = service.get_all_employees()
    print(f"\nTotal de funcionários: {len(all_employees)}")
    if all_employees:
        print(f"Primeiro funcionário: {all_employees[0].name}")
        
        # 2. Buscar um funcionário específico (usando o ID do primeiro)
        first_id = all_employees[0].id
        employee = service.get_employee_by_id(first_id)
        print(f"\nBuscando funcionário ID {first_id}: {employee.name}")
        
        # 3. Listar afastamentos do funcionário
        leaves = service.get_employee_leaves(first_id)
        print(f"Afastamentos de {employee.name}: {len(leaves)}")
        for leave in leaves:
            print(f"  - {leave.reason} ({leave.start_date} a {leave.end_date})")

    # 4. Criar um novo funcionário
    try:
        new_emp = service.create_employee(
            name="Novo Teste",
            position="Estagiário",
            department="RH",
            hire_date=date.today(),
            salary=150000
        )
        print(f"\nNovo funcionário criado: {new_emp.name} (ID: {new_emp.id})")
        
        # 5. Atualizar o funcionário
        updated_emp = service.update_employee(new_emp.id, position="Estagiário Sênior", salary=200000)
        print(f"Funcionário atualizado: {updated_emp.name}, Nova Posição: {updated_emp.position}")
        
        # 6. Deletar o funcionário
        if service.delete_employee(new_emp.id):
            print(f"Funcionário ID {new_emp.id} deletado com sucesso.")
        else:
            print(f"Falha ao deletar funcionário ID {new_emp.id}.")
            
    except Exception as e:
        print(f"\nOcorreu um erro durante o teste de CRUD: {e}")
        print("Certifique-se de que o init_db.py foi executado e as dependências estão instaladas.")
