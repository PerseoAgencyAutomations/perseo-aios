---
name: aios-sync
description: Reconcilia o tronco do AIOS com o que o repo mostra hoje (CLAUDE.md, skill-tree, módulos, connections.md, decisões, wiki, memória). Roda checagem mecânica, lista contradições e caminhos mortos, e propõe correção sem sobrescrever texto humano. Trigger "/aios-sync", "sincroniza o AIOS", "o tronco está velho", "reconcilia o CLAUDE.md", depois de mudança grande no repo.
allowed-tools: Read, Grep, Glob, Bash, Edit
---

# aios-sync

O tronco envelhece sozinho. O repo muda, a decisão muda, a máquina muda, e o `CLAUDE.md` continua descrevendo o sistema de três meses atrás. Isso não aparece como erro: aparece como sessão que começa com o retrato errado.

Esta skill reconcilia o que está escrito com o que existe. Ela **não** reescreve o sistema por conta própria.

Abra a resposta com `[⚡ Skill ativada: Núcleo / aios-sync]`.

## Regras

1. **Texto escrito por humano fica.** Você preenche lacuna e sinaliza conflito. Nunca apaga uma frase do operador porque o código diz outra coisa: mostra os dois e deixa ele decidir.
2. **Nada de correção em massa sem OK.** Achado por achado, com o diff na frente.
3. **Todo achado tem evidência mecânica**: arquivo, linha e o comando que provou. Nada de "parece desatualizado".
4. **Cópia antes de sobrescrever** arquivo do tronco: `archives/AAAA-MM-DD-pre-sync/`.

## Passo 1: checagem mecânica

```bash
python3 tools/aios-check.py
```

O script devolve, sem IA no meio: ponteiros mortos (caminho citado que não existe), caminhos de outro sistema operacional, tamanho das descrições de skill, skills invocáveis e manuais, `decisions/index.md` fora de sincronia com o log, tamanho do `open-items.md` e idade das datas declaradas.

Se o script falhar, conserte o script antes de continuar. Ele é o chão.

## Passo 2: leitura cruzada (o que o script não vê)

Compare, nesta ordem:

1. **CLAUDE.md contra a realidade.** Cada afirmação do tronco tem dono no repo? Stack, canal, oferta, prioridade. Prioridade com data velha é dívida: pergunte.
2. **CLAUDE.md contra a memória.** Alguma memória recente contradiz o tronco? Exemplo típico: o tronco manda publicar por uma API que já foi bloqueada.
3. **CLAUDE.md contra `decisions/index.md`.** As últimas 10 decisões aparecem no tronco ou morreram no log?
4. **`references/skill-tree.md` e `references/modulos.md` contra `.claude/skills/`.** Skill citada que não existe, skill que existe e ninguém cita, módulo marcado como instalado que não está.
5. **`connections.md` contra o que roda.** Integração listada sem dono, integração nova que ninguém registrou.
6. **`wiki/index.md` contra `wiki/*.md`.** Página órfã, link quebrado, página que contradiz decisão recente. Se for muita coisa, delegue pro `/wiki lint`.

## Passo 3: relatório

Achados em ordem de dano, neste formato:

```
[gravidade] arquivo:linha
  o que está escrito:
  o que o repo mostra:
  evidência: <comando>
  correção proposta: <diff curto ou uma linha>
```

Gravidade: **alto** (leva a decisão errada hoje), **médio** (custa tempo ou token), **baixo** (cosmético).

Feche com três números: ponteiros mortos, contradições e o custo fixo do tronco em tokens estimados.

## Passo 4: aplicar

Só depois do OK, item por item. O que o operador não aprovar vira linha em `decisions/open-items.md` com a data. Mudança relevante no tronco vira entrada em `decisions/log.md`.

## Quando rodar

- Depois de arquivar, migrar ou matar alguma peça grande.
- Depois de uma semana de decisões acumuladas.
- Depois de instalar ou tirar um módulo.
