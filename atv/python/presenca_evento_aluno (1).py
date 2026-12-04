import sqlite3
import tkinter as tk
from tkinter import messagebox


def iniciar_banco():
    """Cria o arquivo 'presencas.db' e a tabela 'presencas' se ainda não existirem."""
    conexao = sqlite3.connect("presencas.db")
    cursor = conexao.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS presencas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            participante TEXT NOT NULL,
            origem TEXT NOT NULL
        )
    """)
    conexao.commit()
    conexao.close()


def registrar_presenca():
    """Valida os campos da tela, salva no banco SQLite e atualiza a lista."""
    participante = entrada_participante.get().strip()
    origem = entrada_origem.get().strip()

    if not participante or not origem:
        messagebox.showwarning(
            "Atenção",
            "Preencha o nome do participante e a origem/turma!",
        )
        return

    conexao = sqlite3.connect("presencas.db")
    cursor = conexao.cursor()
    cursor.execute(
        "INSERT INTO presencas (participante, origem) VALUES (?, ?)",
        (participante, origem),
    )
    conexao.commit()
    conexao.close()

    entrada_participante.delete(0, tk.END)
    entrada_origem.delete(0, tk.END)
    exibir_presencas()


def exibir_presencas():
    """Busca as presenças salvas no banco e preenche a Listbox na tela."""
    lista_presencas.delete(0, tk.END)
    conexao = sqlite3.connect("presencas.db")
    cursor = conexao.cursor()
    cursor.execute("SELECT id, participante, origem FROM presencas ORDER BY id DESC")
    registros = cursor.fetchall()
    conexao.close()

    for id_reg, participante, origem in registros:
        lista_presencas.insert(tk.END, f"[{id_reg}] {participante} ({origem})")


iniciar_banco()

janela = tk.Tk()
janela.title("Presença no Evento - Tkinter + SQLite")
janela.geometry("410x360")
janela.configure(bg="#E0F7FA")

tk.Label(
    janela,
    text="Participante:",
    font=("Arial", 10, "bold"),
    bg="#E0F7FA",
    fg="#006064",
).pack(anchor="w", padx=30, pady=(15, 2))
entrada_participante = tk.Entry(janela, width=42, font=("Arial", 10))
entrada_participante.pack(padx=30, pady=2)

tk.Label(
    janela,
    text="Turma / Curso / E-mail:",
    font=("Arial", 10, "bold"),
    bg="#E0F7FA",
    fg="#006064",
).pack(anchor="w", padx=30, pady=(8, 2))
entrada_origem = tk.Entry(janela, width=42, font=("Arial", 10))
entrada_origem.pack(padx=30, pady=2)

tk.Button(
    janela,
    text="Confirmar Presença",
    command=registrar_presenca,
    font=("Arial", 10, "bold"),
    bg="#00838F",
    fg="white",
    width=20,
).pack(pady=12)

lista_presencas = tk.Listbox(janela, width=48, height=9, font=("Arial", 9))
lista_presencas.pack(padx=30, pady=(0, 12))

exibir_presencas()
janela.mainloop()
