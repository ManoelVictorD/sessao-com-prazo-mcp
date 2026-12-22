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

## Matriz do catálogo A57 a A64

Cobertura declarada por item do catálogo e por superfície, sem declarar
cobertura absoluta. Superfícies reais deste projeto: servidor MCP Streamable
HTTP (`POST /mcp`, `DELETE /mcp`, `GET /healthz`, `GET /metricas`),
transporte stdio local, demonstração estática no GitHub Pages e base
versionada do caso em `data/caso.json`. Não há banco de dados, conta de
usuário, pagamento, dado pessoal persistido nem aplicação móvel, de desktop
ou de IoT.

| Item | Aplicação nesta superfície | Controle e evidência |
|---|---|---|
| A57 cobertura por catálogo | OWASP API e LLM/Agentic, CWE e STRIDE sobre a fronteira MCP; MASVS, K8s e IoT sem superfície, N/A justificado | tabela de ameaças acima, matriz de testes A65 em `docs/MATRIZ-TESTES.md`, auditoria de nascimento em `docs/ESPECIALISTAS.md` |
| A58 ASVS por risco | L2 aplicável pela autenticação Bearer e pelo ciclo de vida da sessão; L3 N/A, sem pagamento, saúde ou login de usuário | token em tempo constante e obrigatório fora de loopback, erro de sessão genérico sem eco, testes HTTP reais em `tests/test_http.py` |
| A59 LLM, agente e MCP | superfície central: agente chama ferramenta e o resultado volta para o modelo como dado, nunca como instrução | conjunto fechado de seis ferramentas sem ação destrutiva ou externa, chave pública em conjunto fechado, limite de chamadas por ferramenta, auditoria de cada chamada sem identificador em claro, fixtures adversariais em `tests/fixtures-adversarial-ia.json` com gate em `scripts/ia_adversarial_check.py` e workflow agendado `ia-adversarial.yml`; sem RAG, sem memória do agente e sem segredo em resposta |
| A60 KEV e inventário | inventário de dependências Python pinadas, cruzado no programa diário de auditoria; correspondência com exploração conhecida vira correção imediata | SBOM SPDX gerado no CI e na release, `pip-audit` bloqueante, Dependabot com alertas e atualizações de segurança ligados, Trivy no CI |
| A61 SLSA e proveniência | release pública por tag SemVer com artefato verificável | workflow `release.yml` gera SBOM SPDX e atestação de proveniência com `actions/attest-build-provenance`, verificação em `scripts/verificar-atestacao.sh` e `docs/RELEASE.md`; atestação que não confere é artefato recusado |
| A62 superfícies cloud, K8s, IoT, mobile e desktop | N/A por superfície inexistente: processo local ou hospedado por quem opera, demonstração estática no Pages | quem expõe fora de loopback assume proxy, TLS e rede; o servidor recusa subir sem token, origens e hosts declarados |
| A63 humano | mantenedor único; pagamento e mudança sensível sem superfície neste repositório | branch principal protegida com checks obrigatórios, CODEOWNERS incluindo pastas de agente e workflows, relato privado de vulnerabilidade ligado, rotação do token documentada em `INCIDENT-RESPONSE.md`; voz, vídeo ou rosto não autenticam pedido de mudança |
| A64 detecção e resposta exercitada | cenário de initialize em massa, vazamento de token e queda da demonstração | `INCIDENT-RESPONSE.md` com os três cenários, workflow de uptime que abre issue de alerta, métrica de sessão ativa e auditoria só com resumo SHA-256, sem dado pessoal; tempo de detecção e de resposta registrado quando houver incidente real ou simulado |

## Fora de escopo declarado

OAuth completo, sessão compartilhada entre réplicas e fluxo GET de eventos do servidor ficam fora, registrados no README como limite honesto. Sessão em memória morre no reinício, o que falha fechado.

Canário de detecção (A49): https://x3vrdss098am5uhq2s7oov596.canarytokens.com/ plantado em 22/12/2026. Se esta URL for acessada, o mantenedor é alertado. Não acesse.
