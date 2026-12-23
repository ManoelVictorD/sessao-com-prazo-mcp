# Produto: sessao-com-prazo-mcp

Para quem expõe servidor MCP Streamable HTTP para agente em produção e não quer sessão acumulando até derrubar o serviço. Dor real: os starters Streamable HTTP do Spring AI não limitavam sessões nem expiravam sessão ociosa, retendo sessão até reiniciar a aplicação, como no CVE-2026-59490 registrado em 17/12/2026. Diferente de servidor MCP de banco ou de arquivos: este governa o ciclo de vida da sessão.

## Jobs e métricas

Jobs-to-be-done: quando agentes abrem sessão o dia inteiro, quero teto, prazo e despejo auditado, para o servidor seguir de pé para quem está usando.

Métrica North Star: sessão ativa nunca passa do teto configurado, provado em carga concorrente no CI.

Métrica de guarda: sessão ociosa expira no prazo declarado e nenhum identificador vaza em métrica ou auditoria.

## Árvore de oportunidade e solução (OST)

Resultado desejado: servidor MCP Streamable HTTP de pé o dia inteiro sob agentes abrindo sessão. Oportunidades: sessão sem teto, sessão ociosa sem prazo e despejo sem auditoria. Soluções entregues: teto global e por cliente, expiração ociosa e absoluta, despejo auditado da sessão mais ociosa e métricas de sessão ativa. Experimento de validação: carga concorrente de initialize no CI provando que o teto segura.

## Classificação de Kano (hipótese, sem amostra)

Hipótese sem amostra coletada, a validar com quem opera: básico, teto e prazo que nunca falham; desempenho, métricas e auditoria sem identificador em claro; encantamento, despejo auditado em vez de recusa seca sob pressão. Nenhuma telemetria de uso é coletada, então a classificação não é medição.

### Tabela de Kano nas cinco classes

O parágrafo acima resume três itens; a tabela abaixo completa a
classificação nas cinco classes da baseline A158. A segunda classe
é chamada aqui de Unidimensional, sinônimo de Desempenho, nome usado
na A158 e no grupo A desta passada. Origem declarada: hipótese a
partir das funcionalidades reais documentadas no README e neste
arquivo, sem amostra de operadores, sem telemetria de uso e sem
nenhum coeficiente de satisfação ou de insatisfação inventado.
Regra de lançamento: funcionalidade Obrigatória incompleta reprova
o lançamento. Item Indiferente ou Reversa não entra no produto sem
justificativa registrada.

| Funcionalidade | Classe | Justificativa |
|---|---|---|
| Teto global e por cliente, com HTTP 429 e Retry-After acima do teto, sem criar vaga a mais | Obrigatória | É a correção direta do CVE-2026-59490; sem teto contado, sessão abandonada volta a acumular até derrubar o servidor. |
| Expiração por ociosidade e vida máxima absoluta, conferidas em toda chamada e por varredura periódica | Obrigatória | Prazo que só vale para sessão quieta não resolve sessão eterna com atividade constante; os dois prazos juntos fecham o vazamento. |
| Token obrigatório fora de loopback, Origin em lista fechada e Host conferido contra DNS rebinding | Obrigatória | Governar sessão em servidor aberto sem conferir a porta trocaria exaustão por abuso; sem token o servidor nem sobe fora de loopback. |
| Métricas de sessão ativa com ocupação, pico, criadas, expiradas, despejadas e recusadas | Unidimensional | Quanto mais fiel a ocupação, melhor o ajuste de teto e prazo; métrica atrasada ou parcial leva a teto errado na mesma medida. |
| Auditoria de criação, expiração, despejo, recusa e encerramento com resumo SHA-256, sem identificador em claro | Unidimensional | A utilidade cresce com a completude do rastro, desde que nenhum identificador vaze em métrica ou auditoria, como manda a métrica de guarda. |
| Despejo auditado da sessão mais ociosa além do limiar, em vez de recusa seca sob pressão | Atrativa | Sob pressão, quem opera espera recusa; despejar a mais ociosa com rastro mantém o serviço útil para quem está ativo. |
| Simulação determinística de carga e prova concorrente de initialize no CI, com 200 dentro do teto e 429 acima | Atrativa | Mostra o teto segurando antes da produção, coisa que starter comum promete sem provar. |
| Transporte stdio local opcional | Indiferente | Para quem expõe Streamable HTTP em produção, o stdio local não muda a operação; ele só serve ao uso em máquina de desenvolvimento. |
| Ferramentas de contexto do caso de referência, como explicar_caso e consultar_valor_publico | Indiferente | Explicam a origem do desenho, mas não governam sessão nenhuma; quem opera pode nunca chamá-las. |
| Mostrar o identificador de sessão em claro em métrica e auditoria para facilitar depuração | Reversa | Facilitaria depurar ao custo de vazar credencial de sessão em log e painel; a recusa desse atalho é decisão registrada do produto. |
