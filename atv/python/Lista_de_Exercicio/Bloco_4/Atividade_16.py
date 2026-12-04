class NotificacaoEmail():
    def mostrar(self):
        return "Você recebeu um email"

class NotificacaoSMS():
    def mostrar(self):
        return "Você recebeu um sms"

def notificacao(tipo):
    print(tipo.mostrar())

notificacao(NotificacaoSMS())
notificacao(NotificacaoEmail())