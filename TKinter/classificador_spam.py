"""
╔══════════════════════════════════════════════════════════════════════╗
║       TRABALHO PRÁTICO 2.5 — Classificador de E-mails Spam/Ham       ║
║       Algoritmo: Naive Bayes  |  Interface: Tkinter                   ║
║       Disciplina: Programação em Python                               ║
╚══════════════════════════════════════════════════════════════════════╝
"""

# ─────────────────────────────────────────────
#  IMPORTAÇÕES
# ─────────────────────────────────────────────
import re
import string
import warnings
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix)
from nltk.corpus import stopwords

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────
#  1. CONJUNTO DE DADOS SIMULADO  (30 e-mails)
# ─────────────────────────────────────────────
EMAILS_RAW = {
    "texto": [
        # ── SPAM (15) ──────────────────────────────────────────────────
        "Parabéns! Você ganhou 1 milhão de euros. Clique aqui para resgatar o seu prémio agora!",
        "Oferta exclusiva: ganhe dinheiro fácil trabalhando em casa sem esforço nenhum.",
        "URGENTE: a sua conta bancária foi suspensa. Aceda já ao link para reactivar.",
        "Compre viagra e cialis com 90% de desconto. Entrega discreta ao domicílio.",
        "Você foi selecionado para receber um iPhone 15 grátis. Responda agora!",
        "Invista em criptomoedas e multiplique o seu dinheiro em 24 horas garantido.",
        "Clique aqui para reclamar o seu voucher de 500 euros. Oferta por tempo limitado!",
        "Caro cliente, atualize os seus dados bancários urgente para evitar bloqueio.",
        "Ganhe prémios incríveis participando no nosso sorteio. Registe-se grátis já!",
        "Medicamentos baratos sem receita médica. Compre online com entrega rápida.",
        "Faça negócios milionários em forex. Rendimento garantido de 300% ao mês.",
        "A sua subscrição expirou. Clique para renovar e evitar a suspensão da conta.",
        "Enlarge your profits now! Special offer only for selected members. Act fast.",
        "Você ganhou um cruzeiro de luxo gratuito. Ligue agora para confirmar.",
        "Última chamada: resgate os seus pontos antes que expirem. Clique aqui.",
        # ── HAM (15) ───────────────────────────────────────────────────
        "Olá Maria, a reunião de amanhã foi adiada para as 15h. Cumprimentos, João.",
        "Segue em anexo o relatório mensal de vendas do departamento comercial.",
        "Boa tarde! Confirma presença no jantar de sexta-feira às 20h no restaurante?",
        "A proposta de orçamento está pronta para revisão. Por favor analise e dê feedback.",
        "Lembrete: entrega do projeto final na próxima segunda-feira às 09h00.",
        "Parabéns pelo teu aniversário! Espero que tenhas um dia incrível.",
        "O cliente confirmou a reunião para quinta-feira às 10h na sede da empresa.",
        "Segue o link da apresentação que discutimos ontem na chamada de equipa.",
        "Por favor envia-me o contrato assinado até ao final do dia de hoje.",
        "A formação de Python acontece na sala 3 às 14h. Não te esqueças do portátil.",
        "Bom dia! Podemos remarcar a chamada para amanhã de manhã? Hoje não consigo.",
        "Obrigado pela vossa colaboração. O evento correu muito bem graças a todos.",
        "A fatura número 2024-087 está disponível na área de cliente para download.",
        "Estamos a recrutar para a posição de engenheiro de software. Partilha o teu CV.",
        "A atualização do sistema está agendada para domingo entre as 02h e as 04h.",
    ],
    "tipo": (["spam"] * 15) + (["ham"] * 15)
}

# ─────────────────────────────────────────────
#  2. PRÉ-PROCESSAMENTO DE TEXTO
# ─────────────────────────────────────────────
try:
    STOPWORDS_PT = set(stopwords.words("portuguese"))
    STOPWORDS_EN = set(stopwords.words("english"))
    STOPWORDS = STOPWORDS_PT | STOPWORDS_EN
except Exception:
    STOPWORDS = set()


