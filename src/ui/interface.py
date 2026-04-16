import customtkinter as ctk
from tkinter import filedialog, messagebox
from src.core.algebra import CalculadoraEmergetica
from src.data.loader import LCILoader
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime

class AppEmergia(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("SCALE - Simulador de Álgebra Emergética")
        self.geometry("1000x650")
        ctk.set_appearance_mode("dark")

        # Configuração do Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.historico_calculos = {}

        # --- Sidebar (Lateral) ---
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        self.logo_label = ctk.CTkLabel(self.sidebar, text="Emergia v1.0", font=ctk.CTkFont(size=22, weight="bold"))
        self.logo_label.pack(pady=20)

        self.btn_carregar = ctk.CTkButton(self.sidebar, text="📂 Importar Novo LCI", font=("Arial", 13, "bold"), command=self.importar_csv)
        self.btn_carregar.pack(pady=10, padx=20, fill="x")

        self.label_arquivos = ctk.CTkLabel(self.sidebar, text="Histórico de Análises:", font=("Arial", 12, "bold"))
        self.label_arquivos.pack(pady=(20, 5))

        # Scroll para os "cards" de cada análise
        self.scroll_botoes = ctk.CTkScrollableFrame(self.sidebar, width=250, height=300, fg_color="transparent")
        self.scroll_botoes.pack(pady=5, padx=10, fill="both", expand=True)

        # --- Painel de Resumo Teórico ---
        self.frame_teorico = ctk.CTkFrame(self.sidebar, fg_color="#2b2b2b", corner_radius=10)
        self.frame_teorico.pack(pady=20, padx=15, fill="x")
        self.label_teorico_titulo = ctk.CTkLabel(self.frame_teorico, text="Resumo da Álgebra", font=("Arial", 11, "bold"))
        self.label_teorico_titulo.pack(pady=(5, 0))
        self.info_teorica = ctk.CTkLabel(self.frame_teorico, text="Aguardando dados...", font=("Arial", 10), wraplength=200)
        self.info_teorica.pack(pady=10)

        # --- Área Principal ---
        self.main_frame = ctk.CTkFrame(self, corner_radius=15)
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        self.label_status = ctk.CTkLabel(self.main_frame, text="Selecione um arquivo para iniciar a simulação", font=("Arial", 14))
        self.label_status.pack(pady=15)

        self.textbox_resultados = ctk.CTkTextbox(self.main_frame, width=600, height=450, font=("Courier New", 12))
        self.textbox_resultados.pack(padx=20, pady=10, expand=True, fill="both")

    def importar_csv(self):
        caminho = filedialog.askopenfilename(filetypes=[("Arquivos CSV", "*.csv")])
        if caminho:
            try:
                nome_arq = caminho.split('/')[-1]
                calc = CalculadoraEmergetica()
                LCILoader.carregar_do_csv(caminho, calc)
                calc.calcular_sistema()
                
                self.historico_calculos[nome_arq] = calc
                
                # 1. Atualizar Resumo Teórico
                tem_split = any(not n.e_coproduto for _, n in calc.grafo.nodes(data='objeto') if n)
                resumo = "Estrutura: Co-produtos detectados.\nRegra: Total Inheritance aplicada."
                if tem_split:
                    resumo = "Estrutura: Split detectado.\nRegra: Partilha Proporcional aplicada."
                self.info_teorica.configure(text=resumo, text_color="#3a7ebf")

                # 2. Criar "Card" de Análise na barra lateral
                self.criar_card_analise(calc, nome_arq)

                # 3. Exibir na Tabela Principal
                self.exibir_na_tabela(calc, nome_arq)

            except Exception as e:
                messagebox.showerror("Erro no LCI", f"Falha ao carregar arquivo: {e}")

    def criar_card_analise(self, calc, nome_arq):
        """Cria um grupo de botões organizado para cada arquivo."""
        card = ctk.CTkFrame(self.scroll_botoes, fg_color="#3d3d3d", corner_radius=8)
        card.pack(pady=8, fill="x", padx=5)

        lbl_nome = ctk.CTkLabel(card, text=nome_arq, font=("Arial", 11, "bold"), wraplength=180)
        lbl_nome.pack(pady=5)

        btn_grafico = ctk.CTkButton(card, text="📊 Ver Gráfico", height=28, 
                                   command=lambda c=calc: self.gerar_grafico(c))
        btn_grafico.pack(pady=2, padx=10, fill="x")

        btn_relatorio = ctk.CTkButton(card, text="💾 Relatório", height=28, fg_color="#4a4a4a",
                                     command=lambda c=calc, n=nome_arq: self.exportar_txt(c, n))
        btn_relatorio.pack(pady=2, padx=10, fill="x")

        btn_excluir = ctk.CTkButton(card, text="🗑️ Excluir", height=24, fg_color="#7c2d12", hover_color="#991b1b",
                                   command=lambda f=card, n=nome_arq: self.excluir_analise(f, n))
        btn_excluir.pack(pady=(5, 8), padx=25, fill="x")

    def exibir_na_tabela(self, calc, nome_arq):
        self.label_status.configure(text=f"Exibindo Resultados: {nome_arq}", text_color="#57bbff")
        self.textbox_resultados.delete("1.0", "end")
        header = f"{'RECURSO':<25} | {'DESTINO':<20} | {'EMERGIA (sej)':<15}\n"
        self.textbox_resultados.insert("end", header)
        self.textbox_resultados.insert("end", "="*65 + "\n")
        
        for u, v, d in calc.grafo.edges(data=True):
            f = d['fluxo']
            linha = f"{f.nome:<25} | {v:<20} | {f.emergia_total:>15.2f}\n"
            self.textbox_resultados.insert("end", linha)

    def exportar_txt(self, calc, nome_original):
        caminho_salvar = filedialog.asksaveasfilename(defaultextension=".txt", initialfile=f"Relatorio_{nome_original.replace('.csv','')}")
        
        if caminho_salvar:
            tem_split = any(not n.e_coproduto for _, n in calc.grafo.nodes(data='objeto') if n)
            regra = "Split (Partilha Proporcional)" if tem_split else "Co-produto (Total Inheritance)"

            with open(caminho_salvar, "w", encoding="utf-8") as f:
                f.write("="*65 + "\n")
                f.write("       SCALE - SISTEMA DE CÁLCULO DE ÁLGEBRA EMERGÉTICA\n")
                f.write("="*65 + "\n\n")
                f.write(f"DATA DA ANÁLISE: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
                f.write(f"ARQUIVO FONTE:   {nome_original}\n")
                f.write(f"REGRA APLICADA:  {regra}\n\n")
                
                f.write(f"{'RECURSO':<25} | {'DESTINO':<20} | {'EMERGIA (sej)':<15}\n")
                f.write("-" * 65 + "\n")
                
                total_emergia = 0
                for u, v, d in calc.grafo.edges(data=True):
                    fl = d['fluxo']
                    f.write(f"{fl.nome:<25} | {v:<20} | {fl.emergia_total:>15.2f}\n")
                    if calc.grafo.out_degree(v) == 0:
                        total_emergia += fl.emergia_total
                
                f.write("-" * 65 + "\n")
                f.write(f"{'EMERGIA TOTAL DO SISTEMA':<48} | {total_emergia:>15.2f} sej\n")
                f.write("\nOBSERVAÇÕES:\n- Cálculos baseados em Marvuglia et al. (2013).\n")

            messagebox.showinfo("Sucesso", "Relatório exportado com sucesso!")

    def gerar_grafico(self, calculadora_especifica):
        nomes, valores = [], []
        for u, v, d in calculadora_especifica.grafo.edges(data=True):
            nomes.append(f"{d['fluxo'].nome}\n({v})")
            valores.append(d['fluxo'].emergia_total)

        fig, ax = plt.subplots(figsize=(6, 4), dpi=100)
        ax.bar(nomes, valores, color='#1f538d')
        ax.set_title("Distribuição de Emergia (sej)")
        ax.set_ylabel("Emergia Total")
        plt.xticks(rotation=30, ha='right', fontsize=8)
        plt.tight_layout()

        janela_grafico = ctk.CTkToplevel(self)
        janela_grafico.title("Gráfico de Fluxos")
        janela_grafico.geometry("700x500")
        janela_grafico.attributes('-topmost', True)
        
        canvas = FigureCanvasTkAgg(fig, master=janela_grafico)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    def excluir_analise(self, frame, nome_arq):
        if messagebox.askyesno("Excluir", f"Remover a análise de {nome_arq}?"):
            self.historico_calculos.pop(nome_arq, None)
            frame.destroy()
            self.textbox_resultados.delete("1.0", "end")
            self.label_status.configure(text="Análise removida", text_color="gray")