#!/bin/bash
# Backup do AIOS num repositório privado do GitHub.
# O token vem da variável GITHUB_TOKEN (é como o tools/segredo entrega) ou de secrets/github-token,
# e nunca vai pra URL nem pro .git/config.
#
# Uma vez: crie o repositório privado e ligue ele como remoto "backup".
#   git remote add backup https://github.com/<voce>/<repo-privado>.git
# O backup nunca usa o "origin": se você clonou este repositório público, o origin é ele.
#
# Uso: bash tools/git-backup.sh            (manda o branch atual)
#      RAMO=main bash tools/git-backup.sh  (manda outro branch)
# Trava: aborta se algo de cliente ou segredo estiver versionado no que vai subir.
set -euo pipefail
RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
cd "$RAIZ"
RAMO="${RAMO:-$(git rev-parse --abbrev-ref HEAD)}"
REMOTO="backup"

[ -n "${GITHUB_TOKEN:-}" ] || [ -f secrets/github-token ] || {
  echo "Falta o token: variável GITHUB_TOKEN (pelo tools/segredo) ou o arquivo secrets/github-token."; exit 1; }

# O que nunca pode subir. Acrescente as pastas de cliente e de prospecção do seu negócio.
# Pasta proibida barra tudo que está nela, sem exceção. Arquivo proibido vale em qualquer pasta,
# e só aí o .env.example (modelo sem valor) fica liberado.
PASTA_PROIBIDA='^(clients|secrets)/'
ARQUIVO_PROIBIDO='(^|/)\.env(\.[A-Za-z0-9_-]+)?$|^\.mcp\.json$|(^|/)MEMORY\.md$'

# Tudo que o push vai mandar: a ponta do branch e o que os commits novos tocaram (o push manda o
# histórico, não só a ponta). No primeiro push não há $REMOTO/$RAMO pra comparar: vai o histórico inteiro.
# Três cuidados, cada um com um bug real atrás:
# - lista em variável, sem grep -q no pipe: com pipefail, o grep -q fecha a leitura cedo, o git
#   recebe SIGPIPE e a trava passa sem abortar;
# - -z: sem ele o git põe entre aspas e escapa nome com acento ("clients/a\303\247a\303\255.txt")
#   e o ^clients/ não casa;
# - primeiro push: sem $REMOTO/$RAMO o git log de intervalo falha, então olha o histórico inteiro.
LISTA="$(git ls-tree -r -z --name-only "$RAMO" | tr '\0' '\n')"
if git rev-parse --verify -q "refs/remotes/$REMOTO/$RAMO" >/dev/null; then
  NOVOS="$(git log -z --name-only --format= "$REMOTO/$RAMO..$RAMO" | tr '\0' '\n')"
else
  NOVOS="$(git log -z --name-only --format= "$RAMO" | tr '\0' '\n')"
fi
TUDO="$(printf '%s\n%s\n' "$LISTA" "$NOVOS")"
ACHADOS="$( { printf '%s\n' "$TUDO" | grep -E "$PASTA_PROIBIDA"
              printf '%s\n' "$TUDO" | grep -v -E '(^|/)\.env\.example$' | grep -E "$ARQUIVO_PROIBIDO"; } | sort -u || true)"
if [ -n "$ACHADOS" ]; then
  echo "ABORTADO: dado de cliente ou segredo está versionado. Nada foi enviado. Primeiros casos:"
  printf '%s\n' "$ACHADOS" | head -5 || true
  exit 1
fi

# Destino: o remoto "backup", nunca o origin, e só GitHub (o token vai pra quem receber o push).
# --push mostra o destino real, com pushurl e pushInsteadOf já aplicados.
URL="$(git remote get-url --push "$REMOTO" 2>/dev/null)" || {
  echo "Falta o remoto \"$REMOTO\". Crie um repositório PRIVADO e rode:"
  echo "  git remote add $REMOTO https://github.com/<voce>/<repo-privado>.git"
  exit 1
}
case "$URL" in
  https://github.com/*) ;;
  *) echo "ABORTADO: o push do remoto $REMOTO vai pra $URL, que não é https://github.com/. O token só vai pro GitHub."; exit 1 ;;
esac
if [ "$URL" = "$(git remote get-url --push origin 2>/dev/null || true)" ]; then
  echo "ABORTADO: o remoto $REMOTO aponta pro mesmo lugar que o origin ($URL)."; exit 1
fi

# Aviso: o que ainda não tem commit não vai no backup.
PENDENTE=$(git status --porcelain | wc -l)
[ "$PENDENTE" -eq 0 ] || echo "Atenção: $PENDENTE mudanças sem commit ficam fora deste backup."

echo "Enviando $RAMO para $URL"
ASK="$(mktemp)"; trap 'rm -f "$ASK"' EXIT
if [ -n "${GITHUB_TOKEN:-}" ]; then
  # o askpass lê a variável na hora: o token não fica gravado em arquivo nenhum
  printf '#!/bin/sh\ncase "$1" in *Username*) echo x-access-token ;; *) printf "%%s" "$GITHUB_TOKEN" ;; esac\n' > "$ASK"
else
  printf '#!/bin/sh\ncase "$1" in *Username*) echo x-access-token ;; *) cat "%s/secrets/github-token" ;; esac\n' "$RAIZ" > "$ASK"
fi
chmod 700 "$ASK"

GIT_ASKPASS="$ASK" GIT_TERMINAL_PROMPT=0 git push -u "$REMOTO" "$RAMO"
