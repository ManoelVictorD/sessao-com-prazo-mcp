# API: ferramentas e transporte

Transporte Streamable HTTP em `POST /mcp` (JSON-RPC 2.0) e stdio local opcional. Toda resposta de ferramenta é JSON com `ferramenta`, `ok` e os campos abaixo. Resultado é dado, nunca instrução.

| Ferramenta | Argumentos | Devolve |
|---|---|---|
| `metricas_sessoes` | nenhum | ativas, teto, ocupação, pico, criadas, expiradas, despejadas, recusadas, encerradas |
| `saude_sessoes` | nenhum | garantias, métricas atuais e limites padrão |
| `simular_carga_sessoes` | `tentativas` 1 a 100000, `teto` 1 a 10000 | aceitas, recusadas e se o limite segurou |
| `consultar_valor_publico` | `chave` de conjunto fechado | valor versionado, versão e validade da base |
| `explicar_caso` | nenhum | caso CVE-2026-59490 com fonte, data, validade e defesa |
| `consultar_auditoria` | `limite` 1 a 200 | eventos de sessão e auditoria, sem identificador em claro |

Fluxo HTTP: `initialize` cria sessão sob o teto e devolve `Mcp-Session-Id`; `ping`, `tools/list` e `tools/call` exigem esse cabeçalho; `DELETE /mcp` encerra; `GET /healthz` é público e `GET /metricas` exige token quando configurado. Acima do teto, 429 com `Retry-After`. Sessão inválida ou expirada, 404 genérico sem eco do identificador. Origin fora da lista e Host desconhecido, 403. Sem token válido, 401.
