# Módulos

O núcleo serve pra qualquer negócio. Cada capacidade de negócio entra como módulo: um conjunto de skills em `.claude/skills/`, processos em `references/sops/` e ferramentas em `tools/<módulo>/`, revisado e publicado de uma vez.

Skill de terceiro que vier num módulo mantém a licença original dentro da pasta dela e o texto do autor, em inglês. Só entra licença que permite redistribuir (MIT); licença que proíbe uso comercial ou kit com todos os direitos reservados fica fora. As skills de marketing de terceiro citam outras da coleção original que não vieram: é só indicação, o agente não acha essas.

| Módulo | O que traz | Estado |
|---|---|---|
| Núcleo | roteamento, regras de trabalho, decisões, pendências, wiki, checagem do sistema, depuração, segredo, backup | publicado |
| Marketing e tráfego | estratégia de funil, direção criativa, revisão de copy, conteúdo orgânico, leitura de tráfego pago; processos de aquisição, entrada de cliente, ciclo criativo e relatório | publicado |
| Automação | desenho antes do código (fluxograma e especificação de nós), prova de que a automação cumpre o papel de negócio, limpeza de workflow do n8n pra publicar | publicado |
| Engenharia reversa | desmontar produto físico, software, código, anúncio de concorrente ou automação, com grau de certeza em cada afirmação; auditoria de código com prova e plano por achado; do brief ao pacote de fábrica | publicado |
| Web e sites locais | UX e redesign, site de negócio local, página com história no scroll; checagem automática de site, cartão de compartilhamento e tratamento de foto | publicado |
| Vídeo | vídeo explicativo com cena em HTML renderizada quadro a quadro, narração conferida por outro modelo, legenda nas pausas | publicado |
| Mercado BR | escada de análise da bolsa brasileira: macro (BCB, FRED, B3, Tesouro), setores e empresa (CVM), com o código dos conectores; a análise de opções fica fora | planejado |
| Estudo | aula ou canal vira transcrição e prints pro wiki, sem IA e sem custo | publicado |

## O que cada módulo instala

| Módulo | Skills | De terceiro (MIT) | Processos | Ferramentas |
|---|---|---|---|---|
| Marketing e tráfego | `marketing-strategist`, `creative-director`, `copy-review`, `social-media`, `traffic-manager` | `ad-creative`, `seo-audit`, `ai-seo`, `programmatic-seo`, `pricing`, `churn-prevention` | 01 a 04 | nenhuma |
| Automação | `automation-composer`, `automation-proof` | `ce-optimize` | 05 | `tools/automacao/`, `automations/_TEMPLATE/` |
| Engenharia reversa | `engenharia-reversa`, `auditoria-codigo` | nenhuma | 06, 07 | usa `tools/automacao/` |
| Web e sites locais | `web-designer`, `site-local`, `scroll-story-sites` | `taste-skill` | 08 | `tools/web/`, `tools/lib/` |
| Vídeo | `video-explicativo` | `manimce-best-practices` | nenhum | `tools/video/`, `tools/lib/` |
| Estudo | nenhuma (alimenta o `/wiki ingest`) | nenhuma | nenhum | `tools/estudo/` |

O núcleo traz três de terceiro que servem a qualquer módulo: `stop-slop`, `writing-great-skills` e `teach`.

Os módulos conversam pelo nome da skill: o `marketing-strategist` chama o `creative-director`, o processo 08 chama a `automation-proof`. Tirar um módulo deixa essas chamadas sem destino; o `python3 tools/aios-check.py` aponta onde.

## Como um módulo entra

1. **Revisão:** só texto do autor, ou de terceiro com a licença junto. Nenhum dado de cliente, nenhum caminho da máquina de quem escreveu.
2. **Teste:** cada ferramenta roda do começo ao fim com dado real; cada skill é aplicada a um caso concreto por outro modelo.
3. **Registro:** a linha acima muda pra "publicado", o `CLAUDE.md` ganha o ramo, o `references/skill-tree.md` ganha a seção e o `references/sops/README.md` ganha os processos.

## Como tirar um módulo

Apague as skills dele em `.claude/skills/`, os processos em `references/sops/` e a pasta em `tools/`. Tire a linha do `CLAUDE.md` e a seção do `references/skill-tree.md`. Rode `python3 tools/aios-check.py` pra achar o que ficou apontando pro que saiu.
