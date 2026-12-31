# Privacidade

Este servidor roda na máquina do dono e não envia dado para serviço nenhum. Não há telemetria, conta, cookie ou rastreamento. A auditoria guarda veredito e resumo do caminho, nunca conteúdo.

A auditoria opcional guarda veredito, ferramenta, motivo, resumo SHA-256 do caminho e bytes lidos. Conteúdo de arquivo nunca é guardado. O arquivo de auditoria, quando ligado pelo dono, fica onde ele apontar, com permissão 0600.

A demonstração pública é página estática que carrega a base versionada do caso do próprio site. Ela não recebe arquivo, não manda formulário para servidor e não guarda nada no navegador.

## Operador e instrução do controlador: fronteira de 31/12/2026

A sessão é de máquina e cliente de protocolo, não de pessoa: o
servidor guarda resumo do identificador, contadores e motivos, sem
conteúdo e sem dado pessoal. Sem dado pessoal tratado, não há
controlador nem operador aqui, e o artigo 39 da LGPD não incide.
Se uma implantação futura amarrar sessão a pessoa identificável, o
registro de instrução do controlador nasce antes dessa amarração.