def preprocessar_texto(texto: str) -> str:
    """
    Aplica pipeline de pré-processamento:
      1. Minúsculas
      2. Remove pontuação e caracteres especiais
      3. Tokenização simples (split)
      4. Remoção de stopwords
    Retorna o texto limpo como string.
    """
    # 1. Minúsculas
    texto = texto.lower()
    # 2. Remove pontuação e dígitos
    texto = re.sub(r"[%s]" % re.escape(string.punctuation), " ", texto)
    texto = re.sub(r"\d+", " ", texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    # 3. Tokenização + 4. Remoção de stopwords
    tokens = [t for t in texto.split() if t not in STOPWORDS and len(t) > 2]
    return " ".join(tokens)


# ─────────────────────────────────────────────
#  3. TREINO DO MODELO
# ─────────────────────────────────────────────
def treinar_modelo():
    """
    Constrói o DataFrame, pré-processa, vectoriza (TF-IDF),
    divide em treino/teste e treina o MultinomialNB.
    Devolve modelo, vectorizador e métricas.
    """
    df = pd.DataFrame(EMAILS_RAW)
    df["texto_limpo"] = df["texto"].apply(preprocessar_texto)

    # Vectorização TF-IDF
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
    X = vectorizer.fit_transform(df["texto_limpo"])
    y = df["tipo"]

    # Divisão treino / teste (70 / 30)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.30, random_state=42, stratify=y
    )

    # Treino Naive Bayes
    modelo = MultinomialNB(alpha=1.0)
    modelo.fit(X_train, y_train)

    # Avaliação
    y_pred = modelo.predict(X_test)
    acuracia  = accuracy_score(y_test, y_pred)
    relatorio = classification_report(y_test, y_pred, target_names=["ham", "spam"])
    cm        = confusion_matrix(y_test, y_pred, labels=["ham", "spam"])

    metricas = {
        "acuracia":  acuracia,
        "relatorio": relatorio,
        "cm":        cm,
        "y_test":    list(y_test),
        "y_pred":    list(y_pred),
        "df":        df,
    }
    return modelo, vectorizer, metricas


# ═══════════════════════════════════════════════════════════════════════
#  INTERFACE GRÁFICA (TKINTER)
# ═══════════════════════════════════════════════════════════════════════

# Paleta de cores
COR_FUNDO      = "#1e1e2e"
COR_PAINEL     = "#2a2a3e"
COR_ACCENT     = "#7c3aed"       # roxo
COR_SPAM       = "#ef4444"       # vermelho
COR_HAM        = "#22c55e"       # verde
COR_TEXTO      = "#e2e8f0"
COR_SUBTEXTO   = "#94a3b8"
COR_BORDA      = "#3f3f5a"
COR_ENTRADA    = "#16213e"
COR_BTN_HOVER  = "#6d28d9"


