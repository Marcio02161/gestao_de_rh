python
# app.py
# Arquivo principal da aplicação RH Control, utilizando o framework Flask
# para expor as funcionalidades via API REST.

from flask import Flask, request, jsonify
from datetime import date, datetime
import json

# Importa os serviços e a lógica de autenticação
try:
    from usuario import UsuarioService
    from funcionario import FuncionarioService
    from afastamento import AfastamentoService
    from auth import AuthService, token_required, admin_required
    from init_db import main as init_db_main # Importa a função principal de inicialização
except ImportError as e:
    print(f"Erro de Importação: {e}. Certifique-se de que todos os arquivos (usuario.py, funcionario.py, etc.) estão presentes.")
    exit(1)

# Inicialização do Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = 'sua_chave_secreta_muito_segura' # Deve ser a mesma do auth.py

# Inicialização dos Serviços
user_service = UsuarioService()
employee_service = FuncionarioService()
leave_service = AfastamentoService()
auth_service = AuthService()

# --- Funções Auxiliares ---

def json_serial(obj):
    """Função para serializar objetos não JSON (como datetime.date)"""
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    raise TypeError(f"Objeto do tipo {type(obj)} não é serializável por JSON")

# --- Rotas Públicas ---

@app.route('/status', methods=['GET'])
def status():
    """Rota simples para verificar se a API está online."""
    return jsonify({"status": "online", "service": "RH Control API"}), 200

@app.route('/login', methods=['POST'])
def login():
    """Rota para autenticação de usuário e obtenção do token JWT."""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"message": "Nome de usuário e senha são obrigatórios"}), 400

    token = auth_service.authenticate_and_generate_token(username, password)

    if token:
        return jsonify({"token": token}), 200
    else:
        return jsonify({"message": "Credenciais inválidas"}), 401

# --- Rotas Protegidas (Requerem Token) ---

@app.route('/employees', methods=['GET'])
@token_required(auth_service)
def get_all_employees(current_user):
    """Retorna a lista de todos os funcionários."""
    employees = employee_service.get_all_employees()
    
    # Converte a lista de objetos SQLAlchemy para uma lista de dicionários
    employees_list = []
    for emp in employees:
        employees_list.append({
            "id": emp.id,
            "name": emp.name,
            "position": emp.position,
            "department": emp.department,
            "hire_date": emp.hire_date,
            "salary": emp.salary # Em centavos
        })
        
    # Usa a função auxiliar para serializar datas
    return json.dumps(employees_list, default=json_serial), 200, {'Content-Type': 'application/json'}

@app.route('/employees/<int:employee_id>', methods=['GET'])
@token_required(auth_service)
def get_employee_details(current_user, employee_id):
    """Retorna os detalhes de um funcionário específico."""
    employee = employee_service.get_employee_by_id(employee_id)
    
    if not employee:
        return jsonify({"message": "Funcionário não encontrado"}), 404
        
    # Retorna os detalhes e os afastamentos
    leaves = leave_service.get_employee_leaves(employee_id)
    
    employee_data = {
        "id": employee.id,
        "name": employee.name,
        "position": employee.position,
        "department": employee.department,
        "hire_date": employee.hire_date,
        "salary": employee.salary,
        "leaves": [{
            "id": l.id,
            "start_date": l.start_date,
            "end_date": l.end_date,
            "reason": l.reason,
            "status": l.status
        } for l in leaves]
    }
    
    return json.dumps(employee_data, default=json_serial), 200, {'Content-Type': 'application/json'}

# --- Rotas Protegidas (Requerem Admin) ---

@app.route('/admin/users', methods=['GET'])
@admin_required(auth_service)
def get_all_users(current_user):
    """Retorna a lista de todos os usuários (apenas para administradores)."""
    users = user_service.get_all_users()
    
    users_list = []
    for u in users:
        users_list.append({
            "id": u.id,
            "username": u.username,
            "email": u.email,
            "is_admin": bool(u.is_admin)
        })
        
    return jsonify(users_list), 200

@app.route('/admin/leaves/pending', methods=['GET'])
@admin_required(auth_service)
def get_pending_leaves(current_user):
    """Retorna a lista de afastamentos pendentes de aprovação."""
    pending_leaves = leave_service.get_pending_leaves()
    
    leaves_list = []
    for l in pending_leaves:
        # Busca o nome do funcionário para melhor visualização
        employee = employee_service.get_employee_by_id(l.employee_id)
        employee_name = employee.name if employee else "Desconhecido"
        
        leaves_list.append({
            "id": l.id,
            "employee_id": l.employee_id,
            "employee_name": employee_name,
            "start_date": l.start_date,
            "end_date": l.end_date,
            "reason": l.reason,
            "status": l.status
        })
        
    return json.dumps(leaves_list, default=json_serial), 200, {'Content-Type': 'application/json'}

# --- Inicialização da Aplicação ---

if __name__ == '__main__':
    # 1. Inicializa o banco de dados (cria tabelas e dados de demonstração)
    print("Iniciando a inicialização do banco de dados...")
    init_db_main()
    
    # 2. Inicia o servidor Flask
    print("\nIniciando o servidor Flask...")
    # Para rodar em ambiente de desenvolvimento
    app.run(debug=True, host='0.0.0.0', port=5000)