

source .venv/bin/activate

set -a 
source .env
set +a

echo "Harbor environment activated"
echo "OpenRouter: ${OPENROUTER_API_KEY:+OpenRouter key loaded}"