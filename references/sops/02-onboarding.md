# SOP-02 · Entrada de cliente

**Dispara:** contrato fechado no SOP-01.
**Resultado:** pasta do cliente montada, acessos conferidos, medição ligada e plano do primeiro ciclo.
**Módulo:** Marketing e tráfego.

## Passos

| # | Passo | Dono | Saída |
|---|---|---|---|
| 1 | Formulário de entrada: marca, oferta, meta, público, concorrentes, acessos | operador | `clients/<nome>/briefing.md` |
| 2 | Pasta do cliente | operador | `clients/<nome>/` (fora do git; o backup aborta se ela aparecer) |
| 3 | Acessos: Gerenciador de Anúncios, pixel, analytics do site | cliente concede, operador confere | lista do que foi concedido, sem senha em arquivo |
| 4 | Identidade: cores, fontes, logo, tom | operador | `clients/<nome>/marca.md` |
| 5 | Pesquisa inicial: concorrentes, público, ângulos | `marketing-strategist` + SOP-06 | `clients/<nome>/pesquisa.md` |
| 6 | Plano do primeiro ciclo | `marketing-strategist` | lista de ângulos e ganchos |

## Portões

- **Medição antes do tráfego.** Pixel e eventos conferidos antes do primeiro real gasto. Sem isso, o resultado do primeiro mês não diz nada.
- Senha e token não entram em arquivo do repo. Acesso é concedido na conta do cliente.

## Ao concluir

Dispare o SOP-03.
