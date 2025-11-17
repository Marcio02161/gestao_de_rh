python
# init_db.py
# Arquivo responsável por inicializar o banco de dados do projeto RH Control
# e popular com dados de demonstração.

import os
from datetime import date, timedelta
from sqlalchemy import create_engine, Column, Integer, String, Date, ForeignKey, Text
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.ext.declarative import declarative_base
from werkzeug.security import generate_password_hash

# Configuração do Banco de Dados
# Usaremos um banco de dados SQLite para simplicidade.
DATABASE_FILE = 'rh_control.db'
DATABASE_URL = f'sqlite:///{DATABASE_FILE}'

# Define a base para as classes declarativas do SQLAlchemy
Base = declarative_base()

# --- Definição dos Modelos ---

class User(Base):
    """Modelo para a tabela de Usuários (acesso ao sistema)."""
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    is_admin = Column(Integer, default=0) # 1 para admin, 0 para usuário comum

    def set_password(self, password):
        """Gera o hash da senha para armazenamento seguro."""
        self.password_hash = generate_password_hash(password)

    def __repr__(self):
        return f"<User(username='{self.username}', email='{self.email}')>"

class Employee(Base):
    """Modelo para a tabela de Funcionários."""
    __tablename__ = 'employees'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    position = Column(String(100), nullable=False)
    department = Column(String(100), nullable=False)
    hire_date = Column(Date, nullable=False)
    salary = Column(Integer, nullable=False) # Armazenado em centavos para evitar problemas de ponto flutuante

    # Relacionamento com Afastamentos
    leaves = relationship("Leave", back_populates="employee")

    def __repr__(self):
        return f"<Employee(name='{self.name}', position='{self.position}')>"

class Leave(Base):
    """Modelo para a tabela de Afastamentos (Férias, Licenças, etc.)."""
    __tablename__ = 'leaves'

    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey('employees.id'), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    reason = Column(String(100), nullable=False)
    status = Column(String(50), default='Pendente') # Ex: 'Aprovado', 'Pendente', 'Rejeitado'

    # Relacionamento com Funcionário
    employee = relationship("Employee", back_populates="leaves")

    def __repr__(self):
        return f"<Leave(employee_id={self.employee_id}, reason='{self.reason}')>"

# --- Funções de Inicialização ---

def init_db(engine):
    """Cria todas as tabelas no banco de dados."""
    print(f"Verificando e criando o banco de dados em: {DATABASE_FILE}")
    # Se o arquivo existir, o SQLAlchemy apenas se conecta.
    # Se não existir, ele será criado.
    Base.metadata.create_all(engine)
    print("Tabelas criadas com sucesso.")

def insert_demo_data(Session):
    """Insere dados de demonstração nas tabelas."""
    session = Session()
    
    # 1. Dados de Usuários
    if session.query(User).count() == 0:
        print("Inserindo dados de demonstração para Usuários...")
        
        admin_user = User(username='admin', email='admin@rhcontrol.com', is_admin=1)
        admin_user.set_password('admin123') # Senha de demonstração
        
        common_user = User(username='joao.silva', email='joao.silva@rhcontrol.com', is_admin=0)
        common_user.set_password('senha123')
        
        session.add_all([admin_user, common_user])
        session.commit()
        print("Usuários de demonstração inseridos.")
    else:
        print("Tabela 'users' já contém dados. Pulando inserção de usuários.")

    # 2. Dados de Funcionários
    if session.query(Employee).count() == 0:
        print("Inserindo dados de demonstração para Funcionários...")
        
        employees_data = [
            Employee(name='Ana Paula Costa', position='Gerente de RH', department='Recursos Humanos', hire_date=date(2020, 1, 15), salary=850000),
            Employee(name='Bruno Mendes', position='Desenvolvedor Sênior', department='Tecnologia', hire_date=date(2018, 5, 20), salary=920000),
            Employee(name='Carla Oliveira', position='Analista Financeiro', department='Financeiro', hire_date=date(2021, 11, 1), salary=550000),
            Employee(name='Daniel Pereira', position='Assistente Administrativo', department='Administrativo', hire_date=date(2023, 3, 10), salary=300000),
        ]
        
        session.add_all(employees_data)
        session.commit()
        print("Funcionários de demonstração inseridos.")
    else:
        print("Tabela 'employees' já contém dados. Pulando inserção de funcionários.")
        
    # 3. Dados de Afastamentos
    if session.query(Leave).count() == 0:
        print("Inserindo dados de demonstração para Afastamentos...")
        
        # Recupera IDs dos funcionários para criar afastamentos
        ana = session.query(Employee).filter_by(name='Ana Paula Costa').first()
        bruno = session.query(Employee).filter_by(name='Bruno Mendes').first()
        
        if ana and bruno:
            leaves_data = [
                # Férias da Ana
                Leave(employee_id=ana.id, start_date=date.today() + timedelta(days=30), end_date=date.today() + timedelta(days=45), reason='Férias', status='Pendente'),
                # Licença Médica do Bruno (passada)
                Leave(employee_id=bruno.id, start_date=date.today() - timedelta(days=60), end_date=date.today() - timedelta(days=55), reason='Licença Médica', status='Aprovado'),
            ]
            
            session.add_all(leaves_data)
            session.commit()
            print("Afastamentos de demonstração inseridos.")
        else:
            print("Não foi possível encontrar funcionários para criar afastamentos de demonstração.")
    else:
        print("Tabela 'leaves' já contém dados. Pulando inserção de afastamentos.")

    session.close()

def main():
    """Função principal para executar a inicialização do banco de dados."""
    # 1. Cria o engine de conexão
    engine = create_engine(DATABASE_URL)
    
    # 2. Inicializa o banco de dados (cria tabelas)
    init_db(engine)
    
    # 3. Cria uma sessão de trabalho
    Session = sessionmaker(bind=engine)
    
    # 4. Insere os dados de demonstração
    insert_demo_data(Session)
    
    print("\nInicialização do banco de dados concluída com sucesso!")
    print(f"O arquivo do banco de dados '{DATABASE_FILE}' foi criado/atualizado.")

if __name__ == '__main__':
    # Verifica se o pacote 'werkzeug' e 'sqlalchemy' estão instalados
    try:
        import werkzeug.security
        import sqlalchemy
    except ImportError:
        print("Dependências faltando. Por favor, instale 'SQLAlchemy' e 'Werkzeug':")
        print("pip install SQLAlchemy Werkzeug")
        exit(1)
        
    main()