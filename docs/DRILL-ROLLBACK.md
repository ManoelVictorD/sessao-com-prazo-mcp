# Drill de rollback exercitado (ESP-10)

Exercício real, não só procedimento escrito: o servidor MCP real sobe
em loopback como versão anterior saudável, provada pelo `/healthz`
respondendo 200. Uma versão defeituosa é publicada por cima
(processo que responde 500 no `/healthz`), o health-check reprova a
versão defeituosa, o rollback republica a versão anterior e a saúde
é verificada de novo. O RTO é medido em segundos, da detecção da
falha até o `/healthz` saudável.

Script reproduzível: `python scripts/drill_rollback.py` (dependências
de `requirements.txt` instaladas). O mesmo script roda no CI em todo
push e pull request (job `drill-rollback` em
`.github/workflows/ci.yml`) e reprova o CI se a detecção ou o
rollback falharem.

Limite honesto: o drill mede o mecanismo de retorno do servidor
local. No incidente real somam-se o tempo de o operador perceber e
decidir, que é humano e não deste repositório; o procedimento
completo está em `docs/ROLLBACK.md` e o alvo de RTO do mecanismo
está em `docs/SLO.md`.

## Execução registrada em 22/12/2026, 13:49 (America/Sao_Paulo)

```text
deploy da versao anterior: saudavel (/healthz 200)
falha injetada detectada: health-check reprovou a versao defeituosa
rollback concluido: /healthz saudavel de novo
RTO_SEGUNDOS: 1.040
RESULTADO: PASSA
```

Resultado: PASSA, RTO medido de 1,040 segundos, dentro do alvo de
até 60 segundos para o mecanismo de rollback declarado no SLO.
