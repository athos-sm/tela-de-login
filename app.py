import tkinter as tk
from tkinter import messagebox, ttk
import database

# ─────────────────────────────────────────────
#  PALETA DE CORES
# ─────────────────────────────────────────────
BG       = "#1a1a2e"
CARD     = "#16213e"
PRIMARY  = "#0f3460"
ACCENT   = "#e94560"
TEXT     = "#eaeaea"
TEXT_DIM = "#888888"
SUCCESS  = "#4caf50"
ENTRY_BG = "#0d1b2a"
BORDER   = "#2a2a5a"


# ─────────────────────────────────────────────
#  HELPERS DE LAYOUT
# ─────────────────────────────────────────────

def criar_label(parent, texto, tamanho=11, bold=False, cor=TEXT, pady=(0, 0)):
    peso = "bold" if bold else "normal"
    lbl = tk.Label(parent, text=texto, bg=CARD, fg=cor,
                   font=("Segoe UI", tamanho, peso))
    lbl.pack(anchor="w", pady=pady)
    return lbl


def criar_entry(parent, mostrar=None, placeholder=""):
    frame = tk.Frame(parent, bg=BORDER, padx=1, pady=1)
    frame.pack(fill="x", pady=(0, 14))

    entry = tk.Entry(frame, show=mostrar, bg=ENTRY_BG, fg=TEXT_DIM,
                     insertbackground=TEXT, relief="flat",
                     font=("Segoe UI", 11), bd=0)
    entry.pack(fill="x", ipady=8, padx=8)

    if placeholder:
        entry.insert(0, placeholder)

        def _focus_in(e):
            if entry.get() == placeholder:
                entry.delete(0, "end")
                entry.config(fg=TEXT)
                if mostrar:
                    entry.config(show=mostrar)

        def _focus_out(e):
            if entry.get() == "":
                entry.config(fg=TEXT_DIM, show="")
                entry.insert(0, placeholder)

        entry.bind("<FocusIn>",  _focus_in)
        entry.bind("<FocusOut>", _focus_out)

    return entry


def criar_botao(parent, texto, comando, cor_bg=ACCENT, cor_fg="white", pady=(0, 8)):
    btn = tk.Button(parent, text=texto, command=comando,
                    bg=cor_bg, fg=cor_fg,
                    activebackground=PRIMARY, activeforeground="white",
                    relief="flat", cursor="hand2",
                    font=("Segoe UI", 11, "bold"), bd=0)
    btn.pack(fill="x", ipady=10, pady=pady)
    return btn


def criar_link(parent, texto, comando):
    lbl = tk.Label(parent, text=texto, bg=CARD, fg=ACCENT,
                   font=("Segoe UI", 9, "underline"), cursor="hand2")
    lbl.pack()
    lbl.bind("<Button-1>", lambda e: comando())
    return lbl


# ─────────────────────────────────────────────
#  JANELA PRINCIPAL
# ─────────────────────────────────────────────

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Login")
        self.configure(bg=BG)
        self.state("zoomed")

        database.criar_tabelas()

        self._container = tk.Frame(self, bg=BG)
        self._container.pack(fill="both", expand=True)

        self._frames: dict = {}
        self.usuario_logado = {"nome": "", "usuario": ""}

        # Registra todas as telas (mesma janela, sem Toplevel)
        for Cls in (TelaLogin, TelaCadastro):
            f = Cls(self._container, self)
            self._frames[Cls] = f
            f.place(relwidth=1, relheight=1)

        # Home criado uma vez e reutilizado
        self._home = TelaHome(self._container, self)
        self._frames[TelaHome] = self._home
        self._home.place(relwidth=1, relheight=1)

        self.mostrar(TelaLogin)

    # ── Navegação direta (sem animação) ──────

    def mostrar(self, cls):
        frame = self._frames[cls]
        frame.tkraise()
        if hasattr(frame, "ao_exibir"):
            frame.ao_exibir()

    # ── Navegação com FADE ───────────────────

    def ir_para(self, cls, pre_callback=None):
        if pre_callback:
            pre_callback()
        self.mostrar(cls)

    def abrir_home(self, nome, usuario):
        self.usuario_logado = {"nome": nome, "usuario": usuario}
        self._home.atualizar_dados()
        self.mostrar(TelaHome)

    def voltar_login(self):
        self.mostrar(TelaLogin)


