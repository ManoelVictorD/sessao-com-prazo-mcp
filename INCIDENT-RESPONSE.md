# Resposta a incidente: sessao-com-prazo-mcp

## Cenário exercitado número 1: initialize em massa

Tentativas acima do teto recebem 429 e viram evento de recusa auditado, sem identificador em claro. Resposta: conferir métricas e auditoria, identificar o cliente pela origem no seu proxy, decidir entre bloquear a origem, baixar o teto por cliente ou trocar a política para despejo da mais ociosa.

## Se o token vazar

1. Pare o servidor ou rotacione `SESSAO_COM_PRAZO_TOKEN` na hora.
2. Reinicie o processo: todas as sessões em memória morrem juntas.
3. Confira a auditoria por horário e resumo, sem colar segredo em relato.
4. Abra relato privado conforme `SECURITY.md`, sem conteúdo sensível.

## Se a demonstração cair

Workflow de uptime abre issue de alerta. Recuperação só fecha com Pages respondendo 200 e título conferido, nunca por silêncio.
