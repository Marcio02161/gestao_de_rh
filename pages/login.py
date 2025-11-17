python
# pages/login.py
# Módulo Flask Blueprint para a página de login (frontend/web).

from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from datetime import timedelta

# Importa o serviço de autenticação para validar as credenciais
try:
    from auth import AuthService
except ImportError:
    print("Aviso: auth.py não encontrado. Usando mock para AuthService.")
    class AuthService:
        def authenticate_and_generate_token(self, username, password):
            if username == "admin" and password == "admin123":
                return "mock_jwt_token"
            return None

# Inicializa o serviço de autenticação
auth_service = AuthService()

# Define o Blueprint para as rotas de autenticação
login_bp = Blueprint('login', __name__, url_prefix='/auth')

# Configurações de sessão (para Flask)
SESSION_TIMEOUT_MINUTES = 30

@login_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    Rota para exibir o formulário de login (GET) e processar o login (POST).
    """
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # 1. Tenta autenticar e obter o token
        token = auth_service.authenticate_and_generate_token(username, password)
        
        if token:
            # 2. Se a autenticação for bem-sucedida, armazena o token na sessão
            session['user_token'] = token
            session.permanent = True
            login_bp.permanent_session_lifetime = timedelta(minutes=SESSION_TIMEOUT_MINUTES)
            
            flash('Login realizado com sucesso!', 'success')
            # Redireciona para o dashboard ou página principal
            return redirect(url_for('dashboard.index')) 
        else:
            flash('Credenciais inválidas. Verifique seu nome de usuário e senha.', 'danger')
            
    # Se for GET ou falha no POST, exibe o formulário
    # Nota: O template 'login.html' deve existir no diretório 'templates'
    return render_template('login.html')

@login_bp.route('/logout')
def logout():
    """
    Rota para realizar o logout do usuário.
    """
    session.pop('user_token', None)
    flash('Você foi desconectado com sucesso.', 'info')
    return redirect(url_for('login.login'))

# Exemplo de como registrar este Blueprint no app.py:
# app.register_blueprint(login_bp)

# Exemplo de como usar o token na sessão para proteger outras rotas:
# @app.before_request
# def check_auth():
#     if 'user_token' not in session and request.endpoint not in ['login.login', 'static']:
#         return redirect(url_for('login.login'))