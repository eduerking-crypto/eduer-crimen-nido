#!/usr/bin/env python3
"""Voz colombiana con Edge-TTS + subtítulos temporizados por escena."""
from __future__ import annotations
import asyncio
import json
import re
import subprocess
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
STORY = json.loads((ROOT / "story" / "scenes.json").read_text(encoding="utf-8"))
AUDIO = ROOT / "build" / "audio"
SUBS = ROOT / "build" / "subs"
AUDIO.mkdir(parents=True, exist_ok=True)
SUBS.mkdir(parents=True, exist_ok=True)
FFPROBE = ROOT / "tools" / "ffmpeg" / "bin" / "ffprobe.exe"


def srt_time(seconds: float) -> str:
    ms = max(0, round(seconds * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def duration(path: Path) -> float:
    out = subprocess.check_output([
        str(FFPROBE), "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ], text=True)
    return float(out.strip())


def make_srt(words: list[dict], path: Path):
    """Agrupa palabras en subtítulos breves legibles en móvil."""
    groups = []
    current = []
    for w in words:
        current.append(w)
        text = w["text"]
        if len(current) >= 6 or re.search(r"[.!?…,:;]$", text):
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    blocks = []
    for i, group in enumerate(groups, 1):
        if not group:
            continue
        start = group[0]["offset"] / 1e7
        end = (group[-1]["offset"] + group[-1]["duration"]) / 1e7 + 0.16
        text = " ".join(w["text"] for w in group)
        blocks.append(f"{i}\n{srt_time(start)} --> {srt_time(end)}\n{text}\n")
    path.write_text("\n".join(blocks), encoding="utf-8")


async def synth(scene: dict):
    sid = scene["id"]
    out = AUDIO / f"scene_{sid}.mp3"
    words_path = SUBS / f"scene_{sid}_words.json"
    srt_path = SUBS / f"scene_{sid}.srt"
    if out.exists() and words_path.exists() and srt_path.exists():
        old_words = json.loads(words_path.read_text(encoding="utf-8"))
        if old_words:
            print(f"[skip] escena {sid}")
            return
    communicate = edge_tts.Communicate(
        scene["narration"], STORY["voice"], rate=STORY.get("rate", "+0%"),
        boundary="WordBoundary"
    )
    words = []
    with out.open("wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append({k: chunk[k] for k in ("offset", "duration", "text")})
    words_path.write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")
    make_srt(words, srt_path)
    print(f"[voz] escena {sid}: {len(words)} palabras", flush=True)


async def main():
    for scene in STORY["scenes"]:
        await synth(scene)
    timings = []
    for scene in STORY["scenes"]:
        audio = AUDIO / f"scene_{scene['id']}.mp3"
        d = duration(audio)
        timings.append({"id": scene["id"], "audio_seconds": round(d, 3), "target": scene["target"]})
        print(f"  escena {scene['id']}: {d:.2f}s")
    (ROOT / "build" / "timings.json").write_text(json.dumps(timings, indent=2), encoding="utf-8")


if __name__ == "__main__":
    asyncio.run(main())
