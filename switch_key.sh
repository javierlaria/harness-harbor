#!/usr/bin/env bash

# Must be sourced to update the current shell
if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    echo "Run with: source ./switch-key.sh"
    exit 1
fi

ENV_FILE="$(dirname "${BASH_SOURCE[0]}")/.env"

set -a
source "$ENV_FILE"
set +a

declare -A OPENROUTER_KEYS=(
    ["sf6"]="$sf6"
    ["sf5"]="$sf5"
    ["sf4"]="$sf4"
    ["sf3"]="$sf3"
    ["sf2"]="$sf2"
    ["sf1"]="$sf1"
)

names=()
i=1

echo ""

for name in "${!OPENROUTER_KEYS[@]}"; do
    names+=("$name")
    masked="${OPENROUTER_KEYS[$name]:0:15}..."
    echo " $i)   $name  ($masked)"
    ((i++)) || true
done

echo ""

read -rp "Choose a key: " choice

if ! [[ "$choice" =~ ^[0-9]+$ ]] || (( choice < 1 || choice > ${#names[@]} )); then
    echo "Choose a correct key"
    return 1
fi

selected="${names[$((choice-1))]}"

export OPENROUTER_API_KEY="${OPENROUTER_KEYS[$selected]}"

echo ""
echo "Switched to $selected"
echo ""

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