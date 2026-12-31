# Padrão de codificação segura: Sessão com Prazo MCP

Versão 1, 31/12/2026. Referência: NIST SP 800-218 (SSDF 1.1),
prática PW.5.1, padrão de codificação segura por linguagem.

## Python (src/sessao_com_prazo_mcp/, tests/)

1. Identificador de sessão nasce de `secrets.token_urlsafe` e nunca
   aparece em claro em evento, métrica ou auditoria: só o resumo
   SHA-256 truncado de `_hash` em `sessoes.py`.
2. Entrada HTTP passa por conferência de Host e Origin em
   `http_server.py` antes de qualquer ferramenta; corpo tem teto e
   JSON inválido vira erro curto, sem pilha para quem chamou.
3. Configuração inválida falha na construção de `Configuracao`, com
   faixa declarada por campo, nunca com ajuste silencioso.
4. Registro de auditoria guarda veredito, ferramenta e motivo, nunca
   conteúdo de arquivo nem identificador em claro.
5. Chamada de sistema operacional e SQL montado por concatenação são
   proibidos; a família S do Ruff reprova o padrão na entrega.

## Ferramenta que cobra o padrão

Ruff com `select` incluindo E, F, W, I, UP, B e S no
`pyproject.toml`, rodando `ruff check` e `ruff format --check` no
CI sobre src, tests, fuzz e scripts. O teste
`tests/test_esp_2026_12_31.py` confere que a família S continua
selecionada e que este padrão continua nomeando as peças reais.
