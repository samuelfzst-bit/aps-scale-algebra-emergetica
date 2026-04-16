import pytest
from src.core.models import Processo, Fluxo
from src.core.algebra import CalculadoraEmergetica

def test_calculo_coproduto_simples():
    """Valida se a emergia total é herdada por todos os co-produtos."""
    calc = CalculadoraEmergetica()
    
    # Setup
    p_origem = Processo("Fonte", e_coproduto=True)
    p_destino = Processo("Transformador", e_coproduto=True)
    calc.adicionar_processo(p_origem)
    calc.adicionar_processo(p_destino)
    
    # Fluxo inicial com 500 sej
    f_in = Fluxo("Energia", energia_j=100, transformidade=5.0) 
    calc.conectar_fluxo("Fonte", "Transformador", f_in)
    
    # Duas saídas
    f_out1 = Fluxo("Saida1", energia_j=50)
    f_out2 = Fluxo("Saida2", energia_j=50)
    calc.conectar_fluxo("Transformador", "Final1", f_out1)
    calc.conectar_fluxo("Transformador", "Final2", f_out2)
    
    # Execução
    calc.calcular_sistema()
    
    # Asserção (O que esperamos que aconteça)
    assert f_out1.emergia_total == 500.0
    assert f_out2.emergia_total == 500.0

def test_calculo_split():
    """Valida se a emergia é dividida proporcionalmente em caso de Split."""
    calc = CalculadoraEmergetica()
    
    # Setup: Processo configurado como e_coproduto=False (Split)
    p = Processo("Divisor", e_coproduto=False)
    calc.adicionar_processo(p)
    
    # Entrada de 1000 sej
    calc.conectar_fluxo("In", "Divisor", Fluxo("In", 100, 10))
    
    # Saídas com energias diferentes (proporção 80/20)
    out_80 = Fluxo("80%", energia_j=80)
    out_20 = Fluxo("20%", energia_j=20)
    calc.conectar_fluxo("Divisor", "Dest1", out_80)
    calc.conectar_fluxo("Divisor", "Dest2", out_20)
    
    calc.calcular_sistema()
    
    assert out_80.emergia_total == 800.0
    assert out_20.emergia_total == 200.0

def test_calculo_serie_longa():
    """Valida se a emergia flui corretamente através de 3 processos em série."""
    calc = CalculadoraEmergetica()
    
    # Fonte -> P1 -> P2 -> P3 -> Fim
    calc.adicionar_processo(Processo("Fonte"))
    calc.adicionar_processo(Processo("P1"))
    calc.adicionar_processo(Processo("P2"))
    calc.adicionar_processo(Processo("P3"))
    
    # Injeção de 5000 sej na fonte
    calc.conectar_fluxo("Fonte", "P1", Fluxo("Energia Primaria", 1000, 5.0))
    calc.conectar_fluxo("P1", "P2", Fluxo("Intermediario 1", 500))
    calc.conectar_fluxo("P2", "P3", Fluxo("Intermediario 2", 250))
    calc.conectar_fluxo("P3", "Final", Fluxo("Produto Final", 100))
    
    calc.calcular_sistema()
    
    # O produto final deve ter os mesmos 5000 sej iniciais (Total Inheritance)
    fluxo_final = calc.grafo.edges[("P3", "Final")]['fluxo']
    assert fluxo_final.emergia_total == 5000.0
    # A transformidade deve ter aumentado (5000 / 100 = 50)
    assert fluxo_final.transformidade == 50.0

def test_calculo_complexo_misto():
    """Testa um sistema com Split e Co-produto operando juntos."""
    calc = CalculadoraEmergetica()
    
    # P1 (Split) -> P2 (Co-produto)
    calc.adicionar_processo(Processo("P1", e_coproduto=False))
    calc.adicionar_processo(Processo("P2", e_coproduto=True))
    
    # Entrada de 1000 sej em P1
    calc.conectar_fluxo("Fonte", "P1", Fluxo("Sol", 1000, 1.0))
    
    # P1 divide a energia: 20% vai para P2, 80% vai para 'Perda'
    calc.conectar_fluxo("P1", "P2", Fluxo("ParteUtil", 200))
    calc.conectar_fluxo("P1", "Perda", Fluxo("Calor", 800))
    
    # P2 gera dois co-produtos a partir dos 20% (200 sej) que recebeu
    calc.conectar_fluxo("P2", "SaidaA", Fluxo("ProdA", 100))
    calc.conectar_fluxo("P2", "SaidaB", Fluxo("ProdB", 100))
    
    calc.calcular_sistema()
    
    # P2 recebeu 20% de 1000 = 200 sej. Como é co-produto, ambos saem com 200.
    f_a = calc.grafo.edges[("P2", "SaidaA")]['fluxo']
    f_b = calc.grafo.edges[("P2", "SaidaB")]['fluxo']
    assert f_a.emergia_total == 200.0
    assert f_b.emergia_total == 200.0