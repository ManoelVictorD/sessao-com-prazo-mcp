# Operar a catraca de sessões

Este servidor MCP existe por um motivo estreito: nenhuma sessão vive
para sempre nem entra sem vaga. Quem opera lê primeiro o sintoma na
tabela abaixo e só depois mexe em configuração. Ajustar teto sem olhar
a métrica esconde vazamento de sessão de cliente mal comportado.

| Sintoma | Primeira conferência | Leitura provável |
|---|---|---|
| Cliente novo recebe 429 | `metricas_sessoes`: ativas, teto e recusadas | Teto cheio ou cliente abrindo sessão sem encerrar |
| Ativas não caem no fim do expediente | Tempo desde a última chamada de cada cliente | Ociosidade longa demais ou varredura parada |
| Cliente perde a sessão trabalhando | Contador de despejadas e política vigente | Limiar de despejo curto para o ritmo real |
| 401 ou 403 em cliente conhecido | Token, `Origin` e `Host` da requisição | Porta conferida recusando, não defeito do governador |
| Demonstração fora do ar | Workflow de uptime e última issue de alerta | Pages, não o servidor MCP |

## Subida e publicação

Instalação local com `pip install .` e partida com
`sessao-com-prazo-mcp --porta 8765`. Os padrões nascem contados: 64
sessões no total, 8 por cliente, 300 segundos de ociosidade e 3600
segundos de vida máxima, todos ajustáveis por ambiente com o prefixo
`SESSAO_COM_PRAZO_`. Fora de loopback a partida é recusada sem token,
origens e hosts declarados; essa recusa é o comportamento certo e não
deve ser contornada para "testar rápido" em rede aberta. A demonstração
estática publica pelo workflow de Pages a partir de `docs/`, separada
do processo que guarda sessões.

## Saúde: os números que importam

A ferramenta `saude_sessoes` responde se o governador está de pé; o
quadro completo vem de `metricas_sessoes` ou de `GET /metricas`
autenticado: ativas, ocupação percentual, pico desde a partida,
criadas, expiradas, despejadas, recusadas e encerradas. Saúde boa é
ocupação longe do teto em horário normal, expiradas acompanhando o fim
do uso e recusadas perto de zero. O histórico de `consultar_auditoria`
mostra criação, expiração, despejo e encerramento só com resumo
SHA-256 do identificador, porque log de operação não é lugar de
identificador de sessão em claro. A base do caso CVE-2026-59490 em
`data/caso.json` tem validade própria e o workflow de frescor reprova
quando ela vence, pedindo reconferência da fonte.

## Diagnóstico de incidente

Teto saturado: separe carga legítima de cliente vazando sessão. Carga
legítima pede teto maior por ambiente, registrado com o pico observado.
Cliente vazando pede correção no cliente para encerrar com
`DELETE /mcp`; subir o teto só adia o estouro. Sessão que não expira
depois da ociosidade e da vida máxima é defeito: reproduza com
`simular_carga_sessoes`, que exercita o governador sem rede, e abra
issue com os contadores antes e depois. Despejo em excesso costuma ser
limiar curto: compare o intervalo típico entre chamadas do cliente com
`SESSAO_COM_PRAZO_DESPEJO_OCIOSO_SEGUNDOS` antes de trocar a política
para recusar. Recusa de porta se diagnostica pelo cabeçalho, nunca
desligando a conferência de `Origin` e `Host`, que é a proteção contra
DNS rebinding.

## Rollback

Não há banco nem estado persistido: sessão vive na memória e reiniciar
encerra todas, o que os clientes tratam abrindo sessão nova. Voltar
versão é publicar a tag anterior do pacote e reiniciar o processo com
a mesma configuração de ambiente; a demonstração volta pelo workflow de
Pages da tag anterior. O drill em `docs/DRILL-ROLLBACK.md` exercita
esse caminho e mede o tempo de retorno. Depois do rollback, confira
`saude_sessoes`, abra uma sessão de teste até o `DELETE /mcp` e anote
causa, versão defeituosa e versão restaurada no CHANGELOG antes de
tentar a correção de novo.

## Escalação e contatos

Falha de segurança, como sessão aceita sem token ou identificador em
claro em log, segue o canal privado descrito em `SECURITY.md`, nunca
issue pública com detalhe explorável. Defeito funcional vai para issue
com os contadores de `metricas_sessoes`, a configuração de tetos e
prazos sem o token, e o passo que reproduz. O mantenedor é o dono do
repositório e decide teto, política de despejo e prazo; quem opera não
altera padrão em produção sem registrar o motivo. Alerta de uptime só
fecha com recuperação verificada na demonstração, nunca por silêncio.
