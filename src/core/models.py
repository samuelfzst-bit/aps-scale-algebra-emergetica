from typing import List, Optional

class Fluxo:
    """
    Representa uma aresta no grafo (energia/matéria circulando).
    """
    def __init__(self, nome: str, energia_j: float, transformidade: float = 0.0):
        self.nome = nome
        self.energia_j = energia_j  # Quantidade física (Joules, gramas, etc.)
        self.transformidade = transformidade  # Qualidade (sej/unidade)
        self.emergia_total = energia_j * transformidade  # Valor total em sej

    def atualizar_emergia(self, nova_emergia: float):
        """Atualiza a emergia e recalcula a transformidade do fluxo."""
        self.emergia_total = nova_emergia
        if self.energia_j > 0:
            self.transformidade = nova_emergia / self.energia_j

class Processo:
    """
    Representa um nó no grafo (uma unidade de transformação).
    """
    def __init__(self, nome: str, e_coproduto: bool = True):
        self.nome = nome
        self.e_coproduto = e_coproduto  # Define se as saídas são co-produtos ou splits