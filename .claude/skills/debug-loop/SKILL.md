---
name: debug-loop
description: Loop de depuração disciplinado para quando algo quebra (script, workflow, web, integração). Reproduz primeiro, testa uma hipótese por vez, desfaz a edição que não confirmou nada, corrige a causa e não o sintoma, e deixa prova de regressão. Trigger "/debug-loop", "está quebrado", "deu erro", "não funciona", "acha o bug", "por que isso falhou".
allowed-tools: Read, Grep, Glob, Bash, Edit, Write
---

# debug-loop

O jeito errado é pedir pra IA "consertar": ela muda uma coisa, continua quebrado, muda mais três, e vinte minutos depois tem cinco edições soltas, o bug original e dois novos. Isso não é depuração, é chute com esperança.

Abra a resposta com `[⚡ Skill ativada: Núcleo / debug-loop]`.

## O loop

**1. Reproduzir antes de tocar em qualquer coisa.**
Bug que não se reproduz sob comando é bug que você não consegue provar que corrigiu. Registre a reprodução exata: comando, payload, execução, passo na tela. Se não reproduzir, o trabalho de agora é achar a reprodução, não o conserto.

**2. Reduzir ao menor ponto que falha.**
Qual etapa, qual função, qual linha. Corte metade do caminho por vez. Num workflow, rode etapa por etapa com dado real, não o fluxo inteiro.

**3. Uma hipótese por vez, escrita antes do teste.**
No formato "se a causa é X, então Y tem que acontecer". Hipótese sem previsão testável é palpite.

**4. Testar essa hipótese sozinha.**
Nada de mudar três coisas na mesma rodada: o resultado deixa de significar qualquer coisa. Se a hipótese caiu, **desfaça a edição** antes da próxima. Edição morta espalhada é o que transforma um bug em três.

**5. Causa, não sintoma.**
Não silencie o `null`: descubra por que veio `null`. Não aumente o timeout antes de saber por que está lento. Se a correção esconde o sintoma sem explicar a causa, ela não está pronta.

**6. Prova antes e depois.**
A mesma reprodução do passo 1, saída antes e saída depois, lado a lado. Se não rodou com dado real, o status é "não testado".

**7. Regressão.**
Deixe algo que falha sem o conserto e passa com ele: um teste, uma execução gravada com dado fixo ou uma checagem no script. Sem isso o mesmo bug volta em silêncio.

**8. Procurar o mesmo erro em outro lugar.**
O padrão que causou isso costuma estar copiado em mais um ou dois pontos. Busque antes de fechar.

**9. Se a causa for uma decisão ruim, pare.**
Nem todo bug é erro de código. Se o problema é que ninguém decidiu como aquilo deveria funcionar, não remende: volte pro desenho, registre a decisão em `decisions/log.md` e diga isso com clareza.

## Freio

Três hipóteses testadas sem avanço: pare o loop e peça dado novo (log completo, execução, print, acesso). Continuar chutando depois disso só queima token e contexto.

## Pistas comuns

- O erro real vem da execução com dado real, não da validação estática.
- Ambiente de sandbox (nó de código de ferramenta no-code, função serverless) costuma não ter tudo que o runtime local tem. Esse tipo de bug só aparece rodando.
- Editor com salvamento automático aberto pode sobrescrever o que você mandou pela API. Feche a aba antes de enviar.

## Saída

1. Sintoma e como reproduzir.
2. Hipóteses testadas e descartadas, uma linha cada.
3. Causa, com arquivo e linha ou etapa.
4. Conserto aplicado.
5. Prova antes e depois.
6. Regressão deixada (ou por que não deu).
7. Onde mais o mesmo padrão aparece.
