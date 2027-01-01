# Especialistas por disciplina: sessao-com-prazo-mcp (ESP-01 a ESP-21)

Nascimento em 22/12/2026. Numeração conferida contra o ROSTER oficial, na passada ESP-01 a ESP-07: cada código abaixo é o departamento do ROSTER, sem disciplina inventada. Veredito por especialista: PASSA ou N/A por superfície inexistente com motivo. Referência, decisão e evidência em `docs/ARSENAL-2026-12-22.md`.

| Especialista | Disciplina | Veredito | Evidência ou motivo |
|---|---|---|---|
| ESP-01 | Produto/requisitos | PASSA | dor da sessão MCP sem teto nem prazo acumulando até derrubar o servidor, produto em `docs/PRODUTO.md`, caso versionado com validade |
| ESP-02 | Arquitetura de software | PASSA | governador, transporte HTTP, ferramentas e servidor separados, decisão em `docs/ARQUITETURA.md` e ADR 0001 |
| ESP-03 | UX/UI/design system | PASSA | identidade portaria noturna em papel e oliva com tokens em `docs/styles.css`, hierarquia e contraste AA, `docs/DESIGN.md` |
| ESP-04 | Front-end | PASSA | demonstração sem innerHTML, CSP restritiva, estados completos, console zero, interface sem monolito |
| ESP-05 | Back-end/API | PASSA | contrato em `docs/API.md`, Streamable HTTP governado, sessão com teto e prazo e tetos |
| ESP-06 | Dados/BI | PASSA | base do caso versionada com fonte e validade, dicionário em `docs/DICIONARIO-DE-DADOS.md` e workflow de frescor; sessão em memória com métrica, estado é auditoria e arquivo opcional do dono |
| ESP-07 | Mobile/PWA | PASSA | demonstração web responsiva nos três viewports, toque de 44px e safe-area; aplicativo nativo e PWA instalável N/A em `docs/MOBILE.md` |
| ESP-08 | Desktop | N/A | sem app desktop: superfície inexistente, servidor local do operador com demonstração estática no Pages |
| ESP-09 | IoT/embarcados | N/A | sem firmware nem hardware: superfície inexistente |
| ESP-10 | Cloud/DevOps/SRE | PASSA | workflows por SHA com actions.lock e concurrency, SLO em `docs/SLO.md`, rollback em `docs/ROLLBACK.md` e drill de rollback exercitado com RTO medido em `docs/DRILL-ROLLBACK.md`, script `scripts/drill_rollback.py` rodando no CI (passada ESP-08 a ESP-14 de 22/12/2026, 13:30) |
| ESP-11 | Segurança ofensiva | PASSA | carga concorrente de initialize, corrida no teto exercitada, testes adversariais de IA e canário A49 |
| ESP-12 | Segurança defensiva/AppSec | PASSA | teto e prazo no governador, token Bearer, Origin e Host conferidos, ZAP na demonstração |
| ESP-13 | Privacidade/LGPD/governança de IA Aplicada | PASSA | sem telemetria, auditoria sem identificador de sessão em claro, `PRIVACY.md` |
| ESP-14 | QA/testes | PASSA | unidade, propriedade, E2E, coverage com ratchet, mutação, fuzz e matriz em `docs/MATRIZ-TESTES.md` |
| ESP-15 | Performance | PASSA | orçamento de bytes medido, carga k6 provando 200 dentro do teto e 429 acima, `lighthouserc.json` |
| ESP-16 | Acessibilidade | PASSA | axe, skip link com âncora, foco visível, aria-live, alvo de toque, movimento reduzido e teclado em `scripts/teclado-check.py` |
| ESP-17 | Código limpo/higiene | PASSA | lint, formato, tipos e Bandit no CI, módulos pequenos por responsabilidade, português do Brasil conferido no render |
| ESP-18 | Documentação/DX | PASSA | README com screenshot, modelo de ameaças, matriz, API, arquitetura e design no repositório |
| ESP-19 | Release/supply chain | PASSA | pins por versão e SHA, lock de workflows, SBOM, Dependabot com cooldown e release fechada em `.github/workflows/release.yml` |
| ESP-20 | Observabilidade/incidente | PASSA | auditoria de cada decisão, `INCIDENT-RESPONSE.md` exercitado, canário A49 e SLO |
| ESP-21 | Dados/ML/IA Aplicada | PASSA | superfície de agente e MCP com testes adversariais de IA, saída de modelo tratada como não confiável e segunda verificação sobre evidência bruta |

