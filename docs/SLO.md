# SLO

- Initialize dentro do teto: alvo p95 abaixo de 300 ms em loopback.
- Acima do teto: 429 imediato com Retry-After, nunca fila sem limite nem 5xx.
- Expiração por ociosidade: conferida em toda chamada e por varredura de 15 segundos.
- Demonstração no Pages: disponibilidade do GitHub Pages, conferida pelo workflow de uptime.
- Base do caso dentro da validade: workflow de frescor falha quando vence.
- Rollback do servidor: RTO do mecanismo até 60 segundos, exercitado pelo drill em `docs/DRILL-ROLLBACK.md` e no CI.

## Alerta por taxa de queima

Objetivo de disponibilidade da demonstração: 99% das verificações horárias no mês, orçamento de erro de 1%. Queima de 6 ou mais em janela longa de 24 h com janela curta de 1 h é incidente; 3 ou mais pede investigação no mesmo dia. Taxa de queima calculada por `scripts/taxa_de_queima.py` a partir das verificações registradas.

## Caixa-preta combinada à caixa-branca: 31/12/2026 (ESP-10)

Inventário sintoma externo e sinal interno correspondente, na
leitura do capítulo Monitoring Distributed Systems do Google SRE
Book. Sintoma de fora: `/healthz` sem resposta ou sessão nova
recusada com 429. Causa por dentro: `/metricas` e a ferramenta
`metricas_sessoes` mostram ativas, teto, ocupação, expirações,
despejos e recusas, e os eventos do governador nomeiam o motivo de
cada expiração e recusa sem identificador em claro. Chamado
imediato só para sintoma ativo que atinge quem usa: healthz fora do
ar ou recusa por teto com ocupação no limite. Detalhe interno sem
sintoma, como expiração por ociosidade dentro do prazo, fica em
métrica e evento para investigação, sem chamado. Prova executável:
`tests/test_esp_2026_12_31.py` induz a expiração e confere o mesmo
fato nas métricas e no evento.

## Quando chamar uma pessoa (ESP-20, 2027-01-01)

O chamado exige sintoma com dono e saida: agente legitimo recusado em serie ou healthz sem resposta, acao disponivel na hora (subir o teto com criterio, drenar sessao presa ou reiniciar o servidor) e impacto percebido por quem chama a ferramenta. Expiracao normal por ociosidade e despejo dentro da politica ficam em metrica e auditoria, sem chamado.
