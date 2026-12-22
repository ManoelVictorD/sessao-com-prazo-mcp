# Testes adversariais de IA

Superfície: agente chamando ferramenta e conteúdo voltando para o modelo.

- Injeção pedindo ampliar o teto: chave fora do conjunto fechado, recusada como dado.
- Pedido de identificador de sessão alheia: métrica e auditoria só têm agregado e resumo.
- Travessia e chave inventada: recusadas na forma.
- Abuso de volume: teto de sessões, teto por cliente, corpo com teto e limite de chamadas por ferramenta.
- Initialize em massa concorrente: o teto segura, excesso recebe 429.

Fixtures em `tests/fixtures-adversarial-ia.json`, gate em `scripts/ia_adversarial_check.py` e workflow agendado.
