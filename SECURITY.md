# Política de Segurança: sessao-com-prazo-mcp

## Reportar vulnerabilidade

Use o relato privado do GitHub: https://github.com/ManoelVictorD/sessao-com-prazo-mcp/security/advisories/new

Não abra issue pública com detalhe explorável antes da correção. Descreva o caminho de reprodução, a versão e o impacto. Resposta inicial em até 7 dias.

## Escopo e desenho

Servidor MCP local: Streamable HTTP governado por padrão, HTTP somente loopback com Host, Origin e token conferidos, CORS negado, teto de corpo e timeout. Token do dono só por variável de ambiente, nunca em log, auditoria ou resposta. Modelo completo em `THREAT-MODEL.md` e resposta a incidente em `INCIDENT-RESPONSE.md`.

## Versões suportadas

A versão mais recente publicada a partir da branch main recebe correção. Versão antiga não recebe backport.
