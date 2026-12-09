#!/usr/bin/env python3
"""Pipeline completo del episodio. Usa el Python del entorno virtual del proyecto."""
from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
BLENDER = os.environ.get("BLENDER_EXE", r"C:\Tools\Blender\blender-4.5.16-windows-x64\blender.exe")


def run(args, label):
    print(f"\n######## {label} ########", flush=True)
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    run([PY, "scripts/setup_tools.py"], "FFmpeg local")
    run([PY, "scripts/fetch_media.py"], "Documental y licencias")
    run([BLENDER, "--factory-startup", "--background", "--python", "scripts/render_blender.py"], "Assets 3D")
    run([PY, "scripts/build_narration.py"], "Narración")
    run([PY, "scripts/make_graphics.py"], "Gráficos y subtítulos")
    run([PY, "scripts/make_audio.py"], "Música y ambiente")
    run([PY, "scripts/build_video.py"], "Montaje final")
    print("\nListo: build/EDUER_Crimen_del_Nido_1080x1920.mp4")


if __name__ == "__main__":
    main()
