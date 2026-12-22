# Design: sessao-com-prazo-mcp

## Identidade

Portaria noturna com catraca: topo escuro marrom noite `#211511`, papel quente `#f4e8d3`, brasa `#c7512c` para pressão e despejo, oliva `#5f7231` para vaga livre. Estrutura própria, diferente do modelo: cabeçalho horizontal escuro, painel de catraca com medidor de ocupação animado, fichas de sessão com relógio de ociosidade, grade de garantias e uso. Sem trilho lateral, sem folha pautada, sem paleta da consultoria, sem gradiente genérico de IA Aplicada e sem travessão.

## Referências obrigatórias consultadas antes de codar

Henry Desroches, Ines Cherif, Bruno Arizio, Luis Bizarro, David Heckhoff, ITom, Naresh Khatri, Jay Perry, GSAP ScrollTrigger, Lenis, Three.js, OGL e as skills oil-ui, superdesign-skill, ui-craft e designtaste foram considerados como repertório, com a skill interna mandando sobre as externas. Sem licença clara, referência entra só como estudo visual, nenhum código, asset ou texto copiado.

| Decisão | Referência | Uso |
|---|---|---|
| Identidade de lugar com objeto central | Bruno Arizio e Luis Bizarro | adotado como princípio: a catraca é o objeto que conta a dor, não um cartão genérico |
| Hierarquia editorial com topo forte | Henry Desroches e Ines Cherif | adaptado: topo escuro com título grande e caso datado, sem copiar layout |
| Movimento com sentido | GSAP ScrollTrigger e Lenis | adaptado sem biblioteca: medidor anima a ocupação real da simulação, movimento reduzido respeitado |
| Cena 3D | Three.js e OGL | rejeitado: peso e distração para um painel de operação, orçamento de celular manda |
| Tipografia | David Heckhoff, ITom, Naresh Khatri e Jay Perry | adaptado: DejaVu Sans 800 no título e mono nos números, fonte determinística do sistema, zero download |
| Anti-referências | oil-ui, superdesign-skill, ui-craft, designtaste como alerta | rejeitado molde de dashboard roxo, cartão flutuante igual, ícone decorativo e texto de enfeite |

## Stack justificada

HTML, CSS e JavaScript puros na demonstração, comparados com Astro e Vite: a página é uma simulação local sem rota, sem estado de servidor e sem build, e o orçamento medido fica abaixo de 25 KB. Astro ou Vite trariam cadeia de build e dependência para entregar o mesmo medidor, então a escolha pura é a certa aqui, registrada e não teto criativo: o visual vivo vem do medidor e das fichas reagindo às regras reais do governador. GSAP, Lenis, Three.js e OGL foram avaliados e rejeitados por peso neste tipo de interface. Servidor em Python com biblioteca padrão no HTTP e SDK MCP oficial no stdio, sem framework web adicional.

## Responsividade e acessibilidade

Matriz de larguras 320, 390, 430, 768, 1024, 1280, 1440 e 1920 px mais paisagem de celular e tablet verificada por gate automatizado e capturas olhadas em desktop, tablet e mobile. Zero rolagem horizontal, alvo de toque de 44 px, foco visível, aria-live no veredito e no estado dos dados, contraste AA, movimento reduzido e degradação sem JavaScript com o conteúdo legível. Orçamento de celular: página abaixo de 25 KB medidos, sem fonte baixada, sem imagem principal pesada, CLS controlado por layout sem salto e INP folgado por simulação local leve.

## Descritor e semelhança

Descritor versionado em `docs/descritor-interface.json`. Detector de semelhança rodado contra o modelo e irmãos do lote, resultado registrado no log do lote. Estrutura, paleta, tipografia e objeto central diferem do modelo, não é recolorido.
