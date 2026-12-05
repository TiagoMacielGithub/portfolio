"""ECOJÁ - controle de despesas de viagens corporativas (Tkinter, em memória)."""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import hashlib
import hmac
import secrets

BG = "#f2f6f4"
GREEN = "#126454"
INK = "#18352e"
MUTED = "#698078"
WHITE = "#ffffff"


class RoundedCard(tk.Frame):
    """Painel claro com cantos arredondados, sem dependências externas."""
    def __init__(self, parent, radius=18, padding=18, **kwargs):
        super().__init__(parent, bg=BG, bd=0, highlightthickness=0, **kwargs)
        self.radius, self.padding = radius, padding
        self.canvas = tk.Canvas(self, bg=BG, bd=0, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.content = tk.Frame(self.canvas, bg=WHITE)
        self.window = self.canvas.create_window(padding, padding, anchor="nw", window=self.content)
        self.canvas.bind("<Configure>", self._draw)
        self.content.bind("<Configure>", self._content_changed)

    def _content_changed(self, _event=None):
        self.after_idle(self._resize)

    def _resize(self):
        width = max(self.winfo_width(), 160)
        content_width=width-self.padding*2
        self.canvas.itemconfigure(self.window, width=content_width)
        content_height=self.content.winfo_reqheight()
        card_height=content_height+self.padding*2
        if self.canvas.winfo_reqheight()!=card_height:
            self.canvas.configure(height=card_height)
        self.canvas.configure(scrollregion=(0,0,width,max(card_height,self.winfo_height())))

    def _draw(self, event):
        w, h, r = event.width, event.height, self.radius
        self.canvas.delete("card")
        points = [r,0,w-r,0,w, r,w,h-r,w-r,h,r,h,0,h-r,0,r]
        self.canvas.create_polygon(points, smooth=True, splinesteps=24, fill=WHITE, outline="#e1ebe6", width=1, tags="card")
        self.canvas.tag_lower("card")
        self.canvas.coords(self.window, self.padding, self.padding)
        self.canvas.itemconfigure(self.window, width=max(1, w-self.padding*2))


class AnimatedButton(tk.Button):
    """Botão com resposta visual imediata ao foco e ao clique."""
    def __init__(self, parent, **kwargs):
        kwargs.setdefault("bg", GREEN)
        kwargs.setdefault("fg", WHITE)
        kwargs.setdefault("activebackground", "#0b4d40")
        kwargs.setdefault("activeforeground", WHITE)
        kwargs.setdefault("relief", "flat")
        kwargs.setdefault("bd", 0)
        kwargs.setdefault("padx", 16)
        kwargs.setdefault("pady", 10)
        kwargs.setdefault("cursor", "hand2")
        kwargs.setdefault("font", ("Segoe UI", 10, "bold"))
        super().__init__(parent, **kwargs)
        self.normal_bg = kwargs["bg"]
        self.bind("<Enter>", lambda _e: self.configure(bg="#197865"))
        self.bind("<Leave>", lambda _e: self.configure(bg=self.normal_bg))
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<ButtonRelease-1>", self._release)

    def _press(self, _event):
        self.configure(bg="#0b4d40", relief="sunken", pady=8)

    def _release(self, _event):
        self.after(100, self._restore)

    def _restore(self):
        try:
            self.configure(bg="#197865", relief="flat", pady=10)
        except tk.TclError:
            # A tela pode ter sido trocada pelo comando do próprio botão.
            pass


class TravelArt(tk.Canvas):
    """Ilustração vetorial leve de uma rota aérea, desenhada no próprio Tkinter."""
    def __init__(self,parent,bg=GREEN,height=145,width=330):
        super().__init__(parent,bg=bg,highlightthickness=0,height=height,width=width)
        self.bind("<Configure>",self.draw)

    def draw(self,event):
        self.delete("all")
        w,h=event.width,event.height
        light="#d5eee3"; white="#ffffff"; accent="#8dd0b1"
        # Nuvens suaves no fundo.
        for x,y,r in ((.18,.25,8),(.24,.22,12),(.30,.25,8),(.73,.72,7),(.78,.69,10),(.84,.72,7)):
            cx,cy=x*w,y*h
            self.create_oval(cx-r,cy-r,cx+r,cy+r,fill="#287765",outline="")
        # Rota pontilhada entre dois destinos.
        points=[.12*w,.72*h,.31*w,.30*h,.53*w,.67*h,.76*w,.28*h,.92*w,.56*h]
        self.create_line(*points,smooth=True,fill=light,width=2,dash=(3,5),splinesteps=30)
        for x,y in ((.12*w,.72*h),(.92*w,.56*h)):
            self.create_oval(x-8,y-8,x+8,y+8,fill=accent,outline=white,width=2)
            self.create_oval(x-2,y-2,x+2,y+2,fill=GREEN,outline="")
        # Avião visto de cima, inclinado no meio do percurso.
        x,y=.54*w,.46*h
        shape=[x,y-25,x+5,y-5,x+25,y+7,x+25,y+12,x+5,y+7,x+4,y+24,x+10,y+29,x+10,y+33,x,y+29,x-10,y+33,x-10,y+29,x-4,y+24,x-5,y+7,x-25,y+12,x-25,y+7,x-5,y-5]
        self.create_polygon(shape,fill=white,outline="#d9f0e5",width=1)


def validar_cpf(cpf):
    n = ''.join(c for c in cpf if c.isdigit())
    if len(n) != 11 or n == n[0] * 11:
        return False
    for tamanho in (9, 10):
        soma = sum(int(n[i]) * (tamanho + 1 - i) for i in range(tamanho))
        digito = (soma * 10 % 11) % 10
        if digito != int(n[tamanho]):
            return False
    return True


def gerar_hash_senha(senha):
    sal=secrets.token_bytes(16)
    derivada=hashlib.pbkdf2_hmac("sha256",senha.encode("utf-8"),sal,200_000)
    return sal.hex()+":"+derivada.hex()


def conferir_senha(senha, valor_salvo):
    try:
        sal_hex,hash_hex=valor_salvo.split(":",1)
        derivada=hashlib.pbkdf2_hmac("sha256",senha.encode("utf-8"),bytes.fromhex(sal_hex),200_000)
        return hmac.compare_digest(derivada.hex(),hash_hex)
    except (ValueError,TypeError):
        return False


class Funcionario:
    def __init__(self, nome, cpf, cargo):
        self.nome, self.cpf, self.cargo = nome, cpf, cargo


class Viagem:
    def __init__(self, destino, data_saida, data_retorno, funcionario):
        self.destino, self.data_saida, self.data_retorno = destino, data_saida, data_retorno
        self.funcionario = funcionario
        self.transporte = None
        self.hospedagem = None
        self.despesas = []

    def validar(self):
        if date.fromisoformat(self.data_retorno) < date.fromisoformat(self.data_saida):
            raise ValueError("A data de retorno não pode ser anterior à saída.")


class Transporte:
    def __init__(self, tipo, empresa, valor):
        self.tipo, self.empresa, self.valor = tipo, empresa, valor


class Hospedagem:
    def __init__(self, hotel, checkin, checkout, valor):
        self.hotel, self.checkin, self.checkout, self.valor = hotel, checkin, checkout, valor


class Despesa:
    def __init__(self, descricao, valor, data):
        self.descricao, self.valor, self.data = descricao, valor, data


class Notinha:
    def __init__(self, data, chave, valor_total):
        self.data, self.chave, self.valor_total = data, chave, valor_total
        self.produtos = []


class Produtos:
    def __init__(self, chave, descricao, quantidade, unidade, valor_unidade):
        self.chave, self.descricao = chave, descricao
        self.quantidade, self.unidade, self.valor_unidade = quantidade, unidade, valor_unidade


class Pagamento:
    def __init__(self, valor, forma_pagamento, data):
        self.valor, self.forma_pagamento, self.data = valor, forma_pagamento, data


class Repositorio:
    """Armazena tudo em memória; os dados são descartados ao fechar o programa."""
    def __init__(self):
        self.funcionarios={}; self.viagens={}; self.despesas={}; self.notas={}; self.produtos={}; self.pagamentos={}
        self.ids={"funcionario":0,"viagem":0,"despesa":0,"nota":0,"produto":0,"pagamento":0}

    def _novo_id(self, tipo):
        self.ids[tipo]+=1
        return self.ids[tipo]

    def lista_funcionarios(self): return sorted(self.funcionarios.values(),key=lambda x:x["nome"].lower())
    def funcionario(self, ident): return self.funcionarios.get(int(ident))
    def funcionario_por_cpf(self, cpf): return next((f for f in self.funcionarios.values() if f["cpf"]==cpf),None)
    def adicionar_funcionario(self, f):
        if self.funcionario_por_cpf(f["cpf"]): raise ValueError("Este CPF já está cadastrado.")
        ident=self._novo_id("funcionario"); f["id"]=ident; self.funcionarios[ident]=f; return ident
    def atualizar_funcionario(self, ident, f):
        atual=self.funcionario(ident); outro=self.funcionario_por_cpf(f["cpf"])
        if outro and outro["id"]!=int(ident): raise ValueError("Este CPF já pertence a outro funcionário.")
        atual.update(f)
    def excluir_funcionario(self, ident):
        ident=int(ident); del self.funcionarios[ident]
        for v in [x["id"] for x in self.viagens.values() if x["funcionario_id"]==ident]: self.excluir_viagem(v)
    def viagens_lista(self):
        return sorted(self.viagens.values(),key=lambda x:x["id"],reverse=True)
    def viagem(self, ident): return self.viagens.get(int(ident))
    def adicionar_viagem(self, v):
        ident=self._novo_id("viagem"); v.update(id=ident,transporte=0.0,hospedagem=0.0,checkin="",checkout="",encerrada=False,transporte_tipo="",transporte_empresa="",hotel=""); self.viagens[ident]=v; return ident
    def excluir_viagem(self, ident):
        ident=int(ident); self.viagens.pop(ident,None)
        for d in [x["id"] for x in self.despesas.values() if x["viagem_id"]==ident]: self.despesas.pop(d,None)
        for n in [x["id"] for x in self.notas.values() if x["viagem_id"]==ident]: self.excluir_nota(n)
        self.pagamentos.pop(ident,None)
    def despesa(self, ident): return self.despesas.get(int(ident))
    def lista_despesas(self):
        return sorted(self.despesas.values(),key=lambda x:x["data"],reverse=True)
    def adicionar_despesa(self,d):
        ident=self._novo_id("despesa"); d["id"]=ident; self.despesas[ident]=d; return ident
    def excluir_despesa(self,ident): self.despesas.pop(int(ident),None)
    def nota(self,ident): return self.notas.get(int(ident))
    def lista_notas(self): return sorted(self.notas.values(),key=lambda x:x["id"],reverse=True)
    def adicionar_nota(self,n):
        if any(x["chave"]==n["chave"] for x in self.notas.values()): raise ValueError("Esta chave fiscal já foi cadastrada.")
        ident=self._novo_id("nota"); n.update(id=ident,produtos=[]); self.notas[ident]=n; return ident
    def excluir_nota(self,ident):
        nota=self.notas.pop(int(ident),None)
        if nota:
            for p in nota["produtos"]: self.produtos.pop(p,None)
    def adicionar_produto(self,nota_id,p):
        ident=self._novo_id("produto"); p["id"]=ident; self.produtos[ident]=p; self.notas[int(nota_id)]["produtos"].append(ident)
    def total_nota(self,nota): return sum(self.produtos[p]["quantidade"]*self.produtos[p]["valor_unidade"] for p in nota["produtos"])
    def total(self,viagem_id):
        v=self.viagem(viagem_id)
        return (v["transporte"] or 0)+(v["hospedagem"] or 0)+sum(d["valor"] for d in self.despesas.values() if d["viagem_id"]==int(viagem_id))
    def pagamento(self,viagem_id): return self.pagamentos.get(int(viagem_id))
    def adicionar_pagamento(self,viagem_id,p):
        ident=self._novo_id("pagamento"); p["id"]=ident; p["viagem_id"]=int(viagem_id); self.pagamentos[int(viagem_id)]=p


class EcojaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.repo = Repositorio()
        self.title("ECOJÁ | Gestão de viagens corporativas")
        self.geometry("1120x660"); self.minsize(900, 560)
        self.configure(bg=BG)
        style = ttk.Style(self); style.theme_use("clam"); self.style=style
        style.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(0, 8, 0, 0))
        style.configure("TNotebook.Tab", padding=(18, 11), font=("Segoe UI", 10, "bold"), background="#e4eee9", foreground=MUTED)
        style.map("TNotebook.Tab", background=[("selected", GREEN)], foreground=[("selected", WHITE)])
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=WHITE, foreground=INK, font=("Segoe UI", 10))
        style.configure("TButton", padding=(13, 9), font=("Segoe UI", 10, "bold"), background=GREEN, foreground=WHITE, borderwidth=0)
        style.map("TButton", background=[("active", "#0d5144"), ("disabled", "#a9bdb5")], foreground=[("disabled", WHITE)])
        style.configure("TEntry", padding=8, fieldbackground="#f8fbf9", foreground=INK, bordercolor="#d7e4dd")
        style.configure("Error.TEntry", padding=8, fieldbackground="#fff5f5", foreground=INK, bordercolor="#c83e4d")
        style.configure("TCombobox", padding=8, fieldbackground="#f8fbf9", foreground=INK)
        style.configure("Treeview", rowheight=34, font=("Segoe UI", 10), background=WHITE, fieldbackground=WHITE, foreground=INK, borderwidth=0)
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#eaf2ed", foreground=GREEN, padding=9, relief="flat")
        style.map("Treeview", background=[("selected", "#d9eee5")], foreground=[("selected", INK)])
        self._tela_acesso()

    def _tela_acesso(self):
        self.acesso = tk.Frame(self, bg=BG)
        self.acesso.pack(fill="both", expand=True)
        hero=tk.Frame(self.acesso,bg=GREEN,height=190); hero.pack(fill="x"); hero.pack_propagate(False)
        brand=tk.Frame(hero,bg=GREEN); brand.pack(side="left",fill="y",padx=48)
        tk.Label(brand,text="ECOJÁ",fg=WHITE,bg=GREEN,font=("Segoe UI",32,"bold")).pack(anchor="w",pady=(34,2))
        tk.Label(brand,text="VIAGEM A TRABALHO, SEM COMPLICAÇÃO",fg="#c5e2d5",bg=GREEN,font=("Segoe UI",10,"bold")).pack(anchor="w")
        TravelArt(hero,bg=GREEN,height=165,width=350).pack(side="right",fill="y",padx=42,pady=12)
        card=RoundedCard(self.acesso,padding=28); card.pack(fill="x",padx=40,pady=(28,20))
        body=card.content
        steps=tk.Frame(body,bg=WHITE); steps.pack(fill="x",pady=(0,16))
        for icon,label in (("✈","Planeje"),("◈","Registre gastos"),("✓","Preste contas")):
            chip=tk.Label(steps,text=f"{icon}  {label}",bg="#edf6f1",fg=GREEN,font=("Segoe UI",9,"bold"),padx=12,pady=7)
            chip.pack(side="left",padx=(0,8))
        tk.Label(body,text="Bem-vindo!",bg=WHITE,fg=INK,font=("Segoe UI",21,"bold")).pack(anchor="w")
        tk.Label(body,text="Cadastre seu perfil para começar ou escolha um funcionário já cadastrado.",bg=WHITE,fg=MUTED,font=("Segoe UI",10)).pack(anchor="w",pady=(4,18))
        tk.Label(body,text="NOVO CADASTRO",bg=WHITE,fg=GREEN,font=("Segoe UI",9,"bold")).pack(anchor="w",pady=(0,8))
        self.acesso_form=self._form(body,[("nome","Nome completo",25),("cpf","CPF",18),("cargo","Cargo",22),("senha","Senha (mínimo 8 caracteres)",22)])
        self.acesso_form["senha"].configure(show="•")
        AnimatedButton(body,text="Entrar",command=self.cadastrar_e_entrar).pack(anchor="w",pady=(0,17))
        self.acesso_msg=tk.Label(body,text="",bg=WHITE,fg="#b42332",font=("Segoe UI",9,"bold"),anchor="w")
        self.acesso_msg.pack(fill="x",pady=(0,8))
        for entry in self.acesso_form.values():
            entry.bind("<Return>",lambda _event:self.cadastrar_e_entrar())
            entry.bind("<KeyRelease>",lambda _event:self.limpar_erros_acesso())
        ttk.Separator(body).pack(fill="x",pady=(0,14))
        tk.Label(body,text="JÁ TENHO CADASTRO",bg=WHITE,fg=GREEN,font=("Segoe UI",9,"bold")).pack(anchor="w",pady=(0,7))
        row=tk.Frame(body,bg=WHITE); row.pack(fill="x")
        self.acesso_combo=ttk.Combobox(row,state="readonly",width=31)
        self.acesso_combo.pack(side="left",padx=(0,8))
        ttk.Label(row,text="CPF").pack(side="left",padx=(0,3))
        self.login_cpf=ttk.Entry(row,width=17); self.login_cpf.pack(side="left",padx=5)
        ttk.Label(row,text="Senha").pack(side="left",padx=(3,0))
        self.login_senha=ttk.Entry(row,width=18,show="•"); self.login_senha.pack(side="left",padx=5)
        AnimatedButton(row,text="Entrar",command=self.entrar_com_cadastro).pack(side="left",padx=5)
        self.login_senha.bind("<Return>",lambda _event:self.entrar_com_cadastro())
        self.login_msg=tk.Label(body,text="",bg=WHITE,fg="#b42332",font=("Segoe UI",9,"bold"),anchor="w")
        self.login_msg.pack(fill="x",pady=(8,0))
        for entry in (self.login_cpf,self.login_senha):
            entry.bind("<KeyRelease>",lambda _event:self.limpar_erros_acesso())
        self.atualizar_cadastros_acesso()

    def limpar_erros_acesso(self):
        for entry in getattr(self,"acesso_form",{}).values(): entry.configure(style="TEntry")
        for entry in (getattr(self,"login_cpf",None),getattr(self,"login_senha",None)):
            if entry: entry.configure(style="TEntry")
        for label in (getattr(self,"acesso_msg",None),getattr(self,"login_msg",None)):
            if label: label.configure(text="")

    def erro_cadastro(self,campo,mensagem):
        entry=self.acesso_form[campo]
        entry.configure(style="Error.TEntry")
        self.acesso_msg.configure(text=f"⚠ {mensagem}")
        entry.focus_set()

    def erro_login(self,mensagem,entry=None):
        self.login_msg.configure(text=f"⚠ {mensagem}")
        if entry:
            if entry.winfo_class()=="TEntry": entry.configure(style="Error.TEntry")
            entry.focus_set()

    def atualizar_cadastros_acesso(self):
        self.acesso_combo["values"]=[f"{f['id']} | {f['nome']} — {f['cargo']}" for f in self.repo.lista_funcionarios()]

    def cadastrar_e_entrar(self):
        self.limpar_erros_acesso()
        nome=self.acesso_form["nome"].get().strip()
        cpf=self.acesso_form["cpf"].get().strip()
        cargo=self.acesso_form["cargo"].get().strip()
        senha=self.acesso_form["senha"].get()
        if not nome: return self.erro_cadastro("nome","Digite seu nome completo.")
        if not cpf: return self.erro_cadastro("cpf","Digite seu CPF.")
        if not validar_cpf(cpf): return self.erro_cadastro("cpf","CPF inválido. Confira os 11 dígitos e tente novamente.")
        if not cargo: return self.erro_cadastro("cargo","Informe seu cargo na empresa.")
        if len(senha)<8: return self.erro_cadastro("senha","A senha precisa ter pelo menos 8 caracteres.")
        funcionario=Funcionario(nome,''.join(c for c in cpf if c.isdigit()),cargo)
        existente=self.repo.funcionario_por_cpf(funcionario.cpf)
        if existente:
            self.atualizar_cadastros_acesso()
            self.acesso_combo.set(f"{existente['id']} | {existente['nome']} — {existente['cargo']}")
            self.login_cpf.delete(0,"end"); self.login_cpf.insert(0,funcionario.cpf)
            self.login_senha.delete(0,"end"); self.login_senha.insert(0,senha)
            self.erro_login("Este CPF já tem cadastro. Confira a senha e use o botão Entrar.",self.login_senha)
            return
        self.repo.adicionar_funcionario({"nome":funcionario.nome,"cpf":funcionario.cpf,"cargo":funcionario.cargo,"senha_hash":gerar_hash_senha(senha)})
        self.abrir_sistema()

    def entrar_com_cadastro(self):
        self.limpar_erros_acesso()
        if not self.acesso_combo.get():
            self.erro_login("Selecione um perfil cadastrado primeiro.",self.acesso_combo)
            return
        try:
            funcionario_id=int(self.acesso_combo.get().split(" | ")[0])
            cpf=''.join(c for c in self.login_cpf.get() if c.isdigit())
            senha=self.login_senha.get()
            funcionario=self.repo.funcionario(funcionario_id)
            if cpf!=funcionario["cpf"] or not validar_cpf(cpf):
                self.erro_login("O CPF não corresponde ao perfil selecionado.",self.login_cpf); return
            if not funcionario["senha_hash"]:
                if len(senha)<8:
                    self.erro_login("Crie uma senha com pelo menos 8 caracteres para ativar este perfil.",self.login_senha); return
                funcionario["senha_hash"]=gerar_hash_senha(senha)
            elif not conferir_senha(senha,funcionario["senha_hash"]):
                self.erro_login("Senha incorreta. Confira e tente novamente.",self.login_senha); return
            self.abrir_sistema()
        except (ValueError,IndexError,TypeError):
            self.erro_login("Não foi possível validar esse perfil. Selecione-o novamente.",self.acesso_combo)

    def abrir_sistema(self):
        self.acesso.destroy()
        self._header()
        self.tabs = ttk.Notebook(self); self.tabs.pack(fill="both", expand=True, padx=24, pady=(4, 20))
        self._tab_funcionarios(); self._tab_viagens(); self._tab_despesas(); self._tab_notas(); self._tab_fechamento()
        self.atualizar_tudo()

    def _header(self):
        box = tk.Frame(self, bg=GREEN, height=112); box.pack(fill="x"); box.pack_propagate(False)
        left=tk.Frame(box,bg=GREEN); left.pack(side="left",fill="y",padx=30)
        tk.Label(left, text="ECOJÁ", fg=WHITE, bg=GREEN, font=("Segoe UI", 26, "bold")).pack(anchor="w", pady=(20,0))
        tk.Label(left, text="GESTÃO DE VIAGENS CORPORATIVAS", fg="#c5e2d5", bg=GREEN, font=("Segoe UI", 9, "bold")).pack(anchor="w",pady=(0,14))
        TravelArt(box,bg=GREEN,height=105,width=300).pack(side="right",fill="y",padx=30,pady=4)

    def _page(self, title, hint):
        icons={"Funcionários":"♙","Viagens":"✈","Despesas":"◈","Notas e itens":"▤","Prestação de contas":"R$"}
        icon=icons.get(title,"•")
        f = ttk.Frame(self.tabs, padding=(18, 15)); self.tabs.add(f, text=f"{icon}  {title}")
        card=RoundedCard(f); card.pack(fill="both",expand=True)
        body=card.content
        ttk.Label(body, text=f"{icon}   {title}", font=("Segoe UI", 16, "bold"), foreground=INK).pack(anchor="w", pady=(0, 3))
        ttk.Label(body, text=hint, foreground=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(0, 16))
        return body

    def _form(self, parent, fields):
        box = ttk.Frame(parent); box.pack(fill="x", pady=(0, 12)); entries = {}
        for i, (key, label, width) in enumerate(fields):
            cell = tk.Frame(box, bg=WHITE); cell.grid(row=0, column=i, padx=(0, 12), sticky="w")
            ttk.Label(cell, text=label).pack(anchor="w")
            e = ttk.Entry(cell, width=width); e.pack(anchor="w", pady=(4, 0)); entries[key] = e
        return entries

    def _tree(self, parent, cols, headings):
        frame = ttk.Frame(parent); frame.pack(fill="both", expand=True)
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        for col, text in zip(cols, headings): tree.heading(col, text=text); tree.column(col, width=130, anchor="w")
        sy = ttk.Scrollbar(frame, orient="vertical", command=tree.yview); tree.configure(yscrollcommand=sy.set)
        tree.pack(side="left", fill="both", expand=True); sy.pack(side="right", fill="y"); return tree

    def _tab_funcionarios(self):
        f=self._page("Funcionários", "Cadastre os responsáveis pelas viagens")
        self.fe=self._form(f,[("nome","Nome",24),("cpf","CPF",18),("cargo","Cargo",22),("senha","Senha",18)])
        self.fe["senha"].configure(show="•")
        ttk.Button(f,text="Cadastrar funcionário",command=self.add_funcionario).pack(anchor="w",pady=(0,12))
        self.tf=self._tree(f,("id","nome","cpf","cargo"),("ID","Nome","CPF","Cargo"))
        actions=ttk.Frame(f); actions.pack(fill="x",pady=10)
        ttk.Button(actions,text="Carregar para edição",command=self.carregar_funcionario).pack(side="left",padx=(0,8))
        ttk.Button(actions,text="Salvar alterações",command=self.editar_funcionario).pack(side="left",padx=(0,8))
        ttk.Button(actions,text="Excluir funcionário",command=self.excluir_funcionario).pack(side="left")

    def _tab_viagens(self):
        f=self._page("Viagens", "Organize o período, os custos e os fornecedores da viagem")
        self.vf=self._form(f,[("destino","Destino",20),("saida","Saída (AAAA-MM-DD)",17),("retorno","Retorno (AAAA-MM-DD)",18)])
        self.func_combo=ttk.Combobox(f,state="readonly",width=34); self.func_combo.pack(anchor="w",pady=(0,8))
        ttk.Button(f,text="Cadastrar viagem",command=self.add_viagem).pack(anchor="w",pady=(0,12))
        self.tv=self._tree(f,("id","func","destino","saida","retorno","total"),("ID","Funcionário","Destino","Saída","Retorno","Total atual"))
        trip_actions=ttk.Frame(f); trip_actions.pack(fill="x",pady=(8,0))
        ttk.Button(trip_actions,text="Carregar para edição",command=self.carregar_viagem).pack(side="left",padx=(0,8))
        ttk.Button(trip_actions,text="Salvar alterações",command=self.editar_viagem).pack(side="left",padx=(0,8))
        ttk.Button(trip_actions,text="Excluir viagem",command=self.excluir_viagem).pack(side="left")
        line=ttk.Frame(f); line.pack(fill="x",pady=10)
        ttk.Label(line,text="Viagem selecionada — transporte R$ / hospedagem R$:").pack(side="left")
        self.trans=ttk.Entry(line,width=10); self.trans.pack(side="left",padx=6)
        self.hosp=ttk.Entry(line,width=10); self.hosp.pack(side="left",padx=6)
        ttk.Button(line,text="Salvar custos principais",command=self.salvar_custos).pack(side="left",padx=8)
        details=ttk.Frame(f); details.pack(fill="x",pady=(0,8))
        ttk.Label(details,text="Tipo / empresa do transporte:").pack(side="left")
        self.trans_tipo=ttk.Entry(details,width=13); self.trans_tipo.pack(side="left",padx=5)
        self.trans_empresa=ttk.Entry(details,width=16); self.trans_empresa.pack(side="left",padx=5)
        ttk.Label(details,text="Hotel:").pack(side="left",padx=(10,0))
        self.hotel=ttk.Entry(details,width=17); self.hotel.pack(side="left",padx=5)
        lodging=ttk.Frame(f); lodging.pack(fill="x",pady=(0,10))
        ttk.Label(lodging,text="Check-in / check-out da hospedagem (AAAA-MM-DD):").pack(side="left")
        self.checkin=ttk.Entry(lodging,width=13); self.checkin.pack(side="left",padx=6)
        self.checkout=ttk.Entry(lodging,width=13); self.checkout.pack(side="left",padx=6)
        ttk.Button(lodging,text="Salvar hospedagem",command=self.salvar_hospedagem).pack(side="left",padx=8)

    def _tab_despesas(self):
        f=self._page("Despesas", "Registre os gastos realizados dentro do período da viagem")
        self.df=self._form(f,[("categoria","Categoria",18),("data","Data (AAAA-MM-DD)",18),("descricao","Descrição",30),("valor","Valor (R$)",12)])
        self.viagem_d=ttk.Combobox(f,state="readonly",width=38); self.viagem_d.pack(anchor="w",pady=(0,8))
        ttk.Button(f,text="Adicionar despesa",command=self.add_despesa).pack(anchor="w",pady=(0,12))
        self.td=self._tree(f,("id","data","destino","categoria","descricao","valor"),("ID","Data","Viagem","Categoria","Descrição","Valor"))
        expense_actions=ttk.Frame(f); expense_actions.pack(fill="x",pady=10)
        ttk.Button(expense_actions,text="Carregar para edição",command=self.carregar_despesa).pack(side="left",padx=(0,8))
        ttk.Button(expense_actions,text="Salvar alterações",command=self.editar_despesa).pack(side="left",padx=(0,8))
        ttk.Button(expense_actions,text="Excluir despesa",command=self.excluir_despesa).pack(side="left")

    def _tab_notas(self):
        f=self._page("Notas e itens", "Registre a data, a chave fiscal de 44 dígitos e os produtos do comprovante")
        note_panel=RoundedCard(f,padding=16,radius=14); note_panel.pack(fill="x",pady=(0,14))
        body=note_panel.content
        tk.Label(body,text="▤   NOVO COMPROVANTE FISCAL",bg=WHITE,fg=GREEN,font=("Segoe UI",10,"bold")).pack(anchor="w",pady=(0,9))
        self.nf=self._form(body,[("data","Data (AAAA-MM-DD)",17),("chave","Chave fiscal · 44 dígitos",34)])
        self.nf["data"].insert(0,date.today().isoformat())
        self.viagem_n=ttk.Combobox(body,state="readonly",width=38); self.viagem_n.pack(anchor="w",pady=(0,8))
        AnimatedButton(body,text="Criar nota fiscal",command=self.add_nota).pack(anchor="w",pady=(0,5))
        tk.Label(f,text="ITENS DO COMPROVANTE",bg=WHITE,fg=GREEN,font=("Segoe UI",9,"bold")).pack(anchor="w",pady=(4,7))
        ttk.Separator(f).pack(fill="x",pady=8)
        self.pf=self._form(f,[("produto","Produto",22),("quantidade","Quantidade",12),("unidade","Unidade (un, kg...)",16),("valor","Valor unitário (R$)",16)])
        ttk.Button(f,text="Adicionar item à nota selecionada",command=self.add_produto).pack(anchor="w",pady=(0,12))
        notes_actions=ttk.Frame(f); notes_actions.pack(fill="x",pady=(0,6))
        self.tn=self._tree(f,("id","data","destino","chave","total"),("ID nota","Data","Viagem","Chave fiscal","Total da nota"))

    def _tab_fechamento(self):
        f=self._page("Prestação de contas", "Confira o total consolidado e gere o registro de reembolso")
        self.viagem_p=ttk.Combobox(f,state="readonly",width=45); self.viagem_p.pack(anchor="w",pady=(0,12))
        ttk.Label(f,text="Itens das notas são comprovantes e não entram novamente no total das despesas.",foreground=MUTED).pack(anchor="w",pady=(0,8))
        ttk.Button(f,text="Gerar pagamento e encerrar viagem",command=self.fechar_viagem).pack(anchor="w",pady=(0,12))
        self.tp=self._tree(f,("func","destino","periodo","total","situacao"),("Funcionário","Destino","Período","Reembolso","Situação"))

    def viagem_selecionada(self, combo):
        try: return int(combo.get().split(" | ")[0])
        except (ValueError, IndexError): raise ValueError("Selecione uma viagem.")

    def executar(self, func):
        try: func()
        except (ValueError, IndexError, TypeError) as e: messagebox.showerror("Não foi possível salvar", str(e) or "Confira os dados informados.")
        self.atualizar_tudo()

    def item_selecionado(self, tree):
        sel=tree.selection()
        if not sel: raise ValueError("Selecione um registro na tabela.")
        return tree.item(sel[0],"values")

    def carregar_funcionario(self):
        try:
            row=self.item_selecionado(self.tf)
            for key,value in zip(("nome","cpf","cargo"),row[1:]):
                self.fe[key].delete(0,"end"); self.fe[key].insert(0,value)
            self.funcionario_edit_id=int(row[0])
        except ValueError as e: messagebox.showinfo("Funcionários",str(e))

    def editar_funcionario(self):
        def action():
            if not hasattr(self,"funcionario_edit_id"): raise ValueError("Carregue um funcionário da tabela antes de salvar.")
            nome=self.fe["nome"].get().strip(); cpf=self.fe["cpf"].get().strip(); cargo=self.fe["cargo"].get().strip()
            if not nome or not cargo or not validar_cpf(cpf): raise ValueError("Preencha nome e cargo e informe um CPF válido.")
            f=Funcionario(nome,''.join(c for c in cpf if c.isdigit()),cargo)
            self.repo.atualizar_funcionario(self.funcionario_edit_id,{"nome":f.nome,"cpf":f.cpf,"cargo":f.cargo})
            del self.funcionario_edit_id
        self.executar(action)

    def excluir_funcionario(self):
        try: row=self.item_selecionado(self.tf)
        except ValueError as e: messagebox.showinfo("Funcionários",str(e)); return
        if messagebox.askyesno("Excluir funcionário?","Esta ação também excluirá as viagens e os registros vinculados a este funcionário. Deseja continuar?"):
            self.repo.excluir_funcionario(int(row[0])); self.atualizar_tudo()

    def carregar_viagem(self):
        try:
            row=self.item_selecionado(self.tv); self.viagem_edit_id=int(row[0])
            for key,value in zip(("destino","saida","retorno"),row[2:5]):
                self.vf[key].delete(0,"end"); self.vf[key].insert(0,value)
            viagem=self.repo.viagem(self.viagem_edit_id); funcionario=viagem["funcionario_id"]
            for option in self.func_combo["values"]:
                if option.startswith(f"{funcionario} | "): self.func_combo.set(option); break
            detalhes=viagem
            for entry,value in ((self.trans,detalhes["transporte"]),(self.hosp,detalhes["hospedagem"]),(self.trans_tipo,detalhes["transporte_tipo"]),(self.trans_empresa,detalhes["transporte_empresa"]),(self.hotel,detalhes["hotel"]),(self.checkin,detalhes["checkin"]),(self.checkout,detalhes["checkout"])):
                entry.delete(0,"end")
                if value is not None: entry.insert(0,str(value))
        except (ValueError,IndexError) as e: messagebox.showinfo("Viagens",str(e) or "Não foi possível carregar a viagem.")

    def editar_viagem(self):
        def action():
            if not hasattr(self,"viagem_edit_id"): raise ValueError("Carregue uma viagem da tabela antes de salvar.")
            func_id=int(self.func_combo.get().split(" | ")[0]); dados=self.repo.funcionario(func_id)
            if not dados: raise ValueError("Selecione um funcionário.")
            v=Viagem(self.vf["destino"].get().strip(),self.vf["saida"].get().strip(),self.vf["retorno"].get().strip(),Funcionario(dados["nome"],dados["cpf"],dados["cargo"])); v.validar()
            atual=self.repo.viagem(self.viagem_edit_id)
            if atual["encerrada"]: raise ValueError("Uma viagem encerrada não pode ser alterada.")
            fora_periodo=any(d["viagem_id"]==self.viagem_edit_id and (d["data"]<v.data_saida or d["data"]>v.data_retorno) for d in self.repo.despesas.values())
            if fora_periodo: raise ValueError("A nova data da viagem deixaria despesas fora do período. Ajuste as despesas primeiro.")
            if atual["checkin"] and (atual["checkin"]<v.data_saida or atual["checkout"]>v.data_retorno): raise ValueError("A nova data da viagem precisa incluir o período da hospedagem.")
            atual.update(funcionario_id=func_id,destino=v.destino,saida=v.data_saida,retorno=v.data_retorno)
            del self.viagem_edit_id
        self.executar(action)

    def excluir_viagem(self):
        try: row=self.item_selecionado(self.tv)
        except ValueError as e: messagebox.showinfo("Viagens",str(e)); return
        if messagebox.askyesno("Excluir viagem?","A viagem e as despesas, notas e pagamentos vinculados serão excluídos. Deseja continuar?"):
            self.repo.excluir_viagem(int(row[0])); self.atualizar_tudo()

    def carregar_despesa(self):
        try:
            row=self.item_selecionado(self.td); self.despesa_edit_id=int(row[0])
            self.df["data"].delete(0,"end"); self.df["data"].insert(0,row[1])
            self.df["categoria"].delete(0,"end"); self.df["categoria"].insert(0,row[3])
            self.df["descricao"].delete(0,"end"); self.df["descricao"].insert(0,row[4] or "")
            self.df["valor"].delete(0,"end"); self.df["valor"].insert(0,str(row[5]).replace("R$ ",""))
            despesa=self.repo.despesa(self.despesa_edit_id); vid=despesa["viagem_id"]
            for option in self.viagem_d["values"]:
                if option.startswith(f"{vid} | "): self.viagem_d.set(option); break
        except (ValueError,IndexError) as e: messagebox.showinfo("Despesas",str(e) or "Não foi possível carregar a despesa.")

    def editar_despesa(self):
        def action():
            if not hasattr(self,"despesa_edit_id"): raise ValueError("Carregue uma despesa da tabela antes de salvar.")
            vid=self.viagem_selecionada(self.viagem_d); categoria=self.df["categoria"].get().strip(); data=self.df["data"].get().strip(); descricao=self.df["descricao"].get().strip(); valor=float(self.df["valor"].get().replace(",",".")); d=date.fromisoformat(data)
            viagem=self.repo.viagem(vid); inicio,fim,encerrada=viagem["saida"],viagem["retorno"],viagem["encerrada"]
            if not categoria or valor<=0: raise ValueError("Informe uma categoria e um valor positivo.")
            if not date.fromisoformat(inicio)<=d<=date.fromisoformat(fim): raise ValueError("A data deve estar dentro do período da viagem.")
            if encerrada: raise ValueError("Não é possível alterar despesas de uma viagem encerrada.")
            gasto=Despesa(descricao,valor,data)
            self.repo.despesa(self.despesa_edit_id).update(viagem_id=vid,categoria=categoria,data=gasto.data,descricao=gasto.descricao,valor=gasto.valor)
            del self.despesa_edit_id
        self.executar(action)

    def excluir_despesa(self):
        try: row=self.item_selecionado(self.td)
        except ValueError as e: messagebox.showinfo("Despesas",str(e)); return
        if messagebox.askyesno("Excluir despesa?","Deseja excluir esta despesa?"):
            self.repo.excluir_despesa(int(row[0])); self.atualizar_tudo()

    def add_funcionario(self):
        def action():
            nome=self.fe["nome"].get().strip(); cpf=self.fe["cpf"].get().strip(); cargo=self.fe["cargo"].get().strip(); senha=self.fe["senha"].get()
            if not nome or not cargo or not validar_cpf(cpf) or len(senha)<8: raise ValueError("Informe nome, cargo, CPF válido e senha com pelo menos 8 caracteres.")
            funcionario=Funcionario(nome,''.join(c for c in cpf if c.isdigit()),cargo)
            self.repo.adicionar_funcionario({"nome":funcionario.nome,"cpf":funcionario.cpf,"cargo":funcionario.cargo,"senha_hash":gerar_hash_senha(senha)})
            for e in self.fe.values(): e.delete(0,"end")
        self.executar(action)

    def add_viagem(self):
        def action():
            func_id=int(self.func_combo.get().split(" | ")[0])
            dados=self.repo.funcionario(func_id)
            if not dados: raise ValueError("Selecione um funcionário.")
            funcionario=Funcionario(dados["nome"],dados["cpf"],dados["cargo"])
            v=Viagem(*[self.vf[k].get().strip() for k in ("destino","saida","retorno")],funcionario); v.validar()
            if not v.destino: raise ValueError("Informe o destino.")
            self.repo.adicionar_viagem({"funcionario_id":func_id,"destino":v.destino,"saida":v.data_saida,"retorno":v.data_retorno})
        self.executar(action)

    def add_despesa(self):
        def action():
            vid=self.viagem_selecionada(self.viagem_d); categoria=self.df["categoria"].get().strip(); data=self.df["data"].get().strip(); descricao=self.df["descricao"].get().strip(); valor=float(self.df["valor"].get().replace(",","."))
            d=date.fromisoformat(data); row=self.repo.viagem(vid)
            if not categoria or valor<=0: raise ValueError("Categoria obrigatória e valor deve ser positivo.")
            if not (date.fromisoformat(row["saida"])<=d<=date.fromisoformat(row["retorno"])): raise ValueError("A data da despesa deve estar dentro do período da viagem.")
            if row["encerrada"]: raise ValueError("A viagem já foi encerrada.")
            gasto=Despesa(descricao,valor,data)
            self.repo.adicionar_despesa({"viagem_id":vid,"categoria":categoria,"data":gasto.data,"descricao":gasto.descricao,"valor":gasto.valor})
        self.executar(action)

    def add_nota(self):
        def action():
            vid=self.viagem_selecionada(self.viagem_n); chave=self.nf["chave"].get().strip().replace(" ","").replace("-",""); data=self.nf["data"].get().strip()
            date.fromisoformat(data)
            if len(chave)!=44 or not chave.isdigit(): raise ValueError("A chave de acesso da NF-e deve conter exatamente 44 dígitos.")
            nota=Notinha(data,chave,0)
            self.repo.adicionar_nota({"viagem_id":vid,"chave":nota.chave,"data":nota.data})
        self.executar(action)

    def add_produto(self):
        def action():
            sel=self.tn.selection()
            if not sel: raise ValueError("Selecione uma nota na tabela.")
            nota=int(self.tn.item(sel[0],"values")[0]); nome=self.pf["produto"].get().strip(); q=float(self.pf["quantidade"].get().replace(",",".")); unidade=self.pf["unidade"].get().strip(); valor=float(self.pf["valor"].get().replace(",","."))
            if not nome or not unidade or q<=0 or valor<=0: raise ValueError("Produto, unidade, quantidade e valor devem ser preenchidos com valores positivos.")
            chave=self.repo.nota(nota)["chave"]
            produto=Produtos(chave,nome,q,unidade,valor)
            self.repo.adicionar_produto(nota,{"chave":produto.chave,"descricao":produto.descricao,"quantidade":produto.quantidade,"unidade":produto.unidade,"valor_unidade":produto.valor_unidade})
        self.executar(action)

    def salvar_custos(self):
        def action():
            vid=self.viagem_selecionada(self.viagem_p); trans=float(self.trans.get().replace(",",".")); hosp=float(self.hosp.get().replace(",","."))
            if trans<0 or hosp<0: raise ValueError("Os custos não podem ser negativos.")
            viagem=self.repo.viagem(vid)
            if viagem["encerrada"]: raise ValueError("Não é possível alterar os custos de uma viagem encerrada.")
            tipo=self.trans_tipo.get().strip(); empresa=self.trans_empresa.get().strip(); hotel=self.hotel.get().strip()
            transporte=Transporte(tipo,empresa,trans)
            hospedagem=Hospedagem(hotel,viagem["checkin"],viagem["checkout"],hosp)
            viagem.update(transporte=transporte.valor,hospedagem=hospedagem.valor,transporte_tipo=transporte.tipo,transporte_empresa=transporte.empresa,hotel=hospedagem.hotel)
        self.executar(action)

    def salvar_hospedagem(self):
        def action():
            vid=self.viagem_selecionada(self.viagem_p); checkin=self.checkin.get().strip(); checkout=self.checkout.get().strip()
            viagem=self.repo.viagem(vid); inicio,fim=viagem["saida"],viagem["retorno"]
            di,do=date.fromisoformat(checkin),date.fromisoformat(checkout)
            if do<=di: raise ValueError("O checkout deve ser posterior ao check-in.")
            if di<date.fromisoformat(inicio) or do>date.fromisoformat(fim): raise ValueError("Check-in e checkout devem estar dentro do período da viagem.")
            if viagem["encerrada"]: raise ValueError("Não é possível alterar uma viagem encerrada.")
            hotel=self.hotel.get().strip(); hospedagem=Hospedagem(hotel,checkin,checkout,viagem["hospedagem"])
            viagem.update(checkin=hospedagem.checkin,checkout=hospedagem.checkout,hotel=hospedagem.hotel)
        self.executar(action)

    def fechar_viagem(self):
        def action():
            vid=self.viagem_selecionada(self.viagem_p); total=self.repo.total(vid)
            if total<=0: raise ValueError("A viagem precisa ter despesas ou custos para gerar pagamento.")
            if self.repo.pagamento(vid): raise ValueError("O pagamento desta viagem já foi gerado.")
            pagamento=Pagamento(total,"Reembolso",date.today().isoformat())
            self.repo.adicionar_pagamento(vid,{"valor":pagamento.valor,"forma_pagamento":pagamento.forma_pagamento,"data":pagamento.data})
            self.repo.viagem(vid)["encerrada"]=True
        self.executar(action)

    def atualizar_tudo(self):
        funcionarios=[(f["id"],f["nome"],f["cpf"],f["cargo"]) for f in self.repo.lista_funcionarios()]
        for t in (getattr(self,"tf",None),):
            if t:
                t.delete(*t.get_children())
                for row in funcionarios: t.insert("","end",values=row)
        if hasattr(self,"func_combo"):
            self.func_combo["values"]=[f"{r[0]} | {r[1]}" for r in funcionarios]
        viagens=[]
        for v in self.repo.viagens_lista():
            f=self.repo.funcionario(v["funcionario_id"])
            viagens.append((v["id"],f["nome"],v["destino"],v["saida"],v["retorno"],v["encerrada"]))
        opcoes=[f"{r[0]} | {r[2]} ({r[3]} a {r[4]})" for r in viagens if not r[5]]
        for combo in (getattr(self,"viagem_d",None),getattr(self,"viagem_n",None),getattr(self,"viagem_p",None)):
            if combo is not None: combo["values"]=opcoes
        if hasattr(self,"tv"):
            self.tv.delete(*self.tv.get_children())
            for r in viagens: self.tv.insert("","end",values=(r[0],r[1],r[2],r[3],r[4],f"R$ {self.repo.total(r[0]):.2f}"))
        if hasattr(self,"td"):
            self.td.delete(*self.td.get_children())
            for d in self.repo.lista_despesas():
                v=self.repo.viagem(d["viagem_id"])
                if v: self.td.insert("","end",values=(d["id"],d["data"],v["destino"],d["categoria"],d["descricao"],f"R$ {d['valor']:.2f}"))
        if hasattr(self,"tn"):
            self.tn.delete(*self.tn.get_children())
            for n in self.repo.lista_notas():
                v=self.repo.viagem(n["viagem_id"])
                if v: self.tn.insert("","end",values=(n["id"],n["data"],v["destino"],n["chave"],f"R$ {self.repo.total_nota(n):.2f}"))
        if hasattr(self,"tp"):
            self.tp.delete(*self.tp.get_children())
            for r in viagens:
                pag=self.repo.pagamento(r[0]); self.tp.insert("","end",values=(r[1],r[2],f"{r[3]} a {r[4]}",f"R$ {(pag['valor'] if pag else self.repo.total(r[0])):.2f}","Encerrada" if r[5] else "Em andamento"))


if __name__ == "__main__":
    EcojaApp().mainloop()
