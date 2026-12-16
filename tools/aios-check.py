#!/usr/bin/env python3
"""Checagem mecânica do tronco do AIOS. Sem IA no meio: só o que dá pra provar.

Uso: python3 tools/aios-check.py
Chamado pela skill /aios-sync (passo 1).
"""
import json
import re
import pathlib
import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
TODAY = datetime.date.today()

SYSTEM_FILES = [
    "CLAUDE.md",
    "connections.md",
    "references/skill-tree.md",
    "references/modulos.md",
    "references/sops/README.md",
    "frentes/README.md",
]
SKIP_DIRS = {"node_modules", "archives", ".git", "_work", "__pycache__"}
# comandos nativos do Claude Code: não são skills deste repo
BUILTINS = {
    "code-review", "simplify", "init", "security-review", "loop", "schedule",
    "run", "design", "dataviz", "context", "clear", "help", "config", "artifacts",
    "compact", "mcp", "agents", "skill-doctor", "add-dir", "ultrareview",
    "update-config", "keybindings-help", "fewer-permission-prompts", "claude-api",
}


def read(p):
    return (ROOT / p).read_text(encoding="utf-8", errors="replace")


def ok(path_str, origem="."):
    """Caminho existe? Testa a partir da raiz, da pasta do arquivo que cita, e de references/."""
    p = path_str.rstrip("/")
    if "*" in p:
        return any(ROOT.glob(p))
    if p.startswith("~"):
        return pathlib.Path(p).expanduser().exists()
    bases = [ROOT, ROOT / pathlib.Path(origem).parent, ROOT / "references"]
    return any((b / p).exists() for b in bases)


def check_pointers():
    """Caminho citado entre crases que não existe no disco."""
    dead = []
    for f in SYSTEM_FILES:
        if not (ROOT / f).exists():
            dead.append((f, 0, f"ARQUIVO DO SISTEMA AUSENTE: {f}"))
            continue
        for n, line in enumerate(read(f).splitlines(), 1):
            for tok in re.findall(r"`([^`\s]+)`", line):
                tok = tok.strip().rstrip(".,;:)")
                if tok.startswith(("http", "$", "-", "/api", "npx", "python3")):
                    continue
                if tok.startswith(("secrets/", "clients/")):
                    continue  # fica fora do git: num clone novo a pasta ainda não existe
                if " " in tok or tok.startswith("/") or "{" in tok or "<" in tok:
                    continue
                # só caminho de verdade: nome solto (log.md) ou slug (heygen/avatar-iv) é ambíguo demais
                if "/" not in tok:
                    continue
                if not (tok.endswith("/") or re.search(r"\.[a-z0-9]{1,5}$", tok)):
                    continue
                if re.search(r"arquivad|morreu|morto|não existe|nao existe|legado|snapshot|🗄️|⛔", line, re.I):
                    continue  # a linha já diz que aquilo saiu de circulação
                # scripts/x no catálogo é relativo à skill citada na mesma linha
                citadas = re.findall(r"`/([a-z0-9-]+)`", line) if tok.startswith("scripts/") else []
                if any((ROOT / ".claude/skills" / s / tok).exists() for s in citadas):
                    continue
                if tok.startswith("scripts/") and not citadas and any(ROOT.glob(f".claude/skills/*/{tok}")):
                    continue  # linha sem `/skill`: aceita se alguma skill tem o arquivo
                if not ok(tok, f):
                    dead.append((f, n, tok))
    return dead


def check_foreign_paths():
    """Só a camada de sistema. O histórico (decisions/log.md) pode citar outro sistema de propósito."""
    hits = []
    pat = re.compile(r"(D:[\\/]|C:\\Users|%USERPROFILE%)")
    alvos = [ROOT / "CLAUDE.md", ROOT / "connections.md"]
    alvos += list((ROOT / "references").rglob("*.md")) + list((ROOT / ".claude").rglob("*.md"))
    alvos += [x for x in (ROOT / "wiki").glob("*.md")]
    for p in alvos:
        if not p.is_file() or any(part in SKIP_DIRS for part in p.parts):
            continue
        txt_all = p.read_text(encoding="utf-8", errors="replace")
        if "máquina Windows" in txt_all:
            continue  # o arquivo declara que o alvo é Windows de propósito
        for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if pat.search(line):
                hits.append((str(p.relative_to(ROOT)), n, line.strip()[:90]))
    return hits


def check_skills():
    rows = []
    for d in sorted((ROOT / ".claude" / "skills").iterdir()):
        sk = d / "SKILL.md"
        if not sk.is_file():
            continue
        txt = sk.read_text(encoding="utf-8", errors="replace")
        m = re.match(r"^---\n(.*?)\n---", txt, re.S)
        fm = m.group(1) if m else ""
        dm = re.search(r"^description:\s*(.*?)(?=^\S[\w-]*:|\Z)", fm, re.S | re.M)
        desc = re.sub(r"\s+", " ", dm.group(1).strip().lstrip(">|").strip()) if dm else ""
        manual = bool(re.search(r"^disable-model-invocation:\s*true", fm, re.M))
        rows.append((d.name, len(desc), manual))
    return rows


def listing_settings():
    """Visibilidade e teto da listagem em .claude/settings.json: (skillOverrides, teto por descrição)."""
    p = ROOT / ".claude" / "settings.json"
    if not p.exists():
        return {}, 1536
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except ValueError as e:
        d = None
        erro = e
    if not isinstance(d, dict):
        e = erro if d is None else "o topo não é um objeto"
        print(f"  AVISO: .claude/settings.json inválido ({e}); listagem medida sem overrides")
        return {}, 1536
    return d.get("skillOverrides", {}), d.get("skillListingMaxDescChars", 1536)


