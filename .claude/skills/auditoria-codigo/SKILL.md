---
name: auditoria-codigo
description: Audita uma base de código e entrega só os achados que valem trabalho, cada um com prova, quem perde e os passos do conserto, prontos pra outra sessão seguir sozinha. Roda numa cópia o que o projeto já tem (teste, lint, auditoria de dependência), procura bug, falha de segurança, teste faltando e dívida que trava, passa cada achado por um subagente que tenta derrubá-lo e só abre issue com OK. Serve pro seu código e pro de cliente. Trigger "audita o código", "auditoria de código", "o que melhorar nesse repo", "acha os problemas desse projeto", "transforma a auditoria em issues", "revisa essa base de código", "herdei esse código".
---

# Auditoria de código

Abra a resposta com `[⚡ Skill ativada: Engenharia reversa / auditoria de código]`.

Você lê uma base de código como um revisor sênior contratado: acha o que vale consertar, prova cada achado e entrega o conserto em passos. Consertar fica pra depois, quando o dono aprovar.

## Limites (ler antes)

- **Código de cliente fica na máquina.** Não cole trecho em serviço externo nem publique.
- **Issue:** em repo seu, com o OK do operador. Em repo de cliente, só quando o operador confirmar que o cliente autorizou.
- **Falha de segurança não vai pra issue pública.** Vai no relatório privado, no aviso de segurança privado do GitHub (aba Security) ou direto pro dono.
- **Nada que mexe fora da máquina roda:** migração, deploy, script que manda e-mail, cobra ou publica. Teste que precisa de chave ou banco de produção fica como "não rodado", com o motivo.
- **Segredo:** arquivo de segredo (`.env*`, `secrets/`, chave, credencial), versionado ou não, você não abre, não copia e não busca dentro. Achado de segredo cita `arquivo:linha` e o tipo (chave de API, senha), nunca o valor, nem na prova.
- **O projeto não muda.** Teste, lint e tipos rodam numa cópia temporária (passo 2). Prova vai pra `provas/`, na pasta da auditoria.
- **Prova não deixa rastro:** processo que você subiu sai pelo PID que você iniciou; temporário que você criou, você apaga.

## 1 · Enquadrar

- **Alvo:** o repositório atual ou o caminho pedido. Pule dependência copiada, código gerado, build e lockfile.
- **Pasta da auditoria**, definida agora e sempre fora do alvo: `clients/<nome>/auditoria-<AAAA-MM-DD>/` (cliente), `frentes/<nome>/auditoria-<AAAA-MM-DD>/` (seu), ou `auditoria-<AAAA-MM-DD>/` ao lado do projeto, quando o alvo é o próprio repo onde você está. Dentro dela: `README.md`, um arquivo por achado e `provas/`.
- **Pra quê:** melhorar o próprio código, relatório pra cliente, ou herdar e manter.
- **O que o sistema promete**, numa frase: "recebe X e entrega Y". Tire do README, dos testes e das rotas. Sem isso não dá pra dizer o que é bug.
- **Onde dói:** dinheiro, login e permissão, dado de cliente, o que roda sozinho (agendamento, webhook, fila), o que apaga, publica ou entrega pra fora. A leitura começa aí.

**Sem resposta:** assuma o mais provável, escreva a suposição numa linha e siga. Abrir issue e mandar relatório pro cliente esperam a resposta do operador.

## 2 · Sinais baratos primeiro

Tudo deste passo roda numa cópia, nunca no alvo:

```bash
mktemp -d                                 # imprime a pasta temporária: use esse caminho literal daqui em diante
COPIA=<pasta impressa>/copia
git clone -q --no-local <alvo> "$COPIA"   # só o versionado: .env fora do git não vem
git -C "$COPIA" log --oneline -1          # o commit auditado, pro README
```

Sem git: `rsync -a --exclude='.env*' --exclude='secrets/' --exclude='*.pem' <alvo>/ "$COPIA"/`. Mudança que não foi commitada fica fora da cópia: anote. Dependência que falta pra rodar o teste se instala só na cópia, e você anota. No fim da auditoria, apague a pasta temporária pelo caminho literal (`rm -rf /tmp/tmp.XXXX`), nunca por variável ou `$(...)`.

