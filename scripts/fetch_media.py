#!/usr/bin/env python3
"""Descarga documental real de Wikimedia Commons con licencia y atribución."""
from __future__ import annotations
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "assets" / "media" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
MANIFEST = ROOT / "assets" / "media" / "manifest.json"
UA = "EduerCrimenNido/1.0 (proyecto educativo; Wikimedia Commons)"

MEDIA = [
    {"key": "cuckoo_adult", "title": "File:Common cuckoo (Cuculus canorus) in Slovakia.webm", "kind": "video", "use": "Escena 2: adulto real"},
    {"key": "cuckoo_host", "title": "File:Common cuckoo (Cuculus canorus) and host.webm", "kind": "video", "use": "Escenas 2/7: cuco con hospedador"},
    {"key": "chick_feeding", "title": "File:Reed warbler cuckoo.jpg", "kind": "image", "use": "Escena 4: hospedador criando polluelo de cuco"},
    {"key": "egg_mimicry", "title": "File:Cuckoo Eggs Mimicking Reed Warbler Eggs.JPG", "kind": "image", "use": "Escena 3: huevos miméticos"},
    {"key": "egg_compare", "title": "File:Cuculus canorus canorus MHNT.ZOO.2010.11.149.48.jpg", "kind": "image", "use": "Escena 3: comparación de huevos"},
    {"key": "cuckoo_photo", "title": "File:Cuckoo (51169010335).jpg", "kind": "image", "use": "Escena 2: retrato documental"},
]

def get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def clean_html(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or "")).strip()

def fetch_info(title: str, kind: str) -> dict:
    params = {
        "action": "query", "format": "json", "titles": title,
        "prop": "imageinfo", "iiprop": "url|mime|extmetadata|size",
    }
    if kind == "image":
        params["iiurlwidth"] = "1800"
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    data = get_json(url)
    pages = data.get("query", {}).get("pages", {})
    for page in pages.values():
        ii = page.get("imageinfo", [{}])[0]
        em = ii.get("extmetadata", {})
        return {
            "title": page.get("title", title),
            "description_url": ii.get("descriptionurl"),
            "download_url": ii.get("thumburl") or ii.get("url"),
            "original_url": ii.get("url"),
            "mime": ii.get("mime"),
            "width": ii.get("width"), "height": ii.get("height"),
            "size_bytes": ii.get("size"),
            "artist": clean_html(em.get("Artist", {}).get("value", "")),
            "license": em.get("LicenseShortName", {}).get("value", ""),
            "license_url": em.get("LicenseUrl", {}).get("value", ""),
            "credit": clean_html(em.get("Credit", {}).get("value", "")),
            "description": clean_html(em.get("ImageDescription", {}).get("value", "")),
        }
    raise RuntimeError(f"Sin imageinfo para {title}")

def download(url: str, dest: Path):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as r, dest.open("wb") as f:
        while True:
            chunk = r.read(1024 * 1024)
            if not chunk:
                break
            f.write(chunk)

def main():
    manifest = []
    for item in MEDIA:
        key = item["key"]
        try:
            print(f"[info] {key} ...", flush=True)
            info = fetch_info(item["title"], item["kind"])
            url = info["download_url"]
            suffix = Path(urllib.parse.urlparse(url).path).suffix.lower()
            if item["kind"] == "image" and suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
                suffix = ".jpg"
            dest = RAW / f"{key}{suffix}"
            if not dest.exists() or dest.stat().st_size == 0:
                print(f"  descargando {url}", flush=True)
                download(url, dest)
                time.sleep(0.4)
            info.update({"key": key, "use": item["use"], "local_path": str(dest.relative_to(ROOT)), "bytes": dest.stat().st_size})
            if not info["license"]:
                raise RuntimeError("Licencia ausente; no se usa el archivo")
            manifest.append(info)
            print(f"  OK {dest.name} · {info['license']} · {dest.stat().st_size/1e6:.1f} MB", flush=True)
        except Exception as exc:
            print(f"  ERROR {key}: {exc}", file=sys.stderr, flush=True)
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    credits = ["CRÉDITOS DEL MATERIAL DOCUMENTAL", "=" * 40]
    for m in manifest:
        credits += [
            f"\n{m['key']} — {m['use']}",
            f"Archivo: {m['title']}",
            f"Autor: {m['artist'] or 'ver página del archivo'}",
            f"Licencia: {m['license']} {m['license_url']}",
            f"Fuente: {m['description_url']}",
        ]
    (ROOT / "assets" / "media" / "CREDITOS.txt").write_text("\n".join(credits), encoding="utf-8")
    print(f"\n{len(manifest)} archivos listos. Manifiesto: {MANIFEST}")

if __name__ == "__main__":
    main()