CodeQL em matriz com todas as linguagens presentes (`javascript-typescript`, `python`), `queries: security-extended` e categoria própria por linguagem, para nenhuma linguagem com código ficar sem SAST.

## Práticas itemizadas ESP-08 a ESP-14 (baseline A127/A128, 2026-12-21)

Veredito prática a prática, aplicável onde a superfície existe e N/A
só por superfície inexistente, conferido ao vivo nesta passada.

- ESP-08 Desktop: N/A, sem aplicativo desktop empacotado: superfície inexistente.
- ESP-09 IoT/embarcado: N/A, sem firmware nem hardware: superfície inexistente.

- ESP-10 Cloud/DevOps/SRE: sem servidor próprio nem nuvem paga; IaC,
  multi-AZ, IAM, cofre de segredo de nuvem, drift e FinOps são N/A por
  superfície inexistente (custo zero, GitHub Pages e Actions). SLO e
  orçamento de erro em `docs/SLO.md`, rollback em `docs/ROLLBACK.md`,
  entrega progressiva com canary de tráfego é N/A sem tráfego próprio:
  a promoção é o merge com CI verde e o rollback é a release anterior.
  Game day de resiliência é N/A sem serviço operado; a resiliência
  provada é a recuperação pela release anterior.
- ESP-11 Segurança ofensiva: superfície mapeada e ameaças em
  `THREAT-MODEL.md` (sessão STRIDE por ativo e fronteira), classes
  IDOR, corrida e exfiltração tratadas conforme a superfície abaixo,
  red team do próprio produto registrado em `docs/TESTE-ADVERSARIO.md`
  quando existe e purple team como validação de detecção pelo canário
  A49 e pelos scanners bloqueantes do CI.
- ESP-12 AppSec: OWASP SAMM como referência de maturidade; SCA com
  ferramenta e gate nomeados no CI (Dependabot com cooldown, Socket,
  Trivy e auditoria do ecossistema), DAST ZAP com `fail_action: true` e
  `.zap/rules.tsv` só com header impossível no GitHub Pages, lockfile
  íntegro conferido na instalação do CI, assinatura de artefato pela
  atestação do workflow de release com SBOM. VEX é N/A sem advisory não
  aplicável aberto; havendo um, o VEX nasce com ele. Análise de
  alcançabilidade: CodeQL e Semgrep no código próprio; govulncheck é
  N/A sem Go. Revisão obrigatória de pull request é N/A sem time: o
  gate é o CI bloqueante com CODEOWNERS.
- ESP-14 QA: pirâmide declarada em `docs/MATRIZ-TESTES.md` (muita
  unidade, integração e adversarial no meio, E2E e visual no topo),
  flaky zero: quarentena só com dono e prazo escritos na matriz, nunca
  teste desligado em silêncio; dados de teste isolados, sintéticos e
  limpos após a rodada; teste exploratório por sessão com charter
  registrado na matriz quando a superfície de UI muda.
- ESP-11 (superfície deste repositório): abuso aqui é initialize em massa e sessão retida: classe de teste central da suíte de carga; concorrência, teto por cliente, ociosidade, vida máxima e despejo exercitados contra governador e HTTP real; vazamento contido por erro genérico e auditoria sem identificador.
- ESP-13 Privacidade/LGPD/governança de IA Aplicada: sem telemetria, auditoria sem identificador de sessão em claro, retenção do registro sob controle do dono com permissão 0600, base legal como ausência de tratamento de dado pessoal em `PRIVACY.md`; governança de IA Aplicada: quem chama é agente não confiável e o servidor é decisão do dono, sem decisão automatizada sobre pessoa; Shadow AI inventariado como superfície: servidor MCP novo do operador entra pelo mesmo governador de sessão, nunca por fora dela.

## Práticas itemizadas ESP-15 a ESP-21 (baseline A129/A130, 2026-12-21)

Veredito prática a prática, aplicável onde a superfície existe e N/A
só por superfície inexistente, conferido ao vivo nesta passada.