def check_skill_refs(skill_names):
    """Skill citada como /nome nos arquivos do sistema mas que não existe."""
    missing = []
    known = set(skill_names) | BUILTINS
    known |= {p.stem for p in (ROOT / ".claude" / "commands").glob("*.md")} if (ROOT / ".claude" / "commands").exists() else set()
    for f in SYSTEM_FILES:
        if not (ROOT / f).exists():
            continue
        for n, line in enumerate(read(f).splitlines(), 1):
            for tok in re.findall(r"`/([a-z][a-z0-9-]{2,})`", line):
                if tok not in known:
                    missing.append((f, n, "/" + tok))
    return missing


def check_decisions():
    log = read("decisions/log.md").splitlines()
    heads = [l for l in log if re.match(r"^##\s+\d{4}-\d{2}-\d{2}", l)]
    idx_path = ROOT / "decisions" / "index.md"
    idx_rows = 0
    if idx_path.exists():
        idx_rows = len([l for l in idx_path.read_text(encoding="utf-8").splitlines()
                        if re.match(r"^\|\s*\d{4}-\d{2}-\d{2}", l)])
    return len(heads), idx_rows


def check_dates():
    out = []
    pats = [
        ("CLAUDE.md", r"##\s*Prioridades\s*\((\d{4}-\d{2}-\d{2})\)", "prioridades declaradas"),
        ("connections.md", r"[Úú]ltima varredura:\s*\*{0,2}(\d{4}-\d{2}-\d{2})", "varredura de conexões"),
    ]
    for f, pat, label in pats:
        if not (ROOT / f).exists():
            continue
        m = re.search(pat, read(f))
        if not m and f == "CLAUDE.md":
            out.append((f, label + " SEM DATA (preencha a seção Prioridades)", "-", 999))
        if m:
            age = (TODAY - datetime.date.fromisoformat(m.group(1))).days
            out.append((f, label, m.group(1), age))
    return out


def main():
    print(f"# aios-check  ({TODAY})\n")

    dead = check_pointers()
    print(f"## Ponteiros mortos: {len(dead)}")
    for f, n, tok in dead:
        print(f"  {f}:{n}  {tok}")

    foreign = check_foreign_paths()
    print(f"\n## Caminhos de outro sistema (D:, C:\\Users, %USERPROFILE%): {len(foreign)}")
    for f, n, line in foreign:
        print(f"  {f}:{n}  {line}")

    skills = check_skills()
    invocaveis = [s for s in skills if not s[2]]
    manuais = [s for s in skills if s[2]]
    overrides, teto = listing_settings()
    listadas = [s for s in invocaveis if overrides.get(s[0], "on") == "on"]
    chars = sum(min(s[1], teto) for s in listadas)
    print(f"\n## Skills: {len(skills)} no total, {len(invocaveis)} invocáveis pelo modelo, {len(manuais)} só manuais")
    print(f"  com descrição na listagem: {len(listadas)}, reduzidas por skillOverrides: {len(invocaveis) - len(listadas)}")
    print(f"  descrições: {chars} caracteres (~{chars // 4} tokens por sessão), teto {teto} por skill. Só projeto: medir o real com /skill-doctor")
    sem_desc = [s[0] for s in skills if s[1] == 0]
    if sem_desc:
        print(f"  SEM description: {', '.join(sem_desc)}")

    refs = check_skill_refs([s[0] for s in skills])
    print(f"\n## Skills citadas que não existem: {len(refs)}")
    for f, n, tok in refs:
        print(f"  {f}:{n}  {tok}")

    heads, idx_rows = check_decisions()
    estado = "ok" if heads == idx_rows else "FORA DE SINCRONIA (rode tools/decisions-index.py)"
    print(f"\n## Decisões: {heads} no log, {idx_rows} no índice  [{estado}]")

    itens_path = ROOT / "decisions" / "open-items.md"
    if itens_path.exists():
        itens = itens_path.stat().st_size
        aviso = "  <-- acima do teto: não cabe num Read, faça a triagem" if itens > 25_000 else ""
        print(f"\n## open-items.md: {itens} bytes (teto 25000){aviso}")
    else:
        print("\n## open-items.md: ARQUIVO DO SISTEMA AUSENTE  <-- PROBLEMA")
        raise SystemExit(1)

    print("\n## Datas declaradas")
    for f, label, d, age in check_dates():
        if d == "-":
            print(f"  {f}: {label}  <-- PROBLEMA")
            continue
        flag = "  <-- velho" if age > 30 else ""
        print(f"  {f}: {label} = {d} ({age} dias){flag}")

    trunk = len(read("CLAUDE.md"))
    # o Claude Code guarda a memória do projeto numa pasta com o caminho do repo, sem barra nem sublinhado
    pasta = re.sub(r"[^A-Za-z0-9]", "-", str(ROOT))
    mem = pathlib.Path.home() / ".claude/projects" / pasta / "memory/MEMORY.md"
    mem_chars = len(mem.read_text(encoding="utf-8")) if mem.exists() else 0
    fixo = trunk + mem_chars + chars
    print(f"\n## Custo fixo por sessão (estimado)")
    print(f"  CLAUDE.md {trunk} + MEMORY.md {mem_chars} + descrições {chars} = {fixo} caracteres (~{fixo // 4} tokens)")


if __name__ == "__main__":
    main()
