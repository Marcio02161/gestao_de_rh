# utils/__init__.py
# Este arquivo transforma o diretório 'utils' em um pacote Python.
# Ele pode ser usado para expor funções utilitárias definidas em outros módulos
# dentro deste diretório, facilitando a importação.

# Exemplo: Se tivéssemos um arquivo 'utils/formatters.py' com a função 'format_currency',
# poderíamos importá-la aqui para expor diretamente:
# from .formatters import format_currency

# Para o projeto RH Control, assumimos que ele será usado para agrupar funções
# como formatação de dados, validações, etc.

# O uso mais comum é deixá-lo vazio ou definir a lista de módulos a serem importados
# quando o pacote é importado com um asterisco (*).
__all__ = []