#!/usr/bin/env bash
# Get one public TikTok video (or photo post) with curl.
#   export DATAFORTOK_API_KEY=sk_live_...
#   ./video.sh "https://www.tiktok.com/@user/video/1234567890123456789"
# Short links (vm.tiktok.com/..., vt.tiktok.com/..., tiktok.com/t/...) and bare ids work too.
set -euo pipefail

URL="${1:?usage: ./video.sh <video URL | short link | numeric id>}"
: "${DATAFORTOK_API_KEY:?set DATAFORTOK_API_KEY (https://datafortok.com/dashboard/keys)}"

curl -sS --max-time 70 -X POST "https://api.datafortok.com/v1/tiktok/video?wait=true" \
  -H "Authorization: Bearer $DATAFORTOK_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen 2>/dev/null || date +%s%N)" \
  -d "{\"url\": \"$URL\"}"
echo

# Only the stats, with jq:
#   ./video.sh "$URL" | jq '.results[0].stats'
