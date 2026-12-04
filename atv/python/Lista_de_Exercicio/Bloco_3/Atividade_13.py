class Eletrodomestico:
    def __init__(self, voltagem, preco):
        self.voltagem = voltagem
        self.preco = preco

class Microondas (Eletrodomestico):
    def __init__(self, voltagem, preco, potencia_watts):
        super().__init__(voltagem, preco)
        self.potencia_watts = potencia_watts

    def mostrar(self):
        print(f"Esse microondas trabalha com: {self.voltagem}V, Com uma potência de: {self.potencia_watts}W. Sendo o seu preço: R${self.preco}")

maquinaLavar = Eletrodomestico(110, 2500)
micro1 = Microondas(110, 2500, 1500)
micro1.mostrar()