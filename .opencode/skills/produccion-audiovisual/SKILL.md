---
name: Producción Audiovisual Científica
description: Produce shorts científicos verticales con Blender, FFmpeg, TTS y documental con licencia
---

## Cuándo usar

Para crear o modificar el video de Eduer, sus escenas, narración, personajes, material documental, créditos o exportación.

## Flujo obligatorio

1. Lee `story/scenes.json`, `story/REFERENCIAS.md` y `AGENTS.md`.
2. Conserva las reglas de `references/rigor-cientifico.md`.
3. Descarga documental con `scripts/fetch_media.py` y verifica `assets/media/manifest.json`.
4. Renderiza 3D con Blender en segundo plano (`scripts/render_blender.py`).
5. Genera narración por escena con Edge-TTS (`scripts/build_narration.py`).
6. Genera gráficos/subtítulos (`scripts/make_graphics.py`).
7. Monta con `scripts/build_video.py`.
8. Valida formato, duración, audio, etiquetas y créditos. Revisa el MP4, no solo el código.

## Recursos gratuitos

- **Blender:** personaje, cuco, nido, huevos, ADN y cromosomas.
- **FFmpeg:** montaje, movimiento, audio y exportación H.264/AAC.
- **Edge-TTS:** voz `es-CO-GonzaloNeural`, gratuita vía servicio en línea.
- **Wikimedia Commons:** documental real con metadatos de licencia.
- **Python/Pillow/numpy:** gráficos, música procedural y ambiente.

## Límites honestos

No anuncies un rig Pixar ni clips inexistentes. Si no hay documental auténtico de una acción, etiqueta la recreación. Si Edge-TTS no está disponible, deja claro que hace falta conexión para regenerar la voz y no sustituyas por otra sin informar.

Consulta `references/pipeline.md` para el desglose técnico.
