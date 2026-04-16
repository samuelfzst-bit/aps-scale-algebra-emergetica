# 🌍 SCALE - Simulador de Álgebra Emergética

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![CustomTkinter](https://img.shields.io/badge/GUI-CustomTkinter-darkgreen.svg)
![NetworkX](https://img.shields.io/badge/Grafos-NetworkX-orange.svg)

O **SCALE Python** é uma ferramenta computacional desenvolvida para automatizar e auditar cálculos de **Síntese Emergética** em Inventários de Ciclo de Vida (LCI). 

Baseado na metodologia proposta por *Marvuglia et al. (2013)* e fundamentado na teoria termodinâmica ecológica de *Howard T. Odum*, o software substitui planilhas manuais suscetíveis a erros por um motor algébrico rigoroso baseado em Teoria dos Grafos.

---

## ✨ Funcionalidades Principais

* **Motor de Cálculo em Grafos:** Utiliza ordenação topológica (*Topological Sort*) para garantir a precedência correta dos fluxos de energia.
* **Resolução Automática de Regras Emergéticas:** O sistema identifica autonomamente a tipologia do processo e aplica a regra físico-matemática correta:
  * **Co-produtos:** Aplica a regra de *Total Inheritance* (Herança Total).
  * **Splits:** Aplica a regra de Partilha Proporcional de emergia.
* **Validação Científica (Gatekeeper):** Trava de segurança que impede o cálculo se os recursos de entrada não estiverem em Joules (J), garantindo o rigor da Transformidade ($sej/J$).
* **Interface Gráfica (GUI) Moderna:** Dashboard interativo que suporta múltiplas análises simultâneas sem contaminação de memória.
* **Visualização Analítica:** Geração de gráficos de barras em tempo real para identificação visual de gargalos de impacto ambiental.
* **Auditoria e Exportação:** Geração de relatórios técnicos completos `.txt` com sumarização de emergia total do sistema.

---

## 🚀 Como Instalar e Executar

### Pré-requisitos
* Python 3.11 ou superior.
* Gerenciador de pacotes `pip`.

### Passo a Passo
1. Clone ou baixe este repositório para a sua máquina local.
2. Abra o terminal na pasta raiz do projeto.
3. (Opcional, mas recomendado) Crie e ative um ambiente virtual:
   ```bash
   python -m venv venv
   # No Windows:
   .\venv\Scripts\activate
   # No Linux/Mac:
   source venv/bin/activate