# ─────────────────────────────────────────────
#  TELA 1 – LOGIN
# ─────────────────────────────────────────────

class TelaLogin(tk.Frame):
    def __init__(self, parent, controller: App):
        super().__init__(parent, bg=BG)
        self.controller = controller
        self._construir_ui()

    def _construir_ui(self):
        card = tk.Frame(self, bg=CARD, padx=40, pady=40)
        card.place(relx=0.5, rely=0.5, anchor="center", width=380)

        tk.Label(card, text="ATHOS LTDA ILIMITADOS", bg=CARD, fg=ACCENT,
                 font=("Segoe UI", 13, "bold")).pack(pady=(0, 2))
        tk.Label(card, text="🔐  Bem-vindo", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 22, "bold")).pack(pady=(0, 4))
        tk.Label(card, text="Faça login para continuar", bg=CARD, fg=TEXT_DIM,
                 font=("Segoe UI", 10)).pack(pady=(0, 26))

        criar_label(card, "Usuário")
        self._entry_usuario = criar_entry(card, placeholder="Digite seu usuário")

        criar_label(card, "Senha")
        self._entry_senha = criar_entry(card, mostrar="●", placeholder="Digite sua senha")

        self._lbl_erro = tk.Label(card, text="", bg=CARD, fg=ACCENT,
                                  font=("Segoe UI", 9, "bold"))
        self._lbl_erro.pack(pady=(0, 8))

        criar_botao(card, "Entrar", self._fazer_login)

        tk.Label(card, text="─────  ou  ─────", bg=CARD, fg=TEXT_DIM,
                 font=("Segoe UI", 9)).pack(pady=8)

        criar_link(card, "Não tem conta? Cadastre-se",
                   lambda: self.controller.mostrar(TelaCadastro))

        self._entry_usuario.bind("<Return>", lambda e: self._entry_senha.focus())
        self._entry_senha.bind("<Return>",   lambda e: self._fazer_login())

    def ao_exibir(self):
        self._limpar()

    def _limpar(self):
        for entry, ph in [
            (self._entry_usuario, "Digite seu usuário"),
            (self._entry_senha,   "Digite sua senha"),
        ]:
            entry.config(fg=TEXT_DIM, show="")
            entry.delete(0, "end")
            entry.insert(0, ph)
        self._lbl_erro.config(text="")

    def _val(self, entry, ph):
        v = entry.get()
        return "" if v == ph else v

    def _fazer_login(self):
        usuario = self._val(self._entry_usuario, "Digite seu usuário")
        senha   = self._val(self._entry_senha,   "Digite sua senha")

        if not usuario or not senha:
            self._lbl_erro.config(text="Preencha todos os campos.")
            return

        ok, resultado = database.verificar_login(usuario, senha)

        if ok:
            self._lbl_erro.config(text="")
            self.controller.abrir_home(nome=resultado, usuario=usuario)
        elif resultado == "senha_incorreta":
            self._lbl_erro.config(text="❌  Senha incorreta. Tente novamente.")
        elif resultado == "usuario_nao_encontrado":
            self._lbl_erro.config(text="❌  Usuário não encontrado.")
        else:
            self._lbl_erro.config(text=f"Erro: {resultado}")


# ─────────────────────────────────────────────
#  TELA 2 – CADASTRO
# ─────────────────────────────────────────────

