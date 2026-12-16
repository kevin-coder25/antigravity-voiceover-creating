---
name: kokoro-tts-preset
description: >-
  Default locked text-to-speech (TTS) settings and paragraph-pause workflow for
  generating narration and episode audios with kokoro-tts (voice af_jessica,
  lang en-us, speed 0.85, natural pauses between paragraphs). Always activate and
  follow this skill whenever the user asks to create text-to-speech, voiceover,
  or narration audio unless they explicitly request different settings.
---

# Kokoro TTS Locked Preset

Use these locked defaults for all future narration and episode audio requests unless the user explicitly overrides them.

## Locked Parameters

- **MCP Server / Tool:** `kokoro-tts` -> `generate_speech`
- **Voice:** `af_jessica`
- **Language:** `en-us`
- **Speed:** `0.85`

## Workflow

1. **Clean the script:**
   - Strip markdown formatting markers (`**`, `*`, backticks) so punctuation and symbols are not misparsed or spoken.
   - Preserve exact wording, punctuation, and blank-line paragraph structure.

2. **Synthesize paragraph by paragraph:**
   - Split the cleaned script into paragraphs (blank-line separated beats).
   - Create a `segments_<name>/` subfolder inside the target output directory (e.g., `~/.gemini/antigravity/scratch/<project>/segments_<name>/`).
   - Call `generate_speech` with `voice: "af_jessica"`, `lang: "en-us"`, `speed: 0.85` for each paragraph, saving to `seg_01.wav`, `seg_02.wav`, etc.
   - Keeping individual segment files lets you tweak pause durations later without re-synthesizing.

3. **Stitch segments with natural pauses:**
   - Run [stitch_segments.py](./scripts/stitch_segments.py) on the segments folder to trim leading/trailing near-silence (amplitude threshold `150`, `40ms` safety buffer, `5ms` linear fade-in/out), add `0.25s` lead-in and `0.50s` trail-out, and insert pauses between paragraphs.
   - Example:
     ```bash
     python3 ~/.gemini/config/skills/kokoro-tts-preset/scripts/stitch_segments.py \
       --segments-dir /path/to/segments \
       --output /path/to/output.wav \
       --default-pause 0.85
     ```
   - **Pause guidelines (pass `--pauses` comma-separated when tuning per beat):**
     - `0.65s`: after short setup lines (e.g., *"Let's understand this with a simple example."*, *"So, the key idea is simple:"*)
     - `0.70s–0.80s`: standard beats or follow-up questions
     - `0.85s–0.90s`: section transitions and default gap
     - `0.95s–1.05s`: key reveals, main takeaways, or important caveats

4. **Verify and report:**
   - Confirm the output `.wav` exists, is non-empty, and report its file size, channel/sample rate info, and total duration alongside a clickable `file://` link.
