# ADR 0001: sessão com teto e prazo por construção

Contexto: confiar no padrão da biblioteca é a falha do caso CVE-2026-59490. Sem teto e sem expiração, sessão abandonada acumula até esgotar recurso. Despejar sem critério derruba quem está usando.

Decisão: governador único com teto global e por cliente, expiração por ociosidade, vida máxima absoluta e política declarada de recusa ou despejo auditado da mais ociosa. Sessão em memória, relógio injetável, trava sob concorrência, erro genérico e auditoria sem identificador em claro.

Consequência: acima do teto o cliente recebe 429 e tenta depois, ou perde a sessão mais ociosa com registro. Em troca, o limite é provado em carga no CI e nenhuma sessão fica retida até reiniciar.
