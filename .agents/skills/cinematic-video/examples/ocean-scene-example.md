# Example: Ocean Scene at Sunset

**Prompt**: *"Wide cinematic ocean at sunset with rolling golden waves and subtle mist over the horizon."*

## 1. Environment Detection
- Primary: `ocean` | Time of day: `sunset` | Weather: `fog_mist` | Mixed: `false`

## 2. Technique Selection (`keyword_selector.py`)
- **REQUIRED**: `ocean_surface`, `water_shader`, `wave_displacement`, `sky_reflections`, `volumetric_fog`, `cinematic_camera`, `agx_color_management`
- **USEFUL**: `foam_whitewater`, `atmospheric_haze`, `camera_tracking`, `golden_hour_lighting`, `denoising`
- **OPTIONAL**: `underwater_caustics` (camera stays above water), `flip_fluid_sim` (no ship bow splash)
- **EXCLUDED**: `desert_sand_sim`, `snow_accumulation`, `vegetation_instancing`, `neon_emissive_lighting`, `pyro_explosion_sim`

## 3. Production Setup
- **Modeling**: Large plane (`200m × 200m`) with `OCEAN` modifier (`resolution=16`, `spatial_size=80`, `choppiness=1.2`, `use_foam=True`, animate `time` via driver `#frame * 0.04`).
- **Material**: Deep-ocean fast shader (dark teal-blue `Base Color`, `Roughness=0.03`, `Coat Weight=1.0`, `IOR=1.333`) mixed with matte white foam driven by `Attribute('foam')`. Skip heavy volume transmission since seabed isn't visible.
- **Lighting**: World `ShaderNodeTexSky` (`sky_type='NISHITA'`, `sun_elevation=radians(6)`, `sun_rotation=radians(15)`, `dust_density=1.4`). Horizon haze via `Mist Pass` composite (cheaper than unbounded world volume).
- **Camera**: `35mm` lens, `2.2m` above surface, slow forward dolly (`10m` over `120` frames @ `24 FPS`) with gentle roll sway (`±0.6°`).
- **Output**: Landscape `1920×1080`, `24 FPS`, 5s (`120` frames), H.264 MP4 (`crf 18`).

## 4. QA Focus
- No visible ocean tile edge at horizon (extend skirt or Mist blend).
- Sun specular sparkles stay smooth under `AgX` without harsh white clipping.
- Validate via `python scripts/render_validator.py output.mp4 --preset landscape --fps 24`.
