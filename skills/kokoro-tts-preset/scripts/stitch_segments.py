#!/usr/bin/env python3
"""Trim near-silence edges on TTS segment WAVs and stitch them with pauses."""

import argparse
import array
import os
import re
import wave


def natural_key(name: str):
    return [int(part) if part.isdigit() else part.lower() for part in re.split(r"(\d+)", name)]


def trim_segment(path: str, threshold: int = 150, buffer_ms: float = 40.0, fade_ms: float = 5.0):
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        raise RuntimeError(f"Missing or empty segment: {path}")

    with wave.open(path, "rb") as w:
        params = (w.getnchannels(), w.getsampwidth(), w.getframerate())
        nch, sw, fr = params
        if nch != 1 or sw != 2:
            raise ValueError(f"Expected mono 16-bit PCM in {path}, got {params}")
        raw = w.readframes(w.getnframes())

    samples = array.array("h")
    samples.frombytes(raw)
    n = len(samples)

    start = next((idx for idx in range(n) if abs(samples[idx]) > threshold), None)
    end = next((idx for idx in range(n - 1, -1, -1) if abs(samples[idx]) > threshold), None)
    if start is None or end is None:
        raise RuntimeError(f"Silent segment (no samples > {threshold}): {path}")

    buf = int((buffer_ms / 1000.0) * fr)
    s_idx = max(0, start - buf)
    e_idx = min(n, end + 1 + buf)
    clip = array.array("h", samples[s_idx:e_idx])
    m = len(clip)
    if m == 0:
        raise RuntimeError(f"Zero frames after trimming: {path}")

    fade = min(int((fade_ms / 1000.0) * fr), m // 2)
    for k in range(fade):
        factor = k / fade
        clip[k] = int(clip[k] * factor)
        clip[m - 1 - k] = int(clip[m - 1 - k] * factor)

    return params, n / fr, m / fr, clip


def stitch_segments(
    segments_dir: str,
    output_path: str,
    default_pause: float = 0.85,
    pauses: list[float] | None = None,
    lead_in: float = 0.25,
    trail_out: float = 0.50,
):
    files = sorted(
        [f for f in os.listdir(segments_dir) if f.lower().endswith(".wav")],
        key=natural_key,
    )
    if not files:
        raise RuntimeError(f"No .wav files found in {segments_dir}")

    expected_gaps = len(files) - 1
    if pauses is not None:
        if len(pauses) != expected_gaps:
            raise ValueError(
                f"Expected {expected_gaps} pause values for {len(files)} segments, got {len(pauses)}"
            )
        gap_list = pauses
    else:
        gap_list = [default_pause] * expected_gaps

    base_params = None
    clips = []
    for fname in files:
        fpath = os.path.join(segments_dir, fname)
        vp, orig_dur, trim_dur, clip = trim_segment(fpath)
        if base_params is None:
            base_params = vp
        elif vp != base_params:
            raise ValueError(f"WAV format mismatch in {fname}: {vp} vs {base_params}")
        clips.append(clip)
        print(f"{fname}: orig={orig_dur:.2f}s -> trimmed={trim_dur:.2f}s")

    nch, sw, fr = base_params

    def silence_bytes(sec: float) -> bytes:
        return b"\x00" * (int(round(sec * fr)) * nch * sw)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with wave.open(output_path, "wb") as out:
        out.setnchannels(nch)
        out.setsampwidth(sw)
        out.setframerate(fr)
        if lead_in > 0:
            out.writeframes(silence_bytes(lead_in))
        for idx, clip in enumerate(clips):
            out.writeframes(clip.tobytes())
            if idx < len(gap_list) and gap_list[idx] > 0:
                out.writeframes(silence_bytes(gap_list[idx]))
        if trail_out > 0:
            out.writeframes(silence_bytes(trail_out))

    out_size = os.path.getsize(output_path)
    with wave.open(output_path, "rb") as r:
        out_dur = r.getnframes() / r.getframerate()
    print(
        f"FINAL: {output_path} | size={out_size} bytes ({out_size / (1024 * 1024):.2f} MB) | "
        f"duration={out_dur:.2f}s | channels={nch} | rate={fr}"
    )


def main():
    parser = argparse.ArgumentParser(
        description="Trim near-silence edges on WAV segments and stitch them with pauses."
    )
    parser.add_argument("--segments-dir", required=True, help="Directory containing seg_*.wav files")
    parser.add_argument("--output", required=True, help="Output WAV file path")
    parser.add_argument(
        "--default-pause",
        type=float,
        default=0.85,
        help="Default pause in seconds between segments (default: 0.85)",
    )
    parser.add_argument(
        "--pauses",
        default=None,
        help="Optional comma-separated pause durations in seconds (count = segments - 1)",
    )
    parser.add_argument("--lead-in", type=float, default=0.25, help="Leading silence in seconds (default: 0.25)")
    parser.add_argument("--trail-out", type=float, default=0.50, help="Trailing silence in seconds (default: 0.50)")
    args = parser.parse_args()

    pause_list = None
    if args.pauses:
        pause_list = [float(x.strip()) for x in args.pauses.split(",") if x.strip()]

    stitch_segments(
        segments_dir=args.segments_dir,
        output_path=args.output,
        default_pause=args.default_pause,
        pauses=pause_list,
        lead_in=args.lead_in,
        trail_out=args.trail_out,
    )


if __name__ == "__main__":
    main()
