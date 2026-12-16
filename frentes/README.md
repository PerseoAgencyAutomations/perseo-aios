# Frentes

Uma aposta, uma pasta. Este arquivo é o único lugar que diz o que está vivo.

**Ciclo de vida**
- Frente nova: crie `frentes/<nome>/` e uma linha na tabela. Estudo, dado e rascunho dela nascem dentro da pasta.
- Frente morreu: antes de mover, procure no repo quem depende dela (`git grep <nome>`). Depois `git mv frentes/<nome> archives/AAAA-MM-DD-<nome>/`, escreva um `ARQUIVADO.md` dizendo como reviver e apague a linha.
- Ferramenta que duas frentes usam sai da frente e vai pra `tools/`.

| Frente | Estado | Pasta | Mora fora daqui |
|---|---|---|---|
| | | | |

**Fora de `frentes/`, por serem sistema e não aposta:** `tools/`, `references/`, `wiki/`, `decisions/`.
