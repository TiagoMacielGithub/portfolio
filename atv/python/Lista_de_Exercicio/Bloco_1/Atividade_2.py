class Produto:
    def __init__(self, nome, preco, quantidade_estoque):
        self.nome = nome
        self.preco = preco
        self.quantidade_estoque = quantidade_estoque

    def valor_total_estoque(self):
        valor_total =  self.preco * self.quantidade_estoque
        return f"o preço total é R${valor_total:.2f}"

