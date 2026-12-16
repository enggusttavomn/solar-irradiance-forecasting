# EA019 report video

These production notes cover the pilot and versions 2 through 5. The commands
assume PowerShell at the repository root and the local runtime described below.

## Version 5 — Natural materials and colors

Version 5 writes its output to `docs/ea019_final_report/video/full_v5/`.
Open `assistir_video_v5.html` for local playback. This version keeps the content,
415-second duration, and 75 captions from version 4. The rebuilt factory has
realistic proportions, a zinc roof, light façades, blue glass, loading docks,
vehicles, and vegetation. The horizontal reference surface still measures
exactly 1 m². A directional light and a bright marker represent the Sun.
The cloud uses an irregular mesh.

`natural_style_v5.py` handles surfaces, lines, markers, and text separately.
The factory uses EEVEE with Principled materials and sunlight. Diagrams use
Workbench with matte surfaces and richer colors to avoid metallic reflections.
Camera settings, motion, and experimental data for the diagrams carry over
from version 4.

```powershell
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/delivery_v5.py'
& '.tools/blender/blender-4.5.14-windows-x64/blender.exe' --background --factory-startup -t 6 --python-exit-code 1 --python 'solar_forecasting/ea019_video/director_v5.py' -- --qa
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/qa_v5.py'
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/render_complete_v5.py'
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/qa_v5.py' --final
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/delivery_v5.py'
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/verify_delivery_v5.py'
```

To split the render across partial manifests, use `--render-only` and
`--manifest`. Assign a different `--progress-file` to each parallel process.
Wait for every partial render to finish before compositing the full video.
The player enables the MP4 files after verification.

## Version 4

Version 4 lives in `docs/ea019_final_report/video/full_v4/`.
Open `assistir_video_v4.html` for local playback. The 415-second animation
uses perspective cameras and 3D labels. It omits institutional title cards
and footage of the student. Each network appears on its own during a
75-second sequence introducing the models.

| File | Role |
| --- | --- |
| `plan_v4.py` and `overlays_v4.py` | Narration, 75 captions, and short labels for the opening chapters, without headers or footers |
| `common_v4.py` | Materials, camera-facing labels, and motion |
| `scenes_story_v4.py` | Factory, data, tasks, and protocol |
| `scenes_networks_v4.py` | LSTM, Transformer, and Informer in 14 stages |
| `scenes_analysis_v4.py` | Quantization, MAE, results, limitations, and summary |
| `director_v4.py` | Construction of the 12 chapters and sample frames for composition checks |
| `render_complete_v4.py` | Rendering, compositing, and decoding the complete MP4 files |
| `qa_v4.py` | Previews and contact sheets from the final MP4 samples |
| `player_v4.py` | Local player and index of frames for review |

```powershell
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/plan_v4.py'
& '.tools/blender/blender-4.5.14-windows-x64/blender.exe' --background --factory-startup -t 6 --python-exit-code 1 --python 'solar_forecasting/ea019_video/director_v4.py' -- --qa
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/qa_v4.py'
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/render_complete_v4.py'
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/qa_v4.py' --final
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/player_v4.py'
```

Leave projects untouched during an active render. For subsequent edits,
rebuild only the affected chapters before restarting the assembly script.
The script reuses completed chapters newer than their `.blend` files.

## Version 3

Version 3 runs for 6 minutes and 55 seconds across 63 shots and 13 chapters.
The delivery directory is `docs/ea019_final_report/video/full_v3/`.
Open `assistir_video_completo.html` locally or use `Abrir_video_completo.cmd`
to launch it in the default browser. The MP4 files come with and without
dialogue subtitles. Both versions retain titles, labels, units, and results.

This version includes no synthetic voice, student recordings, or music.
It ships with a narration script and SRT subtitles. Adjust subtitle timing
to the recorded voice. The student supplies the on-camera segments.

### Production scripts

| File | Role |
| --- | --- |
| `shot_plan_v3.py` | Read the original spreadsheet without modifying it |
| `director_v3.py` | Build the 13 Blender projects and apply shot timings |
| `scenes_factory_v3.py` | Show the factory, 1 m² horizontal reference surface, direct and diffuse radiation, and transition to the time series |
| `render_style_v3.py` | Set Workbench 8AA, matte materials, and a `#07090D` background with no grid |
| `overlays_v3.py` | Add text and bar charts with zero baselines and values from the report |
| `render_complete_v3.py` | Render 12,450 frames, join chapters, composite both versions, decode both MP4 files in full, and extract 63 samples |
| `build_delivery_v3.py` | Build the local page, chapter scripts, and supporting files |
| `qa_delivery_v3.py` | Create contact sheets from 63 final frames and verify links |

