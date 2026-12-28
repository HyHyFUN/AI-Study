#!/usr/bin/env bash
# SessionEnd hook: cập nhật reports/ mỗi khi đóng phiên.
# Kết quả lần chạy gần nhất nằm trong .claude/logs/token-report.log.
# Luôn exit 0: report lỗi thì không làm phiền lúc đóng phiên.
log_dir="$CLAUDE_PROJECT_DIR/.claude/logs"
mkdir -p "$log_dir"

{
  date '+%Y-%m-%d %H:%M:%S'
  python "$CLAUDE_PROJECT_DIR/scripts/token_report.py"
} > "$log_dir/token-report.log" 2>&1
exit 0
