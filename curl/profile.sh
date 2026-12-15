#!/usr/bin/env bash
# Look up one public TikTok profile with curl.
#   export DATAFORTOK_API_KEY=sk_live_...   (or a free sk_test_... key for sample data)
#   ./profile.sh tiktok
# Optional: pipe through jq for a readable result.
set -euo pipefail

USERNAME="${1:?usage: ./profile.sh <username | @handle | profile URL>}"
: "${DATAFORTOK_API_KEY:?set DATAFORTOK_API_KEY (https://datafortok.com/dashboard/keys)}"

# ?wait=true holds the request open (up to 60 s) and returns the finished job with its results.
# If the job is still running, the API answers 202 with {"id","status","statusUrl"}: fetch
# https://api.datafortok.com/v1/jobs/<id> a few seconds later (see poll-job.sh).
curl -sS --max-time 70 -X POST "https://api.datafortok.com/v1/tiktok/profile?wait=true" \
  -H "Authorization: Bearer $DATAFORTOK_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen 2>/dev/null || date +%s%N)" \
  -d "{\"username\": \"$USERNAME\"}"
echo
