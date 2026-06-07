#!/bin/bash
# Game of Life launcher — works whether pip-installed, cloned, or bundled in a tarball.
# Auto-detects the best way to launch.

set -euo pipefail

# --- Find our project root (resolve symlinks, follow dir) ---
SCRIPT_SRC="${BASH_SOURCE[0]}"
while [ -h "$SCRIPT_SRC" ]; do
    DIR="$(cd -P "$(dirname "$SCRIPT_SRC")" && pwd)"
    SCRIPT_SRC="$(readlink "$SCRIPT_SRC")"
    [[ "$SCRIPT_SRC" != /* ]] && SCRIPT_SRC="$DIR/$SCRIPT_SRC"
done
PROJECT_DIR="$(cd -P "$(dirname "$SCRIPT_SRC")" && pwd)"

cd "$PROJECT_DIR"

# --- Try launching strategies in order ---
# 1. Check if installed as a pip package (has the CLI command)
if command -v game-of-life &>/dev/null; then
    exec game-of-life
fi

# 2. Check for a venv in the project dir (portable bundle)
if [ -d "$PROJECT_DIR/venv/bin" ]; then
    exec "$PROJECT_DIR/venv/bin/python" "$PROJECT_DIR/main.py"
fi

# 3. Check common mamba/conda env paths
for env_base in "$HOME/.local/miniconda/envs/game-of-life" \
                "$HOME/miniconda/envs/game-of-life" \
                "$HOME/anaconda/envs/game-of-life" \
                "$HOME/miniforge3/envs/game-of-life"; do
    if [ -x "$env_base/bin/python" ]; then
        exec "$env_base/bin/python" "$PROJECT_DIR/main.py"
    fi
done

# 4. Fallback: system python with pip-installable deps
if python3 -c "import numpy, pygame" 2>/dev/null; then
    exec python3 "$PROJECT_DIR/main.py"
fi

# 5. Last resort — try creating a venv and installing deps automatically
echo "Game of Life dependencies not found. Attempting auto-setup..."
python3 -m venv "$PROJECT_DIR/venv"
"$PROJECT_DIR/venv/bin/pip" install --quiet numpy pygame
exec "$PROJECT_DIR/venv/bin/python" "$PROJECT_DIR/main.py"
