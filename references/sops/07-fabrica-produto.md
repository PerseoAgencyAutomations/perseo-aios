# SOP-07 · Fábrica de produto físico

**Dispara:** ideia de produto físico, pedido de cliente, ou desmontagem (`engenharia-reversa`) que terminou em "dá pra fazer melhor".
**Resultado:** `frentes/<nome>/` com brief, arquitetura, lista de materiais, pacote de fabricação, firmware e render. O que existe no fim depende do corte.
**Módulo:** Engenharia reversa.

**Princípio:** o gargalo é dinheiro e prazo de entrega, não o desenho. Toda etapa barata acontece antes de qualquer etapa cara. Desenho antes de compra, compra antes de solda.

## Cortes (decidir na F0)

| Corte | Escopo | Pra quê | Prazo alvo | Custo direto |
|---|---|---|---|---|
| **A · Conceito** | F0 a F2, F5, F8. Sem eletrônica real, sem compra | conteúdo, apresentação, teste de demanda | 3 dias | quase zero |
| **B · Pacote de fábrica** | F0 a F6, até o carrinho montado, sem comprar | entregável vendável: do brief ao pacote | 2 semanas | só ferramenta |
| **C · Peça física** | tudo, com compra e teste de bancada | produto de verdade | B + 3 a 5 semanas de entrega | placa, gabinete, frete |

**Nunca entre no C sem o B fechado e revisado.** Placa errada só aparece depois de paga.

## Fases

| # | Fase | Dono | Saída |
|---|---|---|---|
| F0 | **Enquadrar:** o produto em uma frase, quem usa, as 3 funções obrigatórias, custo unitário alvo, volume (1 protótipo ou 50?), corte | operador + modelo | `BRIEF.md` |
| F1 | **Conceito visual:** 3 direções (silhueta, material, cor, controles), com referência nomeada em vez de descrição vaga | modelo de imagem | `concept/` e uma escolhida **(portão 1)** |
| F2 | **Arquitetura:** microcontrolador, entradas e saídas, alimentação, conexão, mecânica. Sem número de peça ainda | modelo + operador | `ARCH.md` |
| F3 | **Peças e datasheets:** número de peça real por bloco; preço, estoque, footprint, tensão, pegadinha. Datasheet lido e resumido. Use modelo forte nesta fase | modelo pesquisa, operador confere | `bom.csv`, `datasheets/notas.md` **(portão 2)** |
| F4 | **Eletrônica:** esquemático, placa, checagem de regras limpa, pacote de fabricação (gerber, lista, posição de montagem). KiCad por script (`pcbnew`, `kicad-cli`) | modelo, operador revisa footprint | `ecad/`, `fab/` |
| F5 | **Mecânica:** gabinete em CAD por código (build123d ou CadQuery), com as medidas amarradas na placa. Sai STEP e STL | modelo | `cad/*.py`, `cad/out/` |
| F6 | **Compra:** reconferir preço e estoque, montar o carrinho e **parar**. O clique é humano | modelo monta, **operador clica** **(portão 3)** | pedido |
| F7 | **Firmware e bancada:** firmware mínimo que prova um periférico de cada vez. A função completa só depois | modelo + operador | `fw/`, registro de bancada |
| F8 | **Render:** vista explodida animada a partir do STEP, no Blender sem interface (`blender -b -P`). 9:16 pra post, 16:9 pra apresentação | modelo | `render/` |
| F9 | **Fechar:** custo unitário real contra o alvo, o que quebrou, versão 2 da arquitetura | operador + modelo | entrada em `decisions/log.md` |

## Estrutura da pasta

```
frentes/<nome>/
  BRIEF.md   ARCH.md   bom.csv   README.md
  concept/   datasheets/   ecad/   fab/
  cad/       fw/           render/
```

## Portões

- **Portão 1:** nenhuma engenharia sem conceito escolhido. Trocar a silhueta depois da placa custa a placa.
- **Portão 2:** nenhum roteamento sem a lista de materiais conferida pelo operador. Footprint errado é a falha mais comum e a mais cara.
- **Portão 3:** **o modelo nunca recebe credencial de pagamento.** Ele monta o carrinho, o operador clica.
- Nada fica pronto porque o script rodou. No corte C, pronto é o botão funcionando na mão.

## Ciclo

- Falha na bancada (F7) volta pra arquitetura (F2), não vira gambiarra no firmware.
- Bloco que se repete em 3 produtos (fonte, USB, placa de botões) vira módulo reaproveitável.
