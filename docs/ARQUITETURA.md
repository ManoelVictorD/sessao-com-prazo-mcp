# Arquitetura: sessao-com-prazo-mcp

```text
cliente MCP (agente)
  | POST /mcp Streamable HTTP, ou stdio local
http_server.py: autenticação, Origin, Host, corpo, JSON-RPC, sessão
sessoes.py: governador com teto, ociosidade, vida máxima, despejo, métrica
tools.py: ferramentas, rate limit, auditoria, resposta JSON
server.py: ferramentas MCP por stdio e partida HTTP
auditoria.py: veredito e resumo SHA-256, arquivo opcional 0600
caso.py: base versionada do caso e valores públicos
```

Decisões: sessão vive na memória do processo e morre no reinício, falhando fechado; relógio injetável no governador para teste determinístico de prazo; trava única protege teto sob concorrência; erro de sessão é genérico; token só por ambiente. Base do caso versionada em `data/caso.json`, sincronizada para pacote e demonstração por script conferido no CI.
