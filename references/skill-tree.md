# Mapa de skills

> Arquitetura das capacidades. O `CLAUDE.md` faz o roteamento e aponta pra cá.
> Legenda: 🧩 skill do Claude Code · 🛠️ ferramenta local · (MIT) skill de terceiro, com a licença na pasta.

## Como ler

Três níveis:

1. **Núcleo.** O sistema operacional: roteamento, memória, decisões, saúde.
2. **Ramos horizontais.** Capacidades que servem qualquer negócio.
3. **Módulos.** Cada capacidade de negócio entra como módulo, com seus próprios ramos e processos. Lista em `references/modulos.md`.

Regra de roteamento: um pedido ativa **um** ramo e uma folha.

---

## Núcleo

| Folha | Dono |
|---|---|
| Roteamento | `CLAUDE.md`, seção Roteamento |
| Decisões | `decisions/log.md` (só cresce) · `decisions/index.md` (gerado por 🛠️ `tools/decisions-index.py`) |
| Itens abertos | `decisions/open-items.md`: "depois" vira linha, não promessa |
| Memória | índice `MEMORY.md` e um arquivo por fato (pasta de memória do projeto, fora do repo) |
| Saúde do sistema | 🧩 `aios-sync` (roda 🛠️ `tools/aios-check.py`) |
| Conhecimento | 🧩 `wiki` (`wiki/`) |
| Depuração | 🧩 `debug-loop` |
| Segredo | 🛠️ `tools/segredo/` (o modelo usa a chave sem ver o valor) · bloqueios em `.claude/settings.json` · hook `.claude/hooks/block-secrets.py` |
| Backup | 🛠️ `tools/git-backup.sh` (aborta se houver dado de cliente ou segredo no git) |
| Voz | `references/voice.md` · 🧩 `stop-slop` (MIT) |
| Escrever skill nova, aprender um assunto (chamada manual) | 🧩 `writing-great-skills` (MIT) · 🧩 `teach` (MIT) |
| Conexões | `connections.md` |

## Ramos horizontais

### Análise
- Primeiros princípios, planejamento, brainstorm, revisão crítica: o próprio modelo, sem skill.
- Faltou dado: perguntar antes de assumir.

## Módulos

Cada módulo instalado ganha uma seção aqui, com os ramos e as folhas que ele abre.

### Marketing e tráfego

| Folha | Dono |
|---|---|
| Estratégia de funil, orçamento, plano integrado | 🧩 `marketing-strategist` (chama as outras na ordem) |
| Conceito de anúncio, direção de arte, ganchos, plano de teste | 🧩 `creative-director` |
| Revisão de roteiro e copy de anúncio | 🧩 `copy-review` |
| Conteúdo orgânico e calendário | 🧩 `social-media` |
| Leitura de campanha na Meta, auditoria, estrutura | 🧩 `traffic-manager` |
| Variações de copy em volume, várias plataformas | 🧩 `ad-creative` (MIT) |
| SEO técnico, SEO pra buscador de IA, páginas em escala | 🧩 `seo-audit` (MIT) · 🧩 `ai-seo` (MIT) · 🧩 `programmatic-seo` (MIT) |
| Preço, planos, retenção | 🧩 `pricing` (MIT) · 🧩 `churn-prevention` (MIT) |
| Aquisição, entrada de cliente, ciclo criativo, relatório | `references/sops/01-aquisicao.md` a `references/sops/04-relatorio-mensal.md` |

### Automação

| Folha | Dono |
|---|---|
| Desenho: enquadrar, mapa, ferramentas, fluxograma, nós | 🧩 `automation-composer` |
| Prova de papel de negócio, com número | 🧩 `automation-proof` |
| Processo do desenho ao ar | `references/sops/05-fabrica-automacao.md` |
| Modelo de desenho | `automations/_TEMPLATE/DESIGN.md` |
| Limpar workflow do n8n antes de publicar | 🛠️ `tools/automacao/sanitize-workflow.py` |
| Melhorar uma métrica de sistema que já roda | 🧩 `ce-optimize` (MIT) |

### Engenharia reversa

| Folha | Dono |
|---|---|
| Desmontar produto físico, software, código, automação | 🧩 `engenharia-reversa` |
| Auditar código: achados com prova, plano e issue | 🧩 `auditoria-codigo` |
| Desmontar anúncios de concorrentes | `references/sops/06-teardown-anuncios.md` |
| Do brief ao pacote de fábrica | `references/sops/07-fabrica-produto.md` |

### Web e sites locais

| Folha | Dono |
|---|---|
| UX, auditoria, wireframe, redesign, acessibilidade | 🧩 `web-designer` |
| Site de negócio local, da base de dados à prévia | 🧩 `site-local` |
| Página com história no scroll | 🧩 `scroll-story-sites` |
| Direção de arte de página pública | 🧩 `taste-skill` (MIT) |
| Venda e entrega de site local | `references/sops/08-site-local.md` |
| Checagem de site, cartão de compartilhamento, fotos | 🛠️ `tools/web/` |

### Vídeo

| Folha | Dono |
|---|---|
| Vídeo explicativo: roteiro, storyboard, narração, cenas, render | 🧩 `video-explicativo` |
| Render, prévia, lint, narração, legenda, conferência | 🛠️ `tools/video/` |
| Controle do Chromium (compartilhado com Web) | 🛠️ `tools/lib/cdp.mjs` |
| Animação matemática no Manim (chamada manual) | 🧩 `manimce-best-practices` (MIT) |

### Estudo

| Folha | Dono |
|---|---|
| Aula ou canal vira transcrição e prints em `wiki/raw/` | 🛠️ `tools/estudo/` (depois, 🧩 `wiki` faz a síntese) |
