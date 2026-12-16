---
name: wiki
description: Base de conhecimento viva do operador. Mantém wiki/, páginas markdown que o modelo gera e cruza, em vez de RAG do zero a cada pergunta. Três operações. ingest (fonte nova vira página e referências cruzadas), query (responde a partir do wiki, com citação), lint (checagem de saúde). Trigger "/wiki", "ingere isso no wiki", "guarda no wiki", "o que o wiki sabe sobre X", "lint do wiki", "registra essa fonte".
---

## O que é

`wiki/` é a base de conhecimento viva do operador. Não é RAG: em vez de redescobrir conexões a cada pergunta, o conhecimento é **sintetizado uma vez** e mantido. O modelo é dono das páginas: gera, reescreve, cruza referências, sinaliza contradições. O operador faz a curadoria (traz fontes, pergunta). O modelo faz a parte chata.

Três camadas: `wiki/raw/` (fontes imutáveis), `wiki/*.md` (páginas mantidas) e `wiki/SCHEMA.md` mais este arquivo (regras). Leia `wiki/SCHEMA.md` no começo de qualquer operação.

O wiki não duplica o que outro arquivo já é dono. Decisões moram em `decisions/log.md`, processos em `references/`. O wiki **aponta** pra esses arquivos, não copia.

## Roteamento

Sem argumento ou ambíguo: pergunte qual operação. Com pista clara, deduza:
- texto, URL ou arquivo pra guardar: **ingest**
- pergunta ("o que sabemos sobre..."): **query**
- "lint", "checa o wiki", manutenção: **lint**

Abra a resposta com `[⚡ Skill ativada: Núcleo / wiki]`.

## Operação: ingest

Chega uma fonte nova (texto colado, URL, PDF, transcrição, pesquisa).

1. **Salvar em `raw/`**: `kebab-case.md`, imutável. No topo: origem (URL, quem, quando) e data de captura. Uma fonte, um arquivo. Se for URL, busque o conteúdo antes de salvar. Fonte binária (PDF, Word, planilha) vira Markdown antes; se não houver conversor instalado, peça o texto ao operador.
2. **Ler e discutir**: tire 3 a 5 pontos principais e mostre ao operador numa tela.
3. **Escrever ou atualizar a página**: escolha o tipo (`concept`, `entity`, `synthesis`). Frontmatter completo (ver SCHEMA). Resumo de 1 a 3 linhas no topo. Toda afirmação não óbvia cita a fonte.
4. **Atualizar `index.md`**: uma linha na tabela (página, tipo, resumo, data). Se um `[[link]]` apontar pra página que não existe, registre em "Pendentes".
5. **Revisar 10 a 15 páginas relacionadas numa passada.** Esta é a parte que importa: atualize referências cruzadas, sinalize contradição com a fonte nova, ajuste resumos afetados. **Não pule.** É o que separa o wiki de um RAG.
6. **Registrar em `log.md`**: `## [AAAA-MM-DD] ingest | Título`.

Fecho: o que entrou, qual página e quantas relacionadas foram tocadas.

## Operação: query

1. **Comece pelo `index.md`** pra achar as páginas pelo catálogo.
2. **Responda sintetizando** as páginas, **com citação** (`[[pagina]]` e a fonte em `raw/`). Se o wiki não cobre, diga isso e ofereça um `ingest`.
3. **Guarde o que valer**: se a pergunta gerou síntese nova e durável, ofereça criar ou atualizar uma página. Efêmero não entra.

## Operação: lint

Rode o checklist do `wiki/SCHEMA.md` e entregue um relatório curto, em ordem de gravidade:

1. **Contradições** entre páginas.
2. **Páginas velhas**: `status: stale` ou `updated` antigo demais pra realidade.
3. **Órfãs**: fora do `index.md` e sem link de entrada.
4. **Referências cruzadas faltando.**
5. **Links quebrados**: `[[link]]` morto ou `sources:` apontando pra `raw/` inexistente.
6. **Índice e arquivos** batem.
7. **Log** tem uma entrada por ingest.

Pra cada achado: arquivo, linha e correção sugerida. Pergunte antes de corrigir em massa.

## Regras

1. **`raw/` é imutável.** Lê, nunca edita. Fonte mudou, é fonte nova.
2. **Toda afirmação não óbvia cita fonte.** Síntese sem fonte é marcada como inferência.
3. **Ingest sempre revisa as relacionadas.** O valor está na manutenção das referências, não na página isolada.
4. **Datas absolutas.** Nunca "semana passada".
5. **Não duplicar donos.** Apontar pra `decisions/log.md` e `references/`, não copiar.
6. **`log.md` só cresce.** Nunca editar entrada antiga.
7. **Voz:** `references/voice.md`.
