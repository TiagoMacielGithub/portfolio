from Bloco_1.Atividade_4 import Funcionario

func1 = Funcionario("Samuel", "Mercenário", 15000)
print(f"Funcionário: {func1.nome}, cargo: {func1.cargo}, salario: {func1.salario}")
func1.promover("Professor", 20000)
print(f"Funcionário: {func1.nome}, cargo: {func1.cargo}, salario: {func1.salario}")