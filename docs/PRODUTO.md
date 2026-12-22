# Produto: sessao-com-prazo-mcp

Para quem expõe servidor MCP Streamable HTTP para agente em produção e não quer sessão acumulando até derrubar o serviço. Dor real: os starters Streamable HTTP do Spring AI não limitavam sessões nem expiravam sessão ociosa, retendo sessão até reiniciar a aplicação, como no CVE-2026-59490 registrado em 17/12/2026. Diferente de servidor MCP de banco ou de arquivos: este governa o ciclo de vida da sessão.

## Jobs e métricas

Jobs-to-be-done: quando agentes abrem sessão o dia inteiro, quero teto, prazo e despejo auditado, para o servidor seguir de pé para quem está usando.

Métrica North Star: sessão ativa nunca passa do teto configurado, provado em carga concorrente no CI.

Métrica de guarda: sessão ociosa expira no prazo declarado e nenhum identificador vaza em métrica ou auditoria.
