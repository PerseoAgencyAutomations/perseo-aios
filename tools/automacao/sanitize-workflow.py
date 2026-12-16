#!/usr/bin/env python3
"""Sanitiza um export de workflow do n8n para publicacao publica (GitHub, portfolio).

Uso:
    python3 tools/automacao/sanitize-workflow.py entrada.json saida.json

O que sai fora:
  1. Blocos de credencial viram placeholder (o tipo fica, o id some).
  2. Chaves de identificador de recurso (pasta do Drive, database do Notion, chat do
     Telegram, data table, planilha, calendario, destinatario de email) viram REDACTED.
  3. pinData, staticData, meta, versionId, shared, id, datas e contadores somem.
  4. webhookId de cada no vira REDACTED; path de webhook com cara de aleatorio tambem.
  5. Resource locator do n8n ({"__rl": true, "value": ...}) numa chave da lista: o value vira REDACTED.
  6. Cabecalho ou parametro cujo nome lembra chave (authorization, x-api-key, token...): o value vira REDACTED.
  5. Em qualquer string: host da instancia, e-mail, token de bot do Telegram e chave de
     API (sk-, sk-or-, Bearer) viram placeholder.

O que fica: nos, conexoes, parametros de logica, codigo dos Code nodes, sticky notes.
Sempre confira o diff antes de publicar. Codigo de Code node pode conter regra de negocio
ou id escrito na mao, e isso o script nao advinha.
"""
import json
import re
import sys

REDACT_KEYS = {
    "folderid", "driveid", "fileid", "parentid", "databaseid", "datasourceid",
    "pageid", "blockid", "chatid", "chat_id", "datatableid", "tableid", "sheetid",
    "documentid", "spreadsheetid", "calendarid", "instanceid", "projectid",
    "accountid", "adaccountid", "pixelid", "userid", "ownerid", "webhookid",
    "cachedresulturl", "cachedresultname", "apikey", "api_key", "token",
    "accesstoken", "refreshtoken", "secret", "password", "email", "to", "cc", "bcc",
}

PATTERNS = [
    (re.compile(r"https://[a-z0-9-]*n8n[a-z0-9-]*\.up\.railway\.app", re.I), "https://YOUR-N8N-HOST"),
    (re.compile(r"https://[a-z0-9-]+\.up\.railway\.app", re.I), "https://YOUR-HOST"),
    (re.compile(r"https://[a-z0-9]+\.supabase\.co", re.I), "https://YOUR-PROJECT.supabase.co"),
    (re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{30,}\b"), "TELEGRAM_BOT_TOKEN"),
    (re.compile(r"\bsk-or-v1-[A-Za-z0-9]+\b"), "OPENROUTER_API_KEY"),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"), "API_KEY"),
    (re.compile(r"\bBearer\s+[A-Za-z0-9._-]{20,}"), "Bearer API_KEY"),
    (re.compile(r"\beyJ[A-Za-z0-9._-]{30,}\b"), "JWT_TOKEN"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "you@example.com"),
]

DROP_TOP = {
    "pinData", "staticData", "meta", "versionId", "shared", "id", "createdAt",
    "updatedAt", "triggerCount", "activeVersion", "activeVersionId", "homeProject",
    "scopes", "usedCredentials", "isArchived",
}

SECRET_NAME = re.compile(r"auth|api[-_]?key|token|secret|password|senha|signature|cookie", re.I)
RANDOM_PATH = re.compile(r"^[0-9a-f-]{16,}$|^[A-Za-z0-9_-]{24,}$", re.I)

stats = {"credentials": 0, "keys": 0, "patterns": 0, "dropped": 0}


def scrub_string(value):
    for pattern, replacement in PATTERNS:
        new_value, count = pattern.subn(replacement, value)
        if count:
            stats["patterns"] += count
            value = new_value
    return value


def walk(node):
    if isinstance(node, dict):
        out = {}
        for key, value in node.items():
            if key == "credentials" and isinstance(value, dict):
                out[key] = {
                    cred_type: {"id": "REDACTED", "name": "attach your own credential"}
                    for cred_type in value
                }
                stats["credentials"] += len(value)
                continue
            if key.lower() in REDACT_KEYS:
                if isinstance(value, (str, int, float)) and value not in ("", None):
                    out[key] = "REDACTED"
                    stats["keys"] += 1
                    continue
                if isinstance(value, dict) and value.get("value") not in ("", None):
                    out[key] = walk({**value, "value": "REDACTED"})
                    stats["keys"] += 1
                    continue
            if key == "path" and isinstance(value, str) and RANDOM_PATH.match(value):
                out[key] = "REDACTED"
                stats["keys"] += 1
                continue
            out[key] = walk(value)
        # par nome/valor (headerParameters, queryParameters, bodyParameters)
        if isinstance(out.get("name"), str) and SECRET_NAME.search(out["name"]) and isinstance(out.get("value"), str) and out["value"]:
            out["value"] = "REDACTED"
            stats["keys"] += 1
        return out
    if isinstance(node, list):
        return [walk(item) for item in node]
    if isinstance(node, str):
        return scrub_string(node)
    return node


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)

    with open(sys.argv[1], encoding="utf-8") as handle:
        data = json.load(handle)

    for key in list(data):
        if key in DROP_TOP:
            data.pop(key)
            stats["dropped"] += 1

    data = walk(data)
    data["active"] = False

    with open(sys.argv[2], "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
        handle.write("\n")

    print(
        f"{sys.argv[2]}: credenciais {stats['credentials']} · chaves {stats['keys']} · "
        f"padroes {stats['patterns']} · campos de topo removidos {stats['dropped']}"
    )


if __name__ == "__main__":
    main()
