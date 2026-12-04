class Usuario:
    def __init__(self, nome, email):
        self.nome = nome
        self.email = email

class Administrador(Usuario):
    def __init__(self, nome, email, nivel_acesso):
        super().__init__(nome, email)
        self.nivel_acesso = nivel_acesso

    def exibir_permissoes(self):
        print(self.nivel_acesso)

usuario1 = Usuario("Paulo", "p@gmail.com")
adm1 = Administrador("Jackson", "j@gmail.com", "Admin")
print(usuario1.nome, usuario1.email)
adm1.exibir_permissoes()