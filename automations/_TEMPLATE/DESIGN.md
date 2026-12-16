# DESIGN · <nome da automação>

> **STATUS:** rascunho
> (rascunho → fluxograma aprovado → nós conferidos → provado → no ar)
>
> Processo: `references/sops/05-fabrica-automacao.md`. Preencha §1 a §4 **antes** de escrever o `workflow.json`.

---

## §1 · Enquadrar

- **Objetivo (uma frase):**
- **Gatilho:**
- **Saída:**
- **Quem consome:**
- **Restrições:** custo por mês · volume esperado · onde o dado mora · quem opera
- **Autonomia (0 a 4):** _(comece pelo mais baixo que resolve)_
- **Onde o ganho aparece:** mais clientes / mais valor por cliente / menos custo
- **Compensa?** vezes por semana __ · minutos por vez __ · erros por mês hoje __

---

## §2 · Mapa do processo

1. **Gatilho:**
2. **Fontes:**
3. **Transformações:**
4. **Decisões:**
5. **Destino:**

---

## §3 · Ferramentas

Ordem: nó nativo do n8n > nó da comunidade > HTTP Request > serviço externo.

| Passo | Ferramenta | Tipo de nó | Autenticação | Custo por unidade | Limite / pegadinha | Conferido? |
|---|---|---|---|---|---|---|
| | | | | | | ⚠️ |

### Lista de conferência (operador)

- [ ] `<nó>`: existe na instância? _(print da busca de nós)_
- [ ] `<nó da comunidade>`: instalado no worker também? _(modo fila)_
- [ ] `<serviço externo>`: a documentação confirma o endpoint e o parâmetro?

---

## §4 · Nós, um a um

| # | Nó | `type` | recurso / operação | Parâmetros-chave | Credencial | typeVersion | Conferido? |
|---|---|---|---|---|---|---|---|
| 1 | | | | | | | ⚠️ |

---

## Fluxograma

`flow.drawio` (abre no draw.io ou na extensão do VS Code). O resumo em texto fica no `README.md`, seção Fluxo.

## Contrato de entrada e saída

_(se a automação troca dado com outro sistema: formato, onde, quem lê)_

## Prova

_(preenchida pela `automation-proof`: data, casos, rodadas, custo, script que reproduz, veredito)_
