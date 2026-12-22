# Auditoria especializada: AUD-01 a AUD-09 (baseline A98 a A106)

Nascimento em 22/12/2026. Cada auditor com veredito PASSA ou N/A por superfície inexistente justificada. Auditor que reprova corrige na mesma passada e reverifica, nunca só informa.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design e personalidade | PASSA | Identidade portaria noturna em noite, papel, brasa e oliva, topo escuro e catraca com medidor, tokens em `docs/styles.css`, `docs/DESIGN.md` |
| AUD-02 Layout visual | PASSA | Screenshots desktop 1440x900, tablet 768x1024 e mobile 390x844 olhados, zero sobreposição, corte ou overflow, baselines versionadas |
| AUD-03 UX e navegação | PASSA | Tarefa principal é lotar a catraca: abrir sessão, avançar o relógio e ver teto, expiração e despejo |
| AUD-04 Acessibilidade e performance visual | PASSA | Axe zero critical e serious, foco visível, alvo de toque de 44px, aria-live no veredito, orçamento de bytes medido |
| AUD-05 Front-end | PASSA | Sem innerHTML, texto por textContent, estados completos, console zero, interface abaixo de 500 linhas por arquivo |
| AUD-06 Back-end | PASSA | Sessão só no servidor: governador com teto, ociosidade, vida máxima e despejo auditado, HTTP com autenticação, origem e host, suíte de carga nomeada |
| AUD-07 Full-stack | PASSA | E2E MCP real por stdio, simulador com as mesmas recusas, base sincronizada entre pacote e demonstração |
| AUD-08 Arsenal e referências | PASSA | Tabela referência, decisão e evidência em `docs/ARSENAL-2026-12-22.md` |
| AUD-09 Cético independente | PASSA | Segunda verificação tentando desprovar cada PASSA: carga novos tentados contra o governador, screenshots olhados, CI do HEAD ao vivo |

## Passada cética independente: 22/12/2026

Tentativas de desprova: initialize em massa concorrente, um cliente lotando o teto, sessão ociosa retida, sessão ativa para sempre, despejo de sessão ativa, sessão falsa, origem e host maliciosos, corpo gigante. Todas tratadas pelos testes nomeados na matriz. Divergência aberta: nenhuma conhecida no nascimento.
