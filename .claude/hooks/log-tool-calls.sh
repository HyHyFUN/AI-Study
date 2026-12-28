#!/usr/bin/env bash
# PreToolUse hook: ghi lại mỗi lần Claude gọi tool, để quan sát cách Claude làm việc.
# Claude Code gửi thông tin tool dạng JSON qua stdin.
# Luôn exit 0 để không chặn. Muốn chặn một tool thì exit 2 và ghi lý do ra stderr.
input=$(cat)
log_dir="$CLAUDE_PROJECT_DIR/.claude/logs"
mkdir -p "$log_dir"

field() { printf '%s' "$input" | grep -oE "\"($1)\" ?: ?\"([^\"\\\\]|\\\\.)*\"" | head -n 1; }

tool=$(field tool_name | sed -E 's/^"[^"]*" ?: ?"(.*)"$/\1/')
agent=$(field agent_type | sed -E 's/^"[^"]*" ?: ?"(.*)"$/\1/')
detail=$(field 'file_path|command|pattern|skill|subagent_type' | cut -c1-200)

printf '%s | %-14s | %-12s | %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "${agent:-main}" "$tool" "$detail" >> "$log_dir/tool-calls.log"
exit 0
