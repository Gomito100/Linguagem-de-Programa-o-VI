

# ─────────────────────────────────────────────
#  IMPORTAÇÕES
# ─────────────────────────────────────────────
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import traceback

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import seaborn as sns

# ─────────────────────────────────────────────
#  PALETA / TEMA  (dark industrial)
# ─────────────────────────────────────────────
BG       = "#0f1117"        # fundo global
PANEL    = "#1a1d27"        # painéis / cards
PANEL2   = "#222536"        # painel secundário
ACCENT   = "#00d4ff"        # ciano elétrico
ACCENT2  = "#ff6b6b"        # vermelho coral
ACCENT3  = "#ffd93d"        # amarelo
GREEN    = "#6bcb77"        # verde
FG       = "#e8eaf0"        # texto principal
FG2      = "#8892a4"        # texto secundário
BORDER   = "#2d3148"        # bordas
SEL      = "#2e3250"        # linha selecionada
INPUT_BG = "#13151f"        # fundo de caixa

# Paleta Seaborn personalizada
PALETTE  = [ACCENT, ACCENT2, ACCENT3, GREEN, "#c77dff", "#ff9f1c",
            "#4cc9f0", "#f72585"]


# ══════════════════════════════════════════════════════════════════════
#  UTILITÁRIOS
# ══════════════════════════════════════════════════════════════════════

def estilo_matplotlib():
    """Aplica tema escuro ao Matplotlib/Seaborn."""
    plt.rcParams.update({
        "figure.facecolor":  PANEL,
        "axes.facecolor":    PANEL2,
        "axes.edgecolor":    BORDER,
        "axes.labelcolor":   FG,
        "axes.titlecolor":   FG,
        "xtick.color":       FG2,
        "ytick.color":       FG2,
        "grid.color":        BORDER,
        "grid.linestyle":    "--",
        "grid.alpha":        0.5,
        "text.color":        FG,
        "figure.titlesize":  13,
        "axes.titlesize":    11,
        "axes.labelsize":    10,
        "legend.facecolor":  PANEL,
        "legend.edgecolor":  BORDER,
        "legend.labelcolor": FG,
    })
    sns.set_theme(style="darkgrid",
                  rc={"axes.facecolor": PANEL2,
                      "figure.facecolor": PANEL,
                      "grid.color": BORDER})


def colunas_numericas(df: pd.DataFrame) -> list[str]:
    return df.select_dtypes(include="number").columns.tolist()


def colunas_categoricas(df: pd.DataFrame) -> list[str]:
    return df.select_dtypes(exclude="number").columns.tolist()


