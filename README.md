# sessao-com-prazo-mcp

![Demonstração da catraca de sessões do Sessão com Prazo MCP](tests/visual-baselines/desktop.png)

Servidor MCP Streamable HTTP em que toda sessão nasce com vaga contada e prazo: teto configurável, expiração por ociosidade, vida máxima, despejo auditado e métrica de sessão ativa.

![CI](https://github.com/ManoelVictorD/sessao-com-prazo-mcp/actions/workflows/ci.yml/badge.svg)
![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green)

Demonstração: https://manoelvictord.github.io/sessao-com-prazo-mcp/

## A dor

Quem expõe um servidor MCP Streamable HTTP para agente em produção confia no padrão da biblioteca. Em 17/12/2026 foi registrado o CVE-2026-59490: os starters Streamable HTTP do Spring AI não limitavam sessões no servidor nem expiravam sessão ociosa, retendo sessão até reiniciar a aplicação (análise de mercado do lote de 22/12/2026, fonte registrada em `data/caso.json`). Sessão abandonada acumula até esgotar recurso e derrubar o servidor para todos os agentes. A correção registrada na fonte foi limite de sessões e timeout de ociosidade. Este projeto nasce com os dois, mais vida máxima, despejo auditado e prova de carga no CI.

## Como a sessão se governa

- **Teto contado, global e por cliente.** Padrão de 64 sessões e 8 por cliente, configurável por ambiente. Acima do teto, `initialize` recebe HTTP 429 com `Retry-After`, sem criar vaga a mais.
- **Prazo duplo.** Expiração por ociosidade (padrão 300 segundos) conferida em toda chamada e por varredura periódica, mais vida máxima absoluta (padrão 3600 segundos) mesmo com atividade constante.
- **Despejo auditado ou recusa.** Política configurável: recusar a nova sessão ou despejar a mais ociosa além do limiar declarado. Criação, expiração, despejo, recusa e encerramento viram evento com resumo SHA-256, nunca com o identificador em claro.
- **Métrica de sessão ativa.** Ativas, teto, ocupação percentual, pico, criadas, expiradas, despejadas, recusadas e encerradas, por ferramenta MCP e por `GET /metricas` autenticado.
- **Porta conferida.** Token Bearer em tempo constante, obrigatório fora de loopback (sem token o servidor nem sobe), `Origin` em lista fechada, `Host` conferido contra DNS rebinding, corpo até 65536 bytes, `Content-Type` conferido e erro de sessão genérico, sem distinguir desconhecida de expirada e sem ecoar o identificador.
- **Prova de carga no CI.** Suíte concorrente de `initialize` provando que o teto segura (200 dentro, 429 acima, nunca 5xx), simulação determinística de 500 tentativas contra teto de 64 e roteiro k6 versionado em `tests/carga.k6.js`.

## Uso

```bash
pip install .
SESSAO_COM_PRAZO_TETO=64 SESSAO_COM_PRAZO_OCIOSO_SEGUNDOS=300 sessao-com-prazo-mcp --porta 8765
```

O cliente MCP faz `POST /mcp` com `initialize`, guarda o `Mcp-Session-Id` devolvido, chama `tools/list` e `tools/call` com esse cabeçalho e encerra com `DELETE /mcp`. Transporte stdio local opcional com `--transporte Streamable HTTP`. Fora de loopback, defina `SESSAO_COM_PRAZO_TOKEN`, `SESSAO_COM_PRAZO_ORIGENS` e `SESSAO_COM_PRAZO_HOSTS`.

Ferramentas MCP: `metricas_sessoes`, `saude_sessoes`, `simular_carga_sessoes`, `consultar_valor_publico`, `explicar_caso` e `consultar_auditoria`. Resultado é dado para o agente, nunca instrução.

## Caso de referência

CVE-2026-59490, Spring AI, registrado em 17/12/2026, na base versionada 2026.12.22 válida até 21/01/2027, com fonte e data em `data/caso.json`. O que a fonte não informa (versões afetadas, versão corrigida, severidade) fica null e declarado, nunca preenchido por chute. Workflow agendado de frescor falha quando a validade vence.

## Verificação

Suíte do governador (teto, cliente, ociosidade, vida máxima, despejo, concorrência), HTTP real com autenticação, origem, host, corpo e carga concorrente de `initialize`, E2E MCP por stdio, fuzz do governador, mutação dirigida do ciclo de vida, coverage com threshold, lint, tipos, Bandit, Gitleaks, pip-audit, CodeQL, Semgrep, Trivy, SBOM, Zizmor, gate visual com axe e regressão em três viewports. Detalhe em `docs/MATRIZ-TESTES.md` e `docs/TESTES.md`.

## Limites honestos

Sessão vive na memória do processo: reiniciar encerra todas, o que é seguro e declarado, e escalar para várias réplicas pede governador compartilhado com o mesmo desenho de teto e prazo. O transporte implementa o subconjunto Streamable HTTP de `initialize`, `ping`, `tools/list`, `tools/call` e encerramento, sem fluxo GET de eventos do servidor. Quem precisa de OAuth completo coloca este servidor atrás do provedor de identidade da casa, mantendo o token Bearer como segunda trava.

Licença MIT. Feito por Manoel Victor Duarte.

Canário de detecção (A49): https://x3vrdss098am5uhq2s7oov596.canarytokens.com/ plantado em 22/12/2026. Se esta URL for acessada, o mantenedor é alertado. Não acesse.

## Documentação

[como a documentação se organiza](docs/DOCUMENTACAO.md), [performance e orçamento](docs/PERFORMANCE.md), [runbook de operação](docs/RUNBOOK.md), [release e verificação de atestação](docs/RELEASE.md), [cartão do conjunto de dados](docs/DATASET-CARD.md) e [cartão do modelo](docs/MODEL-CARD.md).
