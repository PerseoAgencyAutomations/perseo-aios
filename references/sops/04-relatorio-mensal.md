# SOP-04 · Relatório mensal

**Dispara:** fim do mês ou do ciclo de cada cliente.
**Resultado:** relatório enviado, call de revisão feita, próximo ciclo aberto.
**Módulo:** Marketing e tráfego.

O que segura o cliente é número honesto, mês a mês.

## Passos

| # | Passo | Dono | Saída |
|---|---|---|---|
| 1 | Puxar as métricas do período | operador (export do Gerenciador) | números brutos com data |
| 2 | Descontar tráfego inválido, se houver medição | `traffic-manager` | ROAS real e gasto perdido |
| 3 | Montar o relatório: o que funcionou, o que não funcionou, próximos testes | operador | relatório |
| 4 | Revisar o texto | `references/voice.md` | texto aprovado |
| 5 | Enviar e marcar a call | operador | entregue |
| 6 | Call: próximos ângulos | operador + `marketing-strategist` | plano do próximo ciclo |
| 7 | Abrir o ciclo seguinte | SOP-03 | backlog |

## Portões

- Número sem origem não entra no relatório. Cada métrica diz de onde veio e de que período.
- Resultado ruim entra com a explicação e o próximo teste, não some.

## Ciclo

Volta pro SOP-03 com os ângulos do passo 6.
