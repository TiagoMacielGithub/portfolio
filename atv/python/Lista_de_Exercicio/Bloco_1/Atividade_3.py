class Smartphone:
    def __init__(self, marca, modelo, capacidade_bateria):
        self.marca = marca
        self.modelo = modelo
        self.capacidade_bateria = capacidade_bateria

    def carregar(self, min):
        self.min = min
        return f"O smartphone da marca: {self.marca} - Modelo: {self.modelo} está carregando por {self.min} minutos."


