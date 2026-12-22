#!/usr/bin/env bash
# A separate, empty backend (:8001) and database (:5056) just for recording, so it never touches the
# data or rate limits of the normal local app. Stop it with: kill $(cat <work>/be/*.pid)
# Usage: scripts/tutorials/backend.sh <work-dir>     (the web app itself must be running on :3000)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; BIN="$ROOT/.claude/skills/run-ameer-kisaan/.venv/bin"
mkdir -p "$1/be"; OUT="$(cd "$1/be" && pwd)"; S3=http://127.0.0.1:5056
"$BIN/moto_server" -p 5056 > "$OUT/moto.log" 2>&1 & echo $! > "$OUT/moto.pid"
sleep 2
export APP_ENV=local JWT_SECRET="$(openssl rand -hex 32)" FIELD_ENCRYPTION_KEY="$(openssl rand -base64 32)" COOKIE_SECURE=false \
  CORS_ORIGINS=http://localhost:3000 CLIENT_IP_HEADER=x-demo-ip DYNAMODB_ENDPOINT_URL=$S3 S3_ENDPOINT_URL=$S3 \
  S3_PUBLIC_ENDPOINT_URL=$S3 AWS_ACCESS_KEY_ID=local AWS_SECRET_ACCESS_KEY=local AWS_REGION=ap-south-1 \
  LLM_PROVIDER=fake EMBEDDINGS_PROVIDER=fake INDEX_CACHE_DIR="$OUT/index"
cd "$ROOT/src/Backend"
"$BIN/uvicorn" app.main:app --port 8001 > "$OUT/backend.log" 2>&1 & echo $! > "$OUT/backend.pid"
for _ in $(seq 60); do curl -sf localhost:8001/health > /dev/null && break; sleep 1; done
curl -s -o /dev/null -XPOST localhost:8001/api/v1/auth/register -H 'content-type: application/json' \
  -d '{"username":"Krishi Adhikari","email":"officer@example.com","password":"Kheti-Badi-2026x"}'
"$BIN/python" -m scripts.create_admin officer@example.com
