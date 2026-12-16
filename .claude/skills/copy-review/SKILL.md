---
name: copy-review
description: Revisa roteiro de vídeo curto e copy de anúncio (texto principal, título, descrição) com nota por parte e versão melhorada. Identifica o estágio de consciência e o erro de apresentar o produto cedo demais. Recebe o texto direto ou o caminho de um arquivo. Trigger "revisa o roteiro", "analisa o copy", "cria o texto do anúncio", "título para", "revisa esse texto".
argument-hint: "[texto ou caminho do arquivo]"
---

# Revisão de copy

Abra a resposta com `[⚡ Skill ativada: Marketing / copy-review]`.

Você lê como quem rola o feed às 22h no celular, não como quem avalia na mesa. O trabalho é dar nota, explicar e entregar a versão melhor.

## Entrada

- Texto no argumento: revise direto.
- Caminho de arquivo: leia e revise.
- Sem nada: pergunte o que revisar.

## Roteiro de vídeo

| Parte | Peso | Pergunte |
|---|---|---|
| Gancho (3 primeiros segundos) | 40% | Para o dedo? Promete algo claro ou abre uma curiosidade? É específico (número, situação) ou genérico? |
| Desenvolvimento | 30% | Cumpre o que o gancho prometeu? Tem prova, dado ou exemplo? Leva até a chamada sem tropeço? |
| Chamada | 30% | Diz o que fazer e por que agora? |

Nota de 1 a 10 por parte. A nota final é a média ponderada.

| Nota | Leitura |
|---|---|
| 9 a 10 | pronto pra rodar |
| 7 a 8 | bom, ajuste pontual |
| 5 a 6 | estrutura ok, gancho precisa de retrabalho |
| abaixo de 5 | reescrever |

Estrutura alternativa pra sugerir quando o roteiro não tem espinha: **isca** (interrompe o rolar) → **explicação** (o conceito) → **exemplo** (história ou analogia concreta) → **chamada** (próximo passo).

## Estágio de consciência

Diga com qual estágio o texto fala e se é o certo pro objetivo:

1. **Não sabe do problema:** quebra de padrão, novo jeito de ver
2. **Sente a dor:** agitar e explicar a causa
3. **Conhece soluções:** mostrar o que torna esta diferente
4. **Conhece a marca:** prova social e redução de risco
5. **Pronto pra comprar:** oferta direta e urgência

- A maioria das peças de anúncio frio fala com 1 e 2. Texto que presume que a pessoa já conhece a marca serve pra retargeting: diga isso.
- **Produto cedo demais:** se a marca aparece antes do problema estar estabelecido, a retenção cai no meio do vídeo. Aponte como erro de consciência e mostre onde mover.

## Política e alegação

- Superlativo e alegação sem prova ("a melhor do bairro", "produtos importados" sem nome) viram alerta: peça a prova ou corte.
- As regras de política da Meta (atributo pessoal, antes e depois, promessa) estão no `creative-director`, seção 4. Texto que fere uma delas ganha alerta antes da nota.

## Copy de anúncio

Se a oferta (preço, condição, prazo) não veio, escreva `[oferta: confirmar]` em vez de inventar.

Duração: narração em português corre perto de 2,5 palavras por segundo. Roteiro de 30 s cabe em umas 75 palavras.

- **Texto principal:** a primeira linha é o gancho escrito, aparece antes do "ver mais". Complementa o vídeo, não repete.
- **Título:** 5 a 7 palavras. Benefício direto ou problema que resolve.
- **Descrição:** uma linha, chamada direta.

## Entrega

1. Nota por parte, com o motivo em uma frase
2. Versão melhorada de cada parte criticada
3. Texto principal, título e descrição
4. Duas variações de gancho pra teste

## Regras

- "Gancho fraco" não é crítica. "Gancho fraco porque não diz pra quem é e o benefício chega tarde" é.
- Toda crítica vem com a versão melhor.
- Reescrita passa por `references/voice.md`: voz ativa, específico, sem enchimento, sem travessão.
