# Matriz de testes: sessao-com-prazo-mcp (A65)

Ferramenta real com comando, nunca só menção. Threshold e orçamento são ratchet medido no nascimento: sobem em passadas seguintes, nunca descem abaixo do já alcançado.

| Camada | Ferramenta real | Comando | Nascimento |
|---|---|---|---|
| Unidade e carga | pytest | `pytest -q tests/test_sessoes.py` | teto global e por cliente, ociosidade, vida máxima, despejo auditado, concorrência |
| Ferramentas | pytest | `pytest -q tests/test_tools.py` | métrica, simulação, caso, auditoria sem identificador em claro |
| E2E MCP real | cliente MCP por stdio | `pytest -q tests/test_e2e_mcp.py` | lista as seis ferramentas, simulação prova o limite, caso confere |
| Adversarial de IA | fixtures de injeção | `python scripts/ia_adversarial_check.py` | injeção não muda teto nem vaza sessão |
| Coverage com threshold | pytest-cov e coverage | `pytest -q --cov=sessao_com_prazo_mcp` | medido no nascimento, `fail_under` ratchet em `pyproject.toml` |
| Mutação com break | mutação dirigida do governador | `python scripts/mutation_check.py` | 5 mutantes, todos precisam morrer, workflow agendado |
| Fuzz | atheris | `python fuzz/fuzz_validate.py` | entrada arbitrária nunca passa do teto, workflow agendado |
| Lint, formato e tipos | ruff, mypy, bandit | comandos no CI | bloqueante |
| Segredo | Gitleaks | workflow no CI | histórico completo |
| Dependência | pip-audit, Trivy, Dependabot com cooldown de 7 dias | workflows no CI | bloqueante |
| SAST | CodeQL security-extended e Semgrep | workflows no CI | SARIF no code scanning |
| SBOM | Syft SPDX | workflow no CI | artefato de 30 dias |
| Axe | axe-core com jsdom | `node scripts/axe-check.mjs` | zero critical e serious |
| Regressão visual | Playwright, 3 viewports | `python scripts/visual_regression.py` | baselines versionadas, tolerância 2% entre ambientes |
| Console silencioso | Playwright ouvindo console e pageerror | `python scripts/check_console.py` | zero mensagens nos 3 viewports |
| Performance | orçamento de bytes da demonstração | `node scripts/perf-budget.mjs` | medido e teto em `scripts/perf-budget.json` |
| Carga | k6 contra o servidor local | `k6 run tests/carga.k6.js` | initialize 200 dentro do teto ou 429 acima, nunca 5xx; carga concorrente também no pytest |
| Frescor de dados | validade da base e workflow agendado | `python scripts/check_frescor.py` | base 2026.12.22 válida até 21/01/2027 |
| Canário A49 | trava por sessão de arquivo | workflow `canary-trava` | URL no README e no THREAT-MODEL, nunca acessada |

Camadas sem superfície: firmware e HIL são N/A, não há hardware. Migração é N/A: sessão vive em memória e nada é migrado. Mobile nativo é N/A, a demonstração é web responsiva conferida nos 3 viewports e na matriz de larguras. Pagamento é N/A, nada é cobrado.

## Gate dos 9 auditores (AUD-01 a AUD-09, nascimento)

Veredito registrado em `docs/AUDITORIA-ESPECIALIZADA.md`, especialistas ESP-01 a ESP-21 em `docs/ESPECIALISTAS.md`, arsenal em `docs/ARSENAL-2026-12-22.md`. Push novo invalida o veredito do que mudou e pede reauditoria do afetado.

## Confirmacao e regressao apos correcao (ESP-14, 2026-12-23)

Criterio do catalogo inserido em 2026-12-22. Fonte: ISTQB Certified
Tester Foundation Level Syllabus v4.0, secao 2.2.3. Toda correcao de
defeito reexecuta o caso que falhou nas mesmas condicoes, provando a
correcao, e roda a regressao por analise de impacto do entorno
afetado, provando que a mudanca nao quebrou o resto. O caso que
provou a correcao fica guardado na suite, nunca so no relatorio.
Conferencia desta passada: nenhum GAP aberto real nesta matriz; cada
camada tem teste com comando ou N/A por superficie inexistente.
