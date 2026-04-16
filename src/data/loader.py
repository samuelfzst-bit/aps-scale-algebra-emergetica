import pandas as pd
from src.core.models import Processo, Fluxo
from src.core.algebra import CalculadoraEmergetica

class LCILoader:
    """
    Carrega dados de Inventário do Ciclo de Vida (LCI) de arquivos CSV/Excel.
    """
    @staticmethod
    def carregar_do_csv(caminho_arquivo: str, calculadora: CalculadoraEmergetica):
        df = pd.read_csv(caminho_arquivo)

        # Validação técnica baseada no Artigo 1
        if 'unidade' in df.columns:
            unidades_invalidas = df[df['unidade'].str.upper() != 'J']
            if not unidades_invalidas.empty:
                recursos = ", ".join(unidades_invalidas['recurso'].tolist())
                raise ValueError(f"Erro de Unidade (Artigo 1): Os recursos [{recursos}] devem estar em Joules (J).")
        
        # 1. Criar os processos (Nós) primeiro
        processos_unicos = pd.concat([df['origem'], df['destino']]).unique()
        for p_nome in processos_unicos:
            # Verificamos se o processo é co-produto (simplificação: busca na coluna)
            is_coproduto = True 
            if 'tipo_no' in df.columns:
                tipo = df[df['origem'] == p_nome]['tipo_no'].values
                if len(tipo) > 0 and tipo[0] == 'split':
                    is_coproduto = False
            
            calculadora.adicionar_processo(Processo(str(p_nome), e_coproduto=is_coproduto))

        # 2. Conectar os fluxos
        for _, linha in df.iterrows():
            fluxo = Fluxo(
                nome=linha['recurso'],
                energia_j=linha['energia_j'],
                transformidade=linha.get('transformidade', 0.0)
            )
            calculadora.conectar_fluxo(str(linha['origem']), str(linha['destino']), fluxo)