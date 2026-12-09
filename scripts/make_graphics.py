#!/usr/bin/env python3
"""Fondos, titulares y subtítulos PNG para el montaje vertical."""
from __future__ import annotations
import json
import math
import random
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
W, H = 1080, 1920
STORY = json.loads((ROOT / "story" / "scenes.json").read_text(encoding="utf-8"))
OUT = ROOT / "assets" / "graphics"
SUBOUT = ROOT / "build" / "subtitles"
OUT.mkdir(parents=True, exist_ok=True)
SUBOUT.mkdir(parents=True, exist_ok=True)

CREAM = (244, 240, 230)
GREEN = (22, 59, 42)
BLUE = (67, 184, 232)
CORAL = (255, 138, 107)
YELLOW = (244, 201, 93)
FONT_REG = "C:/Windows/Fonts/segoeui.ttf"
FONT_BOLD = "C:/Windows/Fonts/segoeuib.ttf"
FONT_ITALIC = "C:/Windows/Fonts/segoeuii.ttf"


def font(size: int, bold=False, italic=False):
    path = FONT_BOLD if bold else (FONT_ITALIC if italic else FONT_REG)
    return ImageFont.truetype(path, size)


def text_width(draw, text, f):
    return draw.textbbox((0, 0), text, font=f)[2]


