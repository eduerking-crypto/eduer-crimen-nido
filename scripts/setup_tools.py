#!/usr/bin/env python3
"""Instala FFmpeg dentro del proyecto (sin modificar el sistema)."""
from pathlib import Path
import io
import os
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "tools" / "ffmpeg"
FFMPEG = DEST / "bin" / "ffmpeg.exe"
URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"

if FFMPEG.exists():
    print(f"FFmpeg ya está en {FFMPEG}")
else:
    DEST.parent.mkdir(parents=True, exist_ok=True)
    print("Descargando FFmpeg (build gratuita de gyan.dev)...")
    req = urllib.request.Request(URL, headers={"User-Agent": "EduerCrimenNido/1.0"})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = r.read()
    print(f"Descargados {len(data)/1e6:.1f} MB; extrayendo bin...")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name in z.namelist():
            if name.replace("\\", "/").endswith(("/bin/ffmpeg.exe", "/bin/ffprobe.exe")):
                target = DEST / "bin" / Path(name).name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(z.read(name))
                print(f"  {target.name}")
if not FFMPEG.exists():
    raise SystemExit("No se pudo instalar FFmpeg")
print(f"Listo: {FFMPEG}")
