# Rendering and Optimization

Always run `scripts/blender_system_check.py --json` before committing to high sample counts, 4K textures, or heavy volumetrics. Render **frames first** (`PNG`/`EXR`) for any sequence longer than ~5 seconds so a single crash never loses the whole video.

## Engine Selection

| Engine | Blender ID | Best For | Tradeoffs |
|--------|------------|----------|-----------|
| Cycles | `'CYCLES'` | Final photoreal lighting, glass, water, GI, SSS, caustics | Slower without GPU + denoising |
| Eevee Next | `'BLENDER_EEVEE_NEXT'` (4.2+) | Fast previews, stylized films, rapid lookdev, low-VRAM systems | Approximate reflections/volumetrics |
| Eevee Legacy | `'BLENDER_EEVEE'` (≤4.1) | Previews/fast renders on older Blender installs | Requires manual Screen Space Reflections & Bloom |

## Hardware-Adaptive Defaults

| Hardware Tier | Device | Cycles Final Samples | Adaptive Noise Threshold | Preview Scale | Max Texture | Vol Step Rate |
|---------------|--------|----------------------|--------------------------|---------------|-------------|---------------|
| **High** (≥10 GB VRAM GPU) | OptiX / CUDA | 96–160 | `0.015` | 50% | 4K | `1.0` |
| **Medium** (5–9 GB VRAM GPU or ≥16 GB RAM CPU) | CUDA / CPU | 48–96 | `0.025` | 40–50% | 2K | `2.0–2.5` |
| **Low** (<5 GB VRAM / <16 GB RAM) | CPU / Eevee | 16–32 (or Eevee) | `0.04` | 33% | 1K | `4.0` |

## Optimization Checklist

- **Denoising**: Always enable `scene.cycles.use_denoising = True` (`OPENIMAGEDENOISE` for CPU/universal, `OPTIX` if supported). Cuts needed samples by 3–5×.
- **Light Bounces**: `max_bounces=8`, `diffuse_bounces=4`, `glossy_bounces=4`, `transmission_bounces=8` (only high if glass/water), `transparent_max_bounces=8`, `volume_bounces=0` (rarely needs >0 unless thick snow/clouds).
- **Sample Clamping**: `sample_clamp_indirect = 10.0` kills fireflies from bright emissives/neon without dulling highlights.
- **Persistent Data**: `scene.render.use_persistent_data = True` caches BVH/textures across animation frames (big speedup on static environments).
- **Instancing & LOD**: Use Geometry Nodes / linked mesh data for trees, grass, buildings, rocks; decimate distant meshes.
- **Memory / VRAM**: Avoid 8K textures on small props; disable `simplify` only for final hero renders (`use_simplify = True` during preview with `simplify_subdivision = 1`).

## Intermediate & Final Encoding

- **Image Sequence**: `PNG` (8/16-bit, RGB) for standard grading; `OPEN_EXR_MULTILAYER` (16-bit half float) for heavy VFX/compositing.
- **Final Video (FFmpeg)**:
  - H.264 (broadest compatibility): `ffmpeg -framerate 24 -i frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 -preset slow -c:a aac -b:a 192k output.mp4`
  - H.265 (smaller high-res files): swap `-c:v libx265 -crf 20`.
- **Presets**: Portrait `1080×1920` (9:16), Landscape `1920×1080` (16:9), Square `1080×1080` (1:1); `24` or `30` FPS unless user overrides.
