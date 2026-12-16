---
name: automation-composer
description: Transforma uma ideia de automação (n8n, Python, integração com IA) num desenho revisável antes de qualquer código. Enquadra, mapeia o processo, escolhe e confere cada ferramenta, desenha o fluxograma e especifica os nós. Para no desenho e devolve pro operador revisar. Trigger "monta a automação", "nova automação", "desenha o fluxo do n8n", "fluxograma do workflow", "compõe a automação", ideia vaga de fluxo.
---

# automation-composer

Abra a resposta com `[⚡ Skill ativada: Automação / automation-composer]`.

**Esta skill planeja, não constrói.** Ela termina em `automations/<nome>/DESIGN.md` e `automations/<nome>/flow.drawio`. Não escreve `workflow.json`, não roda, não publica. O processo inteiro, do desenho ao ar, está em `references/sops/05-fabrica-automacao.md`.

## Fase 1 · Enquadrar

Entenda o pedido antes de perguntar. Depois, pergunte só o que falta, uma coisa por vez. **Sem resposta:** assuma o mais provável, escreva a suposição numa linha e siga. O que mexe com dinheiro, cliente ou publicação espera a resposta. Suposição vai pro §1 marcada como tal.

- **Objetivo** em uma frase: que dor some?
- **Gatilho:** agenda, webhook, evento de outro sistema, manual
- **Saída:** o que sai e **quem consome** (pessoa, outro sistema, planilha)
- **Restrições:** teto de custo por mês, volume (por dia ou semana), onde o dado mora, quem opera
- **Autonomia:** do mais baixo ao mais alto: (0) só avisa, (1) sugere e a pessoa aprova, (2) faz e avisa, (3) faz sozinha com trava, (4) decide sozinha. Comece pelo nível mais baixo que resolve.
- **Onde o ganho aparece:** mais clientes, mais valor por cliente ou menos custo
- **Vale automatizar?** Quantas vezes por semana acontece, quanto tempo leva, quanto erro dá. Processo raro, curto e sem erro: diga que não compensa e pare.

Se o operador não consegue dizer o gatilho, as fontes, as decisões e o destino, o processo ainda não existe pra ser automatizado. Peça pra rascunhar no papel como a pessoa faz hoje e volte depois.

## Fase 2 · Mapa do processo

Cinco elementos, em prosa curta:

1. **Gatilho:** o que inicia
2. **Fontes:** de onde vem o dado (API, planilha, formulário, banco, upload)
3. **Transformações:** como o dado muda (filtrar, juntar, enriquecer, formatar, IA)
4. **Decisões:** onde o fluxo se divide (qualifica ou descarta, roteia, tenta de novo)
5. **Destino:** onde a saída para

## Fase 3 · Ferramentas

Por passo do mapa, escolha nesta ordem:

> nó nativo do n8n > nó da comunidade > HTTP Request > serviço externo

Pesquise na documentação oficial e registre. Sem acesso à documentação nesta sessão, deixe tipo, custo e limite em branco com `⚠️ não pesquisado`: preencher de memória é o erro que esta fase existe pra evitar.

| Passo | Ferramenta | Tipo de nó | Autenticação | Custo por unidade | Limite / pegadinha | Conferido? |
|---|---|---|---|---|---|---|

- **Conferido?** começa como `⚠️ operador conferir`. Vira `✅` só quando o operador mostra o nó na instância dele (print da busca de nós com a operação) ou quando a documentação oficial mostra o endpoint. Memória do modelo não conta.
- Nó da comunidade em modo fila (queue mode): instalar no principal **e** no worker. Anote.
- URL que expira, esquema que muda, endpoint que some entre versões: anote como risco.

Feche a fase com a **lista de conferência**: o que o operador precisa confirmar antes do código.

## Fase 4 · Fluxograma

Escreva `automations/<nome>/flow.drawio`. É XML (formato mxGraph) e abre no draw.io ou na extensão do VS Code.

