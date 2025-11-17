python
# utils/charts.py
# Módulo responsável pela geração de gráficos e visualizações de dados
# para o projeto RH Control, utilizando Matplotlib.

import matplotlib.pyplot as plt
import pandas as pd
from io import BytesIO
import base64
from typing import List, Dict, Any

# Importa os serviços e modelos para obter os dados
try:
    from funcionario import FuncionarioService
    from afastamento import AfastamentoService
    from init_db import Employee, Leave
except ImportError:
    print("Aviso: Dependências de serviço não encontradas. Usando mocks.")
    class FuncionarioService:
        def get_all_employees(self): return []
    class AfastamentoService:
        def get_all_leaves(self): return []
    class Employee: pass
    class Leave: pass

# Inicializa os serviços
employee_service = FuncionarioService()
leave_service = AfastamentoService()

def _plot_to_base64(fig: plt.Figure) -> str:
    """Converte um objeto Matplotlib Figure para uma string Base64 (PNG)."""
    buf = BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight')
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode('utf-8')

def generate_employee_distribution_chart() -> Optional[str]:
    """
    Gera um gráfico de pizza mostrando a distribuição de funcionários por departamento.
    Retorna a imagem do gráfico em formato Base64.
    """
    employees: List[Employee] = employee_service.get_all_employees()
    
    if not employees:
        return None

    # 1. Coleta e processa os dados
    data = [{'department': emp.department} for emp in employees]
    df = pd.DataFrame(data)
    
    # Conta a frequência de cada departamento
    department_counts = df['department'].value_counts()
    
    # 2. Cria o gráfico
    fig, ax = plt.subplots(figsize=(8, 8))
    
    # Gráfico de Pizza
    wedges, texts, autotexts = ax.pie(
        department_counts, 
        labels=department_counts.index, 
        autopct='%1.1f%%', 
        startangle=90,
        textprops={'fontsize': 10}
    )
    
    ax.axis('equal')  # Garante que o gráfico de pizza seja um círculo.
    ax.set_title('Distribuição de Funcionários por Departamento', fontsize=14, fontweight='bold')
    
    # 3. Converte para Base64
    return _plot_to_base64(fig)

def generate_leave_status_chart() -> Optional[str]:
    """
    Gera um gráfico de barras mostrando a contagem de afastamentos por status.
    Retorna a imagem do gráfico em formato Base64.
    """
    leaves: List[Leave] = leave_service.get_all_leaves()
    
    if not leaves:
        return None

    # 1. Coleta e processa os dados
    data = [{'status': leave.status} for leave in leaves]
    df = pd.DataFrame(data)
    
    # Conta a frequência de cada status
    status_counts = df['status'].value_counts()
    
    # 2. Cria o gráfico
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Gráfico de Barras
    status_counts.plot(kind='bar', ax=ax, color=['skyblue', 'lightcoral', 'lightgreen'])
    
    ax.set_title('Status dos Pedidos de Afastamento', fontsize=14, fontweight='bold')
    ax.set_xlabel('Status', fontsize=12)
    ax.set_ylabel('Contagem', fontsize=12)
    ax.tick_params(axis='x', rotation=0) # Rotação zero para os rótulos do eixo X
    
    # Adiciona rótulos de valor nas barras
    for i, v in enumerate(status_counts):
        ax.text(i, v + 0.5, str(v), ha='center', fontweight='bold')
        
    # 3. Converte para Base64
    return _plot_to_base64(fig)

# Exemplo de uso (opcional, para testes)
if __name__ == '__main__':
    # Nota: Para este teste funcionar, você precisa ter executado o init_db.py
    # e ter as bibliotecas Matplotlib e Pandas instaladas.
    
    try:
        import pandas as pd
        import matplotlib.pyplot as plt
    except ImportError:
        print("Dependências faltando. Por favor, instale 'pandas' e 'matplotlib':")
        print("pip install pandas matplotlib")
        exit(1)
        
    print("--- Testando Geração de Gráficos ---")
    
    # Teste de Distribuição de Funcionários
    chart1_base64 = generate_employee_distribution_chart()
    if chart1_base64:
        print("\nGráfico de Distribuição de Funcionários gerado com sucesso (Base64).")
        # Para visualizar, você precisaria salvar o Base64 em um arquivo HTML ou decodificá-lo.
        # Exemplo de como decodificar e salvar:
        # with open("employee_distribution.png", "wb") as f:
        #     f.write(base64.b64decode(chart1_base64))
        # print("Gráfico salvo como employee_distribution.png")
    else:
        print("\nNão foi possível gerar o Gráfico de Distribuição (Sem dados de funcionários).")
        
    # Teste de Status de Afastamentos
    chart2_base64 = generate_leave_status_chart()
    if chart2_base64:
        print("\nGráfico de Status de Afastamentos gerado com sucesso (Base64).")
    else:
        print("\nNão foi possível gerar o Gráfico de Status de Afastamentos (Sem dados de afastamentos).")