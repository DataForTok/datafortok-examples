#!/usr/bin/env bash
# Fetch a job by id: use it when a ?wait=true call answered 202 (the job was still running).
#   ./poll-job.sh 6753a1f09c2e4b7d8a3f1e52
# Reading jobs costs nothing. Results are kept for 30 days after the job was created.
set -euo pipefail

JOB_ID="${1:?usage: ./poll-job.sh <job id>}"
: "${DATAFORTOK_API_KEY:?set DATAFORTOK_API_KEY}"

while :; do
  BODY="$(curl -sS "https://api.datafortok.com/v1/jobs/$JOB_ID" -H "Authorization: Bearer $DATAFORTOK_API_KEY")"
  case "$BODY" in
    *'"status":"succeeded"'* | *'"status":"failed"'* | *'"error":{'*) echo "$BODY"; break ;;
  esac
  sleep 2
done
