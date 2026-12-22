# SLO

- Initialize dentro do teto: alvo p95 abaixo de 300 ms em loopback.
- Acima do teto: 429 imediato com Retry-After, nunca fila sem limite nem 5xx.
- Expiração por ociosidade: conferida em toda chamada e por varredura de 15 segundos.
- Demonstração no Pages: disponibilidade do GitHub Pages, conferida pelo workflow de uptime.
- Base do caso dentro da validade: workflow de frescor falha quando vence.
- Rollback do servidor: RTO do mecanismo até 60 segundos, exercitado pelo drill em `docs/DRILL-ROLLBACK.md` e no CI.

## Alerta por taxa de queima

Objetivo de disponibilidade da demonstração: 99% das verificações horárias no mês, orçamento de erro de 1%. Queima de 6 ou mais em janela longa de 24 h com janela curta de 1 h é incidente; 3 ou mais pede investigação no mesmo dia. Taxa de queima calculada por `scripts/taxa_de_queima.py` a partir das verificações registradas.
