#!/usr/bin/env python3
"""Montaje final 1080x1920 con FFmpeg: escenas, subtítulos, narración y música."""
from __future__ import annotations
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORY = json.loads((ROOT / "story" / "scenes.json").read_text(encoding="utf-8"))
DUR = {k: float(v) for k, v in json.loads((ROOT / "build" / "durations.json").read_text()).items()}
FFMPEG = ROOT / "tools" / "ffmpeg" / "bin" / "ffmpeg.exe"
FFPROBE = ROOT / "tools" / "ffmpeg" / "bin" / "ffprobe.exe"
G = ROOT / "assets" / "graphics"
R = ROOT / "assets" / "rendered"
M = ROOT / "assets" / "media" / "raw"
BUILD = ROOT / "build"
SCENES_DIR = BUILD / "scenes"
SCENES_DIR.mkdir(parents=True, exist_ok=True)


def run(cmd, label):
    print(f"\n=== {label} ===", flush=True)
    p = subprocess.run([str(x) for x in cmd], text=True, capture_output=True)
    if p.returncode:
        print(p.stdout[-4000:])
        print(p.stderr[-8000:])
        raise RuntimeError(f"FFmpeg falló en {label} (código {p.returncode})")
    return p


def image_input(path):
    return ["-loop", "1", "-framerate", "30", "-i", str(path)]


def words_groups(sid):
    words = json.loads((BUILD / "subs" / f"scene_{sid}_words.json").read_text(encoding="utf-8"))
    groups, current = [], []
    for w in words:
        current.append(w)
        if len(current) >= 6 or re.search(r"[.!?…,:;]$", w["text"]):
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    return groups


GROUPS = json.loads((ROOT / "build" / "subtitles" / "groups.json").read_text(encoding="utf-8"))

# altura, x, y por escena: evita que el personaje tape el contenido clave.
CHAR_LAYOUT = {
    "01": (600, "W-w-30", 760),
    "02": (470, "60", 780),
    "03": (600, "W-w-35", 880),
    "04": (470, "W-w-30", 1010),
    "05": (600, "W-w-35", 950),
    "06": (540, "W-w-30", 900),
    "07": (520, "W-w-35", 860),
    "08": (620, "W-w-40", 900),
    "09": (470, "W-w-40", 900),
}


