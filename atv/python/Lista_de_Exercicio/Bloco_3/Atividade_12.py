class Veiculo:
    def __init__(self, marca, ano):
        self.marca = marca
        self.ano = ano

class Caminhao(Veiculo):
    def __init__(self, marca, ano, capacidade_carga_toneladas):
        super().__init__(marca, ano)
        self.capacidade_carga_toneladas = capacidade_carga_toneladas

    def exibir_capacidade(self):
        print(f"Esse caminhão possui uma capacidade de: {self.capacidade_carga_toneladas}T")

carro1 = Veiculo("Toyota", "2005")
caminhao1 = Caminhao("Scania", "2012", 3.5)

print(carro1.marca)
caminhao1.exibir_capacidade()
