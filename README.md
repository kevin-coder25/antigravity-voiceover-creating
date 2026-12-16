# Antigravity Voiceover Creating

Open-source local voiceover and narration pipeline for **Google Antigravity**, built around a custom **Kokoro TTS MCP server** (`kokoro-tts`) and the **`kokoro-tts-preset`** skill.

## What's Included

| Component | Path | Description |
| :--- | :--- | :--- |
| **Kokoro MCP Server** | `mcp/kokoro_mcp.py` | Local MCP server exposing `generate_speech` over `kokoro-tts` ONNX |
| **Kokoro Preset Skill** | `skills/kokoro-tts-preset/SKILL.md` | Locked narration workflow (`af_jessica`, `en-us`, speed `0.85`) |
| **Segment Stitcher** | `skills/kokoro-tts-preset/scripts/stitch_segments.py` | Trims near-silence, applies 5ms fades, and stitches WAV beats with natural pauses |
| **MCP Config Template** | `config/mcp_config.example.json` | Snippet to register `kokoro-tts` in `~/.gemini/config/mcp_config.json` |
| **Setup Script** | `scripts/setup.sh` | Installs the MCP script and skill into `~/.local/share` and `~/.gemini/config` |

## Prerequisites

- Python 3.12+
- [`uv`](https://docs.astral.sh/uv/)
- `kokoro-tts` CLI binary in `~/.local/bin/kokoro-tts` or `$PATH`

## Setup

1. Clone this repository and run the setup script:
   ```bash
   git clone https://github.com/<your-username>/antigravity-voiceover-creating.git
   cd antigravity-voiceover-creating
   chmod +x scripts/setup.sh
   ./scripts/setup.sh
   ```

2. Download the Kokoro v1.0 ONNX model and voices binary (kept out of git due to size):
   ```bash
   mkdir -p ~/.local/share/kokoro-tts
   curl -L -o ~/.local/share/kokoro-tts/kokoro-v1.0.onnx \
     https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
   curl -L -o ~/.local/share/kokoro-tts/voices-v1.0.bin \
     https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
   ```

3. Add the `kokoro-tts` entry from `config/mcp_config.example.json` to `~/.gemini/config/mcp_config.json` (using your full `$HOME` path in `args`).

4. *(Optional)* Copy `.env.example` to `.env` if you customize defaults or pair with Gemini API workflows. Never commit `.env`.

## Usage

Once registered, ask Antigravity to generate a narration or voiceover. The `kokoro-tts-preset` skill will:
1. Clean markdown markers from your script.
2. Synthesize each paragraph into `segments_<name>/seg_XX.wav` using `generate_speech`.
3. Stitch all segments with `stitch_segments.py` using natural beat pauses (`0.65s`–`1.05s`).

## License

Custom MCP server, skill, and scripts in this repository are licensed under the **MIT License** (see [LICENSE](./LICENSE)). Upstream Kokoro ONNX models and binaries remain subject to their respective upstream licenses.
