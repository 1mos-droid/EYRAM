#!/bin/bash

# Define Base Directory dynamically
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" &> /dev/null && pwd)"
JARVIS_DIR="${JARVIS_DIR:-$SCRIPT_DIR}"

export JARVIS_BASE_DIR="$JARVIS_DIR"

# 1. Boot the Python Brain in the background
cd "$JARVIS_DIR"
if [ -f "$JARVIS_DIR/jarvis_env/bin/activate" ]; then
    source "$JARVIS_DIR/jarvis_env/bin/activate"
fi
python "$JARVIS_DIR/agent_core.py" &
AGENT_PID=$!

# Give the Python WebSocket server 2 seconds to bind to the port
sleep 2

# 2. Boot the Rust Face in the background
HUD_BIN="$JARVIS_DIR/eyram-hud/src-tauri/target/release/eyram-hud"
if [ -x "$HUD_BIN" ]; then
    "$HUD_BIN" &
else
    echo "HUD Binary not found at $HUD_BIN. Please build the Tauri app first."
fi

wait $AGENT_PID
