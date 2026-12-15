#!/usr/bin/env bash
# Your credit balance, credits held by running jobs, and rate limit. Free.
set -euo pipefail
: "${DATAFORTOK_API_KEY:?set DATAFORTOK_API_KEY}"
curl -sS "https://api.datafortok.com/v1/account" -H "Authorization: Bearer $DATAFORTOK_API_KEY"
echo
