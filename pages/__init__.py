# pages/__init__.py
# Este arquivo transforma o diretório 'pages' em um pacote Python.
# Em um projeto Flask/Django, ele é comumente usado para registrar
# Blueprints (Flask) ou importar views (Django) para que sejam
# reconhecidas pela aplicação principal.

# Para o projeto RH Control, assumimos que ele será usado para agrupar
# diferentes módulos de rotas (ex: pages/auth.py, pages/dashboard.py).

# Exemplo de como importar e expor um Blueprint (se estivéssemos usando Blueprints no Flask):
# from .dashboard import dashboard_bp
# from .auth import auth_bp

# __all__ = ['dashboard_bp', 'auth_bp']

# Por enquanto, o arquivo pode permanecer vazio, servindo apenas para
# marcar o diretório como um pacote.