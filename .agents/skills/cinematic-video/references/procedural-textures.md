# Procedural Textures and Noise

Procedural textures are resolution-independent, seamless in 3D, and ideal for automated `bpy` pipelines where external image packs aren't guaranteed.

## Noise & Pattern Node Library

| Pattern | Node / Method | Best For | Key Parameters |
|---------|---------------|----------|----------------|
| Noise / FBM | `ShaderNodeTexNoise` | Terrain, dirt, clouds, roughness breakup, bumps | `noise_type='FBM'` (4.1+), `Scale`, `Detail`, `Roughness`, `Distortion` |
| Musgrave-style Fractal | `ShaderNodeTexNoise` (4.1+) | Ridged mountains, erosion, multifractal masks | **Blender 4.1 removed `ShaderNodeTexMusgrave`**. Use `ShaderNodeTexNoise` with `noise_type` in `MULTIFRACTAL`, `RIDGED_MULTIFRACTAL`, `HYBRID_MULTIFRACTAL`, `HETERO_TERRAIN` |
| Voronoi / Cellular | `ShaderNodeTexVoronoi` | Cracked mud, cobblestones, scales, ice facets, snow glint, caustics | `feature='F1'`, `'SMOOTH_F1'`, `'DISTANCE_TO_EDGE'` |
| Wave | `ShaderNodeTexWave` | Wood grain, sand ripples, marble bands, water swells | `wave_type='BANDS'/'RINGS'`, `Distortion` |
| Gradient | `ShaderNodeTexGradient` | Height fades, sky tints, vignette masks, puddles | `LINEAR`, `SPHERICAL`, `QUADRATIC` |
| White Noise | `ShaderNodeTexWhiteNoise` | Per-object/per-cell random color or seed | Feed `Object Info -> Random` or snapped vectors |
| Magic / Brick | `ShaderNodeTexBrick` | Masonry, tiles, window grids, urban facades | `Mortar Size`, `Offset`, `Row Height` |

## Coordinate Systems

- **`Object` coordinates**: Scale-consistent across different-sized meshes; best default for procedural stone, wood, rust, dirt, and triplanar shaders.
- **`Generated` coordinates**: Normalized `0..1` bounding box; great for vertical height gradients on a single object.
- **`UV` coordinates**: Required for anisotropic grain following bent curves (cables, roads, curved wood planks) and baked/painted textures.
- **`World Position` (`Geometry -> Position`)**: Essential for continuous terrain biome masks (altitude snowline, world-wide puddle planes, shoreline wet bands).

## Advanced Procedural Patterns

1. **Domain Warping**: Feed one `Noise Texture` (slightly offset via `Vector Math -> Add`) into the `Vector` input of a second `Noise Texture`. Breaks mathematical regularity for clouds, marble, lava, and organic terrain.
2. **Height Masks**: Separate `Geometry -> Position` Z, remap with `Map Range`, add noise distortion so transitions (snowline, wet shore, rising dirt) never form ruler-straight lines.
3. **Slope Masks**: Dot product of `Geometry -> Normal` with `(0, 0, 1)` gives `1.0` on flat tops (snow, grass, dust) and `0.0` on vertical cliffs (exposed rock).
4. **Edge / Curvature Masks**: `Geometry -> Pointiness` (Cycles only, needs mesh density) or `ShaderNodeBevel` dot-product with `Normal` (Cycles, works on low-poly) for chipped paint and worn edges.
5. **Ambient Occlusion Masks**: `ShaderNodeAmbientOcclusion` (`samples=4–8`, `distance=0.2–1.0`) to drive crevice grime, moss, and dark contact patina.
6. **Animated Noise**: Set `Noise Texture` to `4D` and drive `W` with a frame driver (`#frame * 0.015`) for flowing water ripples, boiling lava, drifting clouds, or flickering energy.

## Control & Performance Tips

- Use `Map Range` (with `clamp=True`) over raw `ColorRamp` when scripting in Python—easier to parameterize thresholds deterministically.
- Stacking >3 high-`Detail` (12–15) `Noise` nodes in one shader slows CPU/GPU compilation and evaluation. Cap `Detail` at `4–8` for mid/far assets.
- Combine macro (scale `0.5–2`) + medium (scale `5–15`) + micro (scale `40–150`) layers for convincing scale cues at any camera distance.
