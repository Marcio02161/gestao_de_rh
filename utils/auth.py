python
# auth.py
# Módulo responsável pela lógica de Autenticação (Login) e Autorização (Permissões)
# no projeto RH Control.

import jwt
from datetime import datetime, timedelta
from functools import wraps
from typing import Optional, Callable, Any

# Importa o serviço de usuário para verificar credenciais
try:
    from usuario import UsuarioService
    from init_db import User
except ImportError:
    print("Aviso: Dependências (usuario.py, init_db.py) não encontradas. Usando mocks.")
    class UsuarioService:
        def authenticate_user(self, username, password): return None
        def get_user_by_id(self, user_id): return None
        def is_admin(self, user): return False
    class User:
        def __init__(self, id, username, is_admin):
            self.id = id
            self.username = username
            self.is_admin = is_admin

# Chave secreta para assinar o JWT (DEVE ser mantida em segredo e em variáveis de ambiente)
SECRET_KEY = "sua_chave_secreta_muito_segura"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

class AuthService:
    """
    Classe de Serviço para gerenciar a geração e validação de tokens de autenticação.
    """
    
    def __init__(self):
        self.user_service = UsuarioService()

    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Gera um JSON Web Token (JWT) para o usuário autenticado."""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire, "sub": "access"})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt

    def authenticate_and_generate_token(self, username: str, password: str) -> Optional[str]:
        """
        Autentica o usuário e, se bem-sucedido, gera um token de acesso.
        """
        user = self.user_service.authenticate_user(username, password)
        if user:
            # Dados a serem incluídos no token
            token_data = {
                "user_id": user.id,
                "username": user.username,
                "is_admin": user.is_admin
            }
            return self.create_access_token(token_data)
        return None

    def decode_access_token(self, token: str) -> Optional[dict]:
        """Decodifica e valida o token de acesso."""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            # Verifica se o token é do tipo "access"
            if payload.get("sub") != "access":
                return None
            return payload
        except jwt.ExpiredSignatureError:
            # Token expirado
            return None
        except jwt.InvalidTokenError:
            # Token inválido (assinatura, formato, etc.)
            return None

# --- Funções de Autorização (Decoradores para Frameworks Web) ---

def token_required(auth_service: AuthService) -> Callable:
    """
    Decorador para proteger rotas, exigindo um token de acesso válido.
    Em um framework real, ele extrairia o token do cabeçalho Authorization.
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args: Any, **kwargs: Any) -> Any:
            # Simulação de extração de token (em um framework real, isso seria diferente)
            token = kwargs.get('token') # Assume que o token é passado como argumento
            
            if not token:
                return {"error": "Token de autenticação ausente"}, 401 # Não Autorizado

            payload = auth_service.decode_access_token(token)
            if not payload:
                return {"error": "Token inválido ou expirado"}, 401 # Não Autorizado

            # Adiciona o objeto User (ou apenas o payload) à função da rota
            user = auth_service.user_service.get_user_by_id(payload.get("user_id"))
            if not user:
                return {"error": "Usuário não encontrado"}, 401

            return f(current_user=user, *args, **kwargs)
        return decorated_function
    return decorator

def admin_required(auth_service: AuthService) -> Callable:
    """
    Decorador para proteger rotas, exigindo que o usuário seja administrador.
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        @token_required(auth_service) # Primeiro, garante que o token é válido
        def decorated_function(current_user: User, *args: Any, **kwargs: Any) -> Any:
            if not auth_service.user_service.is_admin(current_user):
                return {"error": "Acesso negado. Requer permissão de administrador"}, 403 # Proibido
            
            return f(current_user=current_user, *args, **kwargs)
        return decorated_function
    return decorator


# Exemplo de uso (opcional, para testes)
if __name__ == '__main__':
    print("--- Testando AuthService ---")
    auth_service = AuthService()
    
    # 1. Tentativa de Login e Geração de Token (Assumindo 'admin'/'admin123' existe)
    print("\nTentando autenticar 'admin'...")
    token = auth_service.authenticate_and_generate_token('admin', 'admin123')
    
    if token:
        print("Login bem-sucedido. Token gerado:")
        # print(token) # Não exibir o token completo
        
        # 2. Decodificação e Validação do Token
        payload = auth_service.decode_access_token(token)
        if payload:
            print(f"Token decodificado com sucesso. Usuário ID: {payload['user_id']}, Admin: {payload['is_admin']}")
            
            # 3. Testando o Decorador (Simulação de Rota)
            
            # Rota protegida por token
            @token_required(auth_service)
            def get_profile(current_user, token):
                return f"Acesso concedido. Perfil de {current_user.username}."

            # Rota protegida por admin
            @admin_required(auth_service)
            def admin_panel(current_user, token):
                return f"Acesso de ADMIN concedido. Bem-vindo, {current_user.username}."

            print("\nTestando rota protegida por token:")
            print(get_profile(token=token))
            
            print("\nTestando rota protegida por admin:")
            print(admin_panel(token=token))
            
        else:
            print("Falha ao decodificar o token.")
    else:
        print("Falha na autenticação. Verifique se o init_db.py foi executado.")
