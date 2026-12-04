class ContaBancaria:
    def __init__(self, titular, saldo):
        self.titular = titular
        self.saldo = saldo

class ContaPoupanca(ContaBancaria):
    def __init__(self, titular, saldo, taxa_rendimento):
        super().__init__(titular, saldo)
        self.taxa_rendimento = taxa_rendimento

    def rendimento(self):
        print(f"Com a taxa de rendimento, em um mês a conta possuirá: R${self.saldo * self.taxa_rendimento}")

conta1 = ContaBancaria("Ulisses", 2500)
conta2 = ContaPoupanca("Jonas", 5000, 1.5)
conta2.rendimento()
