#!/bin/zsh
set -eu
[[ "$(uname -s)" == Darwin ]] || exit 1
export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH"
cd "$(dirname "$0")"
[[ -s .env ]] || { echo "Run setup first."; exit 1; }
open -a Docker
for i in {1..60}; do docker info >/dev/null 2>&1 && break; sleep 2; done
docker info >/dev/null
docker compose up -d --pull never
if command -v ollama >/dev/null && ! curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
  ollama serve >> "${TMPDIR:-/tmp}/outreach-ollama.log" 2>&1 &!
fi
if docker container inspect open-webui >/dev/null 2>&1; then
  docker start open-webui >/dev/null
fi
url="http://$(docker compose port n8n 5678)"
for i in {1..60}; do
 if curl -fsS "$url/healthz/readiness" >/dev/null 2>&1; then
  open "$url"
  exit 0
 fi
 sleep 2
done
docker compose ps
exit 1
