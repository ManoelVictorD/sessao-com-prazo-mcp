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

## Comunicacao de incidente com dado pessoal (ESP-13, 2026-12-23)

Criterio do catalogo inserido em 2026-12-22. Fonte: LGPD, Lei
13.709/2018, artigo 48, e Resolucao CD/ANPD 15/2024.

1. Ao conhecer incidente de seguranca, avaliar na mesma passada se ha
   dado pessoal envolvido e risco ou dano relevante aos titulares.
   Neste produto: nenhum conteudo de arquivo guardado; auditoria opcional guarda veredito e resumo do caminho.
2. Se o criterio legal se aplicar, comunicar a ANPD e os titulares em
   ate tres dias uteis do conhecimento, com a natureza dos dados, os
   titulares afetados, as medidas adotadas e o canal de contato;
   complemento fundamentado entra depois, sem esperar o fechamento.
3. Registrar todo incidente, comunicado ou nao, com data, avaliacao,
   decisao e prova, e guardar o registro por no minimo cinco anos.
4. Sem dado pessoal envolvido, o registro declara isso com a prova da
   avaliacao, em vez de silenciar o incidente.
