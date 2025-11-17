python
# config.py
# Módulo responsável por centralizar todas as configurações da aplicação
# em diferentes classes de ambiente.

import os
from datetime import timedelta

# Variável de ambiente para determinar o ambiente de execução
# Se não for definida, assume 'development'
ENV = os.environ.get('FLASK_ENV', 'development')

class Config:
    """
    Configuração Base, comum a todos os ambientes.
    Contém valores padrão e configurações de segurança.
    """
    # Configurações Gerais do Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'chave_secreta_padrao_para_desenvolvimento')
    
    # Configurações de Banco de Dados (SQLite padrão)
    DATABASE_FILE = 'rh_control.db'
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{DATABASE_FILE}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Configurações de Autenticação (JWT)
    JWT_SECRET_KEY = SECRET_KEY # Reutiliza a chave secreta do Flask
    JWT_ALGORITHM = "HS256"
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=30)
    
    # Configurações de Sessão (Flask)
    SESSION_PERMANENT = True
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)
    
    # Configurações de E-mail (SMTP)
    SMTP_SERVER = os.environ.get('SMTP_SERVER', 'smtp.exemplo.com')
    SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
    SMTP_USERNAME = os.environ.get('SMTP_USERNAME', 'seu_email@exemplo.com')
    SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', 'sua_senha_segura')
    SENDER_EMAIL = os.environ.get('SENDER_EMAIL', 'rh-control@exemplo.com')

class DevelopmentConfig(Config):
    """
    Configuração para o ambiente de Desenvolvimento.
    """
    DEBUG = True
    TESTING = True
    # Usa um banco de dados SQLite local
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{Config.DATABASE_FILE}'

class ProductionConfig(Config):
    """
    Configuração para o ambiente de Produção.
    """
    DEBUG = False
    TESTING = False
    # Desativa o debug e usa variáveis de ambiente para o banco de dados
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'postgresql://user:password@host:port/dbname')
    
    # Aumenta a expiração do token para produção (exemplo)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)

class TestingConfig(Config):
    """
    Configuração para o ambiente de Teste.
    """
    TESTING = True
    # Usa um banco de dados em memória para testes rápidos
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    
# Mapeamento para fácil acesso
config_by_name = dict(
    development=DevelopmentConfig,
    production=ProductionConfig,
    testing=TestingConfig
)

def get_config(env_name: str = ENV) -> Config:
    """
    Retorna a classe de configuração apropriada com base no nome do ambiente.
    """
    return config_by_name.get(env_name, DevelopmentConfig)

# Exemplo de uso (opcional, para testes)
if __name__ == '__main__':
    # Exemplo de como obter a configuração de desenvolvimento
    dev_config = get_config('development')
    print("--- Configuração de Desenvolvimento ---")
    print(f"DEBUG: {dev_config.DEBUG}")
    print(f"DB URI: {dev_config.SQLALCHEMY_DATABASE_URI}")
    print(f"JWT Expira em: {dev_config.JWT_ACCESS_TOKEN_EXPIRES}")
    
    # Exemplo de como obter a configuração de produção
    prod_config = get_config('production')
    print("\n--- Configuração de Produção ---")
    print(f"DEBUG: {prod_config.DEBUG}")
    print(f"DB URI: {prod_config.SQLALCHEMY_DATABASE_URI}")
    print(f"SMTP Server: {prod_config.SMTP_SERVER}")