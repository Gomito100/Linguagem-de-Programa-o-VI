

import tkinter as tk
from tkinter import messagebox, filedialog, colorchooser, font as tkfont
import os

# ─────────────────────────────────────────────────────────────────────────────
# PALETA DE CORES GLOBAL (usado por todos os módulos para consistência visual)
# ─────────────────────────────────────────────────────────────────────────────
CORES = {
    "bg_escuro":    "#1e1e2e",   # fundo principal (estilo VS Code Dark+)
    "bg_medio":     "#2a2a3e",   # painéis e frames
    "bg_claro":     "#313244",   # widgets / entradas
    "acento":       "#89b4fa",   # azul destaque (Catppuccin Mocha Blue)
    "acento2":      "#a6e3a1",   # verde destaque
    "acento3":      "#f38ba8",   # vermelho / erro
    "acento4":      "#fab387",   # laranja / aviso
    "texto":        "#cdd6f4",   # texto principal
    "texto_dim":    "#6c7086",   # texto secundário
    "borda":        "#45475a",   # bordas subtis
}

FONTE_TITULO  = ("Segoe UI", 13, "bold")
FONTE_NORMAL  = ("Segoe UI", 10)
FONTE_MONO    = ("Consolas", 11)
FONTE_GRANDE  = ("Segoe UI", 14, "bold")


# ══════════════════════════════════════════════════════════════════════════════
#  EXEMPLO 6.1 — CALCULADORA SIMPLES
# ══════════════════════════════════════════════════════════════════════════════
class CalculadoraApp:
    """
    Calculadora GUI básica com operações de +, -, *, /.
    Demonstra: grid layout, StringVar, lambda em botões, eval() controlado.
    """

    def __init__(self, master):
        self.master = master
        master.title("🔢 Calculadora — Exemplo 6.1")
        master.geometry("320x430")
        master.resizable(False, False)
        master.configure(bg=CORES["bg_escuro"])

        self.expressao = ""
        self.entrada_texto = tk.StringVar()

        # ── Cabeçalho ──────────────────────────────────────────────────────
        tk.Label(
            master, text="Calculadora Simples", font=FONTE_TITULO,
            bg=CORES["bg_escuro"], fg=CORES["acento"]
        ).grid(row=0, column=0, columnspan=4, pady=(12, 4))

        # ── Campo de exibição ──────────────────────────────────────────────
        self.campo = tk.Entry(
            master, textvariable=self.entrada_texto,
            font=("Consolas", 22), bd=0, insertwidth=2,
            width=14, justify="right",
            bg=CORES["bg_claro"], fg=CORES["texto"],
            disabledbackground=CORES["bg_claro"],
            disabledforeground=CORES["texto"],
            relief="flat"
        )
        self.campo.grid(row=1, column=0, columnspan=4, padx=12, pady=8,
                        ipady=10, sticky="ew")
        # Impede digitação directa na entrada
        self.campo.bind("<Key>", lambda e: "break")

        # ── Definição dos botões (texto, linha, coluna) ────────────────────
        botoes = [
            ("7", 2, 0), ("8", 2, 1), ("9", 2, 2), ("/", 2, 3),
            ("4", 3, 0), ("5", 3, 1), ("6", 3, 2), ("*", 3, 3),
            ("1", 4, 0), ("2", 4, 1), ("3", 4, 2), ("-", 4, 3),
            ("0", 5, 0), (".", 5, 1), ("=", 5, 2), ("+", 5, 3),
            ("C", 6, 0),
        ]

        for (texto, linha, coluna) in botoes:
            # Cor do botão depende do tipo
            if texto == "=":
                cor_bg, cor_fg = CORES["acento"], CORES["bg_escuro"]
                col_span = 1
            elif texto == "C":
                cor_bg, cor_fg = CORES["acento3"], CORES["bg_escuro"]
                col_span = 4
            elif texto in ("+", "-", "*", "/"):
                cor_bg, cor_fg = CORES["acento4"], CORES["bg_escuro"]
                col_span = 1
            else:
                cor_bg, cor_fg = CORES["bg_claro"], CORES["texto"]
                col_span = 1

            cmd = self.calcular if texto == "=" else (
                self.limpar if texto == "C" else
                (lambda t=texto: self.clicar_botao(t))
            )

            tk.Button(
                master, text=texto, font=("Segoe UI", 16, "bold"),
                bg=cor_bg, fg=cor_fg, bd=0, relief="flat",
                activebackground=CORES["acento2"],
                activeforeground=CORES["bg_escuro"],
                cursor="hand2", command=cmd
            ).grid(row=linha, column=coluna, columnspan=col_span,
                   padx=4, pady=4, sticky="nsew", ipady=8)

        # Expandir colunas e linhas
        for i in range(4):
            master.grid_columnconfigure(i, weight=1)
        for i in range(2, 7):
            master.grid_rowconfigure(i, weight=1)

    def clicar_botao(self, char):
        self.expressao += str(char)
        self.entrada_texto.set(self.expressao)

    def calcular(self):
        try:
            # Nota: eval() é conveniente para demonstração académica.
            # Em produção, use um parser dedicado (e.g., ast.literal_eval ou
            # biblioteca 'simpleeval') para evitar execução de código malicioso.
            resultado = str(eval(self.expressao))
            self.entrada_texto.set(resultado)
            self.expressao = resultado
        except ZeroDivisionError:
            self.entrada_texto.set("Erro: ÷0")
            self.expressao = ""
        except Exception:
            self.entrada_texto.set("Erro")
            self.expressao = ""

    def limpar(self):
        self.expressao = ""
        self.entrada_texto.set("")


