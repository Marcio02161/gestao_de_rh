python
# usuario.py
# Módulo responsável pela lógica de negócios e persistência de dados
# relacionados aos Usuários (acesso e autenticação) no projeto RH Control.

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from werkzeug.security import generate_password_hash, check_password_hash
from typing import List, Optional

# Importa o modelo User e a configuração do banco de dados
try:
    from init_db import User, DATABASE_URL
except ImportError:
    # Se init_db não estiver disponível, define um mock para o exemplo
    print("Aviso: init_db.py não encontrado. Usando classe mock para User.")
    class MockBase:
        def __init__(self, **kwargs):
            for key, value in kwargs.items():
                setattr(self, key, value)
    
    class User(MockBase):
        def set_password(self, password):
            self.password_hash = generate_password_hash(password)
            
    DATABASE_URL = 'sqlite:///rh_control.db'


class UsuarioService:
    """
    Classe de Serviço para gerenciar operações CRUD e lógicas de autenticação
    relacionadas aos Usuários.
    """
    
    def __init__(self):
        """Inicializa o motor do banco de dados e a sessão."""
        self.engine = create_engine(DATABASE_URL)
        self.Session = sessionmaker(bind=self.engine)

    def _get_session(self):
        """Retorna uma nova sessão de banco de dados."""
        return self.Session()

    def create_user(self, username: str, email: str, password: str, is_admin: bool = False) -> Optional[User]:
        """Cria um novo usuário no banco de dados com a senha hasheada."""
        session = self._get_session()
        try:
            # Verifica se o nome de usuário ou email já existem
            if session.query(User).filter((User.username == username) | (User.email == email)).first():
                print("Erro: Nome de usuário ou email já em uso.")
                return None
                
            new_user = User(
                username=username,
                email=email,
                is_admin=1 if is_admin else 0
            )
            new_user.set_password(password) # Hash da senha
            
            session.add(new_user)
            session.commit()
            return new_user
        except Exception as e:
            session.rollback()
            print(f"Erro ao criar usuário: {e}")
            raise
        finally:
            session.close()

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Busca um usuário pelo nome de usuário."""
        session = self._get_session()
        try:
            user = session.query(User).filter_by(username=username).first()
            return user
        finally:
            session.close()

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Busca um usuário pelo ID."""
        session = self._get_session()
        try:
            user = session.query(User).filter_by(id=user_id).first()
            return user
        finally:
            session.close()

    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Autentica o usuário verificando a senha hasheada."""
        user = self.get_user_by_username(username)
        if user and check_password_hash(user.password_hash, password):
            return user
        return None

    def is_admin(self, user: User) -> bool:
        """Verifica se o usuário tem permissões de administrador."""
        return user.is_admin == 1

    def get_all_users(self) -> List[User]:
        """Retorna a lista de todos os usuários."""
        session = self._get_session()
        try:
            users = session.query(User).all()
            return users
        finally:
            session.close()

    def delete_user(self, user_id: int) -> bool:
        """Deleta um usuário pelo ID."""
        session = self._get_session()
        try:
            user = session.query(User).filter_by(id=user_id).first()
            if user:
                session.delete(user)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            print(f"Erro ao deletar usuário: {e}")
            raise
        finally:
            session.close()

# Exemplo de uso (opcional, para testes)
if __name__ == '__main__':
    # Nota: Para este exemplo funcionar, você precisa ter executado o init_db.py primeiro
    # para criar o banco de dados e as tabelas.
    
    print("--- Testando UsuarioService ---")
    service = UsuarioService()
    
    # 1. Tenta autenticar o usuário admin (criado em init_db.py)
    admin_user = service.authenticate_user('admin', 'admin123')
    if admin_user:
        print(f"\nAutenticação bem-sucedida para o usuário: {admin_user.username}")
        print(f"É administrador? {service.is_admin(admin_user)}")
    else:
        print("\nFalha na autenticação do usuário 'admin'.")

    # 2. Tenta autenticar com senha errada
    failed_auth = service.authenticate_user('admin', 'senhaerrada')
    if not failed_auth:
        print("Tentativa de autenticação com senha errada falhou (Comportamento esperado).")

    # 3. Criar um novo usuário de teste
    try:
        new_test_user = service.create_user(
            username='teste_user',
            email='teste@rhcontrol.com',
            password='testepassword',
            is_admin=False
        )
        if new_test_user:
            print(f"\nNovo usuário criado: {new_test_user.username} (ID: {new_test_user.id})")
            
            # 4. Deletar o usuário de teste
            if service.delete_user(new_test_user.id):
                print(f"Usuário ID {new_test_user.id} deletado com sucesso.")
            else:
                print(f"Falha ao deletar usuário ID {new_test_user.id}.")
                
    except Exception as e:
        print(f"\nOcorreu um erro durante o teste de CRUD de Usuário: {e}")
        print("Certifique-se de que o init_db.py foi executado e as dependências estão instaladas.")
