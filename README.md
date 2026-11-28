# Trabalho Final — Avaliação de Desempenho Computacional | UECE 2026.2

Projeto desenvolvido como trabalho final da disciplina **Avaliação de Desempenho Computacional**, do curso de Ciência da Computação da Universidade Estadual do Ceará (UECE), ministrada pelo professor JEB Maia.

O objetivo é modelar e avaliar o desempenho de uma **plataforma IoT baseada em Fog Computing**, utilizando técnicas de Teoria das Filas, redes de filas abertas, análise aproximada e simulação de eventos discretos por meio da biblioteca **LINE Solver**.

## Objetivos

O projeto contempla duas questões principais:

- **Q1 — Modelo com uma classe:** análise de uma plataforma IoT composta por 10 nós Fog, um servidor Cloud e um servidor A&F, utilizando filas M/M/1 para os nós Fog e M/M/∞ para os servidores Cloud e A&F.
- **Q2 — Modelo com três classes:** extensão do modelo original para contemplar três classes de requisições, permitindo analisar o comportamento do sistema com diferentes fluxos de chegada e taxas de serviço.

Para ambas as questões, são avaliadas as seguintes métricas de desempenho:

- **L:** número médio de requisições no sistema.
- **L_fog:** número médio de requisições nos nós Fog.
- **T:** tempo médio de permanência das requisições no sistema.

Os resultados são analisados em função da taxa total de chegada externa (\(\gamma\)).

## Tecnologias e bibliotecas

- **Python 3.11 ou superior:** linguagem de programação utilizada.
- **LINE Solver 3.0.9:** modelagem, análise de desempenho e simulação de redes de filas.
- **NumPy:** operações matemáticas e manipulação de dados numéricos.
- **Pandas:** organização, processamento e exportação dos resultados.
- **Matplotlib:** geração dos gráficos de desempenho.

## Estrutura do projeto

```text
computer-performance-evaluation-TF/
│
├── Trabalho_Final_Avaliacao_Desempenho_UECE.docx
│
├── trab_final_line_solver.py
│
├── dados_referencia/
│   ├── ...
│
├── graficos/
│   ├── ...
│
└── README.md
```

### Descrição dos arquivos

| Arquivo / Diretório | Descrição |
|---|---|
| `Trabalho_Final_Avaliacao_Desempenho_UECE.docx` | Relatório do trabalho, contendo modelagem matemática, fórmulas, hipóteses, tabelas, gráficos, interpretações e código. |
| `trab_final_line_solver.py` | Script Python responsável pela implementação dos modelos, análise MVA-QNA e simulação LDES. |
| `dados_referencia/` | Resultados analíticos e de simulação independente utilizados como referências de verificação. |
| `graficos/` | Gráficos das métricas L, L_fog e T para as questões Q1 e Q2. |

## Instalação e configuração

### 1. Pré-requisitos

Certifique-se de possuir Python 3.11 ou superior instalado.

Recomenda-se utilizar um ambiente virtual para isolar as dependências do projeto.

### 2. Criar e ativar o ambiente virtual

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar as dependências

```bash
python -m pip install --upgrade pip
python -m pip install line-solver pandas matplotlib numpy
```

### 4. Verificar a instalação do LINE Solver

```bash
python -c "import line_solver; print(line_solver.__version__)"
```

Caso necessário, consulte também os recursos de instalação disponibilizados pela biblioteca LINE Solver.

## Execução do projeto

Execute os comandos a partir do diretório raiz do projeto, onde está localizado o script `trab_final_line_solver.py`.

### Executar as duas questões

```bash
python trab_final_line_solver.py --samples 1000000 --seed 20261128
```

Essa execução configura:

- 1.000.000 de amostras para cada cenário de simulação;
- semente aleatória 20261128, para permitir a reprodutibilidade;
- execução das análises das questões Q1 e Q2;
- geração dos resultados e gráficos na pasta de saída.

### Executar somente a Q1

```bash
python trab_final_line_solver.py --scenario q1
```

### Executar somente a Q2

```bash
python trab_final_line_solver.py --scenario q2
```

### Personalizar a quantidade de amostras

```bash
python trab_final_line_solver.py --samples 500000 --seed 12345
```

Aumentar a quantidade de amostras pode melhorar a precisão estatística da simulação, embora também aumente o tempo de execução.

## Métodos de avaliação

O projeto utiliza dois métodos disponibilizados pelo LINE Solver:

### 1. MVA-QNA

O método **Mean Value Analysis (MVA)**, utilizando a abordagem **Queueing Network Analyzer (QNA)**, é empregado para obter estimativas analíticas das métricas de desempenho da rede.

### 2. LDES

O método **LINE Discrete Event Simulation (LDES)** utiliza simulação de eventos discretos para avaliar o comportamento do sistema ao longo do tempo.

A comparação entre os resultados analíticos e simulados permite avaliar a consistência das estimativas e identificar possíveis diferenças decorrentes das aproximações matemáticas e da variabilidade estatística da simulação.

## Observações metodológicas e hipóteses

Algumas decisões foram necessárias para complementar as informações disponíveis no enunciado:

1. **Material suplementar:** o documento recebido contém somente uma página do enunciado. A folha suplementar mencionada pelo professor não foi disponibilizada.

2. **Distribuição dos fluxos adicionais da Q2:** como o enunciado não especifica em quais nós Fog devem entrar os novos fluxos, foi adotada a seguinte hipótese:
   - Classe C2: dois fluxos externos direcionados a Fog_1 e Fog_2.
   - Classe C3: dois fluxos externos direcionados a Fog_3 e Fog_4.

3. **Taxas de serviço Fog:** o enunciado apresenta um intervalo de valores, mas não especifica individualmente a taxa de cada nó. Por isso, foi adotado o vetor de taxas utilizado na configuração numérica do artigo de Tang (2023).

4. **Resultados de referência:** as tabelas e os gráficos de referência incluídos no relatório não devem ser confundidos com resultados efetivamente produzidos pelo LINE Solver. A execução do script no ambiente configurado é necessária para obter as saídas efetivas de MVA-QNA e LDES.

Essas hipóteses devem ser consideradas na interpretação dos resultados.

## Referências bibliográficas

- TANG, Shensheng. Performance modeling and optimization for a fog-based IoT platform. *IoT*, v. 4, n. 2, p. 183–201, 2023.
- MENASCÉ, Daniel A.; ALMEIDA, Virgilio AF; DOWDY, Larry W. *Capacity Planning and Performance Modeling: From Mainframes to Client-Server Systems*. Prentice-Hall, 1994.
- LINE Solver. Documentação oficial da biblioteca Python: [Clique aqui](https://line-solver.sourceforge.net/doc/LINE-user-python.pdf)

---

**Disciplina:** Avaliação de Desempenho Computacional  
**Instituição:** Universidade Estadual do Ceará (UECE)  
**Semestre:** 2026.2  
**Professor:** JEB Maia