#!/bin/bash

set -euo pipefail

BOT_TOKEN="${BOT_TOKEN:-}"
CHAT_ID="${CHAT_ID:-}"
TEXT="⚠️ Bot failed. Check service status and logs."

if [[ -z "$BOT_TOKEN" || -z "$CHAT_ID" ]]; then
  exit 0
fi

curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage" \
  -d chat_id="${CHAT_ID}" \
  -d text="${TEXT}" >/dev/null