- ESP-15 Performance: aplicado. Orçamento medido no CI e
  `lighthouserc.json` com LCP até 2,5 s, CLS até 0,1, bloqueio até
  200 ms e teto de JavaScript e CSS do resumo de recursos.
  Core Web Vitals de campo medidos no aparelho por
  `observabilidade-ui.js`, com diagnóstico de INP por Long Animation
  Frames: quadro acima de 50 ms com bloqueio e script causador.
  RAIL, CSS crítico, preload, cache e perfil antes de otimizar
  declarados em `docs/PERFORMANCE.md`; teste de carga com p95 e p99 além do erro em `tests/carga.k6.js`. HTTP/2 ou superior é o
  do GitHub Pages onde a demonstração mora, sem servidor próprio
  para declarar; índice de banco e N+1 são N/A sem banco próprio.
- ESP-16 Acessibilidade: aplicado e verificado. Skip link com âncora
  real, landmarks, rótulos e regiões vivas nomeados, foco visível,
  alvo de toque de 44 por 44 px e linguagem simples. Critérios novos
  da WCAG 2.2 conferidos um a um: foco não obscurecido (2.4.11) sem
  elemento fixo cobrindo o foco e com margem de rolagem nos alvos,
  arrastar com alternativa de toque simples (2.5.7) sem gesto de
  arrastar obrigatório, alvo mínimo (2.5.8) acima do piso interno de
  44, ajuda consistente (3.2.6) no mesmo lugar em toda tela, entrada
  redundante evitada (3.3.7) sem pedir de novo o que já foi dado e
  autenticação acessível (3.3.8) sem teste de memória onde houver
  entrada. Axe executável e teclado conferidos no CI.
- ESP-17 Código limpo: aplicado. `.editorconfig` e `.gitattributes`
  presentes, lint, formato e typecheck reais reprovando no CI,
  cache e artefato gerado fora do versionamento, conventional
  commits declarados no `CONTRIBUTING.md`, refatoração protegida por
  teste de caracterização antes de mexer no comportamento. Knip é superfície inexistente sem `package.json` de produto; código morto em Python é cobrado por ruff (regras F) no CI e os scripts avulsos são entradas nomeadas do CI.
- ESP-18 Documentação e DX: aplicado. README com o que é, por que,
  como usar e captura da interface; `CONTRIBUTING.md`,
  `CODE_OF_CONDUCT.md`, templates de issue e de pull request,
  `CHANGELOG.md` no formato Keep a Changelog e `SUPPORT.md`.
  Documentação nos quatro modos do Diátaxis declarada em
  `docs/DOCUMENTACAO.md`, exemplo executável como está escrito,
  link relativo quebrado zero conferido por ferramenta no CI e
  onboarding pelo caminho do README em minutos. Documentação
  versionada separada é N/A sem versão pública paralela: o documento
  acompanha a release.
- ESP-19 Release e supply chain: aplicado. Tag SemVer com release e
  notas por versão, SBOM anexado e atestação de proveniência do
  workflow de release. Canal estável e de prévia declarados em
  `docs/RELEASE.md`, com verificação da atestação por quem consome
  em `scripts/verificar-atestacao.sh`, identidade do assinante
  conferida e caminho offline com bundle registrado.
- ESP-20 Observabilidade: aplicado. Fronteira de erro acessível na
  interface por `observabilidade-ui.js`, sem vazar dado pessoal.
  Runbook em `docs/RUNBOOK.md` com sinais, recuperação, postmortem
  sem culpa, painel de operação e custo de observabilidade zero
  declarado. Alerta de uptime que fecha só na recuperação e alerta
  por taxa de queima do orçamento de erro em janelas múltiplas no
  runbook e em `docs/SLO.md`, com calculadora executável. Métricas
  RED em serviço e USE em recurso declaradas por superfície no
  runbook; tracing distribuído é N/A sem frota de serviços e
  log estruturado vale onde há serviço, sem dado pessoal.
- ESP-21 Dados, ML e IA Aplicada: aplicado: cartão de modelo em `docs/MODEL-CARD.md` e cartão do conjunto de dados em `docs/DATASET-CARD.md`; avaliação dourada e adversarial no CI, precisão medida pela suíte, viés e deriva declarados, saída tratada como não confiável, alternativa sem automação e humano decidindo. Avaliação humana amostral com rubrica e avaliador independente declarada nos cartões.

## Revalidacao ESP-15 a ESP-21 (22/12/2026, passada das 16:30)

