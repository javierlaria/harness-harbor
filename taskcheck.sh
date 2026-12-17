check_task() {
    local TASK_DIR="$1"
    local TASK="$2"
    local TASK_PATH

    TASK_PATH="$(realpath "$TASK_DIR/$TASK")"

    echo "Task directory: $TASK_PATH"

    test -f "$TASK_PATH/task.toml" \
        && echo "task.toml: OK" \
        || echo "task.toml: MISSING"

    test -f "$TASK_PATH/instruction.md" \
        && echo "instruction.md: OK" \
        || echo "instruction.md: MISSING"

    test -d "$TASK_PATH/environment" \
        && echo "environment: OK" \
        || echo "environment: MISSING"

    echo ""
    echo "Harbor dry run:"

    harbor run --path "$TASK_PATH" --agent oracle --dry-run
}

check_task "$@"