def wrap_text(draw, text, f, max_width):
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        line = ""
        for word in words:
            test = (line + " " + word).strip()
            if text_width(draw, test, f) <= max_width or not line:
                line = test
            else:
                lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def vignette(img):
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for y in range(H):
        alpha = int(120 * max(0, (y - H * 0.75) / (H * 0.25)))
        if alpha:
            d.line((0, y, W, y), fill=(4, 18, 14, min(alpha, 130)))
    top = Image.new("RGBA", img.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(top)
    for y in range(450):
        alpha = int(125 * (1 - y / 450))
        td.line((0, y, W, y), fill=(4, 18, 14, alpha))
    return Image.alpha_composite(Image.alpha_composite(img.convert("RGBA"), overlay), top)


def forest_bg(path: Path, seed=3, dawn=False):
    random.seed(seed)
    img = Image.new("RGB", (W, H), (9, 35, 27))
    px = img.load()
    for y in range(H):
        t = y / H
        for x in range(W):
            glow = max(0, 1 - math.hypot((x - 760) / 800, (y - 250) / 900))
            px[x, y] = (
                int(9 + 20 * t + 36 * glow),
                int(35 + 36 * t + 55 * glow),
                int(27 + 14 * t + 28 * glow),
            )
    d = ImageDraw.Draw(img, "RGBA")
    # haces de luz y hojas desenfocadas
    for i in range(9):
        x = 450 + i * 85
        d.polygon([(x, 0), (x + 50, 0), (x - 330, 1450), (x - 440, 1450)], fill=(190, 230, 160, 15))
    for i in range(150):
        r = random.randint(8, 55)
        x, y = random.randint(-100, W + 100), random.randint(-100, H + 100)
        col = random.choice([(21, 75, 45, 150), (33, 91, 53, 140), (12, 47, 33, 170)])
        d.ellipse((x-r, y-r, x+r, y+r), fill=col)
    img = img.filter(ImageFilter.GaussianBlur(3))
    vignette(img).convert("RGB").save(path)


def lab_bg(path: Path):
    img = Image.new("RGB", (W, H), (5, 17, 31))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(0, H, 70):
        d.line((0, y, W, y), fill=(67, 184, 232, 22), width=1)
    for x in range(0, W, 70):
        d.line((x, 0, x, H), fill=(67, 184, 232, 18), width=1)
    random.seed(8)
    for i in range(80):
        x, y = random.randrange(W), random.randrange(H)
        r = random.choice([2, 3, 4, 6])
        d.ellipse((x-r, y-r, x+r, y+r), fill=(67, 184, 232, random.randint(30, 130)))
    for r in range(100, 750, 130):
        d.ellipse((540-r, 820-r, 540+r, 820+r), outline=(67, 184, 232, 28), width=3)
    vignette(img).convert("RGB").save(path)


def coevolution_bg(path: Path):
    img = Image.new("RGB", (W, H), (15, 43, 40))
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon([(0, 0), (W, 0), (W, H), (0, H)], fill=(13, 42, 38, 255))
    d.polygon([(0, 0), (W, H), (0, H)], fill=(29, 67, 54, 255))
    d.polygon([(W, 0), (W, H), (0, H)], fill=(68, 40, 35, 180))
    size = 120
    for row in range(7):
        for col in range(4):
            x, y = col * size + 300, row * size + 560
            if (row + col) % 2 == 0:
                d.rectangle((x, y, x+size, y+size), fill=(244, 240, 230, 15))
    vignette(img).convert("RGB").save(path)


def badge(draw, text, y, color=BLUE):
    f = font(24, True)
    x = 58
    w = text_width(draw, text, f) + 38
    draw.rounded_rectangle((x, y, x+w, y+48), radius=22, fill=(*color, 225))
    draw.text((x+19, y+10), text, font=f, fill=(8, 24, 28))


def scrims(img):
    """Oscurece arriba y abajo para que los textos se lean sobre cualquier fondo."""
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(0, 520, 4):
        alpha = int(205 * (1 - y / 520) ** 1.4)
        d.rectangle((0, y, W, y + 4), fill=(4, 18, 14, alpha))
    for y in range(1440, H, 4):
        alpha = int(215 * min(1, (y - 1440) / 260) ** 1.2)
        d.rectangle((0, y, W, y + 4), fill=(4, 18, 14, alpha))
    return img


def make_overlay(scene, idx):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    scrims(img)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((50, 52, 560, 108), radius=24, fill=(8, 28, 25, 200))
    d.text((72, 67), f"EDUER · INVESTIGACIÓN {idx:02d}/09", font=font(25, True), fill=CREAM)
    lines = wrap_text(d, scene["headline"], font(55, True), 950)
    y = 155
    for line in lines:
        # sombra para legibilidad
        d.text((53, y+3), line, font=font(55, True), fill=(0, 0, 0, 190))
        d.text((50, y), line, font=font(55, True), fill=CREAM)
        y += 66
    # línea científica de acento
    d.rounded_rectangle((52, y+12, 240, y+20), radius=4, fill=CORAL)
    # etiqueta de evidencia
    label = scene["doc_label"]
    color = (67, 184, 232) if "DOCUMENTAL REAL" in label and "RECREACIÓN" not in label else CORAL
    badge(d, label, 1660, color)
    d.text((58, 1730), scene["ref"], font=font(25), fill=(235, 235, 225))
    credits = {
        "02": "Video: Lubo Ondrasko · CC BY 3.0 · Wikimedia Commons",
        "03": "Foto: Roger Culos · CC BY-SA 4.0 · Wikimedia Commons",
        "04": "Foto: Per Harald Olsen · CC BY-SA 3.0 · Wikimedia Commons",
        "07": "Video: Lubo Ondrasko · CC BY 3.0 · Wikimedia Commons",
    }
    if scene["id"] in credits:
        d.text((58, 1780), credits[scene["id"]], font=font(22), fill=(205, 215, 210))
    if scene["id"] == "06":
        # Etiquetas de cromosoma dentro del diagrama, lejos de los subtítulos.
        d.text((150, 500), "Z", font=font(66, True), fill=BLUE)
        d.text((880, 500), "W", font=font(66, True), fill=CORAL)
    if scene["id"] == "07":
        pass
    img.save(OUT / f"overlay_{scene['id']}.png")


def make_credit_overlay():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((48, 370, 1032, 1190), radius=28, fill=(7, 27, 25, 220))
    d.text((82, 408), "FUENTES CIENTÍFICAS", font=font(42, True), fill=BLUE)
    refs = [
        "Davies & Brooke (1988)\nCuckoos versus reed warblers",
        "Avilés & Møller (2004)\n10.1111/j.1095-8312.2004.00311.x",
        "Fossøy et al. (2016)\n10.1038/ncomms10272",
        "Fossøy et al. (2011)\n10.1098/rspb.2010.2090",
    ]
    y = 500
    for ref in refs:
        for line in ref.split("\n"):
            d.text((86, y), line, font=font(29), fill=CREAM)
            y += 42
        y += 26
    d.text((82, 1090), "Documental: Wikimedia Commons · licencias en credits.txt", font=font(23), fill=(200, 215, 205))
    img.save(OUT / "credits_overlay.png")


KEYWORDS = [
    "cuco", "Cuculus", "canorus", "parasitismo", "mimetismo", "innata", "genética",
    "gen", "ZW", "ZZ", "ADN", "mitocondrial", "coevolución", "selección", "natural",
    "evolución", "expulsión", "espalda", "cromosoma", "W", "herencia", "hospedador",
]
KW_LOWER = {k.lower() for k in KEYWORDS}


def norm_token(text: str) -> str:
    return re.sub(r"[^\wáéíóúüñ]", "", text.lower())


def sentence_ids(words, narration):
    """Asigna a cada palabra TTS el índice de su frase en el guion."""
    sentences = [s for s in re.split(r"(?<=[.!?…:;])\s+", narration.strip()) if s.split()]
    flat = [norm_token(t) for s in sentences for t in s.split()]
    if len(flat) != len(words) or any(a != norm_token(w["text"]) for a, w in zip(flat, words)):
        return None
    ids = []
    for i, sentence in enumerate(sentences):
        ids.extend([i] * len(sentence.split()))
    return ids


def word_groups(words, narration=None, limit=5):
    """Agrupa palabras en cues cortos sin cruzar frases del guion."""
    ids = sentence_ids(words, narration) if narration else None
    groups, current, current_sentence = [], [], None
    for i, w in enumerate(words):
        sentence = ids[i] if ids else None
        if current and (len(current) >= limit or (sentence is not None and sentence != current_sentence)):
            groups.append(current)
            current = []
        current.append(w)
        current_sentence = sentence
    if current:
        groups.append(current)
    return groups


def make_subtitle(text: str, path: Path):
    """Subtítulo centrado, con ancho de panel ajustado al texto."""
    f = font(44, True)
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    space = probe.textlength(" ", font=f)
    words = text.split()
    lines, current, current_w = [], [], 0.0
    for word in words:
        ww = probe.textlength(word, font=f)
        add = ww if not current else space + ww
        if current and current_w + add > 840:
            lines.append((current, current_w))
            current, current_w = [word], ww
        else:
            current.append(word)
            current_w += add
    if current:
        lines.append((current, current_w))

    line_h = 58
    panel_w = min(1000, max(w for _, w in lines) + 68)
    panel_h = len(lines) * line_h + 34
    x0 = (W - panel_w) / 2
    y0 = 1520 - panel_h
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0, y0, x0 + panel_w, 1520), radius=26, fill=(5, 24, 22, 225))
    y = y0 + 17
    for group, width in lines:
        x = (W - width) / 2
        for word in group:
            color = YELLOW if re.sub(r"[^\wÁÉÍÓÚÜÑáéíóúüñ]", "", word).lower() in KW_LOWER else CREAM
            d.text((x + 2, y + 2), word, font=f, fill=(0, 0, 0, 190))
            d.text((x, y), word, font=f, fill=color)
            x += probe.textlength(word, font=f) + space
        y += line_h
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def main():
    forest_bg(OUT / "bg_nest.png", seed=3)
    forest_bg(OUT / "bg_forest.png", seed=7, dawn=True)
    lab_bg(OUT / "bg_lab.png")
    coevolution_bg(OUT / "bg_coevolution.png")
    forest_bg(OUT / "bg_credits.png", seed=12)
    manifest = {}
    for i, scene in enumerate(STORY["scenes"], 1):
        make_overlay(scene, i)
        words = json.loads((ROOT / "build" / "subs" / f"scene_{scene['id']}_words.json").read_text(encoding="utf-8"))
        groups = word_groups(words, scene["narration"])
        if groups and sentence_ids(words, scene["narration"]) is None:
            print(f"  aviso: escena {scene['id']} sin alineación exacta de frases; se agrupa por longitud")
        manifest[scene["id"]] = []
        for j, group in enumerate(groups):
            text = " ".join(w["text"] for w in group)
            make_subtitle(text, SUBOUT / scene["id"] / f"cue_{j:03d}.png")
            start = 0.45 + group[0]["offset"] / 1e7
            end = (group[-1]["offset"] + group[-1]["duration"]) / 1e7 + 0.16
            manifest[scene["id"]].append({"index": j, "text": text, "start": round(start, 3), "end": round(end, 3)})
    (SUBOUT / "groups.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    make_credit_overlay()
    print(f"Gráficos en {OUT}; subtítulos en {SUBOUT}")


if __name__ == "__main__":
    main()