class TelaCadastro(tk.Frame):
    def __init__(self, parent, controller: App):
        super().__init__(parent, bg=BG)
        self.controller = controller
        self._construir_ui()

    def _construir_ui(self):
        canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        card = tk.Frame(canvas, bg=CARD, padx=40, pady=36)
        card.place(relx=0.5, rely=0.5, anchor="center", width=380)

        tk.Label(card, text="📝  Criar Conta", bg=CARD, fg=TEXT,
                 font=("Segoe UI", 22, "bold")).pack(pady=(0, 4))
        tk.Label(card, text="Preencha os dados abaixo", bg=CARD, fg=TEXT_DIM,
                 font=("Segoe UI", 10)).pack(pady=(0, 20))

        criar_label(card, "Nome completo")
        self._entry_nome = criar_entry(card, placeholder="Seu nome")

        criar_label(card, "E-mail")
        self._entry_email = criar_entry(card, placeholder="seu@email.com")

        criar_label(card, "Usuário")
        self._entry_usuario = criar_entry(card, placeholder="Nome de usuário único")

        criar_label(card, "Senha")
        self._entry_senha = criar_entry(card, mostrar="●", placeholder="Crie uma senha")

        criar_label(card, "Confirmar senha")
        self._entry_conf = criar_entry(card, mostrar="●", placeholder="Repita a senha")

        self._lbl_msg = tk.Label(card, text="", bg=CARD, fg=ACCENT,
                                 font=("Segoe UI", 9, "bold"), wraplength=280)
        self._lbl_msg.pack(pady=(0, 6))

        criar_botao(card, "Cadastrar", self._cadastrar)

        tk.Label(card, text="─────  ou  ─────", bg=CARD, fg=TEXT_DIM,
                 font=("Segoe UI", 9)).pack(pady=8)

        criar_link(card, "Já tem conta? Faça login",
                   lambda: self.controller.mostrar(TelaLogin))

    def ao_exibir(self):
        self._limpar()

    def _limpar(self):
        for entry, ph in [
            (self._entry_nome,    "Seu nome"),
            (self._entry_email,   "seu@email.com"),
            (self._entry_usuario, "Nome de usuário único"),
            (self._entry_senha,   "Crie uma senha"),
            (self._entry_conf,    "Repita a senha"),
        ]:
            entry.config(fg=TEXT_DIM, show="")
            entry.delete(0, "end")
            entry.insert(0, ph)
        self._lbl_msg.config(text="", fg=ACCENT)

    def _val(self, entry, ph):
        v = entry.get()
        return "" if v == ph else v

    def _cadastrar(self):
        nome    = self._val(self._entry_nome,    "Seu nome")
        email   = self._val(self._entry_email,   "seu@email.com")
        usuario = self._val(self._entry_usuario, "Nome de usuário único")
        senha   = self._val(self._entry_senha,   "Crie uma senha")
        conf    = self._val(self._entry_conf,    "Repita a senha")

        if not all([nome, email, usuario, senha, conf]):
            self._msg("Preencha todos os campos.", ACCENT); return
        if "@" not in email or "." not in email:
            self._msg("E-mail inválido.", ACCENT); return
        if len(senha) < 6:
            self._msg("A senha deve ter ao menos 6 caracteres.", ACCENT); return
        if senha != conf:
            self._msg("As senhas não coincidem.", ACCENT); return

        ok, mensagem = database.cadastrar_usuario(nome, email, usuario, senha)

        if ok:
            self._msg("✅  " + mensagem, SUCCESS)
            self.after(1500, lambda: self.controller.ir_para(TelaLogin))
        else:
            self._msg("❌  " + mensagem, ACCENT)

    def _msg(self, texto, cor):
        self._lbl_msg.config(text=texto, fg=cor)


# ─────────────────────────────────────────────
#  TELA 3 – HOME  (agora é tk.Frame, mesma janela)
# ─────────────────────────────────────────────

