# Runbook de operação: sessao-com-prazo-mcp

Superfície operada: servidor MCP Streamable HTTP
(`src/sessao_com_prazo_mcp/http_server.py`) com governador de sessões
(`sessoes.py`), transporte stdio local opcional e demonstração
estática no GitHub Pages. Sessão vive na memória do processo:
reiniciar encerra todas as sessões, o que é seguro e declarado.
Nenhum dado de quem usa sai da máquina de quem opera o servidor.

Subir e conferir:

```bash
pip install .
SESSAO_COM_PRAZO_TETO=64 SESSAO_COM_PRAZO_OCIOSO_SEGUNDOS=300 sessao-com-prazo-mcp --porta 8765
```

Fora de loopback o servidor nem sobe sem `SESSAO_COM_PRAZO_TOKEN`,
`SESSAO_COM_PRAZO_ORIGENS` e `SESSAO_COM_PRAZO_HOSTS` definidos.
Saúde e ocupação: ferramenta MCP `saude_sessoes` e
`metricas_sessoes`, ou `GET /metricas` autenticado, com ativas,
teto, ocupação percentual, pico, criadas, expiradas, despejadas,
recusadas e encerradas. Auditoria do ciclo de vida:
`consultar_auditoria`, só com resumo SHA-256, nunca com o
identificador de sessão em claro.

## Sinais próprios deste servidor

- Ocupação encostando no teto: `metricas_sessoes` com ativas perto
  de `SESSAO_COM_PRAZO_TETO` (padrão 64, e 8 por cliente em
  `SESSAO_COM_PRAZO_TETO_CLIENTE`) e recusas subindo. Acima do teto
  o `initialize` responde HTTP 429 com `Retry-After`, nunca 5xx.
- Sessão que não expira: ativas não caem depois de
  `SESSAO_COM_PRAZO_OCIOSO_SEGUNDOS` (padrão 300) sem chamada, nem
  depois da vida máxima `SESSAO_COM_PRAZO_VIDA_MAXIMA_SEGUNDOS`
  (padrão 3600). A expiração é conferida em toda chamada e pela
  varredura de 15 segundos; se não cair, é defeito do governador,
  não ajuste de configuração.
- Despejo em excesso: despejadas subindo com a política
  `SESSAO_COM_PRAZO_POLITICA` de despejar a mais ociosa além de
  `SESSAO_COM_PRAZO_DESPEJO_OCIOSO_SEGUNDOS`. Cliente legítimo
  perdendo sessão no meio do trabalho é sinal de limiar curto
  demais ou de teto pequeno para a carga real.
- Recusa de porta: 401 ou 403 em cliente legítimo aponta token,
  `Origin` fora da lista fechada ou `Host` não conferido contra
  DNS rebinding. Erro de sessão é genérico de propósito, sem
  distinguir desconhecida de expirada e sem ecoar o identificador.
- Base do caso vencida: o workflow de frescor reprova quando a
  validade de `data/caso.json` (caso CVE-2026-59490) vence.
- Demonstração fora do ar: workflow de uptime de hora em hora
  falha e abre issue de alerta, que só fecha com recuperação
  verificada, nunca por silêncio.
- CI do HEAD: lint, tipos, Bandit, testes do governador, carga
  concorrente de `initialize` provando 200 dentro do teto e 429
  acima, orçamento de performance e axe reprovam antes de publicar.

## Incidentes e resposta

1. Teto saturado com recusas: confirmar em `metricas_sessoes` se
   é carga legítima ou cliente abrindo sessão sem encerrar com
   `DELETE /mcp`. Carga legítima: subir o teto por ambiente e
   reiniciar, registrando o novo valor. Cliente vazando sessão:
   encurtar a ociosidade ou trocar a política para despejar a
   mais ociosa, nunca desligar o teto.
2. Sessão vazando sem expirar: reproduzir com a suíte do
   governador antes de corrigir, porque é exatamente o defeito do
   caso de referência. Correção entra com teste que falhava.
3. Token vazado ou cliente indevido: trocar
   `SESSAO_COM_PRAZO_TOKEN`, reiniciar para encerrar todas as
   sessões e conferir `consultar_auditoria` no período. Suspeita
   de sessão indevida segue `INCIDENT-RESPONSE.md`.
4. Origem ou host legítimo recusado: conferir
   `SESSAO_COM_PRAZO_ORIGENS` e `SESSAO_COM_PRAZO_HOSTS` contra o
   cliente real. Nunca abrir a lista para qualquer origem.
5. Frescor vencido: reconferir o caso na fonte registrada em
   `data/caso.json`, atualizar a base com nova validade e publicar.
   Nunca só esticar a validade sem reconferir a fonte.
6. Demonstração fora do ar: confirmar no uptime e no Pages,
   republicar a versão anterior se a queda veio de um commit e
   conferir o console silencioso antes de fechar a issue.

## Alerta por taxa de queima

Objetivo de disponibilidade da demonstração: 99% das verificações
horárias no mês, orçamento de erro de 1%. A taxa de queima é a taxa
de erro observada dividida pela permitida, em janelas múltiplas
(Google SRE Workbook, capítulo 5), calculada por
`scripts/taxa_de_queima.py`:

| Queima | Janela longa | Janela curta | Ação |
|---|---|---|---|
| 6 ou mais | 24 h | 1 h | tratar como incidente e corrigir na mesma passada |
| 3 ou mais | 72 h | 6 h | abrir correção priorizada e acompanhar |
| 1 ou mais | 30 dias | 72 h | revisar o orçamento e a causa na rotação |

A janela longa prova o gasto relevante e a curta prova que ele
continua. Falha única do uptime já abre a issue; a queima decide a
urgência, não substitui o alerta. Para o servidor MCP em si, o SLO
é o de `docs/SLO.md`: `initialize` dentro do teto com p95 abaixo de
300 ms em loopback e 429 imediato acima do teto.

## Recuperação e rollback

Voltar é instalar a versão anterior do pacote ou do commit e subir
de novo, conforme `docs/ROLLBACK.md`, com RTO do mecanismo até 60
segundos exercitado pelo drill em `docs/DRILL-ROLLBACK.md` e no CI.
As variáveis de ambiente de teto, prazo, token, origens e hosts
continuam as mesmas. Depois de subir: `saude_sessoes` respondendo,
`initialize` dentro do teto com 200, acima do teto com 429 e
demonstração no ar com console silencioso. Só então fechar a issue
de alerta.

## Escalação e contato

Mantenedor do `sessao-com-prazo-mcp`: Manoel Victor Duarte. Sessão
recusada, despejada ou vazada em uso real entra como issue no
repositório com versão, sistema e o motivo devolvido pelo
governador, sem identificador de sessão, token nem conteúdo
sensível, conforme `SUPPORT.md`. Vulnerabilidade segue o relato
privado de `SECURITY.md` em
https://github.com/ManoelVictorD/sessao-com-prazo-mcp/security/advisories/new
com resposta inicial em até 7 dias; nunca issue pública com detalhe
explorável antes da correção. Incidente com suspeita de sessão
indevida escala direto para `INCIDENT-RESPONSE.md`, com troca do
token e reinício para encerrar todas as sessões.

## Postmortem sem culpa

Incidente fechado ganha registro curto neste repositório, em
`docs/`: linha do tempo, impacto em sessões recusadas, despejadas
ou vazadas, causa raiz, o que a detecção pegou e o que não pegou, e
correção com dono e prazo. Sem nome de culpado: o sistema é que
falhou. A lição vira critério ou teste quando couber, ligada ao
commit da correção.
