#!/usr/bin/env bash

source .venv/bin/activate

set -a
source .env
set +a

echo "Harbor environment activated"
echo "OpenRouter: ${OPENROUTER_API_KEY:+OpenRouter key loaded}"

# Check OpenRouter free daily quota
if [[ -n "${OPENROUTER_API_KEY:-}" ]]; then
    echo ""

    RESPONSE=$(curl -sS --max-time 10 \
        https://openrouter.ai/api/v1/key \
        -H "Authorization: Bearer $OPENROUTER_API_KEY")

    if ! echo "$RESPONSE" | jq -e '.data.free_model_daily_requests' >/dev/null 2>&1; then
        echo "WARNING: Could not retrieve OpenRouter quota."
        echo "$RESPONSE" | jq -r '.error.message // "Unknown API error"' 2>/dev/null
    else
        USED=$(echo "$RESPONSE" | jq -r '.data.free_model_daily_requests.used')
        LIMIT=$(echo "$RESPONSE" | jq -r '.data.free_model_daily_requests.limit')
        REMAINING=$(echo "$RESPONSE" | jq -r '.data.free_model_daily_requests.remaining')

        echo "Free daily requests: ${USED}/${LIMIT}"
        echo "Remaining requests: ${REMAINING}"
    fi
else
    echo "-> OPENROUTER_API_KEY is not configured."
fi

echo ""