#!/bin/sh
# Launch the AI WorkStation app in a standalone Chromium window.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
PORT="${OPENCODE_CHAT_PORT:-8741}"
URL="http://127.0.0.1:$PORT"
OPENCODE_BIN="/home/adam/.opencode/bin/opencode"

# Make sure the OpenCode background service is running.
"$OPENCODE_BIN" service status >/dev/null 2>&1 || \
  "$OPENCODE_BIN" service start >/dev/null 2>&1 || true

# Start local chat server if needed (restart if dead).
if ! curl -s -o /dev/null "$URL/ping"; then
  nohup python3 "$DIR/server.py" >"$DIR/server.log" 2>&1 &
  for i in $(seq 1 60); do
    if curl -s -o /dev/null "$URL/ping"; then break; fi
    sleep 0.2
  done
fi

# Wait for OpenCode service to respond (best effort).
for i in $(seq 1 30); do
  if curl -s -o /dev/null "$URL/api/global/health"; then break; fi
  sleep 0.25
done

# Open OpenCode terminal alongside the app.
if command -v gnome-terminal >/dev/null 2>&1; then
  gnome-terminal --title="OpenCode" -- bash -lc "\"$OPENCODE_BIN\"; exec bash" >/dev/null 2>&1 &
elif command -v x-terminal-emulator >/dev/null 2>&1; then
  x-terminal-emulator -T "OpenCode" -e bash -lc "\"$OPENCODE_BIN\"; exec bash" >/dev/null 2>&1 &
fi

exec chromium --app="$URL" --class=eva --window-size=1160,840 "$@"
