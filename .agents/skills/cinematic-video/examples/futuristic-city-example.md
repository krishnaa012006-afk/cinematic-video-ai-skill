# Example: Futuristic City in Heavy Rain (Mixed Environment)

**Prompt**: *"Neon-lit futuristic city street during heavy rain at night with wet asphalt reflections and glowing mist."*

## 1. Environment Detection
- Primary: `cyberpunk` | Secondary: `futuristic_city` | Weather: `storm_rain` | Time of day: `night` | Mixed: `true`

## 2. Technique Selection (`keyword_selector.py`)
- **REQUIRED**: `neon_emissive_lighting`, `wet_surfaces`, `modular_architecture`, `glass_metal_pbr`, `emissive_materials`, `rain_particles`, `cinematic_camera`, `agx_color_management`
- **USEFUL**: `volumetric_haze`, `wet_road_reflections`, `traffic_animation`, `puddles`, `storm_clouds`, `compositor_bloom_glare`, `denoising`
- **OPTIONAL**: `hologram_shaders`, `chromatic_aberration`, `ripple_simulation`
- **EXCLUDED**: `ocean_surface`, `vegetation_instancing`, `desert_sand_sim`, `snow_accumulation`, `pyro_explosion_sim`

## 3. Production Setup
- **Modeling**: Modular sci-fi street canyon (`80m` road, `14m` wide) flanked by instanced multi-tier towers, overhead skybridges, vertical signage panels, and spline cables.
- **Materials**: Asphalt driven by noise puddle mask—dry areas `Roughness=0.55`, wet areas `Roughness=0.06` + `Coat Weight=1.0`, puddle interiors `Roughness=0.01` with flattened bump. Controlled emissive strips (cyan/magenta/amber, strength `6–18`).
- **Lighting**: Low cool-blue overcast night sky fill (`strength=0.15`), practical signage + streetlamps as primary motivated light, bounded alley volume haze (`density=0.012`).
- **VFX & Finishing**: Camera-centered rain streak instances (`4k–8k`) slanted slightly by wind with `Motion Blur` shutter `0.35`. Compositor `Glare` (`FOG_GLOW`, `threshold=2.0`, `mix=-0.7`).
- **Camera**: `24mm` low-angle (`0.9m` off wet pavement to maximize neon reflections) pushing slowly forward (`12m` over `120` frames @ `24 FPS`).
- **Output**: Landscape `1920×1080` (or Portrait `1080×1920` for Reels), `24 FPS`.

## 4. QA Focus
- Puddles cleanly mirror signage without washed-out white bloom clipping.
- Rain streaks remain crisp without overpowering dark hero silhouettes.
