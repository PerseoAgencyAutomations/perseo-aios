# Log de decisões

Registro das decisões que importam e do porquê de cada uma. Só cresce: entrada antiga não se edita. Mudou de ideia, escreva uma entrada nova que substitui a anterior.

Formato de cada entrada:

```
## AAAA-MM-DD · Título curto

**Decisão:** o que foi decidido.

**Why:** o motivo, as restrições e o que faria mudar de ideia.

**Alternativas:** o que mais estava na mesa.

**Owner:** quem responde por isso.
```

Depois de escrever, regenere o índice: `python3 tools/decisions-index.py`.

---

## 2026-12-15 · O núcleo sai sozinho e os módulos vêm depois

**Decisão:** a primeira versão pública traz só o núcleo: roteamento, regras de trabalho, decisões, pendências, wiki, checagem do sistema, depuração, segredo e backup. Cada capacidade de negócio (marketing, mercado, automação, vídeo) entra depois como módulo, revisado um por vez.

**Why:** o núcleo é o que serve pra qualquer negócio. Módulo revisado sozinho é mais fácil de conferir do que tudo de uma vez.

**Alternativas:** publicar tudo junto, descartado por ser grande demais pra revisar com cuidado.

**Owner:** operador.

## 2026-12-15 · Cinco módulos entram juntos, com texto próprio

**Decisão:** entram Marketing e tráfego, Automação, Engenharia reversa, Web e sites locais e Vídeo. Toda skill foi reescrita com texto próprio, sem copiar o original de onde veio a ideia. Skill sem origem registrada ou de terceiro sem licença ficou de fora. As ferramentas de vídeo e de site dividem um controle do Chromium sem dependência (`tools/lib/cdp.mjs`).

**Why:** texto próprio dispensa licença de terceiro e tira junto o que era específico de um negócio. Os cinco módulos se chamam entre si (o processo de site local usa a prova de automação; o estrategista chama o diretor de criação), então revisar juntos pega a ligação entre eles.

**Alternativas:** um módulo por vez, como dizia a entrada anterior. Ficou caro rever as chamadas entre módulos cinco vezes.

**Owner:** operador.

## 2026-12-16 · A auditoria de código entra no módulo Engenharia reversa

**Decisão:** entra a `auditoria-codigo`, escrita do zero a partir de uma ficha do que a skill antiga fazia. Ela acrescenta o que faltava na antiga: prova em cada achado (medido, visto ou deduzido), checagem por um subagente novo antes de virar plano, sinais baratos primeiro (teste, lint, dependência, segredo) rodados numa cópia, falha de segurança fora de issue pública e issue só com OK.

**Why:** auditar código com prova é trabalho que se vende e se mostra. Antes de entrar, a skill rodou em dois repositórios de teste. No que tinha 7 bugs conhecidos, ela achou 6 (um pela metade), e 14 dos 15 achados eram reais. No outro, os 5 achados com plano eram reais. O que os dois agentes acharam ambíguo virou regra, e uma revisão no Sonnet pegou mais 10 pontos, todos consertados.

**Alternativas:** publicar a skill antiga só limpa, descartado: abria issue sozinha e não pedia prova.

**Owner:** operador.

## 2026-12-16 · Skills de terceiro com licença MIT entram, e o Estudo é publicado

**Decisão:** entram 12 skills de terceiro com licença MIT, com o texto e a licença do autor dentro da pasta: seis de marketing (`ad-creative`, `seo-audit`, `ai-seo`, `programmatic-seo`, `pricing`, `churn-prevention`), `ce-optimize`, `taste-skill`, `stop-slop`, `teach`, `writing-great-skills` e `manimce-best-practices`. Licença que proíbe uso comercial e kit com todos os direitos reservados ficam fora. O módulo Estudo sai com a ferramenta que transforma aula em transcrição e prints pro wiki.

**Why:** são skills conhecidas e a licença permite redistribuir. Nenhuma foi editada aqui com dado nosso (só vieram do repositório de origem), e o código delas passou por varredura antes de entrar. O Estudo rodou de ponta a ponta com dado real: arquivo local, download de vídeo público e legenda de canal.

**Alternativas:** reescrever as MIT com texto próprio, descartado: a licença já permite, e reescrever custa sem ganho.

**Owner:** operador.
