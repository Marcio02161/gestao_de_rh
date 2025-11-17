python
# backup.py
# Módulo responsável por realizar o backup do banco de dados SQLite.

import shutil
import os
from datetime import datetime
from typing import Optional

# Assume que o nome do arquivo do banco de dados é o mesmo definido em init_db.py
DB_FILE_NAME = 'rh_control.db'
BACKUP_DIR = 'backups'

def create_backup(db_file_path: str = DB_FILE_NAME, backup_dir: str = BACKUP_DIR) -> Optional[str]:
    """
    Cria uma cópia de backup do arquivo do banco de dados SQLite.

    Args:
        db_file_path: O caminho para o arquivo do banco de dados a ser copiado.
        backup_dir: O diretório onde o backup será salvo.

    Returns:
        O caminho completo para o arquivo de backup criado, ou None em caso de falha.
    """
    if not os.path.exists(db_file_path):
        print(f"Erro: Arquivo do banco de dados não encontrado em {db_file_path}")
        return None

    # 1. Cria o diretório de backup se não existir
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)
        print(f"Diretório de backup criado em: {backup_dir}")

    # 2. Gera o nome do arquivo de backup com timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file_name = f"backup_{timestamp}_{db_file_path}"
    backup_file_path = os.path.join(backup_dir, backup_file_name)

    # 3. Copia o arquivo do banco de dados
    try:
        # shutil.copy2 copia o arquivo e preserva metadados (como permissões)
        shutil.copy2(db_file_path, backup_file_path)
        print(f"Backup criado com sucesso em: {backup_file_path}")
        return backup_file_path
    except Exception as e:
        print(f"Erro ao criar o backup: {e}")
        return None

def clean_old_backups(backup_dir: str = BACKUP_DIR, days_to_keep: int = 7):
    """
    Remove arquivos de backup mais antigos que o número de dias especificado.
    """
    if not os.path.exists(backup_dir):
        return

    now = datetime.now()
    cutoff_date = now - timedelta(days=days_to_keep)
    
    deleted_count = 0
    
    for filename in os.listdir(backup_dir):
        file_path = os.path.join(backup_dir, filename)
        
        # Ignora diretórios e links simbólicos
        if not os.path.isfile(file_path):
            continue
            
        # Obtém a data de modificação do arquivo
        file_mod_time = datetime.fromtimestamp(os.path.getmtime(file_path))
        
        if file_mod_time < cutoff_date:
            try:
                os.remove(file_path)
                deleted_count += 1
                # print(f"Backup antigo removido: {filename}")
            except Exception as e:
                print(f"Erro ao remover arquivo {filename}: {e}")

    print(f"Limpeza de backups concluída. {deleted_count} arquivos antigos removidos.")


# Exemplo de uso (opcional, para testes)
if __name__ == '__main__':
    from datetime import timedelta
    
    # 1. Cria um arquivo de banco de dados mock para o teste, se não existir
    if not os.path.exists(DB_FILE_NAME):
        print(f"Criando arquivo mock: {DB_FILE_NAME}")
        with open(DB_FILE_NAME, 'w') as f:
            f.write("Dados de teste do banco de dados.")
            
    # 2. Cria o backup
    backup_path = create_backup()
    
    # 3. Simula um backup antigo para teste de limpeza
    if backup_path:
        print("\nSimulando backup antigo para teste de limpeza...")
        old_backup_name = f"backup_20230101_000000_{DB_FILE_NAME}"
        old_backup_path = os.path.join(BACKUP_DIR, old_backup_name)
        shutil.copy2(backup_path, old_backup_path)
        
        # Altera a data de modificação para ser antiga
        old_timestamp = (datetime.now() - timedelta(days=10)).timestamp()
        os.utime(old_backup_path, (old_timestamp, old_timestamp))
        
        # 4. Limpa backups mais antigos que 7 dias
        print("\nIniciando limpeza de backups...")
        clean_old_backups(days_to_keep=7)
        
        # 5. Verifica se o arquivo antigo foi removido
        if not os.path.exists(old_backup_path):
            print(f"Sucesso: O arquivo antigo {old_backup_name} foi removido.")
        else:
            print(f"Falha: O arquivo antigo {old_backup_name} não foi removido.")
            
    # 6. Limpa o arquivo mock do DB (opcional)
    # os.remove(DB_FILE_NAME)
    # shutil.rmtree(BACKUP_DIR)