# TRABALHO FINAL - AVALIACAO DE DESEMPENHO COMPUTACIONAL - UECE 2026.2

## ARQUIVOS
- Trabalho_Final_Avaliacao_Desempenho_UECE.docx: relatorio com modelagem,
  formulas, hipoteses, tabelas, graficos, interpretacoes e codigo completo.
- trab_final_line_solver.py: script executavel que implementa a rede no LINE Solver,
  calcula MVA-QNA e executa a simulacao LDES.
- dados_referencia/: resultados analiticos e de simulacao independente usados
  como referencias de verificacao, identificados no relatorio.
- graficos/: figuras das curvas L, L_fog e T para Q1 e Q2.

## COMO EXECUTAR O LINE SOLVER
1. Use Python 3.11 ou superior.
2. Instale as dependencias:
   python -m pip install line-solver pandas matplotlib numpy
3. Execute no diretorio onde esta o script:
   python trab_final_line_solver.py --samples 1000000 --seed 20261128
4. Para executar apenas uma questao:
   python trab_final_line_solver.py --scenario q1
   python trab_final_line_solver.py --scenario q2

## OBSERVACOES IMPORTANTES
- O PDF recebido contem somente uma pagina do enunciado; a folha suplementar
  mencionada nao foi anexada.
- A posicao dos novos fluxos C2 e C3 nao e especificada no enunciado. O relatorio
  explicita a hipotese usada: C2 entra em Fog_1 e Fog_2; C3 em Fog_3 e Fog_4.
- O vetor individual de taxas de servico Fog foi adotado a partir da configuracao
  numerica do artigo de Tang (2023), pois o enunciado informa apenas o intervalo.
- As tabelas de referencia no DOCX nao sao resultados do LINE. A execucao do
  script no ambiente com LINE Solver instalado e necessaria para gerar as saidas
  efetivas MVA-QNA e LDES que devem ser comparadas e, se necessario, substituir
  as tabelas e curvas de referencia antes da entrega.