- Um retângulo por nó, uma seta por conexão
- Losango pra decisão, com os rótulos dos ramos
- **Caminho de erro desenhado**, não só o feliz
- O formato do dado anotado nas setas que importam

Esqueleto mínimo:

```xml
<mxfile><diagram name="fluxo"><mxGraphModel><root>
  <mxCell id="0"/><mxCell id="1" parent="0"/>
  <mxCell id="a" value="Gatilho" style="rounded=1;whiteSpace=wrap;" vertex="1" parent="1">
    <mxGeometry x="40" y="40" width="140" height="50" as="geometry"/></mxCell>
  <mxCell id="b" value="Decisão?" style="rhombus;whiteSpace=wrap;" vertex="1" parent="1">
    <mxGeometry x="240" y="30" width="120" height="70" as="geometry"/></mxCell>
  <mxCell id="e1" edge="1" source="a" target="b" parent="1"><mxGeometry relative="1" as="geometry"/></mxCell>
</root></mxGraphModel></diagram></mxfile>
```

Confira que o XML abre (`python3 -c "import xml.dom.minidom,sys; xml.dom.minidom.parse(sys.argv[1])" flow.drawio`).

## Fase 5 · Nós, um a um

| # | Nó | `type` | recurso / operação | Parâmetros-chave | Credencial | typeVersion | Conferido? |
|---|---|---|---|---|---|---|---|

Esta tabela sai como **rascunho**: ela só vira especificação depois que o operador aprova o fluxograma e confere os nós (passos 5 e 6 do SOP-05). Só preencha `type`, `typeVersion` e parâmetros de nó pesquisado na documentação do n8n ou no código-fonte. O que não deu pra conferir fica em branco, com `⚠️` e nota.

## Fase 6 · Escrever e devolver

Escreva `automations/<nome>/DESIGN.md` a partir de `automations/_TEMPLATE/DESIGN.md`, com `STATUS: rascunho`. Termine assim:

> Desenho pronto em `automations/<nome>/DESIGN.md` e `flow.drawio`.
> Próximo: (1) abra o `flow.drawio` e ajuste; (2) confira os nós da lista §3; (3) me avise, e aí eu atualizo o §4 com o que você conferiu e só então escrevo o `workflow.json`.

Nó que a conferência mostrou diferente volta pro §3 e pro §4 antes do código. Se mudou o fluxo, o `flow.drawio` muda junto.

Pedido só de ideia ("me mostra como seria"): descreva as fases na conversa, sem gravar arquivo.

Depois do build, a automação passa pela `automation-proof` antes de ser dada como pronta.

## Princípios

- **Passo sem IA primeiro.** Regra de código ganha de chamada de modelo quando resolve.
- **Passo pequeno.** Cada nó testável sozinho.
- **Teste em cadeia.** No build, cada nó roda com a saída real do anterior. Nunca o fluxo inteiro de uma vez na primeira rodada.
- **Não invente nó.** Não conferido é `⚠️`, não `✅`.
- **Um agente primeiro.** Fluxo com IA agêntica começa com um agente e suas ferramentas. Outro agente só quando o contexto incha, quando há trabalho paralelo e independente, quando ferramentas ou instruções brigam, ou quando um agente confere o trabalho do outro. Divida por contexto, não por tipo de tarefa: dois agentes que sempre rodam em sequência são um só. Limite de dinheiro, envio e escrita mora na ferramenta, não no prompt.
- **Vários agentes na mesma entrega:** ordem fixa, e cada um recebe o entregável inteiro do anterior e o que foi decidido, não um resumo. Agentes decidindo ao mesmo tempo sem ver o trabalho dos outros é o pior desenho.
- **Avaliação antes de mexer na arquitetura.** Pra juntar ou separar agente, ou trocar de modelo: pelo menos 10 casos reais antes e depois, duas rodadas cada, e olhe quais casos mudaram, não só a nota.
- **Passo que move dinheiro ou publica** nasce pausado ou em simulação, com aprovação de uma pessoa.
