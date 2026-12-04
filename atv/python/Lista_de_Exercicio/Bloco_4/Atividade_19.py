class Instrumento:
    def __init__(self, nome):
        self.nome = nome

class Violao(Instrumento):
    def __init__(self, nome):
        super().__init__(nome)
        
    def tocar(self):
        return f"O {self.nome} está sendo tocado."

class Bateria(Instrumento):
    def __init__(self, nome):
        super().__init__(nome)

    def tocar(self):
        return f"O {self.nome} está sendo tocado."

def tocarInstrumento(instrumento):
    print(instrumento.tocar())

violao1 = Violao("Violão elétrico")
bateria1 = Bateria("Batéria")

tocarInstrumento(violao1)
tocarInstrumento(bateria1)

