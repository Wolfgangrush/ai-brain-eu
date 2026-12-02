#!/usr/bin/env bash
# Setup script for AI Brain — EU
# Ensures drafting-agents-core is available as a sibling repo

set -euo pipefail

PARENT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CORE_DIR="$PARENT_DIR/drafting-agents-core"

if [ ! -d "$CORE_DIR" ]; then
  echo "Drafting Agents Core not found alongside this firm."
  echo "Cloning from GitHub..."
  git clone https://github.com/Wolfgangrush/drafting-agents-core "$CORE_DIR"
else
  echo "Drafting Agents Core found at: $CORE_DIR"
  echo "(run 'cd $CORE_DIR && git pull' to update)"
fi

# Create firm config (~/.aibrain-eu/config.json)
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CONFIG_FILE="$HOME/.aibrain-eu/config.json"
mkdir -p "$(dirname "$CONFIG_FILE")"
if [ ! -f "$CONFIG_FILE" ]; then
  python3 - "$SCRIPT_DIR/aibrain_eu/config.py" <<'PY'
import importlib.util
import sys

spec = importlib.util.spec_from_file_location("aibrain_eu_config", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
mod.AIBrainEuConfig().init()
PY
  echo "Firm config created at: $CONFIG_FILE"
fi

echo "Setup complete. Run 'claude' from this directory to start."
