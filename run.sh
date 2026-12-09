#!/usr/bin/env bash

set -e

# Always run from the directory containing this script
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

TASK_DIR="$PROJECT_DIR/tasks"
TEMPLATE_DIR="$PROJECT_DIR/custom_agent/prompt/templates"

AGENTS=(
    "custom_agent.my_agent:MyAgent"
)
MODELS=(
    "openrouter/recursive/flint-v1.1:free" 
    "oracle"
)

select_option() {
    local prompt="$1"
    shift
    local options=("$@")

    if [ ${#options[@]} -eq 0 ]; then
        echo "No options found."
        return 1
    fi

    echo ""
    echo "$prompt"
    echo "----------------------------"

    for i in "${!options[@]}"; do
        echo "  $((i + 1))) ${options[$i]}"
    done

    echo ""
    while true; do
        read -rp "Select an option (1-${#options[@]}): " choice

        if [[ "$choice" =~ ^[0-9]+$ ]] &&
           (( choice >= 1 && choice <= ${#options[@]} )); then
            SELECTED="${options[$((choice - 1))]}"
            break
        fi

        echo "Invalid selection. Try again."
    done
}

# available tasks
mapfile -t TASKS < <(
    find "$TASK_DIR" -mindepth 1 -maxdepth 1 -type d \
    -printf '%f\n' | sort
)

select_option "Available tasks:" "${TASKS[@]}"
TASK="$SELECTED"


# available techniques
mapfile -t TECHNIQUES < <(
    find "$TEMPLATE_DIR" -maxdepth 1 -type f -name '*.txt' \
    -printf '%f\n' |
    sed 's/\.txt$//' |
    sort
)

select_option "Select from the available prompt techniques:" "${TECHNIQUES[@]}"
TECHNIQUE="$SELECTED"

select_option "Select a model:" "${MODELS[@]}"
MODEL="$SELECTED"

select_option "Select an agent:" "${AGENTS[@]}"
AGENT="$SELECTED"

echo ""
echo "Configuration"
echo "Task:      $TASK"
echo "Technique: $TECHNIQUE"
echo "Agent:     $AGENT"
echo "Model:     $MODEL"
echo "================================"
echo ""

read -rp "Start experiment? (y/n): " CONFIRM

if [[ ! "$CONFIRM" =~ ^[Yy]$ ]]; then
    echo "Experiment cancelled."
    return 0
fi

# run harbor
echo ""
echo "Starting Harbor..."
echo ""

PYTHONPATH="$PROJECT_DIR${PYTHONPATH:+:$PYTHONPATH}" harbor run \
    --path "$TASK_DIR/$TASK" \
    --agent "$AGENT" \
    --ak "prompt_technique=$TECHNIQUE" \
    --model "$MODEL"