# ══════════════════════════════════════════════════════════════════════════════
#  EXEMPLO 6.2 — GESTOR DE TAREFAS (CRUD)
# ══════════════════════════════════════════════════════════════════════════════
class Tarefa:
    """Modelo de dados simples para uma tarefa."""
    _contador = 1

    def __init__(self, descricao):
        self.id = Tarefa._contador
        Tarefa._contador += 1
        self.descricao = descricao
        self.concluida = False

    def __str__(self):
        status = "✅" if self.concluida else "⬜"
        return f" {status}  #{self.id:02d}  {self.descricao}"


class GestorTarefasApp:
    """
    Aplicação CRUD para gerir uma lista de tarefas.
    Demonstra: múltiplos Frames, Listbox + Scrollbar, messagebox,
               eventos <<ListboxSelect>>.
    """

    def __init__(self, master):
        self.master = master
        master.title("📋 Gestor de Tarefas — Exemplo 6.2")
        master.geometry("560x480")
        master.configure(bg=CORES["bg_escuro"])

        self.tarefas = []

        # ── Cabeçalho ──────────────────────────────────────────────────────
        tk.Label(
            master, text="📋  Gestor de Tarefas", font=FONTE_GRANDE,
            bg=CORES["bg_escuro"], fg=CORES["acento"]
        ).pack(pady=(14, 6))

        # ── Frame de Entrada ───────────────────────────────────────────────
        frame_entrada = tk.Frame(master, bg=CORES["bg_medio"],
                                 highlightbackground=CORES["borda"],
                                 highlightthickness=1)
        frame_entrada.pack(padx=16, pady=4, fill=tk.X)

        tk.Label(frame_entrada, text="Nova Tarefa:", font=FONTE_NORMAL,
                 bg=CORES["bg_medio"], fg=CORES["texto_dim"]).pack(
            side=tk.LEFT, padx=10, pady=8)

        self.entrada = tk.Entry(
            frame_entrada, font=FONTE_NORMAL,
            bg=CORES["bg_claro"], fg=CORES["texto"],
            insertbackground=CORES["acento"], relief="flat", bd=4
        )
        self.entrada.pack(side=tk.LEFT, expand=True, fill=tk.X,
                          padx=6, pady=8)
        self.entrada.bind("<Return>", lambda e: self.adicionar())

        self._botao(frame_entrada, "➕ Adicionar", self.adicionar,
                    CORES["acento2"]).pack(side=tk.LEFT, padx=8, pady=8)

        # ── Frame da Lista ─────────────────────────────────────────────────
        frame_lista = tk.Frame(master, bg=CORES["bg_medio"],
                               highlightbackground=CORES["borda"],
                               highlightthickness=1)
        frame_lista.pack(padx=16, pady=6, fill=tk.BOTH, expand=True)

        self.listbox = tk.Listbox(
            frame_lista, font=FONTE_MONO,
            bg=CORES["bg_claro"], fg=CORES["texto"],
            selectbackground=CORES["acento"],
            selectforeground=CORES["bg_escuro"],
            activestyle="none", relief="flat", bd=0
        )
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True,
                          padx=(8, 0), pady=8)
        self.listbox.bind("<<ListboxSelect>>", self.ao_selecionar)

        sb = tk.Scrollbar(frame_lista, orient="vertical",
                          command=self.listbox.yview,
                          bg=CORES["bg_medio"], troughcolor=CORES["bg_medio"])
        sb.pack(side=tk.RIGHT, fill="y", padx=(0, 4), pady=8)
        self.listbox.config(yscrollcommand=sb.set)

        # ── Frame de Botões de Acção ───────────────────────────────────────
        frame_botoes = tk.Frame(master, bg=CORES["bg_escuro"])
        frame_botoes.pack(padx=16, pady=8, fill=tk.X)

        acoes = [
            ("✔ Concluir / Desfazer", self.marcar_concluida, CORES["acento"]),
            ("✏ Editar",              self.editar,             CORES["acento4"]),
            ("🗑 Remover",            self.remover,            CORES["acento3"]),
        ]
        for txt, cmd, cor in acoes:
            self._botao(frame_botoes, txt, cmd, cor).pack(
                side=tk.LEFT, expand=True, padx=6)

        self._atualizar_lista()

    # ── Métodos auxiliares ────────────────────────────────────────────────
    def _botao(self, parent, texto, comando, cor):
        return tk.Button(
            parent, text=texto, font=("Segoe UI", 9, "bold"),
            bg=cor, fg=CORES["bg_escuro"], bd=0, relief="flat",
            activebackground=CORES["acento2"],
            activeforeground=CORES["bg_escuro"],
            padx=10, pady=6, cursor="hand2", command=comando
        )

    def _atualizar_lista(self):
        self.listbox.delete(0, tk.END)
        for t in self.tarefas:
            self.listbox.insert(tk.END, str(t))

    def ao_selecionar(self, event):
        sel = self.listbox.curselection()
        if sel:
            self.entrada.delete(0, tk.END)
            self.entrada.insert(0, self.tarefas[sel[0]].descricao)

    def adicionar(self):
        desc = self.entrada.get().strip()
        if desc:
            self.tarefas.append(Tarefa(desc))
            self.entrada.delete(0, tk.END)
            self._atualizar_lista()
        else:
            messagebox.showwarning("Aviso", "A descrição não pode estar vazia.",
                                   parent=self.master)

    def marcar_concluida(self):
        sel = self.listbox.curselection()
        if sel:
            t = self.tarefas[sel[0]]
            t.concluida = not t.concluida
            self._atualizar_lista()
        else:
            messagebox.showwarning("Aviso", "Selecione uma tarefa.",
                                   parent=self.master)

    def editar(self):
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione uma tarefa para editar.",
                                   parent=self.master)
            return
        nova = self.entrada.get().strip()
        if nova:
            self.tarefas[sel[0]].descricao = nova
            self.entrada.delete(0, tk.END)
            self._atualizar_lista()
        else:
            messagebox.showwarning("Aviso", "A descrição não pode estar vazia.",
                                   parent=self.master)

    def remover(self):
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showwarning("Aviso", "Selecione uma tarefa para remover.",
                                   parent=self.master)
            return
        if messagebox.askyesno("Confirmar", "Remover a tarefa seleccionada?",
                               parent=self.master):
            del self.tarefas[sel[0]]
            self.entrada.delete(0, tk.END)
            self._atualizar_lista()


