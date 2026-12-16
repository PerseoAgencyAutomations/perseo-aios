# SOP-08 · Site pra negócio local

**Dispara:** decisão de vender site (com chat, WhatsApp e anúncio no Google) pra negócio local de um nicho.
**Resultado:** cliente com site no ar, medição ligada e o primeiro contato chegando na primeira semana.
**Módulo:** Web e sites locais. Skills: `site-local`, `web-designer`, `traffic-manager` (leitura de anúncio), `automation-composer` (atendimento automático).

**A regra que define a ordem:** o que já existe sai na semana 1. Dono de negócio local cancela se não vê nada nos primeiros dias, e o anúncio no Google é o que traz o primeiro contato. O que precisa ser construído ou testado sai depois.

## 1. Antes de vender (uma vez por nicho)

**Operador**
1. Decide nicho, cidade, preço e canal. Registra em `decisions/log.md`.
2. Cria a conta de administrador do Google Ads (MCC), pra gerenciar a conta de cada cliente sem pagar por ela.
3. No Planejador de palavras-chave, puxa custo por clique e volume dos termos do nicho na cidade. Esse número vai pra ligação.
4. Fecha o modelo de contrato: escopo, preço, limite de alterações por mês, verba de anúncio paga pelo cliente direto ao Google, cancelamento, e o papel de cada um na LGPD (quem trata os dados de quem fala com o atendimento automático).

**Modelo**
1. Roteiro da ligação pro nicho.
2. Modelo de site do nicho: uma base que muda só os dados (nome, serviços, fotos, horário, mapa).
3. Página da oferta, pra mandar depois da ligação.

## 2. Venda

1. **Ligação.** Pergunte quem atende quando o dono está no serviço, por onde o cliente chega hoje, e se ele já anunciou no Google.
2. **Se houver interesse, prévia em 24 horas:**
   - o site montado com os dados públicos do perfil dele no Google
   - o custo por clique na cidade
   - o link mandado no WhatsApp, com o cartão de compartilhamento (`tools/web/og-card.py`)
3. **Fechamento:** contrato e taxa de implantação.

## 3. O que pedir ao cliente

**No fechamento:** contrato assinado, taxa paga, CPF ou CNPJ, verba mensal do anúncio e forma de pagamento.

**Dados do negócio** (formulário ou 15 minutos de conversa):
- serviços com preço ou faixa, e o preço que o atendimento automático **não** pode dar
- área atendida, horário, formas de pagamento, garantia
- as perguntas que ele mais recebe e como responde
- quando o atendimento passa pra ele: emergência, reclamação, orçamento grande
- quem recebe o aviso de contato, e em qual WhatsApp
- fotos do celular (serviço feito, equipe, fachada) e o logo

**Acessos: ele faz o login, você guia. Nunca peça senha.**
- Conta do Google Ads no nome dele, com o cartão dele, ligada à sua MCC.
- Perfil da Empresa no Google: acesso de gerente pra você, ou ele mesmo põe o link do site.
- Domínio no CPF ou CNPJ dele: se ele sair, o domínio é dele.

Dados do cliente moram em `clients/<nome>/`, fora do git.

## 4. Entrega

### Semana 1

| # | Passo | Pronto quando |
|---|---|---|
| 1 | Base do negócio: uma lista única que alimenta o site e o atendimento | o cliente confere e aprova |
| 2 | Site no ar no domínio dele | `node tools/web/checa-site.mjs <url> --local` sem falha, e lido de cima a baixo no celular |
| 3 | Fotos tratadas (`tools/web/foto-nitida.py`) e cartão de compartilhamento | o link no WhatsApp mostra a foto |
| 4 | Medição: conversão de clique no WhatsApp, no telefone e no formulário | um clique de teste aparece no Google Ads |
| 5 | Anúncio de pesquisa por cidade e raio, palavras negativas, recurso de chamada | anúncio aprovado e rodando |
| 6 | Link do site no Perfil da Empresa | o link aparece no Maps |

### Semana 2

| # | Passo | Pronto quando |
|---|---|---|
| 7 | Atendimento automático no site ou no WhatsApp, desenhado pelo SOP-05 | provado pela `automation-proof` com os casos do nicho |
| 8 | Aviso pro dono quando entra contato | primeira conversa real respondida e o aviso chegou |

### Todo mês

- Relatório (semanal no primeiro mês): cliques, ligações, conversas, contatos e custo por contato.
- Anúncio: termos de busca, palavras negativas, lances.
- Preço do cliente mudou, a base muda junto.
- Custo de IA e erros conferidos.

## 5. Portões

- Prévia só com dado público do perfil, e só mostrada ao dono do negócio.
- Nota e número de avaliações no site ou no cartão só se forem os reais do perfil.
- Atendimento automático não vai ao ar sem prova com os casos do nicho.
