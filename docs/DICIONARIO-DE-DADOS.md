# Dicionário de dados

| Campo | Onde | Significado |
|---|---|---|
| `cve.id` | `data/caso.json` | Identificador do caso de referência |
| `cve.data_registro` | `data/caso.json` | Data registrada na fonte, 2026-12-17 |
| `cve.versoes_afetadas` | `data/caso.json` | Null enquanto a fonte não informar |
| `cve.versao_corrigida` | `data/caso.json` | Null enquanto a fonte não informar |
| `cve.severidade` | `data/caso.json` | Null enquanto a fonte não informar |
| `versao` | `data/caso.json` | Versão da base, ano, mês e dia da geração |
| `validade_ate` | `data/caso.json` | Data em que a base precisa de revisão de fonte |
| `sessoes_ativas` | métrica | Sessões vivas no instante da leitura, após varredura |
| `ocupacao_percentual` | métrica | Ativas sobre o teto, em percentual |
| `expiradas` e `despejadas` | métrica | Contadores acumulados desde a partida |
| `sessao_hash` | evento de sessão | Resumo SHA-256 truncado, sem identificador em claro |
| `assunto_hash` | auditoria | Resumo SHA-256 truncado, sem conteúdo em claro |
