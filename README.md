# EDUER y el Crimen del Nido 🪺🧬

Producción audiovisual científica, cinematográfica y educativa, en español latinoamericano, protagonizada por **Eduer**, un joven biólogo. Episodio: **parasitismo de cría del cuco común (*Cuculus canorus*)**.

- **Formato:** vertical 9:16, 1080 × 1920, 30 fps, H.264 + AAC.
- **Duración objetivo:** 3–4 minutos (guion actual: ~3:16, según narración TTS).
- **Destino:** Instagram Reels, TikTok y YouTube Shorts.
- **Herramientas 100 % gratuitas:** Blender 4.5, FFmpeg, Python, Edge-TTS, Wikimedia Commons.

## Estado del episodio 01

| Elemento | Estado |
|---|---|
| Guion y narración (9 escenas) | ✅ 3:16 de voz `es-CO-GonzaloNeural` |
| Eduer y 8 assets 3D propios | ✅ Blender 4.5, Cycles CPU, PNG con alfa |
| Documental real con licencia | ✅ 3 clips/fotos de Wikimedia Commons, atribuidos |
| Música, ambiente y efectos | ✅ síntesis procedural con numpy |
| Subtítulos y gráficos | ✅ quemados, con palabras científicas resaltadas |
| Exportación 1080×1920 | ✅ `build/EDUER_Crimen_del_Nido_1080x1920.mp4` |
| Subtítulos aparte | ✅ `build/EDUER_Crimen_del_Nido.srt` |
| Portada vertical | ✅ `assets/graphics/portada.jpg` |
| Release descargable | ✅ [v1.1.0](https://github.com/eduerking-crypto/eduer-crimen-nido/releases) |

El MP4 no se versiona en Git (pesa ~45 MB); se descarga desde la release.

## Qué hay aquí

| Ruta | Contenido |
|---|---|
| `story/scenes.json` | Guion por escenas, narración y referencias |
| `story/REFERENCIAS.md` | Evidencia científica y cautelas de rigor |
| `.opencode/agents/` | Agentes de producción, guion, ciencia, medios y edición |
| `.opencode/skills/produccion-audiovisual/` | Skill reutilizable de producción |
| `scripts/fetch_media.py` | Descarga documental real + licencias de Wikimedia Commons |
| `scripts/render_blender.py` | Eduer 3D, cuco caricaturizado, nido, huevos, ADN y cromosomas |
| `scripts/build_narration.py` | Voz colombiana con Edge-TTS + subtítulos |
| `scripts/make_graphics.py` | Tarjetas, subtítulos quemados y gráficos científicos |
| `scripts/build_video.py` | Montaje vertical, mezcla de audio y exportación |
| `assets/` | Medios generados y documentales descargados |
| `build/` | Narración, escenas intermedias y MP4 final |

## Arranque rápido

```powershell
cd "eduer-crimen-nido"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts\build_all.py
```

El pipeline:
1. Descarga los clips e imágenes documentales con licencia.
2. Renderiza los assets 3D con Blender en segundo plano.
3. Genera la voz y subtítulos por escena.
4. Compone cada escena con movimiento, textos y personajes.
5. Mezcla narración, música procedural y ambiente.
6. Exporta `build\EDUER_Crimen_del_Nido_1080x1920.mp4` y un `credits.txt` con atribuciones.

## Rigor y licencias

- El material real procede de **Wikimedia Commons**; cada descarga guarda autor, URL y licencia en `assets/media/manifest.json`.
- Las expulsiones de huevos/polluelos y otras acciones sin clip auténtico se presentan como **RECREACIÓN CIENTÍFICA**, nunca como evidencia experimental.
- El guion evita afirmar que existe un gen único de la expulsión o que todo el parasitismo está ligado al cromosoma W. Contrasta `Fossøy et al. (2016)` con `Fossøy et al. (2011)`.
- Música y ambiente: generación procedural propia, sin dependencias de licencias externas.
- Código del proyecto: MIT (`LICENSE`). Los medios de terceros mantienen sus licencias originales; ver `assets/media/manifest.json` y `build/credits.txt`.

## Alcance honesto

El personaje Eduer es un **modelo 3D estilizado creado localmente con primitivas de Blender**, consistente entre escenas. No es un rig facial de nivel Pixar ni sustituye una producción humana completa. El repositorio deja preparado el guion, personaje, material documental, voces y montaje para iterar. Si se desea un acabado de estudio, el siguiente paso es reemplazar los PNG del personaje por animaciones de un rig avanzado, conservando el guion y la edición.

## Agentes del proyecto

- `productor`: orquesta todo el pipeline.
- `guion-cientifico`: mantiene humor + rigor y duración.
- `investigador-medios`: busca solo documental real con licencia.
- `animador-3d`: Eduer, cuco y visualizaciones en Blender.
- `editor-video`: montaje vertical, audio, subtítulos y QA.

Ejemplo: `@productor genera una nueva versión del video`.
