# Modelo de ameaças: sessao-com-prazo-mcp

Caso de referência: CVE-2026-59490, Spring AI, registrado em 17/12/2026, base versionada 2026.12.22 válida até 21/01/2027 em `data/caso.json`. Os starters Streamable HTTP não limitavam sessões nem expiravam sessão ociosa, retendo sessão até reiniciar.

## Ativos e fronteiras

Ativo principal: disponibilidade do servidor MCP para agentes legítimos. Ativos secundários: identificador de sessão, token Bearer do dono e integridade da auditoria. Fronteira de confiança: tudo que chega em `POST /mcp` é entrada não confiável, inclusive argumento de ferramenta vindo de agente com IA Aplicada. O dono configura teto, prazos, token, origens e hosts por ambiente.

| Ameaça | Controle | Teste |
|---|---|---|
| Initialize em massa esgota memória e derruba o servidor | teto global configurável, recusa 429 com Retry-After, nenhuma vaga a mais | carga concorrente HTTP e simulação de 500 contra 64 |
| Um cliente só lota todas as vagas | teto por cliente | teste do governador por cliente |
| Sessão abandonada fica retida até reiniciar | expiração por ociosidade em toda chamada e varredura periódica | relógio injetado, expiração libera vaga |
| Sessão ativa para sempre renova o prazo | vida máxima absoluta | atividade constante até vencer |
| Despejo derruba sessão ativa ou some sem rastro | despejo só da mais ociosa além do limiar, evento auditado | despejo auditado e recusa com sessão ativa |
| Adivinhar ou reutilizar sessão alheia | identificador aleatório de 32 bytes, erro genérico sem eco, sem distinguir desconhecida de expirada | sessão falsa e ausente no HTTP real |
| Vazamento de sessão em log, métrica ou auditoria | só resumo SHA-256, log de acesso desligado, métrica agregada | auditoria e eventos sem identificador em claro |
| DNS rebinding e origem maliciosa no navegador | Host conferido, Origin em lista fechada, sem CORS permissivo | origem e host recusados no HTTP real |
| Servidor exposto sem autenticação | token Bearer em tempo constante, obrigatório fora de loopback | construção fora de loopback sem token falha |
| Corpo gigante ou tipo errado trava o processo | teto de 65536 bytes, Content-Type conferido, JSON-RPC validado | corpo e tipo recusados no HTTP real |
| Injeção de instrução em argumento de ferramenta | chave pública em conjunto fechado, argumento é dado, resultado é dado | fixtures adversariais de IA |
| Segredo no repositório ou na resposta | token só por ambiente, Gitleaks, secret scanning e push protection | CI e settings relidos |

## Fora de escopo declarado

OAuth completo, sessão compartilhada entre réplicas e fluxo GET de eventos do servidor ficam fora, registrados no README como limite honesto. Sessão em memória morre no reinício, o que falha fechado.

Canário de detecção (A49): https://x3vrdss098am5uhq2s7oov596.canarytokens.com/ plantado em 22/12/2026. Se esta URL for acessada, o mantenedor é alertado. Não acesse.