Conferencia ao vivo sobre o HEAD 2fe656c7f2 (arvore remota, workflows e
check-runs verdes), frente E do lote de 22/12. Correcao aplicada nesta
passada onde faltava, um commit por repo. Veredito sem prova nao conta:
cada linha cita o arquivo ou job conferido.

- ESP-15 Performance: PASSA. `scripts/perf-budget.mjs` no CI, carga k6 provando 200 dentro do teto e 429 acima, `lighthouserc.json`.
- ESP-16 Acessibilidade: PASSA. axe no job gate visual, console zero, axe, regressao 3 viewports e performance, teclado em `scripts/teclado-check.py`.
- ESP-17 Codigo limpo e higiene: PASSA. job build + testes + lint verde, ruff, formato, tipos e Bandit.
- ESP-18 Documentacao e DX: PASSA. README com exemplo executavel em
  bloco de codigo, SECURITY.md, CHANGELOG.md e CONTRIBUTING.md na raiz
  e `llms.txt` criado nesta passada na raiz do repositorio, com links
  para as paginas em Markdown (baseline A159).
- ESP-19 Release e supply chain: PASSA. `.github/workflows/release.yml` com SBOM SPDX e attestations write, job SBOM (Syft) verde e drill de rollback com RTO medido no CI.
- ESP-20 Observabilidade e incidente: PASSA. `.github/workflows/uptime.yml`, `docs/SLO.md`, `docs/RUNBOOK.md`, `INCIDENT-RESPONSE.md` e security.txt publicado.
- ESP-21 Dados, ML e IA Aplicada: PASSA: superficie de agente e MCP com job adversarial de IA (injecao e exfiltracao) verde, `docs/MODEL-CARD.md` e `docs/DATASET-CARD.md`, saida de modelo tratada como nao confiavel.

## Revalidação ESP-01 a ESP-07 (23/12/2026, passada das 06:15)

Conferência sobre o HEAD remoto e76e71e26e e correções aplicadas nesta passada, um dono por repo. Veredito sem prova não conta.

- ESP-01 Produto: PASSA. JTBD, North Star e guarda já existiam; árvore de oportunidade e solução (OST) e classificação de Kano como hipótese sem amostra aplicados nesta passada em `docs/PRODUTO.md`. Nenhuma telemetria de uso é coletada.
- ESP-02 Arquitetura: PASSA. `docs/ARQUITETURA.md`, `docs/architecture.md` e ADR 0001 conferidos.
- ESP-03 UX/UI: PASSA. `docs/DESIGN.md` com referências adotadas, rejeitadas e anti-referências e identidade própria conferidos.
- ESP-04 Front-end: PASSA. schema.org, Open Graph e sitemap já existiam; canonical e og:url aplicados nesta passada em `docs/index.html`.
- ESP-05 Back-end/API: PASSA. Contrato das ferramentas MCP e do transporte Streamable HTTP em `docs/API.md` conferido.
- ESP-06 Dados/BI: PASSA. `docs/DICIONARIO-DE-DADOS.md` e base do caso com fonte e validade conferidos.
- ESP-07 Mobile/PWA: N/A justificado para PWA instalável em `docs/MOBILE.md`, página de demonstração sem uso em tela inicial, sem estado local e sem entrada compartilhada; responsividade conferida.

## Passada ESP-08 a ESP-14 de 2026-12-23 (13:30, frente lote)

Conferencia sobre o HEAD remoto `68a2f18bb5a7198ee0d735652a1d367ae6c54ed9` lido ao vivo antes de
editar, com snapshot local identico e diff vazio. Catalogo de boas
praticas, secoes ESP-08 a ESP-14, cruzado pratica a pratica contra a
superficie real: servidor MCP local com teto de sessoes e demonstracao estatica. Veredito sem prova nao conta; N/A so
por superficie inexistente, com o motivo na linha.

