# Particles and Visual Effects

Use particles and volumetrics to sell **scale, motion, and air density**. Prefer **Geometry Nodes point simulation/instancing** for modern deterministic setups; use legacy Particle Systems only for simple emitters or broad addon compatibility.

## Effect Catalogue

| Effect | Preferred Method | Key Parameters | Environment Fit |
|--------|------------------|----------------|-----------------|
| Dust / Pollen Motes | GN instanced tiny low-poly icospheres / drifting noise offset | Very low opacity/subtle emission, slow curl/noise drift | Forests, interiors, ruins, caves, deserts |
| Rain | Elongated translucent cylinder/streak instances angled by wind | High count near camera (`2k–15k`), stretched along velocity, `Motion Blur` enabled | Storms, cyberpunk rain, rainforest |
| Snowfall | Multi-size soft discs/flakes in 2 depth layers (near/far) | Slower fall, gentle sinusoidal sway, slanted wind angle | Snow, winter villages, glaciers |
| Ash / Embers / Sparks | Instanced points with random emission strength & blackbody color | Rising buoyancy + `Turbulence` force; orange-yellow fading to red-black | Volcanoes, battlefields, factories, fires |
| Falling Leaves | Instanced alpha-cutout leaf cards with random 3D spin | Low count hero accents, slow spiral drift | Forests, autumn scenes, ruins |
| Sand / Dust Streaks | Low-altitude drifting sheets + sparse grit particles | Strong horizontal wind vector matching dune crest direction | Deserts, post-apocalyptic wastelands |
| Smoke / Steam / Fog Plumes | Layered billboarding noise-masked cards (fast) or Mantaflow `GAS` / OpenVDB (hero) | Soft alpha falloff, slow vertical rise + curl dissipation | Factories, chimneys, cyberpunk vents, volcanoes |
| Fire / Explosions | OpenVDB / Mantaflow `GAS` (`FIRE_SMOKE`) + `Principled Volume` Blackbody | `Blackbody Intensity`, temperature-driven emission | Volcanoes, battlefields, torches |
| Magic Particles / Trails | GN points on curves or noise-driven floating orbs | Controlled cyan/gold/violet emission + restrained compositor glare | Fantasy, sci-fi holograms |
| Debris / Shockwaves | GN radial point burst or Rigid Body shards + expanding ring mesh | Rapid outward decay + dust puff | Battlefields, impacts, destruction |

## Force Fields & Motion

- **Wind (`WIND`)**: Uniform directional push; add small noise variation so flakes/leaves don't move in stiff parallel lines.
- **Turbulence (`TURBULENCE`)**: Essential for organic swirling embers, dust, snow, and smoke.
- **Vortex (`VORTEX`)**: Swirls magical portals, tornadoes, or swirling leaf eddies.
- **Lifetime & Fade**: Always fade particle scale or alpha in/out at birth and death (`age / lifetime`) so particles never pop abruptly in frame.

## Performance Guardrails

- Place particles inside a **camera-centered bounding box** rather than scattering evenly across a 2 km landscape.
- Keep `Motion Blur` shutter at `0.5` for rain/sparks so streaks stay crisp and cinematic without doubling render noise.
- Never use Mantaflow smoke/fire when a soft noise-animated volumetric box or layered steam cards achieves the same silhouette in 1/20th the render time.
