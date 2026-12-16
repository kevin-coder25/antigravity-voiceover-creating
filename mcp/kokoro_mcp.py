import shutil
import subprocess
from pathlib import Path
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("kokoro-tts")

DATA_DIR = Path.home() / ".local" / "share" / "kokoro-tts"
MODEL_PATH = DATA_DIR / "kokoro-v1.0.onnx"
VOICES_PATH = DATA_DIR / "voices-v1.0.bin"


def _resolve_binary() -> str:
    local_bin = Path.home() / ".local" / "bin" / "kokoro-tts"
    if local_bin.is_file():
        return str(local_bin)
    found = shutil.which("kokoro-tts")
    if found:
        return found
    raise FileNotFoundError("kokoro-tts binary not found in ~/.local/bin or PATH.")


@mcp.tool()
def generate_speech(
    text: str,
    output_path: str,
    voice: str = "af_sarah",
    lang: str = "en-us",
    speed: float = 1.0,
) -> str:
    """Convert text to a WAV audio file using local kokoro-tts."""
    if not MODEL_PATH.is_file() or not VOICES_PATH.is_file():
        return f"Error: Missing model files in {DATA_DIR}"

    out_file = Path(output_path).expanduser().resolve()
    out_file.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        _resolve_binary(),
        "-",
        str(out_file),
        "--model",
        str(MODEL_PATH),
        "--voices",
        str(VOICES_PATH),
        "--lang",
        lang,
        "--voice",
        voice,
        "--speed",
        str(speed),
    ]

    result = subprocess.run(
        cmd,
        input=text,
        text=True,
        capture_output=True,
        timeout=120,
    )

    if result.returncode != 0:
        return f"Error (exit {result.returncode}): {result.stderr.strip() or result.stdout.strip()}"

    return f"Audio saved to {out_file}"


if __name__ == "__main__":
    mcp.run()
