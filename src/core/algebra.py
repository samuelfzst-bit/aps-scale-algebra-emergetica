import networkx as nx
from src.core.models import Processo, Fluxo

class CalculadoraEmergetica:
    """
    Gerencia a rede de processos e executa os cálculos de álgebra emergética.
    """
    def __init__(self):
        # Criamos um Grafo Direcionado (DiGraph)
        self.grafo = nx.DiGraph()

    def adicionar_processo(self, processo: Processo):
        self.grafo.add_node(processo.nome, objeto=processo)

    def conectar_fluxo(self, origem: str, destino: str, fluxo: Fluxo):
        """
        Conecta dois processos através de um fluxo de energia.
        """
        self.grafo.add_edge(origem, destino, fluxo=fluxo)

    def calcular_sistema(self):
        """
        Calcula a emergia percorrendo o grafo. 
        Ignora nós sem definição de objeto e preserva emergia de fontes primárias.
        """
        try:
            # Garante que calculamos a origem antes do destino
            ordem = list(nx.topological_sort(self.grafo))
        except nx.NetworkXUnfeasible:
            print("Erro: Ciclo (Feedback) detectado. O sistema precisa de cálculo iterativo.")
            return

        for nome_no in ordem:
            dados_no = self.grafo.nodes[nome_no]
            
            # 1. Se o nó não foi registrado como Processo (ex: é apenas um 'Sink' final)
            # Nós o pulamos para evitar o KeyError: 'objeto'
            if 'objeto' not in dados_no:
                continue
                
            # 2. Verificar entradas do processo
            entradas = self.grafo.in_edges(nome_no, data=True)
            
            # REGRA DE FONTE PRIMÁRIA:
            # Se o processo não tem entradas (como o Sol), ele é uma fonte.
            # Não recalculamos suas saídas; mantemos o valor inicial de 'Luz Solar'.
            if not entradas:
                continue
            
            # 3. Somar emergia das entradas (Regra da Álgebra Emergética)
            emergia_entrada_total = sum(d['fluxo'].emergia_total for _, _, d in entradas)
            
            # 4. Distribuir para as saídas
            saidas = self.grafo.out_edges(nome_no, data=True)
            processo = dados_no['objeto']

            if processo.e_coproduto:
                # Regra: Co-produtos herdam a emergia total (Artigo 3 e 4)
                for _, _, d in saidas:
                    d['fluxo'].atualizar_emergia(emergia_entrada_total)
            else:
                # Regra de Split: Divisão proporcional à energia
                energia_saida_total = sum(d['fluxo'].energia_j for _, _, d in saidas)
                if energia_saida_total > 0:
                    for _, _, d in saidas:
                        proporcao = d['fluxo'].energia_j / energia_saida_total
                        d['fluxo'].atualizar_emergia(emergia_entrada_total * proporcao)