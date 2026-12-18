#!/usr/bin/env bash

set -e

# Always run from the directory containing this script
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$PROJECT_DIR"

TASK_DIR="$PROJECT_DIR/tasks"
TEMPLATE_DIR="$PROJECT_DIR/custom_agent/prompt/templates"

AGENTS=(
    "custom_agent.my_agent:MyAgent"
    "oracle"
)
MODELS=(
    "openrouter/recursive/flint-v1.1:free" 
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


select_option "Select an agent:" "${AGENTS[@]}"
AGENT="$SELECTED"

if [[ "$AGENT" == "custom_agent.my_agent:MyAgent" ]]; then

    mapfile -t TECHNIQUES < <(
        find "$TEMPLATE_DIR" -maxdepth 1 -type f -name '*.txt' \
        -printf '%f\n' |
        sed 's/\.txt$//' |
        sort
    )

    select_option "Select a prompt technique:" "${TECHNIQUES[@]}"
    TECHNIQUE="$SELECTED"

    select_option "Select a model:" "${MODELS[@]}"
    MODEL="$SELECTED"

    while true; do
        read -r -p "Maximum turns:" count

        if [[ "$count" =~ ^[0-9]+$ ]] && (( count > 1 )); then
            MAX_TURNS="$count"
            break
        fi
        echo "Maximum turns must be higher than 1" 
    done
else
    TECHNIQUE=""
    MODEL=""
fi

# available tasks
mapfile -t TASKS < <(
    find "$TASK_DIR" -mindepth 1 -maxdepth 1 -type d \
    -printf '%f\n' | sort
)

select_option "Available tasks:" "${TASKS[@]}"
TASK="$SELECTED"

JOB="${TASK}_${TECHNIQUE}"

echo ""
echo "Configuration"
echo "Task:      $TASK"
echo "Technique: $TECHNIQUE"
echo "Agent:     $AGENT"
echo "Model:     $MODEL"
echo "Job:       $JOB"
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

HARBOR_ARGS=(
    --path "$TASK_DIR/$TASK"
    --agent "$AGENT"
    --job-name "$JOB"
)

if [[ "$AGENT" == "custom_agent.my_agent:MyAgent" ]]; then
    HARBOR_ARGS+=(
        --ak "prompt_technique=$TECHNIQUE"
        --ak "max_turns=$MAX_TURNS"
        --model "$MODEL"
        --artifact /app
    )
fi

set +e

if [[ "$AGENT" == "custom_agent.my_agent:MyAgent" ]]; then
    PYTHONPATH="$PROJECT_DIR${PYTHONPATH:+:$PYTHONPATH}" \
        harbor run "${HARBOR_ARGS[@]}"
else
    harbor run "${HARBOR_ARGS[@]}"
fi

EXIT_CODE=$?
set -e

if [ "$EXIT_CODE" -ne 0 ]; then
    echo "harbor run failed, exit code $EXIT_CODE"
    return 0
fi
