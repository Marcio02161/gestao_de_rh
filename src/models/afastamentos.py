python
# afastamento.py
# Módulo responsável pela lógica de negócios e persistência de dados
# relacionados aos Afastamentos (Leaves) no projeto RH Control.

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


class AfastamentoService:
    """
    Classe de Serviço para gerenciar operações CRUD e lógicas de negócio
    relacionadas aos Afastamentos (Leaves).
    """
    
    def __init__(self):
        """Inicializa o motor do banco de dados e a sessão."""
        self.engine = create_engine(DATABASE_URL)
        self.Session = sessionmaker(bind=self.engine)

    def _get_session(self):
        """Retorna uma nova sessão de banco de dados."""
        return self.Session()

    def create_leave(self, employee_id: int, start_date: date, end_date: date, reason: str, status: str = 'Pendente') -> Optional[Leave]:
        """Cria um novo registro de afastamento no banco de dados."""
        session = self._get_session()
        try:
            # 1. Verifica se o funcionário existe
            employee = session.query(Employee).filter_by(id=employee_id).first()
            if not employee:
                print(f"Erro: Funcionário com ID {employee_id} não encontrado.")
                return None
                
            # 2. Cria o novo afastamento
            new_leave = Leave(
                employee_id=employee_id,
                start_date=start_date,
                end_date=end_date,
                reason=reason,
                status=status
            )
            session.add(new_leave)
            session.commit()
            return new_leave
        except Exception as e:
            session.rollback()
            print(f"Erro ao criar afastamento: {e}")
            raise
        finally:
            session.close()

    def get_leave_by_id(self, leave_id: int) -> Optional[Leave]:
        """Busca um registro de afastamento pelo ID."""
        session = self._get_session()
        try:
            leave = session.query(Leave).filter_by(id=leave_id).first()
            return leave
        finally:
            session.close()

    def get_all_leaves(self) -> List[Leave]:
        """Retorna a lista de todos os afastamentos."""
        session = self._get_session()
        try:
            leaves = session.query(Leave).all()
            return leaves
        finally:
            session.close()

    def update_leave_status(self, leave_id: int, new_status: str) -> Optional[Leave]:
        """Atualiza o status de um afastamento (ex: 'Aprovado', 'Rejeitado')."""
        session = self._get_session()
        try:
            leave = session.query(Leave).filter_by(id=leave_id).first()
            if leave:
                leave.status = new_status
                session.commit()
                return leave
            return None
        except Exception as e:
            session.rollback()
            print(f"Erro ao atualizar status do afastamento: {e}")
            raise
        finally:
            session.close()

    def delete_leave(self, leave_id: int) -> bool:
        """Deleta um registro de afastamento pelo ID."""
        session = self._get_session()
        try:
            leave = session.query(Leave).filter_by(id=leave_id).first()
            if leave:
                session.delete(leave)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            print(f"Erro ao deletar afastamento: {e}")
            raise
        finally:
            session.close()

    def get_pending_leaves(self) -> List[Leave]:
        """Retorna todos os afastamentos com status 'Pendente'."""
        session = self._get_session()
        try:
            pending_leaves = session.query(Leave).filter_by(status='Pendente').all()
            return pending_leaves
        finally:
            session.close()

# Exemplo de uso (opcional, para testes)
if __name__ == '__main__':
    # Nota: Para este exemplo funcionar, você precisa ter executado o init_db.py primeiro
    # para criar o banco de dados e as tabelas, e ter funcionários cadastrados.
    
    print("--- Testando AfastamentoService ---")
    service = AfastamentoService()
    
    # 1. Listar todos os afastamentos
    all_leaves = service.get_all_leaves()
    print(f"\nTotal de afastamentos registrados: {len(all_leaves)}")
    
    # 2. Listar afastamentos pendentes
    pending_leaves = service.get_pending_leaves()
    print(f"Total de afastamentos pendentes: {len(pending_leaves)}")
    
    # 3. Criar um novo afastamento (Assumindo que o funcionário com ID 1 existe)
    employee_id_test = 1
    try:
        new_leave = service.create_leave(
            employee_id=employee_id_test,
            start_date=date.today() + timedelta(days=60),
            end_date=date.today() + timedelta(days=75),
            reason="Férias Adicionais",
            status='Pendente'
        )
        if new_leave:
            print(f"\nNovo afastamento criado (ID: {new_leave.id}) para o funcionário {employee_id_test}.")
            
            # 4. Atualizar o status do novo afastamento
            updated_leave = service.update_leave_status(new_leave.id, 'Aprovado')
            print(f"Status do afastamento ID {updated_leave.id} atualizado para: {updated_leave.status}")
            
            # 5. Deletar o afastamento
            if service.delete_leave(new_leave.id):
                print(f"Afastamento ID {new_leave.id} deletado com sucesso.")
            else:
                print(f"Falha ao deletar afastamento ID {new_leave.id}.")
                
    except Exception as e:
        print(f"\nOcorreu um erro durante o teste de CRUD de Afastamento: {e}")
        print("Certifique-se de que o init_db.py foi executado e as dependências estão instaladas.")