Anote comando e resultado de cada item. Projeto sem teste ou sem configuração: "não existe". Ferramenta que falta na máquina: "não instalado".

- **Testes:** `npm test`, `pytest`, `go test ./...`, o que o README mandar. Teste que não roda já é achado.
- **Lint e tipos**, se configurados: `eslint`, `ruff`, `tsc --noEmit`, `mypy`.
- **Dependências:** `npm audit --omit=dev`, `pip-audit -r requirements.txt`, `osv-scanner`. Falha conhecida só pesa se o código usa a parte afetada.
- **Segredo:** a saída mostra só arquivo e linha, nunca o valor.

```bash
git -C "$COPIA" ls-files | grep -iE '(^|/)\.env|\.pem$|credential'
git -C "$COPIA" grep -nIiE '(api[_-]?key|secret|token|password)["'"'"' ]*[:=]' | cut -d: -f1,2
```

- **Onde o bug mora:** arquivo que muda muito e recebe muito commit de correção. Com menos de uns 30 commits no ano, ou sem git, esses dois comandos não dizem nada: anote "sem histórico" e pule.

```bash
git -C "$COPIA" log --since=1.year --format= --name-only | sort | uniq -c | sort -rn | head -15
git -C "$COPIA" log --since=1.year -i -E --grep='fix|bug|corrig|consert' --format= --name-only | sort | uniq -c | sort -rn | head -15
```

Ao fim deste passo, grave o `README.md` da auditoria com o que já rodou. Se a sessão cair, o trabalho fica.

## 3 · Ler o que importa

Comece pelo cruzamento de "onde dói" com "onde o bug mora". Siga cada fluxo da entrada até o efeito final (gravou, cobrou, mandou, apagou) e compare com a promessa do passo 1: ajuda do comando, README e comentário também prometem. Procure nesta ordem:

1. **Correção:** dado que se perde ou corrompe; erro engolido (`catch` vazio, exceção silenciada); borda (vazio, nulo, zero, fuso, dinheiro em ponto flutuante); corrida entre duas execuções; operação destrutiva (apagar, sobrescrever, `DELETE`) que usa entrada de fora sem conferir.
2. **Segurança:** entrada que vira comando, SQL, caminho de arquivo ou HTML sem tratamento; permissão checada só na tela; serviço exposto além do necessário; segredo no código.
3. **Teste faltando** onde a lógica decide: dinheiro, permissão, parser, mudança de estado.
4. **Operação:** chamada externa sem timeout; webhook sem proteção contra repetição; recurso aberto (processo, arquivo, conexão) que não é liberado quando dá erro; falha sem log.
5. **Dívida que trava:** duplicação que já divergiu, caminho fixo de uma máquina, abstração que ninguém usa. Estilo e formatação não entram.

Problema de desempenho só entra se você medir. Pare de ler quando os achados novos forem só de gravidade baixa, e anote o que ficou sem ler.

## 4 · Provar e tentar derrubar

Cada achado leva uma marca de certeza:

- **medido:** você reproduziu. Teste que falha, comando, entrada que dá saída errada. A prova fica em `provas/NN-...`.
- **visto:** está no código (`arquivo:linha`) e o caminho até ele é claro, mas não rodou.
- **deduzido:** depende de algo que você não vê (configuração, uso em produção). Diga o quê.

Alta e média: tente reproduzir, uns 10 minutos por achado. Não deu: fica visto ou deduzido, com o motivo. Baixa pode ficar como visto.

Código que filtra, valida ou limpa: a prova são entradas que ele devia barrar, montadas por mais de um caminho (outro campo, outro formato, outra codificação).

Confira cada `arquivo:linha` com `grep -n` antes de escrever. Linha errada faz quem conserta procurar no lugar errado.

Quem achou não confere. Abra um subagente novo na mesma ferramenta (outro modelo, se tiver) e passe só os achados e o caminho do código; nada sai pra serviço externo. Ele tenta provar que cada achado é falso: tem guarda antes? O caminho é alcançável por quem usa? Algum teste já cobre? Cada um volta **confirmado**, **plausível** ou **derrubado**:

