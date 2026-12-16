# AIOS da Perseo

Um sistema operacional pro Claude Code, feito pra quem toca um negócio sozinho. Com ele o agente de código lembra do que foi decidido, sabe o que está pendente e não deixa chamar de pronto o que não rodou.

O AIOS junta práticas de vários autores que circulam na internet, adaptadas e testadas no dia a dia de uma operação solo desde junho de 2026, e aberto pra quem precisar.

## Um pedido, do começo ao fim

Você pede: "monta a integração que puxa os pedidos da loja pra planilha".

1. O `CLAUDE.md` identifica o ramo do pedido e carrega só as regras dele.
2. O Claude desenha o fluxo e só escreve código depois que você aprova.
3. Ele roda a integração com dado real. Se não rodou, o status é "não testado".
4. Outro modelo revisa o trabalho, nunca o que escreveu, em no máximo 3 rodadas.
5. O Claude registra a decisão no log, anota o que faltou em `decisions/open-items.md` e guarda na memória o que deu errado.

Semanas depois você abre uma sessão nova, e o Claude já sabe de tudo isso.

## O que tem no núcleo

- **Roteamento.** O `CLAUDE.md` é curto e só encaminha. O detalhe mora em skills e referências, e só o ramo do pedido entra no contexto.
- **Regras de trabalho.** Portão de fonte (número sem origem não entra), três níveis de rigor com nome, quem escreveu não revisa, revisão com teto de 3 rodadas.
- **Decisões e pendências.** Um log que só cresce, um índice gerado por script e uma lista de pendências com teto de tamanho.
- **Wiki viva (`/wiki`).** Fonte nova vira página, as páginas relacionadas são revisadas na mesma passada e o `lint` acha contradição, órfã e link quebrado.
- **Checagem do sistema (`/aios-sync`).** Um script sem IA acha caminho morto, skill citada que não existe e índice fora de sincronia. A skill cruza o resto e propõe correção sem apagar texto seu.
- **Depuração (`/debug-loop`).** Reproduzir primeiro, uma hipótese por vez, desfazer o que não confirmou, corrigir a causa e deixar teste de regressão.
- **Segurança.**
  - Bloqueios em `.claude/settings.json`: as ferramentas de leitura e edição do Claude não abrem `secrets/` nem `.env`, e os comandos que reescrevem histórico do git não rodam. Comando de terminal (`cat`) não passa por essa regra: o `CLAUDE.md` proíbe, e o `tools/segredo/` existe pra ele não precisar.
  - Um hook barra o prompt que tem cara de chave antes de ele sair da máquina.
  - `tools/segredo/`: o Claude usa uma chave num comando sem ver o valor.
  - `tools/git-backup.sh`: o backup para se encontrar dado de cliente ou segredo versionado.

## Por que as regras existem

Cada regra nasceu de um erro real:

- Um `git filter-branch` apagou 1.179 arquivos do disco de trabalho. Hoje os comandos que reescrevem histórico ficam bloqueados na configuração.
- Alguém colou uma chave no chat. Daí vieram o hook e o `tools/segredo/`.
- Uma pesquisa feita por IA trouxe vagas "reais" que eram inventadas. Daí o portão de fonte.
- Consertos em cadeia transformavam um bug em três. Daí o `/debug-loop`.

## Como usar

1. Clone o repositório e abra a pasta no Claude Code.
2. No `CLAUDE.md`, preencha "O negócio hoje" e "Prioridades".
3. Em `references/voice.md`, cole 2 ou 3 frases suas.
4. Rode `python3 tools/aios-check.py` pra conferir o tronco.
5. Opcional: instale o `tools/segredo/` como root (passo a passo no README dele).
6. Opcional: crie um repositório privado pro backup, ligue ele com `git remote add backup <url-do-privado>` e use `tools/git-backup.sh`. O backup nunca vai pro `origin`, que é este repositório público.

Teste do segredo: `python3 -I tools/segredo/teste.py`.

## Módulos

O núcleo serve pra qualquer negócio. As capacidades de negócio entram como módulos, cada um com suas skills, processos e ferramentas:

| Módulo | Pra quê |
|---|---|
| Marketing e tráfego | estratégia de funil, criativo de anúncio, revisão de copy, conteúdo orgânico, leitura de campanha na Meta |
| Automação | desenhar a automação antes do código e provar com número que ela cumpre o papel |
| Engenharia reversa | desmontar um produto, software, código, anúncio ou automação e desenhar a sua versão; auditar código com prova em cada achado |
| Web e sites locais | UX, site de negócio local, página com história no scroll, checagem automática de site |
| Vídeo | vídeo explicativo com cena em HTML, narração por IA conferida por outro modelo e legenda |
| Estudo | aula ou canal vira transcrição e prints no wiki, sem IA e sem custo |

Alguns módulos trazem skills conhecidas de terceiros, com licença MIT, que ficam com o texto e a licença do autor dentro da pasta. Mercado BR vem depois. O que cada módulo instala, e como tirar um que você não usa: `references/modulos.md`.

As ferramentas rodam sem `npm install`: Node 22 ou mais novo, Python 3, ffmpeg e um Chromium. Detalhe no README de cada pasta em `tools/`.

## Estrutura

```
CLAUDE.md               roteador, carrega em toda sessão
.claude/settings.json   bloqueios e hook
.claude/hooks/          barra segredo no prompt
.claude/skills/         núcleo (aios-sync, wiki, debug-loop) e as skills dos módulos
decisions/              log, índice gerado, pendências
wiki/                   esquema, índice, log, fontes em raw/
references/             voz, mapa de skills, módulos, processos (sops/)
automations/            uma automação, uma pasta, com o desenho
frentes/                uma aposta, uma pasta
archives/               o que saiu de circulação
tools/                  checagem, índice, segredo, backup; web/, video/, automacao/, lib/
connections.md          sistemas que o AIOS alcança
```

## Licença

MIT. Ver `LICENSE`.
