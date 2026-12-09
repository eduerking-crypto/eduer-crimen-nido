#!/usr/bin/env python3
"""Música, ambiente y efectos 100% procedurales (sin samples con copyright)."""
from pathlib import Path
import json
import wave
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
STORY = json.loads((ROOT / "story" / "scenes.json").read_text(encoding="utf-8"))
TIMINGS = json.loads((ROOT / "build" / "timings.json").read_text(encoding="utf-8"))
SR = 48000


def note(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def pluck(freq, dur=0.45):
    t = np.arange(int(SR * dur), dtype=np.float32) / SR
    env = np.exp(-t * 8) * np.minimum(t * 100, 1)
    return (np.sin(2*np.pi*freq*t) + 0.35*np.sin(2*np.pi*freq*2*t)) * env


def soft_chord(midis, dur=4.0):
    t = np.arange(int(SR * dur), dtype=np.float32) / SR
    env = np.minimum(t / 0.8, 1) * np.minimum((dur - t) / 0.8, 1)
    sig = np.zeros_like(t)
    for m in midis:
        f = note(m)
        sig += 0.25*np.sin(2*np.pi*f*t) + 0.08*np.sin(2*np.pi*f*2*t)
    return sig * env / max(1, len(midis))


def main():
    durations = {t["id"]: max(t["audio_seconds"] + 1.0, t["target"] * 0.85) for t in TIMINGS}
    total = sum(durations.values()) + 0.5
    n = int(total * SR)
    music = np.zeros(n, dtype=np.float32)
    ambience = np.zeros(n, dtype=np.float32)
    sfx = np.zeros(n, dtype=np.float32)

    chords = {
        "mystery": [[50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55]],
        "science": [[48, 52, 55], [45, 48, 52], [41, 45, 48], [43, 47, 50]],
        "adventure": [[40, 43, 47], [48, 52, 55], [43, 47, 50], [50, 54, 57]],
        "final": [[48, 52, 55], [43, 47, 50], [45, 48, 52], [41, 45, 48]],
    }
    cursor = 0
    for scene in STORY["scenes"]:
        sid = scene["id"]
        dur = durations[sid]
        start = cursor
        end = cursor + dur
        if sid in {"01", "02"}:
            style, step, level = "mystery", 0.8, 0.50
        elif sid in {"03", "04"}:
            style, step, level = "mystery", 0.55, 0.45
        elif sid in {"05", "06"}:
            style, step, level = "science", 0.45, 0.40
        elif sid == "07":
            style, step, level = "adventure", 0.28, 0.55
        else:
            style, step, level = "final", 0.50, 0.50
        pos = start
        chord_i = 0
        rng = np.random.default_rng(int(sid) * 23)
        while pos < end:
            cd = min(4.0, end - pos)
            chord = chords[style][chord_i % len(chords[style])]
            sig = soft_chord(chord, cd)
            a = int(pos * SR)
            music[a:a+len(sig)] += sig * 0.055 * level
            # bajo suave
            bass = pluck(note(chord[0]-12), min(0.65, cd))
            music[a:a+len(bass)] += bass * 0.08 * level
            # arpegio corto
            t = 0.15
            k = 0
            while t < cd:
                idx = int((pos+t)*SR)
                freq = note(chord[k % 3] + 12)
                p = pluck(freq, 0.38)
                if idx + len(p) <= n:
                    music[idx:idx+len(p)] += p * 0.055 * level
                k += 1
                t += step
            if style == "adventure":
                for beat in np.arange(0.2, cd, 0.55):
                    idx = int((pos+beat)*SR)
                    length = int(0.05*SR)
                    noise = rng.standard_normal(length).astype(np.float32) * np.exp(-np.arange(length)/(SR*0.012))
                    if idx+length <= n:
                        music[idx:idx+length] += noise * 0.035
            chord_i += 1
            pos += cd
        # whoosh de transición
        if sid != "01":
            idx = int(start * SR)
            length = int(0.35*SR)
            tt = np.arange(length)/length
            noise = rng.standard_normal(length).astype(np.float32)
            whoosh = noise * np.sin(np.pi*tt) ** 2 * 0.06
            sfx[idx:idx+length] += whoosh
        cursor = end

    # ambiente de bosque sintético: viento + pequeños pájaros
    rng = np.random.default_rng(9)
    noise = rng.standard_normal(n).astype(np.float32)
    kernel = np.ones(600, dtype=np.float32) / 600
    wind = np.convolve(noise, kernel, mode="same") * 0.018
    ambience += wind
    for when in [1.4, 4.0, 8.8, total-19.0, total-13.5, total-8.0]:
        start = int(when*SR)
        length = int(0.34*SR)
        t = np.arange(length)/SR
        f = 1700 + 500*np.sin(2*np.pi*2*t)
        phase = np.cumsum(f)/SR*2*np.pi
        bird = np.sin(phase) * np.sin(np.pi*t/t[-1])**2 * 0.018
        ambience[start:start+length] += bird

    mix = np.clip(music + ambience + sfx, -0.95, 0.95)
    stereo = np.stack([mix, mix*0.985], axis=1)
    pcm = (stereo * 32767).astype(np.int16)
    out = ROOT / "build" / "instrumental.wav"
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    (ROOT / "build" / "durations.json").write_text(json.dumps(durations, indent=2), encoding="utf-8")
    print(f"Instrumental: {out} · {total:.1f}s")


if __name__ == "__main__":
    main()
