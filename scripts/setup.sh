#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATA_DIR="${HOME}/.local/share/kokoro-tts"
SKILL_DIR="${HOME}/.gemini/config/skills/kokoro-tts-preset"

echo "=== Antigravity Voiceover Creating Setup ==="

# 1. Check prerequisites
for cmd in python3 uv; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "[ERROR] Missing required command: $cmd"
    echo "Install uv: curl -LsSf https://astral.sh/uv/install.sh | sh"
    exit 1
  fi
done

if ! command -v kokoro-tts >/dev/null 2>&1 && [ ! -x "${HOME}/.local/bin/kokoro-tts" ]; then
  echo "[WARN] kokoro-tts CLI binary not found in PATH or ~/.local/bin/kokoro-tts."
  echo "       Install kokoro-tts (e.g., pipx install kokoro-tts or uv tool install kokoro-tts)."
fi

# 2. Install MCP server script
mkdir -p "$DATA_DIR"
cp "$REPO_DIR/mcp/kokoro_mcp.py" "$DATA_DIR/kokoro_mcp.py"
echo "[OK] Installed kokoro_mcp.py -> $DATA_DIR/kokoro_mcp.py"

# 3. Install kokoro-tts-preset skill
mkdir -p "$SKILL_DIR/scripts"
cp "$REPO_DIR/skills/kokoro-tts-preset/SKILL.md" "$SKILL_DIR/SKILL.md"
cp "$REPO_DIR/skills/kokoro-tts-preset/scripts/stitch_segments.py" "$SKILL_DIR/scripts/stitch_segments.py"
chmod +x "$SKILL_DIR/scripts/stitch_segments.py"
echo "[OK] Installed skill -> $SKILL_DIR"

# 4. Check model weights (not committed to git)
if [ ! -f "$DATA_DIR/kokoro-v1.0.onnx" ] || [ ! -f "$DATA_DIR/voices-v1.0.bin" ]; then
  echo ""
  echo "[ACTION REQUIRED] Download Kokoro v1.0 model files into $DATA_DIR:"
  echo "  curl -L -o \"$DATA_DIR/kokoro-v1.0.onnx\" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx"
  echo "  curl -L -o \"$DATA_DIR/voices-v1.0.bin\" https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"
else
  echo "[OK] Model weights already present in $DATA_DIR"
fi

echo ""
echo "[NEXT] Merge config/mcp_config.example.json into ~/.gemini/config/mcp_config.json"
echo "       (replace '~' with '$HOME' if your MCP client does not expand tilde)."
