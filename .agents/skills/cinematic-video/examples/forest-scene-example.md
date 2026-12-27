# Example: Misty Pine Forest at Sunrise

**Prompt**: *"Slow dolly through a dense foggy pine forest at sunrise with warm light shafts and drifting dust."*

## 1. Environment Detection
- Primary: `forest_jungle` | Time of day: `sunrise` | Weather: `fog_mist` | Mixed: `false`

## 2. Technique Selection (`keyword_selector.py`)
- **REQUIRED**: `procedural_terrain`, `vegetation_instancing`, `layered_pbr_bark_foliage`, `volumetric_fog`, `cinematic_camera`, `agx_color_management`
- **USEFUL**: `wind_animation`, `dust_pollen_particles`, `subsurface_scattering`, `golden_hour_lighting`, `denoising`
- **OPTIONAL**: `falling_leaves`
- **EXCLUDED**: `ocean_surface`, `flip_fluid_sim`, `desert_sand_sim`, `snow_accumulation`, `neon_emissive_lighting`

## 3. Production Setup
- **Modeling**: Rolling `120m × 120m` terrain with center clearing path. 3 procedural pine tree variations + fern/rock prototypes scattered via Geometry Nodes `Instance on Points` (`POISSON`, random scale `0.75–1.35`, random Z rotation). Never duplicate mesh data.
- **Materials**: Bark with stretched vertical FBM noise bump (`Roughness=0.82`); needles with varied green HSV + `Subsurface Weight=0.25`; damp mossy floor with AO crevice darkening.
- **Lighting & Atmosphere**: `NISHITA` sky at `sun_elevation=radians(8)` cutting diagonally across the clearing. Bounded cube covering `0–90m` from camera with `Volume Scatter` (`density=0.018`, `anisotropy=0.6`) for god rays without killing sky light.
- **Motion & VFX**: Subtle GN wind sway driven by world-X animated noise; ~800 tiny drifting dust/pollen motes inside a camera-centered box.
- **Camera**: `28mm`, `1.7m` height, `8m` forward dolly over `144` frames @ `24 FPS`, subtle handheld noise (`strength=0.003`).
- **Output**: Landscape `1920×1080`, `24 FPS`, 6s, `AgX - Medium High Contrast`.

## 4. QA Focus
- No tree trunk intersecting camera path.
- Volumetric density stays balanced so distant tree silhouettes still read clearly.
