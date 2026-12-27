# Example: Desert Sand Dunes at Golden Hour

**Prompt**: *"Sweeping desert sand dunes at golden hour with wind-blown sand streaks drifting across the ridge."*

## 1. Environment Detection
- Primary: `desert_dunes` | Time of day: `sunset` | Weather: `wind_dust` | Mixed: `false`

## 2. Technique Selection (`keyword_selector.py`)
- **REQUIRED**: `procedural_dunes`, `sand_ripple_shader`, `golden_hour_lighting`, `dust_particles`, `cinematic_camera`, `agx_color_management`
- **USEFUL**: `atmospheric_perspective`, `heat_haze`, `wind_animation`, `denoising`
- **OPTIONAL**: `sandstorm_volumetrics` (only if full storm beat requested)
- **EXCLUDED**: `ocean_surface`, `flip_fluid_sim`, `snow_accumulation`, `vegetation_instancing`, `neon_emissive_lighting`

## 3. Production Setup
- **Modeling**: High-res subdivided grid (`250m × 250m`) displaced by directional stretched ridged `Noise` (creates sharp wind-carved dune crests vs smooth windward slopes).
- **Material**: Warm ochre `Base Color` (`0.68, 0.45, 0.25`) varied by slope mask; fine directional `Wave` normal ripples (`Scale=35`, subtle `Strength=0.18`); micro Voronoi specular sparkle.
- **Lighting & Atmosphere**: `NISHITA` sky at `sun_elevation=radians(5)`, `dust_density=2.2`, perpendicular cross-light across dune ridges for dramatic half-lit / half-shadow geometry. `Mist Pass` warm dusty horizon blend.
- **VFX**: Low-altitude stretched wind-sand cards + sparse drifting dust grit sliding across the hero crest.
- **Camera**: `85mm` telephoto compression skimming along a sharp ridge (`15m` lateral glide over `120` frames @ `24 FPS`).
- **Output**: Landscape `1920×1080`, `24 FPS`, H.264 MP4.

## 4. QA Focus
- Sharp shadow terminator clearly separates sunny face from cool shadowed slope.
- No repeating grid pattern visible in distant dune ripples.
