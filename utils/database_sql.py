python
# database_sql.py
# Módulo responsável por centralizar a configuração do banco de dados
# e fornecer a sessão de conexão para o restante da aplicação.

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager

# Configuração do Banco de Dados
# Reutiliza o nome do arquivo de banco de dados definido em init_db.py
DATABASE_FILE = 'rh_control.db'
DATABASE_URL = f'sqlite:///{DATABASE_FILE}'

# 1. Cria o Engine de Conexão
# O 'check_same_thread=False' é necessário apenas para SQLite,
# pois o SQLAlchemy assume que cada thread usará sua própria sessão.
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

# 2. Cria a Sessão Local
# Esta é a classe que será usada para criar sessões de banco de dados.
# 'autocommit=False' e 'autoflush=False' são configurações padrão para sessões.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. Cria a Base Declarativa
# A partir desta classe, todos os modelos de banco de dados serão herdados.
Base = declarative_base()

# 4. Função de Utilidade para Obter a Sessão (Context Manager ou Generator)
# Esta função é ideal para ser usada em APIs (como FastAPI ou Flask)
# para garantir que a sessão seja fechada após a requisição.

@contextmanager
def get_db():
    """
    Fornece uma sessão de banco de dados e garante que ela seja fechada
    após o uso, mesmo em caso de exceção.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Exemplo de uso (opcional)
if __name__ == '__main__':
    print(f"URL do Banco de Dados: {DATABASE_URL}")
    
    # Testando a conexão e a sessão
    try:
        with get_db() as db:
            # Tenta executar uma operação simples para verificar a conexão
            # Se o init_db.py tiver sido executado, a tabela 'users' existe.
            from sqlalchemy import text
            result = db.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='users'"))
            
            if result.fetchone():
                print("Conexão com o banco de dados estabelecida com sucesso.")
            else:
                print("Conexão estabelecida, mas a tabela 'users' não foi encontrada. Execute init_db.py.")
                
    except Exception as e:
        print(f"Erro ao conectar ou testar o banco de dados: {e}")
