class Cargo:
    def __init__(self, salario_base):
        self.salario_base = salario_base

    def calculo_bonus(self):
        return 0

class Desenvolvedor(Cargo):
    def calculo_bonus(self):
        return self.salario_base * 0.20

class Gerente(Cargo):
    def calculo_bonus(self):
        return self.salario_base * 0.15

def calcular_bonus(funcionario):
    bonus = funcionario.calculo_bonus()
    print(f"O valor do bônus calculado é: R${bonus:.2f}")

dev1 = Desenvolvedor(3)
gerente1 = Gerente(5)

calcular_bonus(gerente1)
calcular_bonus(dev1)