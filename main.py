from src.core.algebra import CalculadoraEmergetica
from src.data.loader import LCILoader
from src.ui.interface import AppEmergia

def rodar_projeto():
    calc = CalculadoraEmergetica()
    
    # Carregando os dados do arquivo CSV
    try:
        LCILoader.carregar_do_csv("dados_lci.csv", calc)
        calc.calcular_sistema()

        print("\n--- RESULTADOS DO CÁLCULO EMERGÉTICO ---")
        for u, v, d in calc.grafo.edges(data=True):
            f = d['fluxo']
            print(f"Fluxo: {f.nome:15} | Origem: {u:12} | Emergia: {f.emergia_total:>10.2f} sej")
    except Exception as e:
        print(f"Erro ao carregar dados: {e}")

if __name__ == "__main__":
    app = AppEmergia()
    app.mainloop()