# tools/web

Ferramentas do módulo Web e sites locais. Skills que usam: `site-local`, `web-designer`, `scroll-story-sites`.

| Comando | O que faz |
|---|---|
| `node tools/web/checa-site.mjs https://site [--local] [--links 40]` | confere o site em 6 larguras: transbordo, área de toque, erro de JavaScript, link quebrado, h1, viewport; avisa sobre imagem sem `alt`, texto pequeno, título, descrição, `og:image` e, com `--local`, telefone ou WhatsApp no celular. Sai com código 1 se houver falha |
| `python3 tools/web/og-card.py --foto ... --saida ...` | cartão de compartilhamento 1200x630: marca à esquerda, foto à direita. É a prévia do link no WhatsApp |
| `python3 tools/web/foto-nitida.py fotos/*.jpg --saida public/fotos` | amplia e dá nitidez a foto pequena, em 3 larguras pra `srcset` |

## Requisitos

- `checa-site.mjs`: Node 22 ou mais novo e um Chromium (ver `tools/lib/cdp.mjs`). Sem `npm install`.
- Scripts Python: Pillow (`pip install pillow`, de preferência num `.venv`). O `og-card.py` usa as fontes Noto Sans e DejaVu Sans.
