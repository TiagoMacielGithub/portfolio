class Email:
    def __init__(self, remetente, destinatario, assunto):
        self.remetente = remetente
        self.destinatario = destinatario
        self.assunto = assunto

    def enviar_email(self):
        return f"O {self.remetente} enviou um email para {self.destinatario} sobre o assunto: {self.assunto}"

