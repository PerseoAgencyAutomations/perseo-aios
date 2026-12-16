# Mapa de skills

> Arquitetura das capacidades. O `CLAUDE.md` faz o roteamento e aponta pra cá.
> Legenda: 🧩 skill do Claude Code · 🛠️ ferramenta local.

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
| Voz | `references/voice.md` |
| Conexões | `connections.md` |

## Ramos horizontais

### Análise
- Primeiros princípios, planejamento, brainstorm, revisão crítica: o próprio modelo, sem skill.
- Faltou dado: perguntar antes de assumir.

## Módulos

Cada módulo instalado ganha uma seção aqui, com os ramos e as folhas que ele abre.
