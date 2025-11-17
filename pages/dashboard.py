python
# pages/dashboard.py
# Módulo Flask Blueprint para a página principal (Dashboard) do RH Control.

from flask import Blueprint, render_template, session, redirect, url_for
import jwt
from typing import Optional

# Importa os serviços e utilitários
try:
    from funcionario import FuncionarioService
    from afastamento import AfastamentoService
    from utils.charts import generate_employee_distribution_chart, generate_leave_status_chart
    from auth import SECRET_KEY, ALGORITHM
except ImportError as e:
    print(f"Aviso: Dependências não encontradas. Usando mocks. Erro: {e}")
    class FuncionarioService:
        def get_all_employees(self): return []
    class AfastamentoService:
        def get_pending_leaves(self): return []
    def generate_employee_distribution_chart(): return None
    def generate_leave_status_chart(): return None
    SECRET_KEY = "mock_key"
    ALGORITHM = "HS256"

# Inicializa os serviços
employee_service = FuncionarioService()
leave_service = AfastamentoService()

# Define o Blueprint para as rotas do dashboard
dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

def get_user_info_from_session() -> Optional[dict]:
    """Decodifica o token JWT da sessão para obter informações do usuário."""
    token = session.get('user_token')
    if not token:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        # Token expirado, força logout
        session.pop('user_token', None)
        return None
    except jwt.InvalidTokenError:
        return None

@dashboard_bp.route('/')
def index():
    """
    Rota principal do Dashboard.
    Exibe informações resumidas e gráficos.
    """
    user_info = get_user_info_from_session()
    
    # Se o token for inválido ou expirado, redireciona para o login
    if not user_info:
        return redirect(url_for('login.login'))

    # 1. Coleta de Dados
    all_employees = employee_service.get_all_employees()
    total_employees = len(all_employees)
    
    pending_leaves = leave_service.get_pending_leaves()
    total_pending_leaves = len(pending_leaves)
    
    # 2. Geração de Gráficos (Retorna Base64)
    employee_chart_base64 = generate_employee_distribution_chart()
    leave_chart_base64 = generate_leave_status_chart()
    
    # 3. Prepara o Contexto para o Template
    context = {
        'username': user_info.get('username', 'Usuário'),
        'is_admin': user_info.get('is_admin', 0) == 1,
        'total_employees': total_employees,
        'total_pending_leaves': total_pending_leaves,
        'employee_chart': employee_chart_base64,
        'leave_chart': leave_chart_base64,
        'pending_leaves': pending_leaves[:5] # Exibe apenas os 5 primeiros
    }
    
    # Nota: O template 'dashboard.html' deve existir no diretório 'templates'
    return render_template('dashboard.html', **context)

# Exemplo de como registrar este Blueprint no app.py:
# app.register_blueprint(dashboard_bp)