# Keyword Selection Engine

Never activate every technique in the library. For every scene, run the selection decision tree (implemented in `scripts/keyword_selector.py`) and explicitly audit all four tiers.

## Decision Flow

1. **Parse intent**: hero subject, realism tier (`stylized` / `balanced` / `cinematic` / `photoreal`), duration, aspect ratio.
2. **Detect environments**: primary, secondary, weather, and time-of-day layers (`scripts/environment_detector.py`).
3. **Merge profiles**: union required/useful/optional sets across all active layers. Conflicts resolve: **weather > surface roughness**, **time-of-day > default sky**, **interior > outdoor weather particles**.
4. **Gate by hardware budget**: inspect host RAM/VRAM/CPU (`scripts/blender_system_check.py`). On `low` budget, demote expensive simulations (`flip_fluid_sim`, `pyro_explosion_sim`, `rigid_body_destruction`, `sandstorm_volumetrics`) from `REQUIRED`/`USEFUL` → `OPTIONAL`.
5. **Gate by camera visibility**: never enable underwater caustics, interior portals, or distant collision physics if the camera never sees them.
6. **Audit exclusions**: list key unused techniques under `EXCLUDED` with a one-line reason so downstream scripts never accidentally turn them on.

## Classification Semantics

| Tier | Meaning | Action |
|------|---------|--------|
| `REQUIRED` | Scene fails visually without it | Must implement and verify in preview render |
| `USEFUL` | Noticeably boosts cinematic realism at reasonable cost | Implement unless hardware tier or deadline forbids |
| `OPTIONAL` | Hero/polish accent or high-cost enhancement | Implement only if shot warrants it and budget allows |
| `EXCLUDED` | Irrelevant, visually harmful, or unjustified cost | Do **not** build, enable, or allocate VRAM for it |

## Example Audit — Realistic Ocean at Sunset

- **REQUIRED**: `ocean_surface`, `water_shader`, `wave_displacement`, `sky_reflections`, `cinematic_camera`, `agx_color_management`
- **USEFUL**: `foam_whitewater`, `atmospheric_haze`, `camera_tracking`, `golden_hour_lighting`, `denoising`
- **OPTIONAL**: `underwater_caustics` (camera stays above water), `flip_fluid_sim` (no ship bow crash)
- **EXCLUDED**: `desert_sand_sim`, `snow_accumulation`, `vegetation_instancing`, `neon_emissive_lighting`, `pyro_explosion_sim`
