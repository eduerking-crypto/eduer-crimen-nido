#!/usr/bin/env python3
"""Portada 1080x1920 para Reels, TikTok y Shorts."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / "assets" / "graphics"
R = ROOT / "assets" / "rendered"
OUT = ROOT / "assets" / "graphics" / "portada.jpg"
W, H = 1080, 1920
CREAM = (244, 240, 230)
BLUE = (67, 184, 232)
CORAL = (255, 138, 107)
YELLOW = (244, 201, 93)


def font(size, bold=True):
    path = "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"
    return ImageFont.truetype(path, size)


def main():
    bg = Image.open(G / "bg_forest.png").convert("RGB").resize((W, H))
    img = bg.convert("RGBA")

    # oscurecer la mitad superior para el titular
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(shade)
    for y in range(0, 1100):
        d.line((0, y, W, y), fill=(4, 18, 14, int(210 * (1 - y / 1100) ** 1.2)))
    img = Image.alpha_composite(img, shade)

    # nido al centro
    nest = Image.open(R / "nest_eggs.png").convert("RGBA")
    nest_w = 740
    nest = nest.resize((nest_w, int(nest.height * nest_w / nest.width)))
    img.alpha_composite(nest, (60, 630))

    # Eduer con lupa a la derecha
    char = Image.open(R / "eduer_lupa.png").convert("RGBA")
    char_h = 720
    char = char.resize((int(char.width * char_h / char.height), char_h))
    img.alpha_composite(char, (W - char.width - 20, 900))

    d = ImageDraw.Draw(img)
    # badge
    d.rounded_rectangle((56, 62, 470, 122), radius=30, fill=(8, 28, 25, 225))
    d.text((80, 78), "EPISODIO 01 · GENÉTICA", font=font(30), fill=CREAM)
    # titular con sombra
    for i, line in enumerate(["EL CRIMEN", "DEL NIDO"]):
        y = 160 + i * 122
        d.text((62, y + 5), line, font=font(112), fill=(0, 0, 0, 170))
        d.text((58, y), line, font=font(112), fill=CREAM)
    d.rounded_rectangle((60, 410, 330, 424), radius=7, fill=CORAL)
    d.text((58, 452), "¿QUIÉN ESTÁ CRIANDO", font=font(52), fill=CREAM)
    d.text((58, 512), "A QUIÉN?", font=font(52), fill=YELLOW)

    # franja inferior
    d.rectangle((0, 1620, W, H), fill=(6, 26, 23, 235))
    d.text((56, 1660), "CUCULUS CANORUS", font=font(40), fill=CORAL)
    d.text((56, 1716), "Parasitismo de cría explicado", font=font(36, False), fill=CREAM)
    d.text((56, 1782), "EDUER · BIOLOGÍA Y GENÉTICA EVOLUTIVA", font=font(28), fill=(200, 215, 205))

    img.convert("RGB").save(OUT, quality=94)
    print(f"Portada: {OUT}")


if __name__ == "__main__":
    main()
