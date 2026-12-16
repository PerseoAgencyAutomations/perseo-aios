#!/usr/bin/env python3
"""UserPromptSubmit: barra prompt com cara de segredo antes de sair da máquina.

Regra do CLAUDE.md: segredo vai em arquivo, nunca no chat.
Exit 2 = prompt bloqueado (não chega ao modelo) e o stderr aparece pro operador.
Falso positivo: reescreva o trecho (ex.: troque 3 caracteres por ...).
"""
import json
import re
import sys

PADROES = [
    ("chave Anthropic", r"sk-ant-[A-Za-z0-9_-]{20,}"),
    ("chave OpenRouter", r"sk-or-v1-[A-Za-z0-9]{20,}"),
    ("chave estilo OpenAI (sk-)", r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}"),
    ("token GitHub", r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}"),
    ("token Slack", r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    ("chave AWS", r"\bAKIA[0-9A-Z]{16}\b"),
    ("chave Google", r"\bAIza[0-9A-Za-z_-]{35}\b"),
    ("JWT (n8n API, Supabase service_role etc.)", r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"),
    ("token Apify", r"\bapify_api_[A-Za-z0-9]{20,}"),
    ("token de bot Telegram", r"\b\d{8,10}:AA[A-Za-z0-9_-]{33}\b"),
    ("chave privada", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("chave Stripe", r"\b(?:sk|rk)_live_[A-Za-z0-9]{20,}"),
]


def main() -> int:
    try:
        dados = json.load(sys.stdin)
    except Exception:
        return 0  # sem payload legível, não trava o operador
    prompt = dados.get("prompt") or ""
    achados = [nome for nome, rx in PADROES if re.search(rx, prompt)]
    if not achados:
        return 0
    sys.stderr.write(
        "Prompt barrado: parece ter segredo (" + ", ".join(achados) + ").\n"
        "Ele não foi enviado ao modelo.\n"
        "1. Salve o valor num arquivo (.env ou ~/.config/...) e me diga só o caminho.\n"
        "2. Se colou esse valor em outro lugar (chat, print, site), trate como queimado e rotacione.\n"
        "Falso positivo? Reescreva o trecho truncado (ex.: sk-or-v1-abc...) e envie de novo.\n"
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
