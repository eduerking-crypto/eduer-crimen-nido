# Pipeline técnico

## Entradas

- Guion: `story/scenes.json`.
- Blender: ruta detectada por `BLENDER_EXE` o búsqueda local.
- FFmpeg: `tools/ffmpeg/bin` o `FFMPEG_EXE`/`FFPROBE_EXE`.

## Escenas y medios

Cada escena define narración, fondo, personaje, etiqueta y crédito. Los fondos documentales se recortan a 9:16; las imágenes usan zoom lento. Los PNG 3D conservan alfa y se superponen con leve movimiento.

## Audio

Narración por escena (Edge-TTS), música procedural por bloque, ambiente suave y efectos sintetizados. La música se atenúa bajo la voz. El mezclador final produce AAC 192 kbps.

## Salida

`build/EDUER_Crimen_del_Nido_1080x1920.mp4`, `build/credits.txt`, y escenas intermedias para depuración.

## QA

Usa ffprobe para comprobar formato y duración; extrae fotogramas de inicio, mitad y final para revisar composición. Comprueba que no haya subtítulos fuera de los márgenes seguros (aprox. 90 px laterales, 200 px inferiores).
