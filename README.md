# Modelagem de Desempenho de uma Plataforma IoT baseada em Fog Computing

Trabalho final da disciplina **Avaliação de Desempenho Computacional** — Ciência da Computação, Universidade Estadual do Ceará (UECE), 2026.2.

O projeto modela uma plataforma IoT com 10 nós Fog, um servidor Cloud e um servidor A&F como **rede de filas aberta**, e avalia o seu desempenho com o **LINE Solver**, comparando a análise aproximada (MVA-QNA) com a simulação de eventos discretos (LDES).

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![LINE Solver](https://img.shields.io/badge/LINE%20Solver-line--solver-informational)

---

## Visão geral

| Questão | Descrição |
|---|---|
| **Q1** | Uma classe de requisições (C1). Filas M/M/1 nos nós Fog e M/M/∞ no Cloud e no A&F. |
| **Q2** | Extensão para três classes (C1, C2, C3), com fluxos adicionais e taxas de serviço próprias. |

Métricas avaliadas em função da taxa externa total de chegada **γ**:

- **L** — número médio de requisições no sistema;
- **L_fog** — número médio de requisições nos nós Fog;
- **T** — tempo médio no sistema, obtido pela Lei de Little (T = L / γ).

## Modelo

```mermaid
flowchart LR
    S([Chegadas externas]) -->|γᵢ| F["Fog 1 … Fog 10<br/>(M/M/1)"]
    F -->|"p = 0,5"| A["A&F<br/>(M/M/∞)"]
    F -->|"1 − p = 0,5"| C["Cloud<br/>(M/M/∞)"]
    C -->|"q = 0,05 por Fog"| F
    C -->|"1 − 10q = 0,5"| A
    A --> E([Saída])
```

**Parâmetros adotados**

| Parâmetro | Valor |
|---|---|
| Nós Fog | 10 |
| Taxa externa por Fog (C1) | x = 1, …, 10 → γ = 10x (10 a 100) |
| Taxas de serviço Fog (C1) | 25, 26, 25, 24, 26, 27, 25, 25, 24, 26 |
| Taxa de serviço Cloud e A&F | 200 |
| Fog → A&F / Fog → Cloud | 0,5 / 0,5 |
| Cloud → cada Fog | 0,05 (restante, 0,5, segue para A&F) |
| Q2 — C2 | 2 fluxos de λ = 5 (Fog 1 e Fog 2), μ = 40 |
| Q2 — C3 | 2 fluxos de λ = 4 (Fog 3 e Fog 4), μ = 50 |

Na Q2, γ_total = 10x + 18, variando de 28 a 118.

## Métodos de avaliação

- **MVA-QNA** — Mean Value Analysis com *Queueing Network Analyzer*, aproximação analítica de dois momentos para redes abertas.
- **LDES** — simulação de eventos discretos do LINE, com descarte de aquecimento (MSER-5) e intervalos de confiança (OBM).

O script calcula as métricas somando o `QLen` por estação (Fog, Cloud e A&F; Source e Sink são excluídos) e reporta a diferença relativa entre MVA-QNA e LDES.

## Estrutura do repositório

```text
.
├── trab_final.py        # Modelos Q1/Q2, MVA-QNA, LDES e geração de gráficos
├── doc/
│   └── Relatorio.pdf    # Relatório completo: equações de tráfego, tabelas e discussão
├── graficos/            # Curvas de L, L_fog e T (Q1 e Q2)
└── README.md
```

## Instalação

Requer **Python 3.11 ou superior**.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows (PowerShell): .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install line-solver pandas matplotlib numpy
```

## Uso

```bash
# Q1 e Q2, com os parâmetros padrão
python trab_final.py

# Reprodutibilidade explícita
python trab_final.py --samples 1000000 --seed 20261128

# Apenas uma questão
python trab_final.py --scenario q1
python trab_final.py --scenario q2

# Teste rápido
python trab_final.py --samples 100000
```

| Opção | Padrão | Descrição |
|---|---|---|
| `--scenario` | `all` | `q1`, `q2` ou `all`. |
| `--samples` | `1000000` | Amostras do LDES por cenário (mínimo de 5.000). |
| `--seed` | `20261128` | Semente aleatória inicial. |
| `--output` | `resultados_trabalho_final` | Pasta de saída. |

**Saídas** (na pasta `--output`):

- `qN_resultados_LINE.csv` — comparação MVA-QNA × LDES por cenário;
- `qN_mva_detalhe_xNN.csv` e `qN_ldes_detalhe_xNN.csv` — tabelas por estação e classe;
- `qN_{l,lfog,t}_vs_gamma.png` — curvas das métricas;
- `resultados_completos_LINE.csv` — consolidado de Q1 e Q2.

## Resultados de referência

Os valores abaixo vêm das equações de tráfego da Q1 (solução analítica fechada, descrita no relatório).

| γ | L_fog | L | T |
|---:|---:|---:|---:|
| 10 | 0,5571 | 0,6404 | 0,06404 |
| 50 | 3,5861 | 4,0028 | 0,08006 |
| 100 | 11,2049 | 12,0383 | 0,12038 |

No maior cenário da Q1 a utilização máxima de um nó Fog é ρ = 0,5556, e na Q2 ρ ≈ 0,672. Ambos os modelos permanecem estáveis em todos os cenários.

| | L | L_fog | T |
|---|---|---|---|
| **Q1** | ![Q1 L](graficos/Q1_L_vs_gamma.png) | ![Q1 L_fog](graficos/Q1_Lfog_vs_gamma.png) | ![Q1 T](graficos/Q1_T_vs_gamma.png) |
| **Q2** | ![Q2 L](graficos/Q2_L_vs_gamma.png) | ![Q2 L_fog](graficos/Q2_Lfog_vs_gamma.png) | ![Q2 T](graficos/Q2_T_vs_gamma.png) |

> **Nota importante.** Os gráficos em `graficos/` e as tabelas de referência do relatório comparam uma **solução analítica** (Q1) ou **aproximação M/G/1** (Q2) com uma **simulação independente**. Eles **não** são a saída do LINE Solver. Os resultados efetivos de MVA-QNA e LDES são gerados ao executar `trab_final.py`.

## Referências

- TANG, S. Performance modeling and optimization for a fog-based IoT platform. *IoT*, v. 4, n. 2, p. 183–201, 2023.
- MENASCÉ, D. A.; ALMEIDA, V. A. F.; DOWDY, L. W. *Capacity Planning and Performance Modeling: From Mainframes to Client-Server Systems*. Prentice-Hall, 1994.
- LINE Solver — [pacote Python no PyPI](https://pypi.org/project/line-solver/) e [manual do usuário (Python)](https://line-solver.sourceforge.net/doc/LINE-user-python.pdf).

## Autoria

**Aluno:** João Lucas Simões Rocha da Silveira

**Professor:** Prof. José Everardo Bessa Maia

**Disciplina:** Avaliação de Desempenho Computacional — UECE, 2026.2