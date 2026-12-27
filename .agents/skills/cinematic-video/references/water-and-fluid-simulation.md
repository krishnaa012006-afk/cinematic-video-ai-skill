# Water and Fluid Simulation

Pick the **cheapest technique that sells the shot**. Full FLIP fluid simulation is rarely required for wide ocean, lake, or river establishing shots.

## Technique Selection Ladder

| Tier | Technique | Best For | Perf |
|------|-----------|----------|------|
| 1 (Cheapest) | Animated multi-scale `Noise` / `Wave` bump shader | Calm lakes, distant rivers, puddles, background water | Very Low |
| 2 (Recommended) | `OCEAN` modifier (`resolution=12–20`, `spatial_size=50–200`, `choppiness=0.8–1.5`) | Open oceans, storm swells, coastal waves, wide aerials | Low–Med |
| 3 (Stylized/Control) | Procedural Gerstner wave Geometry Nodes displacement | Directionally controlled waves hitting beaches or boats | Low–Med |
| 4 (Hero Only) | Blender Mantaflow `FLUID` (`domain_type='LIQUID'`) or FLIP Fluids addon | Close-up splashes, pouring water, crashing hero waterfall, ship bow wakes | High (cache + bake) |

## Water Shader Essentials

- **Surface**: `Principled BSDF` with `Transmission Weight=1.0`, `Roughness=0.01–0.05`, `IOR=1.333`, `Base Color=(1, 1, 1)`. For **deep ocean**, skip expensive transmission where seabed isn't visible—use dark blue/teal `Base Color` + `Coat Weight=1.0` + `Roughness=0.03` (renders 3–5× faster with crisp sky Fresnel reflections!).
- **Volume Absorption (Shallow / Underwater)**: Attach `Volume Absorption` (cyan-blue tint, density tuned to world scale in meters) to the water volume output so shallow edges stay clear and deep water absorbs red light first.
- **Foam & Whitewater**:
  - With `OCEAN` modifier: enable `use_foam=True`, set `foam_layer_name='foam'`, read it via `ShaderNodeAttribute` in the material to mix white matte foam (`Roughness=0.6`, subtle bubble bump).
  - With procedural rivers/shores: use `Ambient Occlusion` or Geometry Nodes distance-to-terrain attribute to mask shoreline foam rings.
- **Ripples & Rain Puddles**: Combine `ShaderNodeTexVoronoi` (`4D`, animated `W`) concentric rings or Geometry Nodes proximity ripples on flat wet planes.
- **Caustics**: Cycles struggles with true refractive caustics (slow noise). Options:
  - Cheap/fast: project animated Voronoi texture through a spotlight/shader on seabed or underwater walls.
  - True (Blender 3.2+): enable Shadow Caustics (`is_caustics_caster` on water, `is_caustics_receiver` on seabed) with Cycles Path Guiding (CPU).

## Waterfall & Underwater Rules

- **Waterfall**: Combine curving sheet meshes with stretched downward-scrolling noise alpha/emission foam + layered mist volume/particle spray at the impact pool. Reserve Mantaflow liquid sims only for tight close-ups.
- **Underwater**: Bounded `Volume Scatter` + `Volume Absorption` (red absorbed first → blue-green scatter), downward caustic shafts, slow floating marine-snow particles, and shallow depth of field.

## Baking & Cache Rules

- Never enable liquid simulation unless a shot requires true physical splashing/collision.
- Always set `cache_type='ALL'` or `'MODULAR'` inside a dedicated project `cache/` folder so renders resume cleanly across crashes.
- Always inspect foam coverage and wave scale in a single clay/preview frame before baking a long animation.
