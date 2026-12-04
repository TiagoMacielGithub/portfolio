class LivroBiblioteca:
    def __init__(self, titulo, autor):
        self.titulo = titulo
        self.autor = autor
        self.disponivel = True

    def emprestar(self):
        if self.disponivel == True:
            self.disponivel = False
            print(f"O livro {self.titulo} foi emprestado")
        else:
            print(f"O livro {self.titulo} está indisponível para empréstimo")

