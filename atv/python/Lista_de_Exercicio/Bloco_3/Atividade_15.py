class Animal:
    def __init__(self, nome, idade):
        self.nome = nome
        self.idade = idade

class Gato(Animal):
    def __init__(self, nome, idade, raca):
        super().__init__(nome, idade)
        self.raca = raca

    def emissao_som(self):
        print(f"Miau!")

animal1 = Animal("Mimosa", "2 anos")
gato1 = Gato("Gato", "6 meses", "Siamês")

gato1.emissao_som()