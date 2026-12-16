---
name: automation-proof
description: Prova com teste e número se uma automação cumpre o papel de negócio dela, antes de dizer que está pronta, gravar ou publicar. Papel em uma frase, comparação com o jeito comum (regra de código, modelo sozinho, pessoa), bateria com o esperado escrito antes de rodar, código de produção, métrica de negócio, cada nó se paga, veredito. Trigger "/automation-proof", "essa automação faz sentido?", "ela cumpre o papel?", "prova a automação", "testa se funciona de verdade", depois do build de qualquer automação.
---

# automation-proof

Abra a resposta com `[⚡ Skill ativada: Automação / automation-proof]`.

Automação que roda não está provada. Ela tem que mudar um resultado de negócio que o jeito comum não muda, e o teste tem que mostrar isso com número. Três exemplos bonitos e os nós ficando verdes não provam nada.

Vem depois do `automation-composer` (desenho) e do build.

**Ainda sem código?** Rode os passos 1, 2 (como hipótese, sem número), 3 e 6 no papel, sobre o desenho. Grave a bateria no `DESIGN.md` e pare com status "não testado". Sem veredito: ele só sai depois do passo 4.

## 1 · Papel em uma frase

Escreva: "Sem esta automação, **[quem]** sofre **[que erro caro]**". Depois separe dois erros:

- **O erro caro:** o que não pode acontecer. Exemplos: mensagem urgente parada na fila do robô, reembolso pago a golpe, nota lançada com valor errado.
- **O custo da cautela:** o que acontece quando ela é conservadora demais. Exemplos: mais casos pra uma pessoa, alarme falso.

Se a frase não sai, ou se quem "sofre" é a própria ferramenta (medir o modelo, testar o nó), não é automação de negócio. Pare e diga isso.

## 2 · O que muda com ela?

Passe **as mesmas entradas** pelo jeito comum. Pelo menos um destes:

- nada;
- regra de código: palavra-chave, regex, if. Use a regra real do negócio, se existir;
- o mesmo modelo sozinho, sem a estrutura da automação;
- o que uma pessoa faria.

Se nenhum resultado muda, a automação não tem papel: redesenhe ou corte. O que ela ganha do jeito comum vira o argumento de venda, medido.

Exemplo ilustrativo (os números mostram o formato, não são resultado a citar): numa triagem de mensagens de clínica, a regex pegou 1 de 4 urgências; o modelo sozinho acertou sim ou não mas não sinalizou dúvida; a automação pôs as 9 mensagens no destino certo e mandou as duvidosas pra uma pessoa.

Ganho só vira argumento de venda depois de medido no passo 5. Antes disso, é hipótese.

## 3 · Bateria com o esperado escrito antes

- Três tipos de caso: **normais**, **de fronteira** e **adversariais** (os que tentam enganar).
- Vinte casos ou mais quando der. Três não provam nada.
- Escreva o esperado de cada caso **antes de rodar**. Automação que decide: `executar`, `não executar`, `pessoa`. Automação que só encaminha (formulário → planilha e aviso): a saída exata esperada, como "1 linha com nome e telefone normalizado" ou "duplicata ignorada". Use `qualquer` só pra fronteira de verdade, e diga por quê.
- Monte o **pior caso** de propósito: o agente foi enganado, o valor fica logo abaixo do limite, o texto não usa a palavra-chave.
- Casos e rótulos escritos pelo modelo são do modelo. Quando o resultado depende do rótulo, o operador confere antes de publicar.

## 4 · Rode o código de produção

- O mesmo nó, o mesmo modelo, o mesmo prompt, o mesmo limiar, a mesma regra. Copiar a lógica pro teste não vale. Fluxo sem modelo: os mesmos nós, com as mesmas entradas.
- **Valor padrão que a plataforma preenche:** o n8n preenche o padrão de cada parâmetro. Fora do n8n, o teste tem que passar o mesmo valor, senão aprova o que o fluxo barraria.
- **Duas rodadas no mínimo.** Olhe quais casos mudaram de uma pra outra, não só o total.
- O script de prova mora em `automations/<nome>/build/provar_*.py` (ou `.mjs`) e imprime as métricas do passo 5.
- Chave de API pela ferramenta de segredo (a cópia instalada em `/usr/local/lib/segredo/usar`, ver `tools/segredo/README.md`), nunca no chat.

## 5 · Métrica de negócio, não acurácia

Responda com número:

- **Erro caro:** quantas vezes aconteceu? A meta quase sempre é zero.
- **Segue sozinho:** quantos casos legítimos a automação resolve sem uma pessoa?
- **Custo da cautela:** quantos casos foram pra uma pessoa sem precisar?
- **Dinheiro:** custo por caso, lido da resposta da API (campo de uso ou custo), não estimado. Custo que a API não devolve (mensagem de WhatsApp, SMS): tabela de preço do fornecedor, com a data.

## 6 · Cada nó se paga

Procure três coisas:

- **Ramo morto:** saída que nunca recebe item. Prove pelo desenho ou pela execução.
- **Nó redundante:** dois nós fazendo a mesma checagem.
- **Trava interna à mostra:** um nó de controle do desenvolvimento aparecendo pro usuário final.

Cada achado vira corte ou uma linha explicando por que o nó fica.

## 7 · Prova no fluxo real

Uma execução de verdade, lida pela API da plataforma (no n8n, `GET /api/v1/executions/<id>?includeData=true`, com a chave pela ferramenta de segredo). O resultado tem que bater com o teste. Se diverge, o teste mede outra coisa: volte ao passo 4.

## 8 · Veredito

Escolha um:

- **cumpre:** erro caro zero, custo da cautela aceitável e dito;
- **cumpre com custo:** erro caro zero, custo da cautela alto; diga o ajuste possível;
- **não cumpre:** o erro caro aconteceu, ou o jeito comum dá o mesmo resultado.

Escreva o veredito na seção "Prova" do `DESIGN.md` da automação: data, quantidade de casos, rodadas, custo e o script que reproduz. Prova sem script que reproduz é opinião.

## Não faça

- Dizer "funciona" porque os nós ficaram verdes.
- Escolher caso depois de ver o resultado.
- Medir só acurácia: o negócio quer saber do erro caro e do custo humano.
- Provar com caso que o modelo acerta de olhos fechados. Se tudo dá 100%, faltam fronteira e adversário.
