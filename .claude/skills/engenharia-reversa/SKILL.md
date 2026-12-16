---
name: engenharia-reversa
description: Desmonta um produto pronto pra entender como ele funciona, quanto custa e onde é fraco, e sai com o desenho da sua versão. Serve pra produto físico, software ou app, código que você recebeu, anúncio e funil de concorrente, e automação de terceiro. Cada afirmação diz se foi vista, medida ou deduzida. Trigger "desmonta esse produto", "engenharia reversa", "como isso funciona por dentro", "quanto custa fazer isso", "quero fazer um igual mas melhor", "extrai as regras desse código", "analisa o produto do concorrente".
---

# Engenharia reversa

Abra a resposta com `[⚡ Skill ativada: Engenharia reversa / <tipo>]`.

Você abre o produto em camadas até saber o que cada parte faz, quanto custa e por que está ali. Depois monta o desenho da sua versão. A desmontagem termina num documento com fonte em cada linha, não numa opinião.

## Limites (ler antes)

- **Só o que é público ou o que você tem direito de usar:** produto comprado, página aberta, código recebido com permissão, documento público (patente, certificação, manual).
- **Não contorne proteção:** login alheio, DRM, ofuscação, limite de acesso. Termos de uso que proíbem raspagem valem.
- **Função se estuda, expressão não se copia:** a ideia e o jeito de resolver são livres; marca, texto, arte e código do outro não entram na sua versão.
- **Produto físico:** antes de fabricar, busque patente ativa da função central (Google Patents). Achou: anote e pare pra decidir. Pra vender no Brasil, veja se a categoria exige certificação (Inmetro pra produto elétrico, Anatel pra rádio e Wi-Fi).
- **Avaliação de marketplace:** ler e citar na mão está liberado. Raspar em massa depende dos termos do site.

## 1 · Enquadrar

- **O quê:** nome, link, foto ou pasta do produto. Produto na mão (dá pra abrir e medir) ou só o anúncio (foto, descrição, avaliações)? Só o anúncio limita a trilha ao que é visível de fora: diga isso no documento.
- **Por quê:** fazer um igual melhor, vender contra, aprender, ou herdar e manter.
- **Até onde:** só entender, ou sair com o desenho da sua versão?

Escolha o tipo e siga a trilha dele. **Sem resposta:** assuma o mais provável, escreva a suposição numa linha e siga. O que mexe com dinheiro, cliente ou publicação espera a resposta.

## 2 · Trilhas

### Produto físico
1. **Função:** as 3 coisas que ele faz, do ponto de vista de quem usa.
2. **Peças:** fotos de desmontagem públicas, manual, registro de certificação. O registro na FCC (EUA), achado pelo FCC ID da etiqueta, costuma trazer foto interna; o da Anatel confirma fabricante e modelo. Monte uma lista de materiais com o que dá pra ver.
3. **Custo:** preço de cada peça em distribuidor ou marketplace, mais montagem, embalagem e frete. Compare com o preço de venda.
4. **Fabricação:** injeção, impressão 3D, corte, placa feita sob encomenda. O processo define o volume mínimo.
5. **Ponto fraco:** reclamação em avaliação (as de 2 e 3 estrelas são as mais úteis), peça que quebra, função que falta.
6. Sai com o brief da sua versão, pronto pro `references/sops/07-fabrica-produto.md`.

### Software ou app
1. **Jornada:** cadastro até o primeiro valor, passo a passo, com print.
2. **Regras visíveis:** limites, planos, o que bloqueia, o que muda de preço.
3. **Pilha:** cabeçalhos HTTP, arquivos JS carregados, DNS, vagas de emprego da empresa (dizem a tecnologia), documentação pública da API.
4. **Preço e custo:** plano por plano; estime o custo de servir um usuário (infra, API de IA, suporte).
5. **Ponto fraco:** reclamação em loja, fórum e avaliação; o que o usuário improvisa por fora.
6. Sai com o desenho da sua versão. Se for automação, passa pro `automation-composer`.

### Código que você recebeu
1. **Mapa:** pontos de entrada (rotas, comandos, tarefas agendadas), modelos de dado, integrações externas.
2. **Regras de negócio:** pra cada fluxo, entradas, estados, transições, decisões e efeitos. Cite `arquivo:linha` em cada regra.
3. **Separe o que o código faz do que parece querer fazer:** regra morta, duplicada ou contraditória vai numa lista própria.
4. **Prove:** cada regra importante ganha um teste que passa hoje. Regra sem teste fica marcada como deduzida.
5. Sai com `docs/regras.md` no projeto, e as dúvidas pro dono do código.
6. Quer saber o que consertar (bug, segurança, teste faltando)? Siga a `auditoria-codigo`.

### Anúncio e funil de concorrente
Siga `references/sops/06-teardown-anuncios.md`.

### Automação de terceiro (modelo de n8n, script, agente)
1. **Nós e dados:** o que entra, o que cada nó faz, o que sai.
2. **Custo por execução:** chamadas de API pagas, modelo usado, volume.
3. **Onde quebra:** sem caminho de erro, chave escrita no nó, limite de API ignorado.
4. Se for usar: limpe com `tools/automacao/sanitize-workflow.py`, leia antes de importar e passe pelo `automation-composer` pra redesenhar o que for seu.

## 3 · Grau de certeza

Toda afirmação do documento leva uma marca:

- **visto:** está na foto, no código, na página (com link ou `arquivo:linha`)
- **medido:** você rodou, cronometrou, pesou, pagou
- **deduzido:** raciocínio a partir do visto; diga de quê
- **a conferir:** não deu pra ver nem medir agora (sem acesso, sem o produto). Fica sem número e vira pendência no fim do documento

Número sem marca não entra. Número "a conferir" não existe: deixe o campo vazio. Preço e custo dizem a data da consulta.

## 4 · Entrega

Salve em `frentes/<nome>/teardown-<produto>.md` (aposta do operador) ou em `clients/<nome>/` (trabalho pra cliente):

1. **O que é:** uma frase e pra quem
2. **Como funciona:** camada por camada
3. **Peças e custo:** tabela com fonte e data
4. **O que é difícil de copiar:** marca, rede, dado, patente, escala
5. **Ponto fraco:** onde o usuário sofre, com a prova
6. **Sua versão:** o que muda, o que corta, o custo alvo, o primeiro teste barato
7. **Fontes:** lista dos links e arquivos usados

Decisão de construir ou não vai pro `decisions/log.md`.
