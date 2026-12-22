# Cartão do modelo: sessao-com-prazo-mcp

Não há modelo de IA generativa nem chamada a LLM neste produto:
caso de referência versionado e auditoria por sessão sem conteúdo. Este cartão declara o que a automação faz, onde ela
erra e quem decide, no espírito dos model cards.

## O que decide e o que não decide

A ferramenta aponta sinal e explica. Quem decide é a pessoa, com o
sinal ao lado. Decisão sobre pessoa nunca é automática aqui.

## Avaliação

Conjunto dourado e conjunto adversarial rodam no CI: casos bons
precisam passar e ataques conhecidos precisam ser pegos. Precisão é
a da suíte medida, declarada pelo resultado do CI, nunca afirmada
sem medição. Custo e latência por chamada são os do aparelho local,
sem rede e sem cobrança por uso.

## Viés, deriva e limite

O limite conhecido é o repertório de sinais: truque novo fora do
repertório pode passar, e o texto da interface diz isso. Deriva é
tratada por frescor da fonte e por caso novo virando teste. Saída da
ferramenta é tratada como não confiável por quem a consome: texto
analisado nunca é executado nem seguido como instrução.

## Alternativa sem automação e avaliação humana

Sem a ferramenta, o caminho manual continua descrito no produto.
Antes de publicar regra nova, amostra conferida por rubrica escrita
com avaliador independente de quem construiu, conforme o cartão do
conjunto de dados quando houver.