class ClassificadorApp(tk.Tk):
    """Janela principal da aplicação."""

    def __init__(self):
        super().__init__()
        self.title("Classificador de Spam — Naive Bayes  |  TP 2.5")
        self.geometry("1100x760")
        self.minsize(900, 640)
        self.configure(bg=COR_FUNDO)
        self.resizable(True, True)

        # Treinar modelo ao iniciar
        self.modelo, self.vectorizer, self.metricas = treinar_modelo()

        self._construir_ui()

    # ── Construção da UI ───────────────────────────────────────────────
    def _construir_ui(self):
        # ── Cabeçalho ──
        cabecalho = tk.Frame(self, bg=COR_ACCENT, pady=12)
        cabecalho.pack(fill="x")
        tk.Label(cabecalho,
                 text="📧  Classificador de E-mails  Spam / Ham",
                 font=("Segoe UI", 18, "bold"),
                 bg=COR_ACCENT, fg="white").pack()
        tk.Label(cabecalho,
                 text="Naive Bayes  ·  TF-IDF  ·  scikit-learn  ·  Python",
                 font=("Segoe UI", 9),
                 bg=COR_ACCENT, fg="#ddd6fe").pack()

        # ── Notebook (abas) ──
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook",
                        background=COR_FUNDO, borderwidth=0)
        style.configure("TNotebook.Tab",
                        background=COR_PAINEL, foreground=COR_TEXTO,
                        padding=[14, 6], font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab",
                  background=[("selected", COR_ACCENT)],
                  foreground=[("selected", "white")])

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=10, pady=10)

        # Abas
        self.aba_classificar = tk.Frame(nb, bg=COR_FUNDO)
        self.aba_metricas    = tk.Frame(nb, bg=COR_FUNDO)
        self.aba_dados       = tk.Frame(nb, bg=COR_FUNDO)

        nb.add(self.aba_classificar, text="  🔍 Classificar E-mail  ")
        nb.add(self.aba_metricas,    text="  📊 Métricas do Modelo  ")
        nb.add(self.aba_dados,       text="  🗃️  Conjunto de Dados  ")

        self._aba_classificar()
        self._aba_metricas()
        self._aba_dados()

    # ── ABA 1: Classificar ─────────────────────────────────────────────
    def _aba_classificar(self):
        frame = self.aba_classificar

        # Painel de entrada
        painel_esq = tk.Frame(frame, bg=COR_PAINEL,
                              bd=0, relief="flat", padx=20, pady=20)
        painel_esq.pack(side="left", fill="both", expand=True,
                        padx=(10, 5), pady=10)

        tk.Label(painel_esq, text="✏️  Escreva ou cole um e-mail:",
                 font=("Segoe UI", 11, "bold"),
                 bg=COR_PAINEL, fg=COR_TEXTO).pack(anchor="w")
        tk.Label(painel_esq,
                 text="O modelo irá prever se é SPAM ou HAM (legítimo).",
                 font=("Segoe UI", 9), bg=COR_PAINEL,
                 fg=COR_SUBTEXTO).pack(anchor="w", pady=(0, 8))

        self.txt_email = tk.Text(painel_esq, height=10,
                                 font=("Consolas", 11),
                                 bg=COR_ENTRADA, fg=COR_TEXTO,
                                 insertbackground=COR_TEXTO,
                                 relief="flat", padx=10, pady=10,
                                 wrap="word", bd=1,
                                 highlightbackground=COR_BORDA,
                                 highlightthickness=1)
        self.txt_email.pack(fill="both", expand=True)

        # Botões
        frame_btns = tk.Frame(painel_esq, bg=COR_PAINEL)
        frame_btns.pack(fill="x", pady=(12, 0))

        btn_classificar = tk.Button(
            frame_btns, text="  🚀  Classificar E-mail  ",
            font=("Segoe UI", 11, "bold"),
            bg=COR_ACCENT, fg="white", relief="flat",
            cursor="hand2", padx=16, pady=8,
            command=self._classificar_email
        )
        btn_classificar.pack(side="left")
        btn_classificar.bind("<Enter>",
            lambda e: btn_classificar.config(bg=COR_BTN_HOVER))
        btn_classificar.bind("<Leave>",
            lambda e: btn_classificar.config(bg=COR_ACCENT))

        btn_limpar = tk.Button(
            frame_btns, text="  🗑️  Limpar  ",
            font=("Segoe UI", 10),
            bg=COR_BORDA, fg=COR_TEXTO, relief="flat",
            cursor="hand2", padx=12, pady=8,
            command=lambda: (self.txt_email.delete("1.0", "end"),
                             self._reset_resultado())
        )
        btn_limpar.pack(side="left", padx=(10, 0))

        # Botões de exemplo
        tk.Label(painel_esq, text="Exemplos rápidos:",
                 font=("Segoe UI", 9), bg=COR_PAINEL,
                 fg=COR_SUBTEXTO).pack(anchor="w", pady=(16, 4))
        exemplos = [
            ("🔴 Spam", "URGENTE: você ganhou 500 euros! Clique aqui para resgatar o seu prémio exclusivo agora!"),
            ("🟢 Ham",  "Olá Pedro, lembrete da reunião de equipa amanhã às 10h na sala de conferências. Obrigado."),
        ]
        for lbl, texto in exemplos:
            tk.Button(
                painel_esq, text=lbl,
                font=("Segoe UI", 9),
                bg=COR_PAINEL, fg=COR_TEXTO,
                relief="groove", cursor="hand2", padx=8, pady=4,
                command=lambda t=texto: self._inserir_exemplo(t)
            ).pack(side="left" if lbl.startswith("🔴") else "left",
                   anchor="w", pady=2, padx=(0, 6))

        # Painel de resultado
        painel_dir = tk.Frame(frame, bg=COR_PAINEL,
                              bd=0, padx=20, pady=20, width=300)
        painel_dir.pack(side="right", fill="y",
                        padx=(5, 10), pady=10)
        painel_dir.pack_propagate(False)

        tk.Label(painel_dir, text="📋  Resultado da Classificação",
                 font=("Segoe UI", 11, "bold"),
                 bg=COR_PAINEL, fg=COR_TEXTO).pack(anchor="w")

        # Ícone de resultado
        self.lbl_icone = tk.Label(painel_dir, text="❓",
                                  font=("Segoe UI", 64),
                                  bg=COR_PAINEL, fg=COR_SUBTEXTO)
        self.lbl_icone.pack(pady=(24, 8))

        self.lbl_resultado = tk.Label(painel_dir, text="Aguardando…",
                                      font=("Segoe UI", 20, "bold"),
                                      bg=COR_PAINEL, fg=COR_SUBTEXTO)
        self.lbl_resultado.pack()

        self.lbl_confianca = tk.Label(painel_dir, text="",
                                       font=("Segoe UI", 10),
                                       bg=COR_PAINEL, fg=COR_SUBTEXTO)
        self.lbl_confianca.pack(pady=(6, 0))

        # Barra de probabilidade
        tk.Label(painel_dir, text="Probabilidade Spam vs Ham",
                 font=("Segoe UI", 9), bg=COR_PAINEL,
                 fg=COR_SUBTEXTO).pack(pady=(20, 4))

        self.canvas_prob = tk.Canvas(painel_dir, height=30, bg=COR_ENTRADA,
                                     highlightthickness=0)
        self.canvas_prob.pack(fill="x")
        self.lbl_prob_spam = tk.Label(painel_dir, text="",
                                       font=("Segoe UI", 9),
                                       bg=COR_PAINEL, fg=COR_SPAM)
        self.lbl_prob_spam.pack()

        # Texto pré-processado
        tk.Label(painel_dir, text="Texto após pré-processamento:",
                 font=("Segoe UI", 9), bg=COR_PAINEL,
                 fg=COR_SUBTEXTO).pack(anchor="w", pady=(20, 2))
        self.txt_preprocessado = tk.Text(
            painel_dir, height=6,
            font=("Consolas", 8), bg=COR_ENTRADA, fg=COR_SUBTEXTO,
            relief="flat", state="disabled", wrap="word",
            padx=6, pady=6,
            highlightbackground=COR_BORDA, highlightthickness=1
        )
        self.txt_preprocessado.pack(fill="x")

    # ── ABA 2: Métricas ────────────────────────────────────────────────
    def _aba_metricas(self):
        frame = self.aba_metricas
        m = self.metricas

        # Linha superior — cards de métricas
        frame_cards = tk.Frame(frame, bg=COR_FUNDO)
        frame_cards.pack(fill="x", padx=10, pady=(10, 0))

        # Extrair métricas do classification_report
        linhas = m["relatorio"].strip().split("\n")
        prec_spam = rec_spam = f1_spam = 0.0
        for linha in linhas:
            if "spam" in linha:
                partes = linha.split()
                try:
                    prec_spam = float(partes[1])
                    rec_spam  = float(partes[2])
                    f1_spam   = float(partes[3])
                except Exception:
                    pass

        cards = [
            ("🎯 Acurácia",   f"{m['acuracia']*100:.1f}%",  COR_ACCENT),
            ("🔎 Precisão",   f"{prec_spam*100:.1f}%",       "#3b82f6"),
            ("📡 Recall",     f"{rec_spam*100:.1f}%",        "#f59e0b"),
            ("⚖️ F1-Score",   f"{f1_spam*100:.1f}%",         COR_HAM),
        ]
        for titulo, valor, cor in cards:
            card = tk.Frame(frame_cards, bg=COR_PAINEL,
                            relief="flat", padx=16, pady=12)
            card.pack(side="left", fill="both", expand=True,
                      padx=5, pady=5)
            tk.Label(card, text=titulo, font=("Segoe UI", 9),
                     bg=COR_PAINEL, fg=COR_SUBTEXTO).pack()
            tk.Label(card, text=valor,
                     font=("Segoe UI", 22, "bold"),
                     bg=COR_PAINEL, fg=cor).pack()

        # Linha inferior — Matriz de Confusão + Relatório
        frame_baixo = tk.Frame(frame, bg=COR_FUNDO)
        frame_baixo.pack(fill="both", expand=True,
                         padx=10, pady=(0, 10))

        # Matriz de confusão (matplotlib)
        painel_cm = tk.Frame(frame_baixo, bg=COR_PAINEL,
                             padx=10, pady=10)
        painel_cm.pack(side="left", fill="both", expand=True,
                       padx=(0, 5))
        tk.Label(painel_cm, text="Matriz de Confusão",
                 font=("Segoe UI", 11, "bold"),
                 bg=COR_PAINEL, fg=COR_TEXTO).pack(anchor="w")

        fig, ax = plt.subplots(figsize=(4, 3.2))
        fig.patch.set_facecolor("#2a2a3e")
        ax.set_facecolor("#2a2a3e")
        sns.heatmap(m["cm"], annot=True, fmt="d",
                    cmap="RdPu",
                    xticklabels=["ham", "spam"],
                    yticklabels=["ham", "spam"],
                    ax=ax, linewidths=0.5,
                    annot_kws={"size": 14, "weight": "bold",
                               "color": "white"})
        ax.set_xlabel("Previsto", color=COR_TEXTO)
        ax.set_ylabel("Real",     color=COR_TEXTO)
        ax.set_title("ham vs spam", color=COR_TEXTO, pad=8)
        ax.tick_params(colors=COR_TEXTO)
        plt.setp(ax.get_xticklabels(), color=COR_TEXTO)
        plt.setp(ax.get_yticklabels(), color=COR_TEXTO)
        plt.tight_layout()
        canvas_fig = FigureCanvasTkAgg(fig, painel_cm)
        canvas_fig.draw()
        canvas_fig.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)

        # Relatório de classificação
        painel_rel = tk.Frame(frame_baixo, bg=COR_PAINEL,
                              padx=14, pady=10)
        painel_rel.pack(side="right", fill="both", expand=True,
                        padx=(5, 0))
        tk.Label(painel_rel, text="Relatório de Classificação",
                 font=("Segoe UI", 11, "bold"),
                 bg=COR_PAINEL, fg=COR_TEXTO).pack(anchor="w",
                                                    pady=(0, 6))
        txt_rel = tk.Text(painel_rel,
                          font=("Consolas", 10),
                          bg=COR_ENTRADA, fg=COR_TEXTO,
                          relief="flat", state="normal",
                          padx=10, pady=10,
                          highlightbackground=COR_BORDA,
                          highlightthickness=1)
        txt_rel.insert("1.0", m["relatorio"])
        txt_rel.config(state="disabled")
        txt_rel.pack(fill="both", expand=True)

    # ── ABA 3: Dados ───────────────────────────────────────────────────
    def _aba_dados(self):
        frame = self.aba_dados
        df = self.metricas["df"]

        tk.Label(frame,
                 text=f"  📦  Conjunto de dados simulado — {len(df)} e-mails  "
                      f"({df['tipo'].value_counts()['spam']} spam / "
                      f"{df['tipo'].value_counts()['ham']} ham)",
                 font=("Segoe UI", 10, "bold"),
                 bg=COR_FUNDO, fg=COR_TEXTO).pack(anchor="w",
                                                    padx=12, pady=8)

        # Treeview estilizada
        style = ttk.Style()
        style.configure("Custom.Treeview",
                        background=COR_PAINEL,
                        foreground=COR_TEXTO,
                        rowheight=28,
                        fieldbackground=COR_PAINEL,
                        borderwidth=0,
                        font=("Segoe UI", 9))
        style.configure("Custom.Treeview.Heading",
                        background=COR_ACCENT,
                        foreground="white",
                        font=("Segoe UI", 10, "bold"))
        style.map("Custom.Treeview",
                  background=[("selected", COR_ACCENT)])

        colunas = ("#", "Tipo", "Texto Original", "Texto Pré-processado")
        tree = ttk.Treeview(frame, columns=colunas,
                            show="headings",
                            style="Custom.Treeview")
        tree.heading("#", text="#")
        tree.heading("Tipo", text="Tipo")
        tree.heading("Texto Original", text="Texto Original")
        tree.heading("Texto Pré-processado", text="Texto Pré-processado")
        tree.column("#", width=40, anchor="center")
        tree.column("Tipo", width=70, anchor="center")
        tree.column("Texto Original", width=420)
        tree.column("Texto Pré-processado", width=380)

        for i, row in df.iterrows():
            tag = "spam" if row["tipo"] == "spam" else "ham"
            tree.insert("", "end",
                        values=(i + 1, row["tipo"].upper(),
                                row["texto"][:90] + "…"
                                if len(row["texto"]) > 90 else row["texto"],
                                row["texto_limpo"][:80] + "…"
                                if len(row["texto_limpo"]) > 80
                                else row["texto_limpo"]),
                        tags=(tag,))

        tree.tag_configure("spam", foreground=COR_SPAM)
        tree.tag_configure("ham",  foreground=COR_HAM)

        sb_v = ttk.Scrollbar(frame, orient="vertical",
                             command=tree.yview)
        sb_h = ttk.Scrollbar(frame, orient="horizontal",
                             command=tree.xview)
        tree.configure(yscrollcommand=sb_v.set,
                        xscrollcommand=sb_h.set)
        tree.pack(side="top", fill="both", expand=True,
                  padx=12, pady=(0, 0))
        sb_h.pack(side="bottom", fill="x", padx=12)

    # ── Lógica de classificação ────────────────────────────────────────
    def _classificar_email(self):
        texto = self.txt_email.get("1.0", "end").strip()
        if not texto:
            messagebox.showwarning("Campo vazio",
                                   "Por favor escreva ou cole um e-mail.")
            return

        # Pré-processamento
        texto_limpo = preprocessar_texto(texto)

        # Vectorização e previsão
        X_novo = self.vectorizer.transform([texto_limpo])
        previsao      = self.modelo.predict(X_novo)[0]
        probabilidades = self.modelo.predict_proba(X_novo)[0]
        classes        = list(self.modelo.classes_)
        idx_spam = classes.index("spam")
        idx_ham  = classes.index("ham")
        prob_spam = probabilidades[idx_spam]
        prob_ham  = probabilidades[idx_ham]

        # Atualizar UI
        if previsao == "spam":
            cor    = COR_SPAM
            icone  = "🚨"
            rotulo = "SPAM"
        else:
            cor    = COR_HAM
            icone  = "✅"
            rotulo = "HAM  (Legítimo)"

        self.lbl_icone.config(text=icone, fg=cor)
        self.lbl_resultado.config(text=rotulo, fg=cor)
        conf = max(prob_spam, prob_ham) * 100
        self.lbl_confianca.config(
            text=f"Confiança: {conf:.1f}%", fg=cor)

        # Barra de probabilidade
        self.canvas_prob.update_idletasks()
        w = self.canvas_prob.winfo_width() or 260
        self.canvas_prob.delete("all")
        spam_w = int(w * prob_spam)
        self.canvas_prob.create_rectangle(
            0, 0, spam_w, 30, fill=COR_SPAM, outline="")
        self.canvas_prob.create_rectangle(
            spam_w, 0, w, 30, fill=COR_HAM, outline="")
        self.canvas_prob.create_text(
            spam_w // 2, 15,
            text=f"Spam {prob_spam*100:.0f}%",
            fill="white", font=("Segoe UI", 8, "bold"))
        self.canvas_prob.create_text(
            spam_w + (w - spam_w) // 2, 15,
            text=f"Ham {prob_ham*100:.0f}%",
            fill="white", font=("Segoe UI", 8, "bold"))
        self.lbl_prob_spam.config(
            text=f"Spam: {prob_spam*100:.1f}%   Ham: {prob_ham*100:.1f}%")

        # Texto pré-processado
        self.txt_preprocessado.config(state="normal")
        self.txt_preprocessado.delete("1.0", "end")
        self.txt_preprocessado.insert("1.0",
            texto_limpo if texto_limpo else "(sem tokens após limpeza)")
        self.txt_preprocessado.config(state="disabled")

    def _reset_resultado(self):
        self.lbl_icone.config(text="❓", fg=COR_SUBTEXTO)
        self.lbl_resultado.config(text="Aguardando…", fg=COR_SUBTEXTO)
        self.lbl_confianca.config(text="")
        self.lbl_prob_spam.config(text="")
        self.canvas_prob.delete("all")
        self.txt_preprocessado.config(state="normal")
        self.txt_preprocessado.delete("1.0", "end")
        self.txt_preprocessado.config(state="disabled")

    def _inserir_exemplo(self, texto):
        self.txt_email.delete("1.0", "end")
        self.txt_email.insert("1.0", texto)
        self._classificar_email()


# ─────────────────────────────────────────────
#  PONTO DE ENTRADA
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = ClassificadorApp()
    app.mainloop()