| Codigo | Catalogo para decisao | Veredito e evidencia |
|---|---|---|
| ESP-08 Desktop | Electron endurecido e particao de sessao por contexto (inserido em 2026-12-22, documentacao do Electron, session e clearStorageData) | N/A justificado: sem aplicativo desktop empacotado, superficie inexistente |
| ESP-09 IoT/embarcados | Validacao de todo dado de entrada do dispositivo por tamanho, estrutura e conteudo (inserido em 2026-12-22, ETSI EN 303 645, provisao 5.13) | N/A justificado: sem firmware, sensor ou hardware proprio, superficie inexistente |
| ESP-10 Cloud/DevOps/SRE | SLO com orcamento de erro, rollback exercitado e postmortem sem culpa (inserido em 2026-12-22, Google SRE Book, capitulo 15) | PASSA: `docs/SLO.md`, `docs/ROLLBACK.md` e `docs/RUNBOOK.md` conferidos, com postmortem sem culpa registrado onde faltava nesta passada |
| ESP-11 Seguranca ofensiva | Engano de cache web e confusao de caminho pelo caminho real (inserido em 2026-12-22, OWASP Cheat Sheet Series, Web Cache Security) | PASSA aplicado nesta passada: teste em `tests/test_http.py` prova que `/mcp.css` e `/metricas.css` com credencial respondem 404 com Cache-Control no-store e que o initialize autenticado responde no-store, sem sessao em cache compartilhado |
| ESP-12 Seguranca defensiva/AppSec | DAST ZAP com fail_action e instalacao Python com verificacao de hash onde houver requirements (inserido em 2026-12-22, documentacao oficial do pip, Secure installs) | PASSA: PASSA aplicado nesta passada: `requirements.txt` e `requirements-dev.txt` regenerados com todas as transitivas fixadas e hashes sha256 do PyPI, instalacao no CI com --require-hashes; ZAP com fail_action true conferido |
| ESP-13 Privacidade/LGPD/governanca de IA Aplicada | Plano de comunicacao de incidente com dado pessoal (inserido em 2026-12-22, LGPD artigo 48 e Resolucao CD/ANPD 15/2024) | PASSA aplicado nesta passada em `INCIDENT-RESPONSE.md`: avaliacao de risco, comunicacao em ate tres dias uteis quando o criterio legal se aplicar e registro de todo incidente por no minimo cinco anos; `PRIVACY.md` conferido |
| ESP-14 QA todas as camadas | Teste de confirmacao e de regressao apos correcao de defeito (inserido em 2026-12-22, ISTQB CTFL v4.0, secao 2.2.3) | PASSA aplicado nesta passada em `docs/MATRIZ-TESTES.md`, com conferencia de zero GAP aberto real na matriz |

## Passada ESP-15 a ESP-21 de 2026-12-23 (16:30, frente lote)

Base conferida ao vivo no HEAD remoto `dde5eb1dcf07d24d01bcb953f4e132d674081904` antes desta passada,
snapshot local idêntico ao remoto pelo dry-run do api_push.py e
check-runs do HEAD lidos pela API. Vereditos valem para a árvore
resultante desta passada; o SHA final está no relatório da passada
no goal do programa.

- ESP-15 Performance: PASSA: orçamento de performance executável no
  CI e `lighthouserc.json` conferidos. Dicas antecipadas 103 Early
  Hints da fila A167 são N/A por superfície inexistente: sem
  servidor HTTP/2 próprio com espera e recurso crítico previsível
  sob controle deste repositório, a demonstração é estática e o
  serviço, quando existe, é local.
- ESP-16 Acessibilidade: CORRIGIDO nesta passada (fila A167, WCAG 3.3.3): o campo de teto da demonstração ajustava valor fora da faixa em silêncio; agora marca aria-invalid e sugere junto do campo o inteiro de 1 a 24 com exemplo, em `docs/app.js` e `docs/index.html`. Axe e teclado seguem no CI.
- ESP-17 Código limpo e higiene: PASSA: lint e tipos reais no CI
  conferidos. Relatório de superfície pública da fila A167 é N/A
  por superfície inexistente: sem biblioteca ou pacote TypeScript
  publicado para consumidores externos.
- ESP-18 Documentação e DX: PASSA: README com uso executável,
  SECURITY, CHANGELOG, CONTRIBUTING e `llms.txt` conferidos, com
  todos os links do `llms.txt` resolvendo para arquivo existente.
  Lint de prosa Vale da fila A167 segue na fila de aplicação da
  frota, sem `.vale.ini` ainda neste repositório, registrado sem
  declarar aplicação que não existe.
- ESP-19 Release e supply chain: PASSA: `.github/workflows/release.yml`
  com SBOM SPDX e atestação conferidos. Nível SLSA Build L3 da fila
  A167 não é declarado neste repositório, então não há nível sem
  prova; a proveniência existente é a atestação do GitHub.