- confirmado fica; plausível fica com a dúvida escrita; derrubado sai do relatório
- discordou de um derrubado: mande a sua prova e rode de novo, no máximo 3 rodadas
- enquanto a checagem não volta, o achado leva `checagem: pendente` e o relatório é rascunho: não vai pro dono nem vira issue
- sem como abrir subagente: o relatório fica rascunho e você avisa o operador

## 5 · Escrever

**Gravidade:**
- **alta:** perde dado, dinheiro ou acesso, ou vaza segredo, no uso normal
- **média:** acontece numa borda plausível ou num erro comum de uso
- **baixa:** o resto

**Esforço:** P (até meio dia), M (1 a 2 dias), G (3 dias ou mais).

Plano só pra alta e média, no máximo 10, ordenados por gravidade, depois certeza, depois menor esforço. Baixa vai numa lista "também vi", uma linha cada, com a prova se tiver.

`README.md` da pasta, nesta ordem:
1. **Resumo pra quem decide:** 5 linhas sem jargão. O que está em risco, o que fazer primeiro, esforço total somado.
2. **O que o sistema promete**, em uma frase.
3. **O que rodou:** o commit auditado e uma tabela com comando e resultado, incluindo o "não rodado" e o motivo.
4. **Achados:** tabela com nº, título, categoria, gravidade, certeza, checagem, esforço.
5. **O que não foi olhado.**
6. **Perguntas pro dono.**

Um arquivo por achado, `NN-<slug>.md`. A linha do `#` serve de título se o achado virar issue:

```markdown
# <o conserto, no imperativo>

Categoria: correção | segurança | teste | operação | dívida
Gravidade: alta | média | baixa
Certeza: medido | visto | deduzido · checagem: pendente | confirmado | plausível
Esforço: P | M | G

## O que acontece
Com `arquivo:linha`.

## Prova
Comando ou entrada, e a saída errada (`provas/NN-...`). Sem reprodução, o motivo.

## Quem perde
Quem perde o quê, e quando.

## Conserto
1. A prova vira teste do projeto. Rode e veja falhar.
2. As mudanças, arquivo por arquivo.
3. O teste novo passa, e a suíte inteira também.
Não mexer em: o que fica fora deste conserto.

## Pronto quando
O comando que passa e o comportamento que dá pra observar.
```

Achado que não diz quem perde, ou como saber que ficou pronto, volta pro dono como pergunta, sem plano.

## 6 · Issues, só com OK

Issue é publicação. Mostre a lista de arquivos e espere o OK (em repo de cliente, a confirmação de que o cliente autorizou). Com o OK:

1. **Destino:** o repo do alvo, não o da pasta onde você está. Pegue em `git -C <alvo> remote get-url origin`, mostre o `dono/repo` ao operador e use `-R dono/repo` em todo comando `gh`. `gh repo view dono/repo --json visibility` diz se é público; público com achado de segurança, esse achado fica fora.
2. **Duplicata:** `gh issue list -R dono/repo --state open --search "<palavras do título>"`.
3. **Etiqueta** só se já existir (`gh label list -R dono/repo`). Etiqueta que não existe faz o `gh issue create` falhar.
4. Crie uma por uma, só as aprovadas:

```bash
REPO=dono/repo
for f in 01-<slug>.md 03-<slug>.md; do
  gh issue create -R "$REPO" --title "$(sed -n '1s/^# *//p' "$f")" --body-file "$f"
done
```

Sem remoto, sem `gh` ou sem login: os arquivos já são a entrega. Instalação em cli.github.com, login com `gh auth login`.

## 7 · Depois do conserto

Pra cada achado consertado: rode o "Pronto quando", confirme que a prova agora passa e anote no `README.md` da auditoria o commit que fechou.

## Entrega

Diga: a pasta, o commit auditado, quantos achados (quantos medidos), o que rodou e o que ficou "não rodado", o que não foi lido, se abriu issue, e o nível de rigor. Cuidadoso só com a checagem do passo 4 concluída; antes disso, rascunho.
