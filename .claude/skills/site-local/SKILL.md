---
name: site-local
description: Monta e confere o site de um negócio local (clínica, pet shop, prestador de serviço, restaurante) a partir dos dados do perfil dele, pra prévia de venda ou pra entrega. Base única de dados, página de uma rolagem, telefone e WhatsApp clicáveis, fotos tratadas, cartão de compartilhamento, checagem automática. Trigger "site pra esse negócio", "prévia do site", "site local", "monta o site do cliente", "site pra clínica", "site pro pet shop".
---

# Site local

Abra a resposta com `[⚡ Skill ativada: Web / site-local]`.

Site de negócio local tem um trabalho: fazer quem achou o negócio no Google ligar, chamar no WhatsApp ou ir até lá. O processo de venda e entrega está em `references/sops/08-site-local.md`.

## 1 · Base do negócio

Antes de qualquer HTML, escreva `clients/<nome>/base.json`. A pasta `clients/` fica fora do git e não vem no clone: crie na primeira vez.

```json
{
  "nome": "", "segmento": "", "cidade": "", "endereco": "", "mapa_url": "",
  "telefone": "", "whatsapp": "", "horario": [["seg a sex", "8h às 18h"]],
  "servicos": [{"nome": "", "linha": "", "preco": "a partir de R$ 0"}],
  "area_atendida": [], "pagamento": [], "diferenciais": [],
  "avaliacao": {"nota": null, "quantidade": null, "fonte": "Perfil da Empresa no Google, AAAA-MM-DD"},
  "como_funciona": ["", "", ""], "depoimentos": [{"texto": "", "autor": "", "autorizado": false}],
  "whatsapp_texto": "Oi! Vim pelo site e quero agendar.",
  "registro_profissional": "", "redes": {"instagram": ""},
  "fotos": [], "cores": {"marca": "", "escura": "", "destaque": ""}
}
```

- Fonte de cada campo: perfil público do Google, site antigo, ou o próprio dono. Campo sem fonte fica vazio, não inventado.
- Prévia de venda usa só dado público. Entrega usa o que o dono confirmou.
- **Demonstração** (portfólio, teste, negócio inventado): marque `"_ficticio": true` na base e escreva "(fictício)" em todo dado inventado. Nunca use nome ou endereço de negócio real numa demonstração.
- **Profissão regulada** (veterinário, médico, dentista, psicólogo, advogado): o conselho exige nome e registro do responsável técnico, e restringe preço, foto de antes e depois e promessa de resultado. Confira a regra do conselho antes de publicar.
- A mesma base alimenta o site e o atendimento automático, se houver. Preço mudou, muda num lugar só.

## 2 · Estrutura da página

Não existe gerador de página neste módulo: escreva o HTML (ou o projeto na pilha que o operador usa) lendo a base. Repetiu o mesmo nicho três vezes, transforme em modelo.

Prévia de venda: `<meta name="robots" content="noindex">` no `<head>` desde o primeiro arquivo.

Uma rolagem, nesta ordem:

1. **Topo:** nome, o que faz em uma linha, cidade, botão de WhatsApp e de ligar. Foto real da fachada ou do serviço.
2. **Prova:** nota e número de avaliações do Google, com a data. Dois ou três depoimentos curtos, com permissão.
3. **Serviços:** cartões com nome, uma linha e preço ou "a partir de".
4. **Como funciona:** três passos, do contato ao atendimento.
5. **Onde fica:** endereço, mapa, horário, área atendida.
6. **Chamada final:** repete o WhatsApp e o telefone.

No celular, o botão de WhatsApp fica visível na primeira tela. Telefone sempre `tel:`, WhatsApp sempre `https://wa.me/55DDDNUMERO` com texto pronto (`?text=`).

## 3 · Fotos e cartão

- Fotos do perfil: `python3 tools/web/foto-nitida.py fotos/*.jpg --saida public/fotos` (gera 3 larguras pra `srcset`).
- Foto do celular do dono: use a original.
- Cartão de compartilhamento: `python3 tools/web/og-card.py` com a fachada; o selo só com a nota real. Aponte `og:image` pra ele: é a foto que aparece quando o link cai no WhatsApp.

## 4 · Conferir antes de mostrar

```bash
node tools/web/checa-site.mjs https://endereco-do-site --local
node tools/web/checa-site.mjs site/index.html --local      # antes de publicar
```

Zero falha. Os avisos, um por um: conserte ou diga por que fica. Depois, leia a página de cima a baixo no celular de verdade.

Pra auditoria visual e ajuste de layout, chame a `web-designer`.

## Regras

- Nada de nota, número de clientes ou "anos de experiência" sem fonte.
- Depoimento só com permissão de quem escreveu.
- Senha do cliente nunca entra em arquivo nem no chat. Acesso é concedido na conta dele.
- Prévia publicada pra venda continua com `noindex` até o dono aprovar.