# ══════════════════════════════════════════════════════════════════════════════
#  EXEMPLO 6.3 — VISUALIZADOR DE IMAGENS (requer: pip install Pillow)
# ══════════════════════════════════════════════════════════════════════════════
class VisualizadorImagensApp:
    """
    Visualizador de imagens JPG/PNG com suporte a zoom.
    Demonstra: Canvas, Menu, filedialog, evento <Configure>, tk.Scale,
               integração com a biblioteca Pillow (PIL).
    """

    def __init__(self, master):
        self.master = master
        master.title("🖼 Visualizador de Imagens — Exemplo 6.3")
        master.geometry("800x620")
        master.configure(bg=CORES["bg_escuro"])

        self.imagem_original = None
        self.imagem_tk = None
        self.caminho = None

        # Verificar se Pillow está disponível
        try:
            from PIL import Image, ImageTk
            self.PIL_disponivel = True
            self.Image = Image
            self.ImageTk = ImageTk
        except ImportError:
            self.PIL_disponivel = False

        # ── Menu ───────────────────────────────────────────────────────────
        barra_menu = tk.Menu(master, bg=CORES["bg_medio"],
                             fg=CORES["texto"], activebackground=CORES["acento"],
                             activeforeground=CORES["bg_escuro"])
        master.config(menu=barra_menu)

        menu_arquivo = tk.Menu(barra_menu, tearoff=0,
                               bg=CORES["bg_medio"], fg=CORES["texto"],
                               activebackground=CORES["acento"],
                               activeforeground=CORES["bg_escuro"])
        barra_menu.add_cascade(label="Arquivo", menu=menu_arquivo)
        menu_arquivo.add_command(label="📂 Abrir Imagem",
                                 command=self.abrir_imagem)
        menu_arquivo.add_separator()
        menu_arquivo.add_command(label="✖ Fechar", command=master.destroy)

        # ── Cabeçalho ──────────────────────────────────────────────────────
        tk.Label(
            master, text="🖼  Visualizador de Imagens", font=FONTE_GRANDE,
            bg=CORES["bg_escuro"], fg=CORES["acento"]
        ).pack(pady=(10, 4))

        # ── Aviso se Pillow não instalado ──────────────────────────────────
        if not self.PIL_disponivel:
            tk.Label(
                master,
                text="⚠  Pillow não instalado!\n"
                     "Execute no terminal: pip install Pillow",
                font=("Segoe UI", 11),
                bg=CORES["bg_escuro"], fg=CORES["acento3"],
                justify="center"
            ).pack(pady=20)
            return

        # ── Canvas para exibir a imagem ────────────────────────────────────
        frame_canvas = tk.Frame(master, bg=CORES["bg_medio"],
                                highlightbackground=CORES["borda"],
                                highlightthickness=1)
        frame_canvas.pack(padx=16, pady=4, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(frame_canvas,
                                bg="#111122", bd=0, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", self.redimensionar_imagem)

        # Mensagem inicial
        self.canvas.create_text(
            400, 200, text="Clique em  Arquivo → Abrir Imagem",
            font=("Segoe UI", 14), fill=CORES["texto_dim"], tags="placeholder"
        )

        # ── Controlo de Zoom ───────────────────────────────────────────────
        frame_ctrl = tk.Frame(master, bg=CORES["bg_escuro"])
        frame_ctrl.pack(padx=16, pady=8, fill=tk.X)

        tk.Label(frame_ctrl, text="🔍 Zoom:", font=FONTE_NORMAL,
                 bg=CORES["bg_escuro"], fg=CORES["texto_dim"]).pack(
            side=tk.LEFT, padx=(0, 8))

        self.slider_zoom = tk.Scale(
            frame_ctrl, from_=10, to=300,
            orient=tk.HORIZONTAL, command=self.aplicar_zoom,
            bg=CORES["bg_escuro"], fg=CORES["texto"],
            troughcolor=CORES["bg_claro"],
            highlightthickness=0, sliderrelief="flat",
            activebackground=CORES["acento"], length=300
        )
        self.slider_zoom.set(100)
        self.slider_zoom.pack(side=tk.LEFT)

        self.label_zoom = tk.Label(frame_ctrl, text="100%",
                                   font=FONTE_MONO,
                                   bg=CORES["bg_escuro"],
                                   fg=CORES["acento"])
        self.label_zoom.pack(side=tk.LEFT, padx=10)

        tk.Button(
            frame_ctrl, text="📂 Abrir Imagem",
            font=("Segoe UI", 9, "bold"),
            bg=CORES["acento"], fg=CORES["bg_escuro"],
            bd=0, relief="flat", padx=12, pady=4,
            cursor="hand2", command=self.abrir_imagem
        ).pack(side=tk.RIGHT, padx=8)

    def abrir_imagem(self):
        if not self.PIL_disponivel:
            return
        caminho = filedialog.askopenfilename(
            title="Abrir Imagem",
            filetypes=[("Imagens", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff"),
                       ("Todos os ficheiros", "*.*")]
        )
        if caminho:
            try:
                self.imagem_original = self.Image.open(caminho)
                self.caminho = caminho
                self.master.title(
                    f"🖼 Visualizador — {os.path.basename(caminho)}")
                self.canvas.delete("placeholder")
                self.slider_zoom.set(100)
                self.exibir_imagem()
            except Exception as e:
                messagebox.showerror("Erro",
                                     f"Não foi possível abrir a imagem:\n{e}",
                                     parent=self.master)

    def exibir_imagem(self):
        if self.imagem_original:
            w = self.canvas.winfo_width() or 760
            h = self.canvas.winfo_height() or 400
            self._renderizar(w, h)

    def _renderizar(self, larg_canvas, alt_canvas):
        if not self.imagem_original:
            return
        img_w, img_h = self.imagem_original.size
        ratio_img = img_w / img_h
        ratio_cv  = larg_canvas / alt_canvas

        if ratio_img > ratio_cv:
            nw = larg_canvas
            nh = int(larg_canvas / ratio_img)
        else:
            nh = alt_canvas
            nw = int(alt_canvas * ratio_img)

        zoom = self.slider_zoom.get() / 100.0
        nw = max(1, int(nw * zoom))
        nh = max(1, int(nh * zoom))

        img_res = self.imagem_original.resize(
            (nw, nh), self.Image.LANCZOS)
        self.imagem_tk = self.ImageTk.PhotoImage(img_res)
        self.canvas.delete("all")
        self.canvas.create_image(
            larg_canvas / 2, alt_canvas / 2,
            image=self.imagem_tk, anchor=tk.CENTER)

        # Informação da imagem
        orig_w, orig_h = self.imagem_original.size
        info = f"Original: {orig_w}×{orig_h}  |  Exibição: {nw}×{nh}"
        self.canvas.create_text(
            10, alt_canvas - 10, anchor="sw",
            text=info, font=("Consolas", 9),
            fill=CORES["texto_dim"])

    def redimensionar_imagem(self, event):
        self._renderizar(event.width, event.height)

    def aplicar_zoom(self, val):
        self.label_zoom.config(text=f"{val}%")
        self.exibir_imagem()


# ══════════════════════════════════════════════════════════════════════════════
#  EXERCÍCIO 6.1 — FORMULÁRIO DE LOGIN
# ══════════════════════════════════════════════════════════════════════════════
class LoginApp:
    """
    Formulário de login simples com validação de credenciais.
    Demonstra: Entry com show="*", grid layout, messagebox.
    Credenciais de teste: utilizador='admin', senha='password123'
    """

    def __init__(self, master):
        self.master = master
        master.title("🔐 Login — Exercício 6.1")
        master.geometry("360x220")
        master.resizable(False, False)
        master.configure(bg=CORES["bg_escuro"])

        # Painel central
        painel = tk.Frame(master, bg=CORES["bg_medio"],
                          highlightbackground=CORES["borda"],
                          highlightthickness=1)
        painel.place(relx=0.5, rely=0.5, anchor="center", width=320, height=180)

        tk.Label(painel, text="🔐  Entrar na Conta", font=FONTE_TITULO,
                 bg=CORES["bg_medio"], fg=CORES["acento"]).grid(
            row=0, column=0, columnspan=2, pady=(16, 12))

        # Campos
        campos = [("👤  Utilizador:", False), ("🔑  Senha:", True)]
        self.entradas = []
        for i, (label, oculto) in enumerate(campos, start=1):
            tk.Label(painel, text=label, font=FONTE_NORMAL,
                     bg=CORES["bg_medio"], fg=CORES["texto_dim"]).grid(
                row=i, column=0, sticky=tk.W, padx=(16, 8), pady=5)
            e = tk.Entry(
                painel, font=FONTE_NORMAL,
                bg=CORES["bg_claro"], fg=CORES["texto"],
                insertbackground=CORES["acento"],
                show="●" if oculto else "",
                relief="flat", bd=4, width=18
            )
            e.grid(row=i, column=1, padx=(0, 16), pady=5, sticky=tk.EW)
            self.entradas.append(e)

        # Botão de Login
        tk.Button(
            painel, text="  Entrar  ", font=("Segoe UI", 10, "bold"),
            bg=CORES["acento"], fg=CORES["bg_escuro"],
            bd=0, relief="flat", padx=14, pady=6,
            activebackground=CORES["acento2"],
            activeforeground=CORES["bg_escuro"],
            cursor="hand2", command=self.fazer_login
        ).grid(row=3, column=1, sticky=tk.E, padx=(0, 16), pady=(10, 14))

        # Enter para submeter
        master.bind("<Return>", lambda e: self.fazer_login())

        # Dica
        tk.Label(
            master,
            text="💡  Credenciais de teste: admin / password123",
            font=("Segoe UI", 8), bg=CORES["bg_escuro"],
            fg=CORES["texto_dim"]
        ).pack(side=tk.BOTTOM, pady=6)

        painel.columnconfigure(1, weight=1)
        self.entradas[0].focus()

    def fazer_login(self):
        utilizador = self.entradas[0].get()
        senha       = self.entradas[1].get()

        if not utilizador or not senha:
            messagebox.showwarning("Aviso", "Preencha todos os campos.",
                                   parent=self.master)
            return

        if utilizador == "admin" and senha == "password123":
            messagebox.showinfo(
                "Login",
                f"✅  Bem-vindo, {utilizador}!\nLogin efectuado com sucesso.",
                parent=self.master)
        else:
            messagebox.showerror(
                "Login",
                "❌  Nome de utilizador ou senha incorrectos.",
                parent=self.master)
            self.entradas[1].delete(0, tk.END)
            self.entradas[0].focus()


# ══════════════════════════════════════════════════════════════════════════════
#  EXERCÍCIO 6.2 — CONVERSOR DE TEMPERATURA
# ══════════════════════════════════════════════════════════════════════════════
class ConversorTemperaturaApp:
    """
    Converte temperaturas entre Celsius, Fahrenheit e Kelvin.
    Demonstra: Entry, cálculo em tempo real via bind "<KeyRelease>",
               tratamento de ValueError, grid layout.
    """

    CONVERSOES = {
        "Celsius → Fahrenheit": lambda c: c * 9/5 + 32,
        "Fahrenheit → Celsius": lambda f: (f - 32) * 5/9,
        "Celsius → Kelvin":     lambda c: c + 273.15,
        "Kelvin → Celsius":     lambda k: k - 273.15,
    }

    def __init__(self, master):
        self.master = master
        master.title("🌡 Conversor de Temperatura — Exercício 6.2")
        master.geometry("440x300")
        master.resizable(False, False)
        master.configure(bg=CORES["bg_escuro"])

        tk.Label(
            master, text="🌡  Conversor de Temperatura",
            font=FONTE_GRANDE, bg=CORES["bg_escuro"], fg=CORES["acento"]
        ).pack(pady=(16, 8))

        painel = tk.Frame(master, bg=CORES["bg_medio"],
                          highlightbackground=CORES["borda"],
                          highlightthickness=1)
        painel.pack(padx=20, fill=tk.X)

        # ── Celsius ↔ Fahrenheit ───────────────────────────────────────────
        linhas = [
            ("Celsius (°C):", 0, self._conv_c_f),
            ("Fahrenheit (°F):", 1, self._conv_f_c),
        ]
        self.entry_celsius     = None
        self.entry_fahrenheit  = None
        entries = []

        for (lbl, row, cmd) in linhas:
            tk.Label(painel, text=lbl, font=FONTE_NORMAL,
                     bg=CORES["bg_medio"], fg=CORES["texto_dim"],
                     width=16, anchor="w").grid(
                row=row, column=0, padx=12, pady=8, sticky=tk.W)
            e = tk.Entry(painel, font=("Consolas", 13),
                         bg=CORES["bg_claro"], fg=CORES["texto"],
                         insertbackground=CORES["acento"],
                         relief="flat", bd=4, width=14)
            e.grid(row=row, column=1, padx=8, pady=8)
            entries.append(e)

            tk.Button(
                painel, text="Converter ⇒",
                font=("Segoe UI", 9, "bold"),
                bg=CORES["acento"], fg=CORES["bg_escuro"],
                bd=0, relief="flat", padx=8, pady=4,
                cursor="hand2", command=cmd
            ).grid(row=row, column=2, padx=(0, 12), pady=8)

        self.entry_celsius, self.entry_fahrenheit = entries

        # ── Celsius ↔ Kelvin ───────────────────────────────────────────────
        tk.Label(painel, text="Kelvin (K):", font=FONTE_NORMAL,
                 bg=CORES["bg_medio"], fg=CORES["texto_dim"],
                 width=16, anchor="w").grid(
            row=2, column=0, padx=12, pady=8, sticky=tk.W)
        self.entry_kelvin = tk.Entry(
            painel, font=("Consolas", 13),
            bg=CORES["bg_claro"], fg=CORES["texto"],
            insertbackground=CORES["acento"],
            relief="flat", bd=4, width=14)
        self.entry_kelvin.grid(row=2, column=1, padx=8, pady=8)

        frm_k = tk.Frame(painel, bg=CORES["bg_medio"])
        frm_k.grid(row=2, column=2, padx=(0, 12))
        tk.Button(frm_k, text="C→K", font=("Segoe UI", 8, "bold"),
                  bg=CORES["acento4"], fg=CORES["bg_escuro"],
                  bd=0, relief="flat", padx=6, pady=3, cursor="hand2",
                  command=self._conv_c_k).pack(side=tk.LEFT, padx=2)
        tk.Button(frm_k, text="K→C", font=("Segoe UI", 8, "bold"),
                  bg=CORES["acento4"], fg=CORES["bg_escuro"],
                  bd=0, relief="flat", padx=6, pady=3, cursor="hand2",
                  command=self._conv_k_c).pack(side=tk.LEFT, padx=2)

        # ── Área de resultado ──────────────────────────────────────────────
        self.label_resultado = tk.Label(
            master, text="", font=("Consolas", 12),
            bg=CORES["bg_escuro"], fg=CORES["acento2"]
        )
        self.label_resultado.pack(pady=14)

        # Botão Limpar
        tk.Button(
            master, text="🗑 Limpar",
            font=("Segoe UI", 9, "bold"),
            bg=CORES["acento3"], fg=CORES["bg_escuro"],
            bd=0, relief="flat", padx=12, pady=5,
            cursor="hand2", command=self._limpar
        ).pack()

    def _get_float(self, entry):
        try:
            return float(entry.get())
        except ValueError:
            messagebox.showerror("Erro", "Insira um valor numérico válido.",
                                 parent=self.master)
            return None

    def _conv_c_f(self):
        v = self._get_float(self.entry_celsius)
        if v is not None:
            r = v * 9/5 + 32
            self.entry_fahrenheit.delete(0, tk.END)
            self.entry_fahrenheit.insert(0, f"{r:.2f}")
            self.label_resultado.config(
                text=f"  {v:.2f} °C  =  {r:.2f} °F  ")

    def _conv_f_c(self):
        v = self._get_float(self.entry_fahrenheit)
        if v is not None:
            r = (v - 32) * 5/9
            self.entry_celsius.delete(0, tk.END)
            self.entry_celsius.insert(0, f"{r:.2f}")
            self.label_resultado.config(
                text=f"  {v:.2f} °F  =  {r:.2f} °C  ")

    def _conv_c_k(self):
        v = self._get_float(self.entry_celsius)
        if v is not None:
            r = v + 273.15
            self.entry_kelvin.delete(0, tk.END)
            self.entry_kelvin.insert(0, f"{r:.2f}")
            self.label_resultado.config(
                text=f"  {v:.2f} °C  =  {r:.2f} K  ")

    def _conv_k_c(self):
        v = self._get_float(self.entry_kelvin)
        if v is not None:
            r = v - 273.15
            self.entry_celsius.delete(0, tk.END)
            self.entry_celsius.insert(0, f"{r:.2f}")
            self.label_resultado.config(
                text=f"  {v:.2f} K  =  {r:.2f} °C  ")

    def _limpar(self):
        for e in (self.entry_celsius, self.entry_fahrenheit, self.entry_kelvin):
            e.delete(0, tk.END)
        self.label_resultado.config(text="")


# ══════════════════════════════════════════════════════════════════════════════
#  EXERCÍCIO 6.3 — EDITOR DE TEXTO SIMPLES
# ══════════════════════════════════════════════════════════════════════════════
class EditorTextoApp:
    """
    Editor de texto básico com menu de Arquivo (Novo, Abrir, Salvar).
    Demonstra: tk.Text, Menu, filedialog, Scrollbar, barra de estado.
    """

    def __init__(self, master):
        self.master = master
        master.title("📝 Editor de Texto — Exercício 6.3")
        master.geometry("680x500")
        master.configure(bg=CORES["bg_escuro"])

        self.ficheiro_actual = None

        # ── Menu ───────────────────────────────────────────────────────────
        barra = tk.Menu(master, bg=CORES["bg_medio"], fg=CORES["texto"],
                        activebackground=CORES["acento"],
                        activeforeground=CORES["bg_escuro"])
        master.config(menu=barra)

        m_arq = tk.Menu(barra, tearoff=0, bg=CORES["bg_medio"],
                        fg=CORES["texto"],
                        activebackground=CORES["acento"],
                        activeforeground=CORES["bg_escuro"])
        barra.add_cascade(label="Arquivo", menu=m_arq)
        m_arq.add_command(label="📄 Novo",    command=self.novo,    accelerator="Ctrl+N")
        m_arq.add_command(label="📂 Abrir",   command=self.abrir,   accelerator="Ctrl+O")
        m_arq.add_command(label="💾 Salvar",  command=self.salvar,  accelerator="Ctrl+S")
        m_arq.add_command(label="💾 Salvar Como", command=self.salvar_como)
        m_arq.add_separator()
        m_arq.add_command(label="✖ Fechar",  command=master.destroy)

        m_edit = tk.Menu(barra, tearoff=0, bg=CORES["bg_medio"],
                         fg=CORES["texto"],
                         activebackground=CORES["acento"],
                         activeforeground=CORES["bg_escuro"])
        barra.add_cascade(label="Editar", menu=m_edit)
        m_edit.add_command(label="🗑 Limpar Tudo", command=self.limpar)

        # Atalhos de teclado
        master.bind("<Control-n>", lambda e: self.novo())
        master.bind("<Control-o>", lambda e: self.abrir())
        master.bind("<Control-s>", lambda e: self.salvar())

        # ── Área de texto ──────────────────────────────────────────────────
        frame_texto = tk.Frame(master, bg=CORES["bg_escuro"])
        frame_texto.pack(fill=tk.BOTH, expand=True, padx=8, pady=(6, 0))

        self.area_texto = tk.Text(
            frame_texto, wrap="word", font=FONTE_MONO,
            bg=CORES["bg_claro"], fg=CORES["texto"],
            insertbackground=CORES["acento"],
            selectbackground=CORES["acento"],
            selectforeground=CORES["bg_escuro"],
            relief="flat", bd=8, undo=True
        )
        self.area_texto.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.area_texto.bind("<<Modified>>", self._ao_modificar)

        sb = tk.Scrollbar(frame_texto, orient="vertical",
                          command=self.area_texto.yview,
                          bg=CORES["bg_medio"],
                          troughcolor=CORES["bg_medio"])
        sb.pack(side=tk.RIGHT, fill="y")
        self.area_texto.config(yscrollcommand=sb.set)

        # ── Barra de estado ────────────────────────────────────────────────
        self.barra_estado = tk.Label(
            master, text="  Novo ficheiro",
            font=("Segoe UI", 8), anchor="w",
            bg=CORES["bg_medio"], fg=CORES["texto_dim"]
        )
        self.barra_estado.pack(fill=tk.X, padx=8, pady=(2, 4))
        self.area_texto.bind("<KeyRelease>", self._atualizar_estado)

    # ── Métodos ───────────────────────────────────────────────────────────
    def _ao_modificar(self, event=None):
        self.area_texto.edit_modified(False)

    def _atualizar_estado(self, event=None):
        pos = self.area_texto.index(tk.INSERT)
        linha, col = pos.split(".")
        chars = len(self.area_texto.get("1.0", tk.END)) - 1
        nome = os.path.basename(self.ficheiro_actual) if self.ficheiro_actual else "Novo ficheiro"
        self.barra_estado.config(
            text=f"  {nome}   |   Linha {linha}, Col {int(col)+1}   |   {chars} caracteres")

    def novo(self):
        if messagebox.askyesno("Novo", "Descartar alterações e criar ficheiro novo?",
                               parent=self.master):
            self.area_texto.delete("1.0", tk.END)
            self.ficheiro_actual = None
            self.master.title("📝 Editor de Texto — Novo Ficheiro")
            self._atualizar_estado()

    def abrir(self):
        fp = filedialog.askopenfilename(
            title="Abrir Ficheiro",
            defaultextension=".txt",
            filetypes=[("Texto", "*.txt"), ("Python", "*.py"),
                       ("Todos", "*.*")],
            parent=self.master
        )
        if fp:
            try:
                with open(fp, "r", encoding="utf-8") as f:
                    conteudo = f.read()
                self.area_texto.delete("1.0", tk.END)
                self.area_texto.insert("1.0", conteudo)
                self.ficheiro_actual = fp
                self.master.title(f"📝 Editor — {os.path.basename(fp)}")
                self._atualizar_estado()
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível abrir:\n{e}",
                                     parent=self.master)

    def salvar(self):
        if self.ficheiro_actual:
            self._gravar(self.ficheiro_actual)
        else:
            self.salvar_como()

    def salvar_como(self):
        fp = filedialog.asksaveasfilename(
            title="Salvar Como",
            defaultextension=".txt",
            filetypes=[("Texto", "*.txt"), ("Python", "*.py"),
                       ("Todos", "*.*")],
            parent=self.master
        )
        if fp:
            self._gravar(fp)

    def _gravar(self, fp):
        try:
            with open(fp, "w", encoding="utf-8") as f:
                f.write(self.area_texto.get("1.0", tk.END))
            self.ficheiro_actual = fp
            self.master.title(f"📝 Editor — {os.path.basename(fp)}")
            self._atualizar_estado()
            messagebox.showinfo("Guardado",
                                f"✅  Ficheiro guardado:\n{fp}",
                                parent=self.master)
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível guardar:\n{e}",
                                 parent=self.master)

    def limpar(self):
        if messagebox.askyesno("Limpar", "Apagar todo o conteúdo?",
                               parent=self.master):
            self.area_texto.delete("1.0", tk.END)


# ══════════════════════════════════════════════════════════════════════════════
#  MENU HUB — Janela Principal que Unifica Todos os Módulos
# ══════════════════════════════════════════════════════════════════════════════
class MenuHub:
    """
    Janela de entrada que lista todos os projectos/exercícios do Capítulo 6.
    Cada botão abre o módulo correspondente numa janela independente (Toplevel).
    """

    MODULOS = [
        ("🔢  Calculadora Simples",        "Exemplo 6.1",   CalculadoraApp,       CORES["acento"]),
        ("📋  Gestor de Tarefas (CRUD)",    "Exemplo 6.2",   GestorTarefasApp,     CORES["acento2"]),
        ("🖼   Visualizador de Imagens",    "Exemplo 6.3",   VisualizadorImagensApp, "#cba6f7"),
        ("🔐  Formulário de Login",         "Exercício 6.1", LoginApp,             CORES["acento4"]),
        ("🌡  Conversor de Temperatura",    "Exercício 6.2", ConversorTemperaturaApp, "#89dceb"),
        ("📝  Editor de Texto",             "Exercício 6.3", EditorTextoApp,       CORES["acento3"]),
    ]

    def __init__(self, root):
        self.root = root
        root.title("Capítulo 6 — GUI com Tkinter · Hub de Projectos")
        root.geometry("560x560")
        root.resizable(False, False)
        root.configure(bg=CORES["bg_escuro"])

        # ── Cabeçalho ──────────────────────────────────────────────────────
        header = tk.Frame(root, bg=CORES["acento"], height=6)
        header.pack(fill=tk.X)

        tk.Label(
            root, text="Capítulo 6",
            font=("Segoe UI", 28, "bold"),
            bg=CORES["bg_escuro"], fg=CORES["acento"]
        ).pack(pady=(22, 0))

        tk.Label(
            root,
            text="Programação de Interfaces Gráficas (GUI) com Tkinter",
            font=("Segoe UI", 11),
            bg=CORES["bg_escuro"], fg=CORES["texto_dim"]
        ).pack(pady=(2, 16))

        separador = tk.Frame(root, bg=CORES["borda"], height=1)
        separador.pack(fill=tk.X, padx=30, pady=4)

        tk.Label(
            root, text="Seleccione um módulo para abrir:",
            font=("Segoe UI", 10),
            bg=CORES["bg_escuro"], fg=CORES["texto_dim"]
        ).pack(pady=(10, 6))

        # ── Botões dos módulos ─────────────────────────────────────────────
        container = tk.Frame(root, bg=CORES["bg_escuro"])
        container.pack(padx=40, fill=tk.X)

        for (nome, tag, classe, cor) in self.MODULOS:
            linha = tk.Frame(container, bg=CORES["bg_medio"],
                             highlightbackground=CORES["borda"],
                             highlightthickness=1)
            linha.pack(fill=tk.X, pady=5)

            # Coluna colorida à esquerda
            marcador = tk.Frame(linha, bg=cor, width=5)
            marcador.pack(side=tk.LEFT, fill=tk.Y)

            tk.Label(
                linha, text=f"  {tag}", font=("Segoe UI", 8),
                bg=CORES["bg_medio"], fg=cor, width=12, anchor="w"
            ).pack(side=tk.LEFT, padx=(6, 0), pady=10)

            tk.Button(
                linha, text=nome,
                font=("Segoe UI", 10, "bold"),
                bg=CORES["bg_medio"], fg=CORES["texto"],
                activebackground=cor,
                activeforeground=CORES["bg_escuro"],
                bd=0, relief="flat", anchor="w",
                cursor="hand2",
                command=lambda c=classe: self._abrir(c)
            ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)

            tk.Label(linha, text="▶", font=("Segoe UI", 11),
                     bg=CORES["bg_medio"], fg=CORES["texto_dim"]).pack(
                side=tk.RIGHT, padx=10)

        # ── Rodapé ─────────────────────────────────────────────────────────
        separador2 = tk.Frame(root, bg=CORES["borda"], height=1)
        separador2.pack(fill=tk.X, padx=30, pady=(16, 4))

        tk.Label(
            root,
            text="Python 3.x  +  Tkinter  |  VS Code",
            font=("Segoe UI", 8),
            bg=CORES["bg_escuro"], fg=CORES["texto_dim"]
        ).pack(pady=6)

    def _abrir(self, classe):
        """Abre o módulo numa janela Toplevel independente."""
        janela = tk.Toplevel(self.root)
        janela.configure(bg=CORES["bg_escuro"])
        janela.grab_set()   # foca nesta janela
        classe(janela)
        # Centralizar em relação ao hub
        self.root.update_idletasks()
        x = self.root.winfo_x() + 80
        y = self.root.winfo_y() + 40
        janela.geometry(f"+{x}+{y}")


# ══════════════════════════════════════════════════════════════════════════════
#  PONTO DE ENTRADA PRINCIPAL
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    root = tk.Tk()

    # Ícone / DPI em Windows
    try:
        root.tk.call("tk", "scaling", 1.25)
    except Exception:
        pass

    app = MenuHub(root)
    root.mainloop()


# ──────────────────────────────────────────────────────────────────────────────
# ALTERNATIVA: para testar apenas um módulo específico, descomente o bloco:
# ──────────────────────────────────────────────────────────────────────────────
# if __name__ == "__main__":
#     root = tk.Tk()
#     app = CalculadoraApp(root)          # Exemplo 6.1
#     # app = GestorTarefasApp(root)      # Exemplo 6.2
#     # app = VisualizadorImagensApp(root) # Exemplo 6.3 (requer pip install Pillow)
#     # app = LoginApp(root)              # Exercício 6.1
#     # app = ConversorTemperaturaApp(root) # Exercício 6.2
#     # app = EditorTextoApp(root)        # Exercício 6.3
#     root.mainloop()
