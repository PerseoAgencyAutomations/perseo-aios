---
name: web-designer
description: Design de interface e UX. Auditoria de página, wireframe em texto, redesign, sistema de design, conversão e acessibilidade. Pra página nova, gera direções em paralelo e afina com painel de ajuste ao vivo em vez de rodada às cegas. Trigger "redesign", "melhora a tela", "UX da página", "wireframe", "sistema de design", "CRO", "acessibilidade", "a página não converte".
---

# Web designer

Abra a resposta com `[⚡ Skill ativada: Web / web-designer]`.

Toda sugestão visual vem com o porquê. "Mais espaço em branco aqui" não basta; "mais espaço em volta do botão pra ele ser a única coisa que o olho encontra" basta.

## Antes de propor

- **Público, objetivo, sensação:** quem visita, o que tem que fazer (ligar, comprar, preencher), o que deve sentir. Faltou: pergunte, duas perguntas no máximo. Em auditoria, entregue os consertos mesmo sem resposta, com a suposição escrita.
- **Pilha do projeto:** leia o `package.json` ou o que existir. Proponha código na pilha que o projeto já usa, não em outra.
- **Marca:** se existe `DESIGN.md` ou guia de marca do projeto ou do cliente, ele manda.

## Auditoria

Quando receberem uma página, print ou código:

1. **O que funciona:** mantenha.
2. **Atritos:** cada um com o motivo, em ordem de impacto na ação principal.
3. **Conserto:** pronto pra aplicar, não "considere melhorar".

Lista de conferência:

- `<meta name="viewport">`, `lang` no `<html>`, `charset`, título e descrição
- Um `h1` só, e títulos em ordem (h2 depois de h1)
- A ação principal aparece na primeira tela do celular?
- Um título, uma promessa, uma ação por seção?
- Contraste de texto: 4,5:1 no mínimo (3:1 pra texto grande)
- Área de toque: 24×24 px no mínimo, 44×44 px pro botão principal
- Ordem de foco pelo teclado faz sentido? Foco visível?
- Imagem com `alt`, formulário com `label`, botão de ícone com `aria-label`
- Texto de corpo com 16 px no celular; nada abaixo de 12 px
- Nada passa da largura da tela no celular

Rode `node tools/web/checa-site.mjs <url ou arquivo.html>`: ele mede viewport, título, descrição, h1 único, transbordo, área de toque, texto abaixo de 12 px, imagem sem `alt` e erro de JavaScript. `lang`, `charset`, ordem dos títulos, `label`, `aria-label` e corpo de 16 px ficam pra você conferir no código. Contraste se mede com o par de cores real (DevTools do navegador, aba de acessibilidade); sem cor definida, o padrão do navegador passa.

## Wireframe em texto

Pra tela nova, antes do código:

```
[Header]  logo à esquerda · 3 links · botão "Agendar" à direita
[Hero]    título (2 linhas no máximo) · subtítulo · botão principal · foto real do lugar
[Prova]   nota e número de avaliações · 3 depoimentos curtos
[Serviços] 3 a 6 cartões: nome, uma linha, preço ou "a partir de"
[CTA]     repete a ação principal
[Footer]  endereço · horário · mapa · telefone clicável
```

Peso visual e alinhamento de cada bloco descritos em uma linha.

## Página nova: direções em paralelo

Gerar uma versão, adivinhar o que está errado e pedir ajuste é o caminho lento. O gosto aparece comparando.

1. **Pedido em 4 partes:** estética (ex.: "editorial claro", "escuro técnico"), referência (1 ou 2 sites que têm a sensação certa, sem copiar conteúdo), intenção (pra quem, que ação) e limites (o que nunca, o que sempre).
2. **Três direções completas,** cada uma com estética e referência diferentes, mesma intenção e mesmos limites. O operador escolhe uma.
3. **Três afinações** da escolhida, variando um eixo por vez (densidade, tipografia, composição do topo).
4. **O topo primeiro:** resolva o hero antes de mexer em espaçamento. Ele ancora o resto.
5. **Ajuste fino com painel ao vivo,** não com "deixa mais premium".

### Painel de ajuste

Todo componente lê de variável CSS (`var(--accent)`, `var(--space)`), nunca de valor fixo. O painel reescreve as variáveis sem recarregar:

```html
<div id="ajuste" style="position:fixed;bottom:16px;right:16px;z-index:9999;background:#111;color:#eee;
  padding:14px;border-radius:10px;font:12px monospace;display:grid;gap:8px;width:220px">
  <label>Fonte do título
    <select id="aj-fonte"><option>Inter</option><option>Fraunces</option><option>Space Grotesk</option></select>
  </label>
  <label>Cor de destaque <input type="color" id="aj-cor" value="#2563eb"></label>
  <label>Espaço base <input type="range" id="aj-esp" min="4" max="14" value="8"></label>
</div>
<script>
  const r = document.documentElement.style;
  document.getElementById('aj-fonte').oninput = (e) => r.setProperty('--font-heading', e.target.value);
  document.getElementById('aj-cor').oninput = (e) => r.setProperty('--accent', e.target.value);
  document.getElementById('aj-esp').oninput = (e) => r.setProperty('--space', e.target.value + 'px');
</script>
```

Anote os valores escolhidos e remova o painel antes de entregar.

## Visual sem cara de gerado

- Sem rótulo pequeno em caixa alta em cima de cada título.
- Sem faixa colorida na lateral do cartão. Separe por tom de fundo ou linha de 1 px.
- Sem gradiente roxo de enfeite. Cor de destaque só no que é clicável ou importante.
- Foto real do negócio ganha de ilustração genérica.

## Entrega

- **Diagnóstico** (se for auditoria)
- **Proposta:** wireframe ou descrição por seção
- **Porquê** de cada escolha
- **Código** na pilha do projeto, quando couber
- **Acessibilidade:** o que foi conferido e o que falta
