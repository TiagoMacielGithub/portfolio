class Funcionario:
    def __init__(self, nome, cargo, salario):
        self.nome = nome
        self.cargo = cargo
        self.salario = salario

    def promover(self, novocargo, novosalario):
        self.cargo = novocargo
        self.salario = novosalario

