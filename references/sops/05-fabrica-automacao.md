# SOP-05 · Fábrica de automação

**Dispara:** pedido de automação (n8n, Python, integração com IA).
**Resultado:** `automations/<nome>/` com `DESIGN.md`, `flow.drawio`, `workflow.json` e `README.md`, testado nó a nó e provado.
**Módulo:** Automação. Skills: `automation-composer` (passos 1 a 6), `automation-proof` (passo 9).

**Princípio:** desenho antes de código. O `workflow.json` é o último passo, não o primeiro. A iteração barata acontece no fluxograma e na especificação, não em remendo de JSON.

## Passos

| # | Passo | Dono | Saída |
|---|---|---|---|
| 1 | **Enquadrar:** objetivo em uma frase, gatilho, saída, quem consome, restrições, nível de autonomia, se compensa automatizar | operador + modelo | `DESIGN.md §1` |
| 2 | **Mapa do processo:** gatilho, fontes, transformações, decisões, destino | modelo + operador | `DESIGN.md §2` |
| 3 | **Ferramentas:** por passo do mapa, nó nativo > nó da comunidade > HTTP Request > serviço externo; autenticação, custo, limite, pegadinha | modelo pesquisa, operador confere | `DESIGN.md §3` e lista de conferência |
| 4 | **Fluxograma:** um retângulo por nó, decisões, caminho de erro, formato do dado | `automation-composer` | `flow.drawio` |
| 5 | **Revisão do fluxograma** | operador | fluxograma aprovado **(portão)** |
| 6 | **Especificação dos nós:** `type`, operação, parâmetros, credencial, `typeVersion`, conferidos na instância | modelo, operador confere | `DESIGN.md §4` |
| 7 | **Código:** `workflow.json` a partir da especificação. Passos sem IA primeiro. Dado real fixado no nó pra testar sem chamar a API de novo | modelo | `workflow.json` |
| 8 | **Teste em cadeia:** importar e rodar nó a nó com a saída real do anterior | operador no n8n | cada nó com sucesso |
| 9 | **Prova:** papel de negócio, comparação com o jeito comum, bateria, veredito com número. A bateria pode ser escrita já no passo 6; o veredito só sai aqui | `automation-proof` | `DESIGN.md`, seção Prova |
| 10 | **Subida gradual:** uma execução real pequena, depois parte do volume, depois tudo. Botão de desligar definido | operador | no ar |
| 11 | **README:** fluxo em texto, credenciais por nó, como testar, contrato de entrada e saída | modelo | `README.md` |

## Portões

- Nada de `workflow.json` antes do passo 5 (fluxograma aprovado) e do passo 6 (nós conferidos).
- Todo nó da comunidade conferido na instância, não na memória do modelo. Em modo fila, instalado também no worker.
- Passo que move dinheiro ou publica nasce pausado ou em simulação, com aprovação de uma pessoa.
- Antes de publicar um workflow (portfólio, GitHub): `python3 tools/automacao/sanitize-workflow.py entrada.json saida.json` e leia o diff.

## Ciclo

- Problema em produção volta pro `DESIGN.md` e pro fluxograma (passos 2 a 6), não vira remendo no JSON.
- Pedaço que se repete em 3 automações vira modelo reaproveitável.
