python
# utils/email_sender.py
# Módulo utilitário para encapsular a lógica de envio de e-mails via SMTP.

import smtplib
from email.mime.text import MIMEText
from typing import List, Optional

# Configurações de E-mail (Devem ser carregadas de variáveis de ambiente ou arquivo de config)
# Usamos um valor padrão para simulação.
SMTP_SERVER = "smtp.exemplo.com"
SMTP_PORT = 587
SMTP_USERNAME = "seu_email@exemplo.com"
SMTP_PASSWORD = "sua_senha_segura"
SENDER_EMAIL = "rh-control@exemplo.com"

class EmailSender:
    """
    Classe utilitária para enviar e-mails de forma síncrona.
    """
    
    def __init__(self, smtp_server: str = SMTP_SERVER, smtp_port: int = SMTP_PORT, 
                 username: str = SMTP_USERNAME, password: str = SMTP_PASSWORD, 
                 sender_email: str = SENDER_EMAIL):
        """Inicializa o EmailSender com as configurações SMTP."""
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.sender_email = sender_email

    def send_email(self, recipient_email: str, subject: str, body: str, is_html: bool = False) -> bool:
        """
        Envia um e-mail para um único destinatário.
        
        Args:
            recipient_email: O endereço de e-mail do destinatário.
            subject: O assunto do e-mail.
            body: O corpo do e-mail (texto ou HTML).
            is_html: Se True, o corpo é tratado como HTML.
            
        Returns:
            True se o envio for bem-sucedido (ou simulado), False caso contrário.
        """
        
        # Simulação para ambiente de desenvolvimento
        if self.smtp_server == "smtp.exemplo.com":
            print(f"\n--- SIMULAÇÃO DE ENVIO DE E-MAIL ---")
            print(f"DE: {self.sender_email}")
            print(f"PARA: {recipient_email}")
            print(f"ASSUNTO: {subject}")
            print(f"TIPO: {'HTML' if is_html else 'TEXTO'}")
            print(f"CORPO:\n{body}")
            print(f"-----------------------------------\n")
            return True # Simula sucesso
        
        # Lógica de envio real
        try:
            msg = MIMEText(body, 'html' if is_html else 'plain')
            msg['Subject'] = subject
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls() # Usar TLS
                server.login(self.username, self.password)
                server.sendmail(self.sender_email, recipient_email, msg.as_string())
            return True
        except Exception as e:
            print(f"Erro real ao enviar e-mail para {recipient_email}: {e}")
            return False

    def send_bulk_email(self, recipient_emails: List[str], subject: str, body: str, is_html: bool = False) -> bool:
        """
        Envia o mesmo e-mail para múltiplos destinatários.
        """
        success = True
        for email in recipient_emails:
            if not self.send_email(email, subject, body, is_html):
                success = False
        return success

# Exemplo de uso (opcional, para testes)
if __name__ == '__main__':
    print("--- Testando EmailSender ---")
    sender = EmailSender()
    
    # 1. Teste de envio simples
    print("\nTeste 1: Envio de E-mail Simples")
    sender.send_email(
        recipient_email="teste@destino.com",
        subject="Teste de Envio RH Control",
        body="Este é um e-mail de teste do sistema RH Control."
    )
    
    # 2. Teste de envio em massa
    print("\nTeste 2: Envio de E-mail em Massa")
    sender.send_bulk_email(
        recipient_emails=["admin1@rh.com", "admin2@rh.com"],
        subject="Alerta de Sistema",
        body="O sistema de RH está passando por manutenção programada."
    )
    
    # 3. Teste de envio HTML
    print("\nTeste 3: Envio de E-mail HTML")
    html_body = """
    <html>
        <body>
            <h1>Relatório Semanal</h1>
            <p>Seu relatório semanal de RH está pronto. Clique <a href="#">aqui</a> para acessar.</p>
        </body>
    </html>
    """
    sender.send_email(
        recipient_email="relatorio@rh.com",
        subject="Relatório Semanal (HTML)",
        body=html_body,
        is_html=True
    )