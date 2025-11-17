python
# utils/notifications.py
# Módulo responsável pelo envio de notificações (e-mail) no projeto RH Control.

import smtplib
from email.mime.text import MIMEText
from typing import List

# Configurações de E-mail (Devem ser carregadas de variáveis de ambiente ou arquivo de config)
SMTP_SERVER = "smtp.exemplo.com"
SMTP_PORT = 587  # Ou 465 para SSL
SMTP_USERNAME = "seu_email@exemplo.com"
SMTP_PASSWORD = "sua_senha_segura"
SENDER_EMAIL = "rh-control@exemplo.com"

class NotificationService:
    """
    Classe de Serviço para gerenciar o envio de notificações por e-mail.
    Em um ambiente de produção, esta classe faria a conexão real com um servidor SMTP.
    """
    
    def __init__(self):
        # Em um projeto real, a conexão SMTP seria inicializada aqui
        pass

    def _send_email(self, recipient_email: str, subject: str, body: str) -> bool:
        """
        Função interna para simular ou realizar o envio de e-mail.
        """
        if SMTP_SERVER == "smtp.exemplo.com":
            print(f"\n--- SIMULAÇÃO DE ENVIO DE E-MAIL ---")
            print(f"PARA: {recipient_email}")
            print(f"ASSUNTO: {subject}")
            print(f"CORPO:\n{body}")
            print(f"-----------------------------------\n")
            return True # Simula sucesso
        
        # Lógica de envio real (descomentar e configurar para produção)
        # try:
        #     msg = MIMEText(body)
        #     msg['Subject'] = subject
        #     msg['From'] = SENDER_EMAIL
        #     msg['To'] = recipient_email
            
        #     with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        #         server.starttls() # Usar TLS
        #         server.login(SMTP_USERNAME, SMTP_PASSWORD)
        #         server.sendmail(SENDER_EMAIL, recipient_email, msg.as_string())
        #     return True
        # except Exception as e:
        #     print(f"Erro real ao enviar e-mail para {recipient_email}: {e}")
        #     return False
        
        return False

    def notify_leave_status(self, recipient_email: str, employee_name: str, reason: str, status: str) -> bool:
        """
        Notifica o funcionário sobre a mudança de status de seu afastamento.
        """
        subject = f"Atualização de Status de Afastamento: {status}"
        
        body = f"""
Prezado(a) {employee_name},

Seu pedido de afastamento por motivo de "{reason}" foi atualizado.

Novo Status: {status}

Por favor, verifique o sistema RH Control para mais detalhes.

Atenciosamente,
Equipe de Recursos Humanos
"""
        return self._send_email(recipient_email, subject, body)

    def notify_admin_new_leave(self, admin_emails: List[str], employee_name: str, reason: str) -> bool:
        """
        Notifica os administradores sobre um novo pedido de afastamento pendente.
        """
        subject = f"NOVO PEDIDO DE AFASTAMENTO PENDENTE: {employee_name}"
        
        body = f"""
Prezado(a) Administrador(a),

Um novo pedido de afastamento foi submetido e requer sua aprovação.

Funcionário: {employee_name}
Motivo: {reason}
Status: Pendente

Acesse o painel de administração do RH Control para revisar e tomar uma decisão.

Atenciosamente,
Sistema de Notificação Automática
"""
        # Envia para todos os administradores
        success = True
        for email in admin_emails:
            if not self._send_email(email, subject, body):
                success = False
        return success

# Exemplo de uso (opcional, para testes)
if __name__ == '__main__':
    print("--- Testando NotificationService ---")
    service = NotificationService()
    
    # 1. Teste de notificação de status
    print("\nTeste 1: Notificação de Status Aprovado")
    service.notify_leave_status(
        recipient_email="ana.paula@exemplo.com",
        employee_name="Ana Paula Costa",
        reason="Férias",
        status="Aprovado"
    )
    
    # 2. Teste de notificação para administradores
    print("\nTeste 2: Notificação de Novo Pedido para Admin")
    service.notify_admin_new_leave(
        admin_emails=["admin@rhcontrol.com", "rh_manager@exemplo.com"],
        employee_name="Bruno Mendes",
        reason="Licença Paternidade"
    )