```powershell
# Build the editable projects. The --qa flag also exports samples before the full render.
& '.tools/blender/blender-4.5.14-windows-x64/blender.exe' --background --factory-startup -t 6 --python-exit-code 1 --python 'solar_forecasting/ea019_video/director_v3.py' -- --qa
# Render, composite, and verify. Reuse completed chapters newer than their .blend files.
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/render_complete_v3.py'
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/build_delivery_v3.py'
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/qa_delivery_v3.py'
```

Track progress in `full_v3/progresso_render_v3.json`. Final verification
requires 415 seconds, 1920×1080 resolution, 30 fps, H.264/yuv420p, 12,450
frames, and no audio. The script writes `verificacao_video_completo_v3.json`
only after completing both MP4 files and the samples. Review the video
visually in addition to checking contact sheets and statistics.

## Pilot and version 2

The pilot is a condensed 30-second demonstration. The following files and
commands document the stages that preceded the `full_v3/` delivery.

### Files

| File | Role |
| --- | --- |
| `blender_pilot.py` | Create the 3D scene and animation in Blender 4.5 LTS with EEVEE |
| `overlays.py` | Prepare titles and subtitles in ASS format separately from the 3D render |
| `compose_pilot.py` | Composite and verify MP4 files with and without subtitles |
| `scenes_models.py` | Prepare architecture and quantization scenes for render review before full production |
| `scenes_map.py` | Show the Natural Earth coastline, actual coordinates of the ten sites, illustrative histories, and both input types |
| `scenes_explainer.py` | Build other explanatory elements, windows, and panels |
| `blender_full.py` | Prepare and render the 13 chapters separately |
| `compose_full.py` | Join completed chapters, apply text, and verify the full video once all renders are ready |

### Local runtime

The portable runtime in `.tools` bypasses the broken Python installation in
the original `.venv` and leaves the project's scientific dependencies intact.

| Component | Location or configuration |
| --- | --- |
| Blender | `.tools/blender/blender-4.5.14-windows-x64/blender.exe` |
| FFmpeg | `.tools/video-python/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v7.1.exe` |
| Python for compositing | `.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe` |
| Fonts | Windows Segoe UI and Segoe UI Bold, identified through DirectWrite |
| Downloads, checksums, and tests | `tmp/video_runtime/runtime_manifest.json` |

### Reproducing the pilot

```powershell
& '.tools/blender/blender-4.5.14-windows-x64/blender.exe' --background --factory-startup -t 6 --python-exit-code 1 --python 'solar_forecasting/ea019_video/blender_pilot.py' -- --output-dir 'docs/ea019_final_report/video/pilot_v1' --samples 16 --stills 240 510 840 --render
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/compose_pilot.py'
```

The version without subtitles retains the titles. The intermediate file
`sem_textos.mp4` contains only the 3D layer before compositing.

### Verification

Each final pilot MP4 must run for 30 seconds at 1920×1080, H.264/yuv420p,
and 30 fps, for a total of 900 frames. The compositor decodes every frame
to detect errors, records SHA-256 checksums, and extracts samples for visual
review. Watch the video to verify motion and transitions.

The pilot uses abbreviated captions. The full narration and timings remain
in `docs/ea019_final_report/video/animated_segment_v2/`.

### Full production for version 2

Prepared chapters live in `animated_segment_v2/production/`. Generating a `.blend`
file confirms that the script builds the scene. Rendering and motion review
are separate steps. Check frames from each chapter before the full render.

```powershell
# Prepare the projects without rendering.
& '.tools/blender/blender-4.5.14-windows-x64/blender.exe' --background --factory-startup -t 6 --python-exit-code 1 --python 'solar_forecasting/ea019_video/blender_full.py' --
# Add --index and --render to render a reviewed scene.
& '.tools/blender/blender-4.5.14-windows-x64/blender.exe' --background --factory-startup -t 6 --python-exit-code 1 --python 'solar_forecasting/ea019_video/blender_full.py' -- --index 7 --render
# Run after completing all thirteen chapters.
& '.tools/python/cpython-3.12.16-windows-x86_64-none/python.exe' 'solar_forecasting/ea019_video/compose_full.py'
```

The map uses [public-domain Natural Earth data](https://www.naturalearthdata.com/about/terms-of-use/).
The two JSON files used by the scene and their provenance records live in
`assets/`. The original downloads and preparation script are in
`tmp/video_ea019_runtime/geodata/`. Existing `.blend` projects embed the geometry.

For technical details, see [Blender 4.5 LTS](https://www.blender.org/download/releases/4-5/),
the [command-line documentation](https://docs.blender.org/manual/en/4.5/advanced/command_line/index.html),
and the [EEVEE and compositor migration guide](https://developer.blender.org/docs/release_notes/4.2/eevee_migration/).