class TelaHome(tk.Frame):
    def __init__(self, parent, controller: App):
        super().__init__(parent, bg=BG)
        self.controller   = controller
        self._nome_var    = tk.StringVar(value="")
        self._usuario_var = tk.StringVar(value="")
        self._construir_ui()

    def atualizar_dados(self):
        dados = self.controller.usuario_logado
        self._nome_var.set(f"Olá, {dados.get('nome', '')}! 👋")
        self._usuario_var.set(f"@{dados.get('usuario', '')}")

    def ao_exibir(self):
        self.atualizar_dados()
        self._carregar_lista()

    def _construir_ui(self):
        # ── Cabeçalho ────────────────────────
        header = tk.Frame(self, bg=PRIMARY, padx=36, pady=18)
        header.pack(fill="x")

        # Cabeçalho: esquerda = info, direita = botões de conta
        esq = tk.Frame(header, bg=PRIMARY)
        esq.pack(side="left", fill="y")
        dir_ = tk.Frame(header, bg=PRIMARY)
        dir_.pack(side="right", anchor="e")

        tk.Label(esq, text="ATHOS LTDA ILIMITADOS", bg=PRIMARY, fg=ACCENT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 4))
        tk.Label(esq, textvariable=self._nome_var, bg=PRIMARY, fg=TEXT,
                 font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(esq, textvariable=self._usuario_var, bg=PRIMARY, fg=TEXT_DIM,
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 0))

        tk.Button(dir_, text="  🚪  Logout  ",
                  command=self._logout,
                  bg=BORDER, fg="white",
                  activebackground=PRIMARY, activeforeground="white",
                  relief="flat", cursor="hand2",
                  font=("Segoe UI", 10, "bold"), bd=0
                  ).pack(side="left", ipady=8, ipadx=4, padx=(0, 10))

        tk.Button(dir_, text="  🗑️  Excluir Conta  ",
                  command=self._excluir_conta,
                  bg="#7b1a1a", fg="white",
                  activebackground=ACCENT, activeforeground="white",
                  relief="flat", cursor="hand2",
                  font=("Segoe UI", 10, "bold"), bd=0
                  ).pack(side="left", ipady=8, ipadx=4)

        # ── Corpo principal ───────────────────
        corpo = tk.Frame(self, bg=BG, padx=44, pady=28)
        corpo.pack(fill="both", expand=True)

        tk.Label(corpo, text="📋  Lista de Cadastros", bg=BG, fg=TEXT,
                 font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(0, 18))

        # ── Formulário de adição ──────────────
        form = tk.Frame(corpo, bg=BG)
        form.pack(fill="x", anchor="w", pady=(0, 16))

        # Campo Nome
        tk.Label(form, text="Nome", bg=BG, fg=TEXT_DIM,
                 font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w", padx=(0, 6))
        frame_nome = tk.Frame(form, bg=BORDER, padx=1, pady=1)
        frame_nome.grid(row=1, column=0, padx=(0, 10))
        self._entry_nome_item = tk.Entry(frame_nome, bg=ENTRY_BG, fg=TEXT,
                                         insertbackground=TEXT, relief="flat",
                                         font=("Segoe UI", 11), bd=0, width=28)
        self._entry_nome_item.pack(ipady=7, padx=8)

        # Campo Quantidade
        tk.Label(form, text="Quantidade", bg=BG, fg=TEXT_DIM,
                 font=("Segoe UI", 10)).grid(row=0, column=1, sticky="w", padx=(0, 6))
        frame_qtd = tk.Frame(form, bg=BORDER, padx=1, pady=1)
        frame_qtd.grid(row=1, column=1, padx=(0, 10))
        self._entry_qtd = tk.Entry(frame_qtd, bg=ENTRY_BG, fg=TEXT,
                                    insertbackground=TEXT, relief="flat",
                                    font=("Segoe UI", 11), bd=0, width=10)
        self._entry_qtd.pack(ipady=7, padx=8)

        # Botão Adicionar
        tk.Label(form, text="", bg=BG).grid(row=0, column=2)
        tk.Button(form, text="  ➕  Adicionar  ",
                  command=self._adicionar_item,
                  bg=SUCCESS, fg="white",
                  activebackground="#388e3c", activeforeground="white",
                  relief="flat", cursor="hand2",
                  font=("Segoe UI", 10, "bold"), bd=0
                  ).grid(row=1, column=2, ipady=8, ipadx=4)

        self._entry_nome_item.bind("<Return>", lambda e: self._entry_qtd.focus())
        self._entry_qtd.bind("<Return>",       lambda e: self._adicionar_item())

        # ── Label de feedback ─────────────────
        self._lbl_feedback = tk.Label(corpo, text="", bg=BG,
                                       font=("Segoe UI", 9, "bold"))
        self._lbl_feedback.pack(anchor="w", pady=(0, 8))

        # ── Tabela (Treeview) ─────────────────
        tabela_frame = tk.Frame(corpo, bg=BORDER, padx=1, pady=1)
        tabela_frame.pack(fill="both", expand=True)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Custom.Treeview",
                         background=ENTRY_BG, foreground=TEXT,
                         fieldbackground=ENTRY_BG,
                         rowheight=34, font=("Segoe UI", 11),
                         borderwidth=0)
        style.configure("Custom.Treeview.Heading",
                         background=PRIMARY, foreground=TEXT,
                         font=("Segoe UI", 11, "bold"),
                         relief="flat")
        style.map("Custom.Treeview",
                  background=[("selected", ACCENT)],
                  foreground=[("selected", "white")])

        self._tree = ttk.Treeview(tabela_frame, style="Custom.Treeview",
                                   columns=("id", "nome", "quantidade"),
                                   show="headings", selectmode="browse")
        self._tree.heading("id",          text="#")
        self._tree.heading("nome",        text="Nome")
        self._tree.heading("quantidade",  text="Quantidade")
        self._tree.column("id",          width=50,  anchor="center", stretch=False)
        self._tree.column("nome",        width=400, anchor="w")
        self._tree.column("quantidade",  width=120, anchor="center", stretch=False)

        scroll = ttk.Scrollbar(tabela_frame, orient="vertical",
                               command=self._tree.yview)
        self._tree.configure(yscrollcommand=scroll.set)

        self._tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # ── Botão Excluir selecionado ─────────
        btn_bar = tk.Frame(corpo, bg=BG)
        btn_bar.pack(fill="x", pady=(10, 0))

        tk.Button(btn_bar, text="  🗑️  Excluir Item Selecionado  ",
                  command=self._excluir_item,
                  bg="#7b1a1a", fg="white",
                  activebackground=ACCENT, activeforeground="white",
                  relief="flat", cursor="hand2",
                  font=("Segoe UI", 10, "bold"), bd=0
                  ).pack(side="left", ipady=8, ipadx=6)

    # ── Lista: operações ─────────────────────

    def _carregar_lista(self):
        for row in self._tree.get_children():
            self._tree.delete(row)
        for item in database.listar_itens():
            self._tree.insert("", "end",
                               values=(item["id"], item["nome"], item["quantidade"]))

    def _adicionar_item(self):
        nome = self._entry_nome_item.get().strip()
        qtd_str = self._entry_qtd.get().strip()

        if not nome:
            self._feedback("⚠️  Informe o nome do item.", WARNING)
            return
        if not qtd_str:
            self._feedback("⚠️  Informe a quantidade.", WARNING)
            return
        try:
            qtd = int(qtd_str)
            if qtd <= 0:
                raise ValueError
        except ValueError:
            self._feedback("⚠️  Quantidade deve ser um número inteiro positivo.", WARNING)
            return

        ok, resultado = database.adicionar_item(nome, qtd)
        if ok:
            self._entry_nome_item.delete(0, "end")
            self._entry_qtd.delete(0, "end")
            self._entry_nome_item.focus()
            self._carregar_lista()
            self._feedback("✅  Item adicionado com sucesso.", SUCCESS)
        else:
            self._feedback(f"❌  Erro: {resultado}", ACCENT)

    def _excluir_item(self):
        selecionado = self._tree.selection()
        if not selecionado:
            self._feedback("⚠️  Selecione um item na lista.", WARNING)
            return
        valores = self._tree.item(selecionado[0], "values")
        item_id = int(valores[0])
        nome    = valores[1]

        if not messagebox.askyesno("Excluir Item",
                                    f"Excluir '{nome}' da lista?",
                                    icon="warning"):
            return

        ok, msg = database.excluir_item(item_id)
        if ok:
            self._carregar_lista()
            self._feedback("✅  Item excluído.", SUCCESS)
        else:
            self._feedback(f"❌  {msg}", ACCENT)

    def _feedback(self, texto, cor):
        self._lbl_feedback.config(text=texto, fg=cor)
        self.after(3000, lambda: self._lbl_feedback.config(text=""))

    # ── Conta ────────────────────────────────

    def _logout(self):
        self.controller.voltar_login()

    def _excluir_conta(self):
        usuario = self.controller.usuario_logado.get("usuario", "")
        nome    = self.controller.usuario_logado.get("nome", "")

        if not messagebox.askyesno(
            title="Excluir Conta",
            message=(
                f"Tem certeza que deseja excluir a conta de '{nome}' (@{usuario})?\n\n"
                "Esta ação é irreversível e todos os seus dados serão removidos."
            ),
            icon="warning"
        ):
            return

        ok, msg = database.excluir_usuario(usuario)

        if ok:
            messagebox.showinfo("Conta Excluída", "Sua conta foi excluída com sucesso.")
            self.controller.voltar_login()
        else:
            messagebox.showerror("Erro", f"Não foi possível excluir a conta.\n{msg}")
