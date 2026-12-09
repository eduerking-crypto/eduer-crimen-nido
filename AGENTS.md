# Instrucciones del proyecto — EDUER y el Crimen del Nido

## Objetivo

Producir un short científico de 3–4 min, vertical 1080×1920, en español latinoamericano, con Eduer como protagonista. Debe ser entretenido sin inventar evidencia.

## Reglas innegociables

1. Documental real solo de fuentes con licencia verificable. Registrar autor, URL y licencia en `assets/media/manifest.json`.
2. Las recreaciones se etiquetan `RECREACIÓN CIENTÍFICA`.
3. No afirmar que existe un gen único para la expulsión.
4. No afirmar que todo el parasitismo está ligado al cromosoma W. Presentar la evidencia materna y la evidencia autosómica como hipótesis complementarias/en estudio.
5. La expulsión de huevos/polluelos se limita a especies donde está documentada; no universalizarla.
6. No atribuir maldad, intención o conciencia humana a las aves. El humor es narrativo, no una afirmación biológica.
7. Voz masculina joven colombiana: `es-CO-GonzaloNeural` por defecto.
8. Mantener el diseño de Eduer entre escenas: piel cálida, cabello oscuro ondulado, bata blanca, camiseta turquesa, pantalón oscuro, tenis, libreta y lupa.

## Flujo

`fetch_media.py` → `render_blender.py` → `build_narration.py` → `make_graphics.py` → `make_audio.py` → `build_video.py` → `make_thumbnail.py`.

No se suben al repo: `.venv`, `tools/ffmpeg`, `assets/media/raw`, `assets/rendered` (PNG grandes) ni `build`. El manifiesto de licencias y todos los scripts sí se versionan.

## Estilo

Bosque verde `#163B2A`, crema `#F4F0E6`, azul científico `#43B8E8`, coral de acento `#FF8A6B`. Cortes ágiles, textos cortos, palabras clave destacadas, narración siempre por encima de la música.

## Validación antes de entregar

- 1080×1920, 30 fps, H.264/AAC, yuv420p.
- Duración 180–240 s.
- Audio con voz inteligible, sin clipping.
- Revisar que las escenas de recreación lleven su etiqueta.
- Revisar `build/credits.txt` y `assets/media/manifest.json`.