def make_scene(scene):
    sid = scene["id"]
    dur = DUR[sid]
    bg_kind = scene["bg"]
    out = SCENES_DIR / f"scene_{sid}.mp4"
    cmd = [str(FFMPEG), "-y"]
    filters = []
    if bg_kind in {"cuckoo_video", "coevolution"}:
        video = M / ("cuckoo_adult.webm" if bg_kind == "cuckoo_video" else "cuckoo_host.webm")
        cmd += ["-stream_loop", "-1", "-i", str(video)]
        filters.append(f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30[bg]")
    else:
        bg_file = {
            "nest": G / "bg_nest.png", "egg_mimicry": G / "bg_nest.png",
            "chick": G / "bg_nest.png", "lab": G / "bg_lab.png",
            "chromosomes": G / "bg_lab.png", "forest": G / "bg_forest.png",
            "credits": G / "bg_credits.png",
        }[bg_kind]
        cmd += image_input(bg_file)
        frames = int(dur * 30) + 2
        filters.append(f"[0:v]scale=1400:2490:force_original_aspect_ratio=increase,crop=1400:2490,zoompan=z='min(zoom+0.00025,1.07)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps=30[bg]")

    # titular siempre visible
    cmd += image_input(G / f"overlay_{sid}.png")
    last = "bg"
    filters.append(f"[{last}][1:v]overlay=0:0[v1]")
    last = "v1"

    # asset central por escena
    assets = []
    if sid == "01":
        assets = [(R / "nest_eggs.png", 700, "(W-w)/2", 660)]
    elif sid == "03":
        assets = [(M / "egg_mimicry.jpg", 860, "(W-w)/2", 640)]
    elif sid == "04":
        assets = [(R / "nest_chick.png", 760, "(W-w)/2", 800), (M / "chick_feeding.jpg", 300, 44, 400)]
    elif sid == "05":
        assets = [(R / "dna.png", 430, 60, 470), (R / "neuron.png", 420, 580, 500)]
    elif sid == "06":
        assets = [(R / "chromosomes.png", 790, "(W-w)/2", 430)]
    elif sid == "08":
        assets = [(R / "dna.png", 360, 60, 500)]
    elif sid == "09":
        assets = [(G / "credits_overlay.png", 1080, 0, 0)]

    def add_assets():
        nonlocal last
        for asset, width, x, y in assets:
            cmd.extend(image_input(asset))
            idx = cmd_inputs_so_far(cmd)
            filters.append(f"[{idx}:v]scale={width}:-1[a{idx}]")
            filters.append(f"[{last}][a{idx}]overlay=x={x}:y={y}[v{idx}]")
            last = f"v{idx}"

    def add_character():
        nonlocal last
        char = R / f"{scene['character']}.png"
        if not char.exists():
            raise FileNotFoundError(f"Falta personaje: {char}")
        cmd.extend(image_input(char))
        idx = cmd_inputs_so_far(cmd)
        char_h, char_x, char_y = CHAR_LAYOUT.get(sid, (620, "W-w-40", 900))
        filters.append(f"[{idx}:v]scale=-1:{char_h}[char]")
        filters.append(f"[{last}][char]overlay=x={char_x}:y='{char_y}+7*sin(2*PI*t/3)'[v{idx}c]")
        last = f"v{idx}c"

    # el personaje va delante del contenido; en créditos no aparece
    if sid == "09":
        add_assets()
    else:
        add_assets()
        add_character()

    # subtítulos quemados
    for cue in GROUPS.get(sid, []):
        j = cue["index"]
        cue_png = BUILD / "subtitles" / sid / f"cue_{j:03d}.png"
        cmd += image_input(cue_png)
        idx = cmd_inputs_so_far(cmd)
        start, end = cue["start"], min(cue["end"], dur - 0.12)
        if end <= start:
            continue
        filters.append(f"[{last}][{idx}:v]overlay=0:0:enable='between(t,{start:.3f},{end:.3f})'[s{idx}]")
        last = f"s{idx}"

    filters.append(f"[{last}]format=yuv420p[out]")
    cmd += ["-filter_complex", ";".join(filters), "-map", "[out]", "-t", f"{dur:.3f}",
            "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-r", "30",
            "-pix_fmt", "yuv420p", "-threads", "4", "-movflags", "+faststart", str(out)]
    run(cmd, f"Escena {sid} ({dur:.1f}s)")
    return out


def cmd_inputs_so_far(cmd):
    # Índice (base 0) del input que acabamos de añadir al comando.
    return sum(1 for x in cmd if x == "-i") - 1


def concat_scenes(files):
    listing = BUILD / "concat.txt"
    listing.write_text("\n".join(f"file '{f.as_posix()}'" for f in files), encoding="utf-8")
    out = BUILD / "joined.mp4"
    run([str(FFMPEG), "-y", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(out)], "Concatenar escenas")
    return out


def mix_audio(joined):
    final = BUILD / "EDUER_Crimen_del_Nido_1080x1920.mp4"
    cmd = [str(FFMPEG), "-y", "-i", str(joined)]
    filters = []
    labels = []
    for i, scene in enumerate(STORY["scenes"], 1):
        sid = scene["id"]
        cmd += ["-i", str(BUILD / "audio" / f"scene_{sid}.mp3")]
        dur = DUR[sid]
        filters.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay=450:all=1,apad=pad_dur={dur:.3f},atrim=duration={dur:.3f}[a{i}]")
        labels.append(f"[a{i}]")
    cmd += ["-i", str(BUILD / "instrumental.wav")]
    n = len(STORY["scenes"])
    filters.append("".join(labels) + f"concat=n={n}:v=0:a=1[narr]")
    filters.append("[narr]loudnorm=I=-16:TP=-1.5:LRA=11[voice]")
    filters.append(f"[{n+1}:a]volume=0.75[music]")
    filters.append("[music][voice]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[aout]")
    cmd += ["-filter_complex", ";".join(filters), "-map", "0:v:0", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            "-metadata", "title=EDUER y el Crimen del Nido", str(final)]
    run(cmd, "Mezcla narración + instrumental")
    return final


def write_credits(final):
    media = ROOT / "assets" / "media" / "CREDITOS.txt"
    text = media.read_text(encoding="utf-8") if media.exists() else ""
    text += "\n\nGUIÓN Y REFERENCIAS\n===================\n"
    text += (ROOT / "story" / "REFERENCIAS.md").read_text(encoding="utf-8")
    text += "\n\nPRODUCCIÓN\n==========\n"
    text += "Eduer y visualizaciones: modelos 3D propios renderizados con Blender 4.5 (Cycles CPU).\n"
    text += "Voz: es-CO-GonzaloNeural mediante Edge-TTS.\n"
    text += "Música, ambiente y efectos: síntesis procedural propia con numpy.\n"
    text += "Montaje: FFmpeg. Código del proyecto: MIT.\n"
    text += "Las escenas marcadas RECREACIÓN CIENTÍFICA no son evidencia experimental.\n"
    (BUILD / "credits.txt").write_text(text, encoding="utf-8")


def write_srt():
    """SRT completo del episodio, útil para subtítulos de YouTube/TikTok."""
    def stamp(seconds):
        ms = max(0, round(seconds * 1000))
        h, ms = divmod(ms, 3600000)
        m, ms = divmod(ms, 60000)
        s, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    blocks, index, offset = [], 1, 0.0
    for scene in STORY["scenes"]:
        sid = scene["id"]
        for cue in GROUPS.get(sid, []):
            start = offset + cue["start"]
            end = offset + min(cue["end"], DUR[sid] - 0.12)
            blocks.append(f"{index}\n{stamp(start)} --> {stamp(end)}\n{cue['text']}\n")
            index += 1
        offset += DUR[sid]
    (BUILD / "EDUER_Crimen_del_Nido.srt").write_text("\n".join(blocks), encoding="utf-8")


def qa(final):
    out = subprocess.check_output([
        str(FFPROBE), "-v", "error", "-show_entries",
        "format=duration,size:stream=codec_name,width,height,r_frame_rate,pix_fmt",
        "-of", "json", str(final)
    ], text=True)
    (BUILD / "qa.json").write_text(out, encoding="utf-8")
    info = json.loads(out)
    dur = float(info["format"]["duration"])
    print(json.dumps(info, indent=2))
    assert 180 <= dur <= 240, f"Duración fuera de objetivo: {dur}"
    for t, name in [(4, "inicio"), (dur/2, "mitad"), (dur-5, "final")]:
        run([str(FFMPEG), "-y", "-ss", f"{t:.2f}", "-i", str(final), "-frames:v", "1",
             "-q:v", "2", str(BUILD / f"preview_{name}.jpg")], f"Preview {name}")
    print(f"\nFINAL: {final}\nDuración: {dur:.1f}s · Tamaño: {int(info['format']['size'])/1e6:.1f} MB")


def main():
    files = [make_scene(scene) for scene in STORY["scenes"]]
    joined = concat_scenes(files)
    final = mix_audio(joined)
    write_credits(final)
    write_srt()
    qa(final)


if __name__ == "__main__":
    main()