def janela_grafico(title: str, fig: Figure, parent: tk.Misc):
    """Abre o Matplotlib Figure numa janela Toplevel com toolbar."""
    top = tk.Toplevel(parent)
    top.title(title)
    top.configure(bg=PANEL)
    top.geometry("820x580")
    top.resizable(True, True)

    frame = tk.Frame(top, bg=PANEL)
    frame.pack(fill="both", expand=True, padx=8, pady=8)

    canvas = FigureCanvasTkAgg(fig, frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

    toolbar = NavigationToolbar2Tk(canvas, frame, pack_toolbar=False)
    toolbar.config(background=PANEL)
    toolbar.update()
    toolbar.pack(fill="x")

    top.protocol("WM_DELETE_WINDOW", lambda: (plt.close(fig), top.destroy()))


# ══════════════════════════════════════════════════════════════════════
#  DIÁLOGO: SELECÇÃO DE COLUNA(S)
# ══════════════════════════════════════════════════════════════════════

class DialogoColunas(tk.Toplevel):
    """
    Caixa de diálogo modal para o utilizador escolher uma ou duas colunas
    a partir de listas filtradas.
    """
    def __init__(self, parent, titulo: str,
                 opcoes_a: list[str], label_a: str = "Coluna X",
                 opcoes_b: list[str] | None = None, label_b: str = "Coluna Y"):
        super().__init__(parent)
        self.title(titulo)
        self.configure(bg=PANEL)
        self.resizable(False, False)
        self.grab_set()                 # modal
        self.resultado: tuple | None = None

        self._construir(label_a, opcoes_a, label_b, opcoes_b)
        self.wait_window()

    def _lbl(self, master, text, **kw):
        return tk.Label(master, text=text, bg=PANEL,
                        fg=FG2, font=("Consolas", 9), **kw)

    def _construir(self, la, oa, lb, ob):
        pad = dict(padx=16, pady=8)

        self._lbl(self, la).grid(row=0, column=0, sticky="w", **pad)
        self.cb_a = ttk.Combobox(self, values=oa, state="readonly", width=26,
                                  font=("Consolas", 9))
        self.cb_a.current(0)
        self.cb_a.grid(row=1, column=0, **pad)

        if ob is not None:
            self._lbl(self, lb).grid(row=0, column=1, sticky="w", **pad)
            self.cb_b = ttk.Combobox(self, values=ob, state="readonly",
                                      width=26, font=("Consolas", 9))
            self.cb_b.current(min(1, len(ob) - 1))
            self.cb_b.grid(row=1, column=1, **pad)
        else:
            self.cb_b = None

        # Botões
        frame_btn = tk.Frame(self, bg=PANEL)
        frame_btn.grid(row=2, column=0,
                       columnspan=2 if ob else 1, pady=(0, 12))

        tk.Button(frame_btn, text="✔  Confirmar",
                  bg=ACCENT, fg=BG, font=("Consolas", 9, "bold"),
                  relief="flat", padx=14, pady=6, cursor="hand2",
                  command=self._confirmar).pack(side="left", padx=6)
        tk.Button(frame_btn, text="✖  Cancelar",
                  bg=BORDER, fg=FG, font=("Consolas", 9),
                  relief="flat", padx=14, pady=6, cursor="hand2",
                  command=self.destroy).pack(side="left", padx=6)

    def _confirmar(self):
        col_a = self.cb_a.get()
        col_b = self.cb_b.get() if self.cb_b else None
        self.resultado = (col_a, col_b) if col_b else (col_a,)
        self.destroy()


# ══════════════════════════════════════════════════════════════════════
#  JANELA PRINCIPAL
# ══════════════════════════════════════════════════════════════════════

class App(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("DataViz Studio — TP 2.3")
        self.geometry("1200x780")
        self.minsize(900, 600)
        self.configure(bg=BG)
        self.resizable(True, True)
        estilo_matplotlib()

        self.df: pd.DataFrame | None = None   # DataFrame activo
        self._aplicar_estilos_ttk()
        self._construir_ui()

    # ── Estilos ttk ────────────────────────────────────────────────────
    def _aplicar_estilos_ttk(self):
        s = ttk.Style(self)
        s.theme_use("clam")

        s.configure("TNotebook",        background=BG, borderwidth=0)
        s.configure("TNotebook.Tab",    background=PANEL, foreground=FG2,
                    padding=[14, 6],    font=("Consolas", 9, "bold"))
        s.map("TNotebook.Tab",
              background=[("selected", ACCENT)],
              foreground=[("selected", BG)])

        s.configure("Treeview",
                    background=PANEL2, foreground=FG,
                    rowheight=24, fieldbackground=PANEL2,
                    borderwidth=0, font=("Consolas", 9))
        s.configure("Treeview.Heading",
                    background=PANEL, foreground=ACCENT,
                    font=("Consolas", 9, "bold"), relief="flat")
        s.map("Treeview", background=[("selected", SEL)])

        s.configure("Vertical.TScrollbar",
                    background=PANEL, troughcolor=BG,
                    arrowcolor=FG2, borderwidth=0)
        s.configure("Horizontal.TScrollbar",
                    background=PANEL, troughcolor=BG,
                    arrowcolor=FG2, borderwidth=0)

        s.configure("TCombobox",
                    fieldbackground=INPUT_BG, background=PANEL,
                    foreground=FG, selectbackground=SEL,
                    selectforeground=FG, font=("Consolas", 9))

    # ── Estrutura principal ────────────────────────────────────────────
    def _construir_ui(self):
        # ── Cabeçalho ──
        hdr = tk.Frame(self, bg=PANEL, pady=0)
        hdr.pack(fill="x")

        tk.Label(hdr, text="◈  DataViz Studio",
                 font=("Courier New", 17, "bold"),
                 bg=PANEL, fg=ACCENT).pack(side="left", padx=18, pady=10)
        tk.Label(hdr, text="Pandas · Matplotlib · Seaborn · Tkinter",
                 font=("Courier New", 9),
                 bg=PANEL, fg=FG2).pack(side="left", pady=10)

        # Barra de status (topo direito)
        self.lbl_status = tk.Label(hdr, text="Nenhum ficheiro carregado",
                                   font=("Courier New", 9),
                                   bg=PANEL, fg=FG2)
        self.lbl_status.pack(side="right", padx=18)

        # ── Separador ──
        tk.Frame(self, bg=ACCENT, height=2).pack(fill="x")

        # ── Barra lateral + área principal ──
        corpo = tk.Frame(self, bg=BG)
        corpo.pack(fill="both", expand=True)

        self._sidebar(corpo)

        # Notebook com abas
        self.nb = ttk.Notebook(corpo)
        self.nb.pack(side="right", fill="both", expand=True,
                     padx=(0, 10), pady=10)

        self.aba_dados    = tk.Frame(self.nb, bg=BG)
        self.aba_stats    = tk.Frame(self.nb, bg=BG)
        self.aba_graficos = tk.Frame(self.nb, bg=BG)

        self.nb.add(self.aba_dados,    text="  📋  Dados  ")
        self.nb.add(self.aba_stats,    text="  📐  Estatísticas  ")
        self.nb.add(self.aba_graficos, text="  📊  Gráficos Embutidos  ")

        self._aba_dados()
        self._aba_stats()
        self._aba_graficos()

    # ── Barra lateral ──────────────────────────────────────────────────
    def _sidebar(self, parent):
        sb = tk.Frame(parent, bg=PANEL, width=210)
        sb.pack(side="left", fill="y", padx=(10, 0), pady=10)
        sb.pack_propagate(False)

        def secao(txt):
            tk.Label(sb, text=txt, font=("Courier New", 8, "bold"),
                     bg=PANEL, fg=FG2).pack(anchor="w",
                                             padx=12, pady=(16, 2))
            tk.Frame(sb, bg=BORDER, height=1).pack(fill="x", padx=12)

        def btn(parent, text, cmd, cor=ACCENT):
            b = tk.Button(parent, text=text,
                          font=("Courier New", 9),
                          bg=PANEL2, fg=FG, activebackground=SEL,
                          activeforeground=FG, relief="flat",
                          cursor="hand2", anchor="w",
                          padx=14, pady=7,
                          command=cmd)
            b.pack(fill="x", padx=8, pady=2)
            b.bind("<Enter>", lambda e: b.config(fg=cor))
            b.bind("<Leave>", lambda e: b.config(fg=FG))
            return b

        # ── Ficheiro
        secao("FICHEIRO")
        btn(sb, "📂  Abrir CSV…",          self._abrir_csv,   ACCENT)
        btn(sb, "📝  Gerar CSV de Exemplo", self._gerar_demo,  ACCENT3)

        # ── Análise
        secao("ANÁLISE ESTATÍSTICA")
        btn(sb, "📊  Estatísticas Descritivas", self._stats_descritivas, GREEN)
        btn(sb, "🔗  Matriz de Correlação",      self._matriz_correlacao,  GREEN)

        # ── Gráficos (janela separada)
        secao("GRÁFICOS (NOVA JANELA)")
        btn(sb, "📉  Histograma",     self._histograma,   ACCENT2)
        btn(sb, "⚬  Scatter Plot",   self._scatter,      ACCENT2)
        btn(sb, "📦  Box Plot",       self._boxplot,      ACCENT2)
        btn(sb, "🌡  Heatmap Correl.",self._heatmap,      ACCENT2)
        btn(sb, "🎻  Violin Plot",    self._violin,       ACCENT2)

        # ── Info DataFrame
        secao("INFO DO DATASET")
        self.lbl_info = tk.Label(sb, text="—",
                                  font=("Courier New", 8),
                                  bg=PANEL, fg=FG2,
                                  justify="left", anchor="w",
                                  wraplength=190)
        self.lbl_info.pack(anchor="w", padx=12, pady=6)

    # ══════════════════════════════════════════════════════════════════
    #  ABA 1 — DADOS
    # ══════════════════════════════════════════════════════════════════
    def _aba_dados(self):
        frame = self.aba_dados

        tk.Label(frame, text="Primeiras linhas do ficheiro carregado",
                 font=("Courier New", 9, "bold"),
                 bg=BG, fg=FG2).pack(anchor="w", padx=12, pady=(10, 2))

        # Treeview + scrollbars
        container = tk.Frame(frame, bg=BG)
        container.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.tree = ttk.Treeview(container, show="headings",
                                  selectmode="extended")
        sb_v = ttk.Scrollbar(container, orient="vertical",
                             command=self.tree.yview)
        sb_h = ttk.Scrollbar(container, orient="horizontal",
                             command=self.tree.xview)
        self.tree.configure(yscrollcommand=sb_v.set,
                             xscrollcommand=sb_h.set)

        sb_v.pack(side="right", fill="y")
        sb_h.pack(side="bottom", fill="x")
        self.tree.pack(fill="both", expand=True)

        # Tags para linhas alternadas
        self.tree.tag_configure("par", background=PANEL)
        self.tree.tag_configure("impar", background=PANEL2)

    def _popular_tree(self):
        """Preenche o Treeview com as primeiras 100 linhas do DataFrame."""
        tree = self.tree
        tree.delete(*tree.get_children())
        tree["columns"] = list(self.df.columns)
        for col in self.df.columns:
            tree.heading(col, text=col, anchor="w")
            tree.column(col, width=max(100, len(str(col)) * 9),
                        anchor="w")
        for i, row in self.df.head(100).iterrows():
            tag = "par" if i % 2 == 0 else "impar"
            tree.insert("", "end",
                        values=[str(v) for v in row], tags=(tag,))

    # ══════════════════════════════════════════════════════════════════
    #  ABA 2 — ESTATÍSTICAS
    # ══════════════════════════════════════════════════════════════════
    def _aba_stats(self):
        frame = self.aba_stats

        tk.Label(frame,
                 text="Clique nos botões da barra lateral para gerar análises.",
                 font=("Courier New", 9), bg=BG, fg=FG2).pack(
                     anchor="w", padx=12, pady=(10, 4))

        self.txt_stats = tk.Text(
            frame, font=("Courier New", 10),
            bg=PANEL2, fg=FG, insertbackground=FG,
            relief="flat", state="disabled",
            padx=14, pady=14, wrap="none",
            highlightbackground=BORDER, highlightthickness=1
        )
        sb_v = ttk.Scrollbar(frame, orient="vertical",
                             command=self.txt_stats.yview)
        sb_h = ttk.Scrollbar(frame, orient="horizontal",
                             command=self.txt_stats.xview)
        self.txt_stats.configure(yscrollcommand=sb_v.set,
                                  xscrollcommand=sb_h.set)
        sb_v.pack(side="right", fill="y")
        sb_h.pack(side="bottom", fill="x")
        self.txt_stats.pack(fill="both", expand=True,
                            padx=(10, 0), pady=(0, 10))

        # Tags de cor
        self.txt_stats.tag_configure("titulo",
            foreground=ACCENT, font=("Courier New", 11, "bold"))
        self.txt_stats.tag_configure("header",
            foreground=ACCENT3, font=("Courier New", 10, "bold"))
        self.txt_stats.tag_configure("valor",
            foreground=GREEN)
        self.txt_stats.tag_configure("neg",
            foreground=ACCENT2)

    def _escrever_stats(self, titulo: str, conteudo: str):
        """Insere texto formatado na área de estatísticas."""
        t = self.txt_stats
        t.config(state="normal")
        t.delete("1.0", "end")
        t.insert("end", f" ◈  {titulo}\n", "titulo")
        t.insert("end", "─" * 72 + "\n\n", "header")
        for linha in conteudo.split("\n"):
            t.insert("end", linha + "\n")
        t.config(state="disabled")
        self.nb.select(self.aba_stats)

    # ══════════════════════════════════════════════════════════════════
    #  ABA 3 — GRÁFICOS EMBUTIDOS
    # ══════════════════════════════════════════════════════════════════
    def _aba_graficos(self):
        frame = self.aba_graficos

        # Controles no topo
        ctrl = tk.Frame(frame, bg=PANEL, pady=8)
        ctrl.pack(fill="x", padx=10, pady=(10, 0))

        tk.Label(ctrl, text="Tipo de gráfico:",
                 font=("Courier New", 9), bg=PANEL, fg=FG2).pack(
                     side="left", padx=(10, 6))

        self.combo_tipo = ttk.Combobox(
            ctrl,
            values=["Histograma", "Scatter Plot", "Box Plot",
                    "Heatmap de Correlação", "Violin Plot",
                    "Distribuição (KDE)"],
            state="readonly", width=24, font=("Courier New", 9)
        )
        self.combo_tipo.current(0)
        self.combo_tipo.pack(side="left", padx=4)

        tk.Button(ctrl, text="▶  Gerar",
                  font=("Courier New", 9, "bold"),
                  bg=ACCENT, fg=BG, relief="flat",
                  padx=12, pady=4, cursor="hand2",
                  command=self._gerar_embutido).pack(side="left", padx=8)

        tk.Button(ctrl, text="🗑  Limpar",
                  font=("Courier New", 9),
                  bg=PANEL2, fg=FG2, relief="flat",
                  padx=10, pady=4, cursor="hand2",
                  command=self._limpar_grafico_embutido
                  ).pack(side="left")

        # Área do canvas
        self.frame_canvas = tk.Frame(frame, bg=BG)
        self.frame_canvas.pack(fill="both", expand=True,
                               padx=10, pady=8)
        self.canvas_embutido = None
        self.fig_embutida    = None

        tk.Label(self.frame_canvas,
                 text="Carregue um CSV e clique em ▶ Gerar",
                 font=("Courier New", 10), bg=BG, fg=FG2).pack(
                     expand=True)

    def _limpar_grafico_embutido(self):
        for w in self.frame_canvas.winfo_children():
            w.destroy()
        if self.fig_embutida:
            plt.close(self.fig_embutida)
        self.canvas_embutido = None
        self.fig_embutida    = None

    def _mostrar_grafico_embutido(self, fig: Figure):
        """Substitui o conteúdo da aba Gráficos Embutidos pela nova figure."""
        self._limpar_grafico_embutido()
        self.fig_embutida = fig
        canvas = FigureCanvasTkAgg(fig, self.frame_canvas)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        toolbar = NavigationToolbar2Tk(canvas, self.frame_canvas,
                                       pack_toolbar=False)
        toolbar.config(background=PANEL)
        toolbar.update()
        toolbar.pack(fill="x")
        self.canvas_embutido = canvas
        self.nb.select(self.aba_graficos)

    def _gerar_embutido(self):
        tipo = self.combo_tipo.get()
        mapa = {
            "Histograma":               self._histograma,
            "Scatter Plot":             self._scatter,
            "Box Plot":                 self._boxplot,
            "Heatmap de Correlação":    self._heatmap,
            "Violin Plot":              self._violin,
            "Distribuição (KDE)":       self._kde,
        }
        mapa[tipo](embutido=True)

    # ══════════════════════════════════════════════════════════════════
    #  ACÇÕES: FICHEIRO
    # ══════════════════════════════════════════════════════════════════

    def _verificar_df(self) -> bool:
        """Retorna False e mostra aviso se não há DataFrame carregado."""
        if self.df is None:
            messagebox.showwarning("Sem dados",
                "Carregue primeiro um ficheiro CSV.")
            return False
        return True

    def _abrir_csv(self):
        """Abre diálogo para seleccionar CSV e carrega para DataFrame."""
        caminho = filedialog.askopenfilename(
            title="Seleccionar ficheiro CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not caminho:
            return
        try:
            df = pd.read_csv(caminho, encoding="utf-8")
        except UnicodeDecodeError:
            try:
                df = pd.read_csv(caminho, encoding="latin-1")
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível ler o ficheiro:\n{e}")
                return
        except Exception as e:
            messagebox.showerror("Erro ao ler CSV", str(e))
            return

        if df.empty:
            messagebox.showwarning("Ficheiro vazio",
                "O CSV seleccionado não contém dados.")
            return

        self.df = df
        self._atualizar_info(caminho)
        self._popular_tree()
        self.nb.select(self.aba_dados)

    def _gerar_demo(self):
        """Cria e carrega um DataFrame de exemplo (vendas simuladas)."""
        np.random.seed(7)
        n = 120
        self.df = pd.DataFrame({
            "Idade":       np.random.randint(18, 65, n),
            "Salario":     np.random.normal(2800, 800, n).round(2),
            "Vendas":      np.random.poisson(42, n).astype(float),
            "Satisfacao":  np.clip(np.random.normal(7.2, 1.5, n), 1, 10).round(1),
            "Departamento": np.random.choice(
                ["Vendas", "TI", "RH", "Marketing", "Operações"], n),
            "Regiao":      np.random.choice(
                ["Norte", "Sul", "Centro", "Leste", "Oeste"], n),
            "Experiencia": np.random.randint(0, 30, n),
        })
        self._atualizar_info("demo_gerado.csv")
        self._popular_tree()
        self.nb.select(self.aba_dados)

    def _atualizar_info(self, nome: str):
        df = self.df
        nome_curto = nome.split("/")[-1].split("\\")[-1]
        self.lbl_status.config(
            text=f"✔  {nome_curto}  ({len(df)} linhas × {len(df.columns)} colunas)",
            fg=GREEN)
        self.lbl_info.config(
            text=f"Ficheiro: {nome_curto}\n"
                 f"Linhas: {len(df):,}\n"
                 f"Colunas: {len(df.columns)}\n"
                 f"Numéricas: {len(colunas_numericas(df))}\n"
                 f"Categóricas: {len(colunas_categoricas(df))}\n"
                 f"Nulos: {df.isnull().sum().sum():,}")

    # ══════════════════════════════════════════════════════════════════
    #  ACÇÕES: ESTATÍSTICAS
    # ══════════════════════════════════════════════════════════════════

    def _stats_descritivas(self):
        if not self._verificar_df():
            return
        try:
            descricao = self.df.describe(include="all").T.to_string()
            self._escrever_stats("Estatísticas Descritivas  (df.describe())",
                                 descricao)
        except Exception as e:
            messagebox.showerror("Erro", traceback.format_exc())

    def _matriz_correlacao(self):
        if not self._verificar_df():
            return
        num = colunas_numericas(self.df)
        if len(num) < 2:
            messagebox.showwarning("Dados insuficientes",
                "São necessárias pelo menos 2 colunas numéricas.")
            return
        try:
            corr = self.df[num].corr().round(3).to_string()
            self._escrever_stats("Matriz de Correlação  (Pearson)", corr)
        except Exception as e:
            messagebox.showerror("Erro", traceback.format_exc())

    # ══════════════════════════════════════════════════════════════════
    #  ACÇÕES: GRÁFICOS
    # ══════════════════════════════════════════════════════════════════

    def _histograma(self, embutido=False):
        if not self._verificar_df():
            return
        num = colunas_numericas(self.df)
        if not num:
            messagebox.showwarning("Sem colunas numéricas",
                "O dataset não tem colunas numéricas.")
            return
        dlg = DialogoColunas(self, "Histograma — seleccione coluna",
                             num, "Coluna numérica")
        if not dlg.resultado:
            return
        col = dlg.resultado[0]
        try:
            fig, ax = plt.subplots(figsize=(7, 4.5))
            sns.histplot(self.df[col].dropna(), kde=True, ax=ax,
                         color=ACCENT, edgecolor=BG, linewidth=0.4,
                         bins="auto")
            ax.set_title(f"Histograma — {col}", pad=12)
            ax.set_xlabel(col)
            ax.set_ylabel("Frequência")
            plt.tight_layout()
            if embutido:
                self._mostrar_grafico_embutido(fig)
            else:
                janela_grafico(f"Histograma — {col}", fig, self)
        except Exception:
            messagebox.showerror("Erro", traceback.format_exc())

    def _scatter(self, embutido=False):
        if not self._verificar_df():
            return
        num = colunas_numericas(self.df)
        if len(num) < 2:
            messagebox.showwarning("Dados insuficientes",
                "São necessárias pelo menos 2 colunas numéricas.")
            return
        dlg = DialogoColunas(self, "Scatter Plot — seleccione colunas",
                             num, "Eixo X", num, "Eixo Y")
        if not dlg.resultado:
            return
        col_x, col_y = dlg.resultado
        try:
            fig, ax = plt.subplots(figsize=(7, 4.5))
            cats = colunas_categoricas(self.df)
            hue_col = cats[0] if cats else None
            sns.scatterplot(data=self.df, x=col_x, y=col_y,
                            hue=hue_col, ax=ax,
                            palette=PALETTE, alpha=0.75,
                            edgecolor=BG, linewidth=0.3, s=60)
            ax.set_title(f"Scatter Plot — {col_x}  ×  {col_y}", pad=12)
            plt.tight_layout()
            if embutido:
                self._mostrar_grafico_embutido(fig)
            else:
                janela_grafico(f"Scatter — {col_x} × {col_y}", fig, self)
        except Exception:
            messagebox.showerror("Erro", traceback.format_exc())

    def _boxplot(self, embutido=False):
        if not self._verificar_df():
            return
        num  = colunas_numericas(self.df)
        cats = colunas_categoricas(self.df)
        if not num:
            messagebox.showwarning("Sem colunas numéricas", "")
            return

        # Se não houver colunas categóricas, usamos apenas a numérica
        if cats:
            dlg = DialogoColunas(self, "Box Plot — seleccione colunas",
                                 cats, "Coluna categórica (X)",
                                 num,  "Coluna numérica (Y)")
            if not dlg.resultado:
                return
            col_cat, col_num = dlg.resultado
        else:
            dlg = DialogoColunas(self, "Box Plot — coluna numérica",
                                 num, "Coluna numérica")
            if not dlg.resultado:
                return
            col_cat = None
            col_num = dlg.resultado[0]

        try:
            fig, ax = plt.subplots(figsize=(7, 4.5))
            sns.boxplot(data=self.df, x=col_cat, y=col_num,
                        ax=ax, palette=PALETTE,
                        linewidth=1.2, flierprops=dict(
                            marker="o", color=ACCENT2,
                            markersize=4, alpha=0.6))
            titulo = (f"Box Plot — {col_num}"
                      + (f"  por  {col_cat}" if col_cat else ""))
            ax.set_title(titulo, pad=12)
            if col_cat:
                ax.set_xlabel(col_cat)
            plt.tight_layout()
            if embutido:
                self._mostrar_grafico_embutido(fig)
            else:
                janela_grafico(titulo, fig, self)
        except Exception:
            messagebox.showerror("Erro", traceback.format_exc())

    def _heatmap(self, embutido=False):
        if not self._verificar_df():
            return
        num = colunas_numericas(self.df)
        if len(num) < 2:
            messagebox.showwarning("Dados insuficientes",
                "São necessárias pelo menos 2 colunas numéricas.")
            return
        try:
            corr = self.df[num].corr()
            fig, ax = plt.subplots(figsize=(max(6, len(num) * 0.9),
                                            max(5, len(num) * 0.75)))
            mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
            sns.heatmap(corr, annot=True, fmt=".2f",
                        cmap="coolwarm", center=0,
                        ax=ax, linewidths=0.5,
                        annot_kws={"size": 9},
                        cbar_kws={"shrink": 0.8})
            ax.set_title("Heatmap de Correlação (Pearson)", pad=12)
            plt.tight_layout()
            if embutido:
                self._mostrar_grafico_embutido(fig)
            else:
                janela_grafico("Heatmap de Correlação", fig, self)
        except Exception:
            messagebox.showerror("Erro", traceback.format_exc())

    def _violin(self, embutido=False):
        if not self._verificar_df():
            return
        num  = colunas_numericas(self.df)
        cats = colunas_categoricas(self.df)
        if not num:
            messagebox.showwarning("Sem colunas numéricas", "")
            return

        if cats:
            dlg = DialogoColunas(self, "Violin Plot — seleccione colunas",
                                 cats, "Coluna categórica (X)",
                                 num,  "Coluna numérica (Y)")
            if not dlg.resultado:
                return
            col_cat, col_num = dlg.resultado
        else:
            dlg = DialogoColunas(self, "Violin Plot — coluna numérica",
                                 num, "Coluna numérica")
            if not dlg.resultado:
                return
            col_cat = None
            col_num = dlg.resultado[0]

        try:
            fig, ax = plt.subplots(figsize=(7, 4.5))
            sns.violinplot(data=self.df, x=col_cat, y=col_num,
                           ax=ax, palette=PALETTE,
                           inner="box", linewidth=1)
            titulo = (f"Violin Plot — {col_num}"
                      + (f"  por  {col_cat}" if col_cat else ""))
            ax.set_title(titulo, pad=12)
            plt.tight_layout()
            if embutido:
                self._mostrar_grafico_embutido(fig)
            else:
                janela_grafico(titulo, fig, self)
        except Exception:
            messagebox.showerror("Erro", traceback.format_exc())

    def _kde(self, embutido=False):
        if not self._verificar_df():
            return
        num = colunas_numericas(self.df)
        if not num:
            messagebox.showwarning("Sem colunas numéricas", "")
            return
        dlg = DialogoColunas(self, "Distribuição KDE — seleccione coluna",
                             num, "Coluna numérica")
        if not dlg.resultado:
            return
        col = dlg.resultado[0]
        try:
            fig, ax = plt.subplots(figsize=(7, 4.5))
            sns.kdeplot(self.df[col].dropna(), fill=True,
                        color=ACCENT3, alpha=0.5, ax=ax, linewidth=2)
            ax.axvline(self.df[col].mean(), color=ACCENT2,
                       linestyle="--", linewidth=1.5,
                       label=f"Média: {self.df[col].mean():.2f}")
            ax.axvline(self.df[col].median(), color=GREEN,
                       linestyle=":", linewidth=1.5,
                       label=f"Mediana: {self.df[col].median():.2f}")
            ax.set_title(f"Distribuição KDE — {col}", pad=12)
            ax.legend()
            plt.tight_layout()
            if embutido:
                self._mostrar_grafico_embutido(fig)
            else:
                janela_grafico(f"KDE — {col}", fig, self)
        except Exception:
            messagebox.showerror("Erro", traceback.format_exc())


# ─────────────────────────────────────────────
#  PONTO DE ENTRADA
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = App()
    app.mainloop()