- ESP-20 Observabilidade e incidente: CORRIGIDO nesta passada: `docs/RUNBOOK.md` era o texto genérico idêntico ao de outros repositórios e ainda descrevia a superfície errada; reescrito específico do servidor MCP Streamable HTTP, com sinais de ocupação, expiração, despejo e recusa de porta, incidentes próprios, taxa de queima, rollback com drill e postmortem sem culpa. Uptime, SLO e security.txt conferidos.
- ESP-21 Dados, ML e IA Aplicada: PASSA: job adversarial de IA, `docs/DATASET-CARD.md` e `docs/MODEL-CARD.md` conferidos; sem modelo treinado. Divisão treino e teste da fila A167 é N/A por superfície inexistente.

## 31/12/2026: catraca de sessões sob as práticas A200

Commit de partida conferido na API: `899d5af526b9` (base completa no registro da frente B). O governador que conta
vaga, cobra prazo e despeja sessão ociosa foi o objeto de cada
verificação abaixo.

- ESP-08 Desktop, N/A: procurei Electron e BrowserWindow no pacote
  Python e no manifesto; o que existe é servidor HTTP em loopback
  mais página de demonstração, janela nenhuma para proteger.
- ESP-09 IoT/embarcado, N/A: firmware, ESP32 e MQTT não aparecem no
  fonte; quem conversa aqui são processos pelo protocolo MCP.
- ESP-10 Cloud/DevOps/SRE, PASSA: pelo capítulo de monitoramento do
  Google SRE Book, o sintoma externo (healthz mudo, recusa 429 por
  teto) ganhou par interno nomeado em docs/SLO.md: métricas de
  ocupação e eventos de expiração com motivo. O teste novo força a
  expiração e lê o mesmo fato dos dois lados.
- ESP-11 Segurança ofensiva, N/A: WSTG-IDNT-04 pede conta de pessoa;
  aqui o identificador é sessão de máquina sorteada com 32 bytes e
  a recusa não entrega quem existe.
- ESP-12 Defensiva/AppSec, PASSA: padrão de codificação Python
  registrado em docs/CODIFICACAO-SEGURA.md conforme PW.5.1 do SSDF,
  cobrado pelo Ruff com família S e pela conferência de formato.
- ESP-13 Privacidade/LGPD, N/A: sessão de máquina, resumo e
  contador, zero dado pessoal; artigo 39 sem objeto, fronteira no
  PRIVACY.md.
- ESP-14 QA, PASSA: MC/DC da expiração, ociosidade ou vida máxima,
  com quatro cenários provando cada condição sozinha.

## ESP-15 a ESP-21 (2027-01-01)

| Pratica | Veredito | Evidencia nesta passada |
|---|---|---|
| ESP-15 imagem responsiva | N/A | A demonstracao em docs nao carrega foto nem ilustracao raster de conteudo; a catraca e texto e controles, e PNG so existe em baseline visual de teste. Busca executada sem imagem para dimensionar. |
| ESP-16 titulo da pagina | PASSA | Pagina unica da demonstracao com titulo que nomeia sessao MCP com teto e prazo; abrir ou expirar sessao nao troca de vista e nenhum identificador aparece no titulo. |
| ESP-17 excecao nao ignorada | PASSA | Recusas esperadas do fuzz, do teto na demonstracao e no teste de concorrencia ganharam justificativa no lugar; Ctrl+C do servidor HTTP tambem, e o check-links declara o arquivo pulado. |
| ESP-18 ambiente documentado | PASSA | .env.example novo cobrindo token, origens, hosts, auditoria, politica e limites do governador, alvo do k6 e PYTHONPATH, sem valor real; .gitignore passou a proteger .env. |
| ESP-19 dependency review | PASSA | Job conferido no ci.yml restrito a pull_request, severidade alta reprovando e SHA completo fixado. |
| ESP-20 alerta acionavel | PASSA | Regra de chamado propria no docs/SLO.md, amarrada a sessao recusada. |
| ESP-21 esquema de modelo | N/A | O governador conta sessoes e prazos por regra fixa; busca sem treino, inferencia, embedding ou biblioteca de modelo. Nao ha dado de treino nem servico de modelo para esquematizar. |
