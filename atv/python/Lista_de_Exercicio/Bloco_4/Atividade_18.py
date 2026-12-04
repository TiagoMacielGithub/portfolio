class FreteSedex:
    def __init__(self, peso):
        self.peso = peso

    def calcular_peso(self):
        return f"O preço do frete será: R${self.peso * 1.5}"

class FreteTransportadora:
    def __init__(self, peso):
        self.peso = peso

    def calcular_peso(self):
        return f"O preço do frete será: R${self.peso * 2}"

def calcular(frete):
    print(frete.calcular_peso())

calcular(FreteSedex(200))
calcular(FreteTransportadora(200))