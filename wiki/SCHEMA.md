# Wiki: esquema e convenções

> Esta é a camada de **regras**. As outras duas: `raw/` (fontes imutáveis) e as páginas `*.md` (conhecimento que o modelo mantém).
> Não é RAG. Em vez de redescobrir tudo a cada pergunta, o conhecimento é **sintetizado uma vez** e mantido vivo: as referências cruzadas já existem e as contradições já estão marcadas.

## Três camadas

1. **Fontes** (`wiki/raw/`): artigos, transcrições, pesquisas, briefings. **Imutável**: o modelo lê, nunca edita. Um arquivo por fonte.
2. **Wiki** (`wiki/*.md`): páginas de que o **modelo é dono**. Ele gera, reescreve, cruza referências e mantém a consistência.
3. **Esquema** (este arquivo e o `CLAUDE.md`): convenções e fluxo.

O wiki aponta pros donos que já existem, não os substitui: decisões em `decisions/`, processos e guias em `references/`.

## Tipos de página (campo `type` no frontmatter)

- `concept`: uma ideia ou tema durável.
- `entity`: pessoa, empresa, ferramenta, concorrente.
- `synthesis`: liga várias fontes ou páginas numa tese.
- `system`: páginas do próprio wiki (`index`, `log`, `SCHEMA`).

## Anatomia de uma página

```markdown
---
title: Título legível
type: concept | entity | synthesis
status: living | stable | stale
updated: AAAA-MM-DD
sources:
  - raw/nome-da-fonte.md
---

**Resumo (1 a 3 linhas no topo).** O que é e por que importa.

## Corpo
Conteúdo sintetizado. Afirmação factual cita a fonte: afirmação [^s1].

## Relacionadas
- [[outra-pagina]]: por que se liga

## Fontes
[^s1]: raw/nome-da-fonte.md, descrição curta
```

## Convenções

- **Nome de arquivo:** `kebab-case.md`. O tipo vive no frontmatter, não no nome.
- **Link cruzado:** `[[nome-do-arquivo-sem-extensao]]`. Linke à vontade: um `[[link]]` pra página que ainda não existe marca uma página a criar.
- **Citação:** toda afirmação não óbvia aponta pra uma fonte em `raw/`. Síntese sem fonte é marcada como inferência.
- **`status`:** `living` (em evolução), `stable` (maduro), `stale` (suspeito de desatualizado; o lint sinaliza).
- **Datas absolutas.** Nunca "semana passada".

## As três operações

- **ingest**: fonte nova é salva em `raw/`, lida, vira página nova ou atualiza uma existente, entra no `index.md`, as 10 a 15 páginas relacionadas são revisadas numa passada e o `log.md` ganha uma entrada.
- **query**: pergunta começa pelo `index.md` e a resposta sai com citação. Se a exploração valer, vira página nova.
- **lint**: checagem de saúde periódica (checklist abaixo).

## Checklist do lint

1. **Contradições** entre páginas.
2. **Velhas**: `status: stale` ou `updated` antigo demais pra realidade.
3. **Órfãs**: página fora do `index.md` e sem link de entrada.
4. **Referências cruzadas faltando.**
5. **Links quebrados**: `[[link]]` morto ou `sources:` apontando pra `raw/` inexistente.
6. **Índice e arquivos** batem.
7. **Log**: todo ingest tem entrada em `log.md`.

## Divisão de trabalho

O operador faz a **curadoria**: traz fontes, dirige a análise, pergunta. O modelo faz a **parte chata**: atualizar referências cruzadas, manter resumos em dia, sinalizar contradições. Como a manutenção custa quase nada, o wiki continua mantido.
