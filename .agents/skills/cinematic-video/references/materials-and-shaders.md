# Materials and PBR Shaders

Build every surface with **Principled BSDF** using physically plausible energy conservation. Real surfaces are never 100% uniform, 0% rough (except mirrors/water), or pure `#000000` / `#FFFFFF` albedo.

## Principled BSDF Inputs (Blender 4.x vs 3.x)

| Property | Purpose | Typical Range / Note | Version Note |
|----------|---------|----------------------|--------------|
| `Base Color` | Diffuse/metal reflectance | Darkest matte ~0.03–0.05; snow/white paint ≤0.85 | Same |
| `Metallic` | Conductor vs dielectric | `0.0` (stone/wood/water/plastic) or `1.0` (bare metal); avoid middle except dusty metal | Same |
| `Roughness` | Micro-surface scatter | `0.02` (wet/glass) to `0.9` (soil/fabric); **always modulate with a map** | Same |
| `IOR` | Index of refraction | Glass `1.5`, water `1.333`, ice `1.31`, dielectric default `1.45–1.5` | Same |
| `Specular IOR Level` | Non-metal specular strength | Default `0.5`; lower slightly for porous dusty surfaces | Renamed from `Specular` in **Blender 4.0** |
| `Transmission Weight` | Transparent dielectric refraction | `1.0` for glass/water/ice | Renamed from `Transmission` in **Blender 4.0** |
| `Subsurface Weight` | Translucent light scatter | Snow, skin, leaves, wax, marble (`Scale` set in meters) | Renamed from `Subsurface` in **Blender 4.0** |
| `Coat Weight` | Clear lacquer/wet film layer | Wet surfaces, car paint, varnished wood | Renamed from `Clearcoat` in **Blender 4.0** |
| `Sheen Weight` | Grazing velvet/fabric fuzz | Cloth, moss, dust layer | Renamed from `Sheen` in **Blender 4.0** |
| `Emission Color` / `Emission Strength` | Self-illumination | Neon, lava, screens, windows | Renamed from `Emission` in **Blender 4.0** |
| `Alpha` | Transparency cutout/fade | Leaves, fences, holograms, glass overlays | Same |
| `Anisotropic` | Directional brushed reflection | Brushed metal, silk, wet streaks | Same |
| `Normal` / `Bump` | Tangent/micro surface detail | Normal maps (Non-Color) or `ShaderNodeBump` | Same |

## Surface & Mapping Techniques

- **Triplanar / Box Projection**: `ShaderNodeTexImage` with `projection='BOX'`, `projection_blend=0.2` using `Object` coordinates. Essential for cliffs, caves, and displaced terrain where UVs stretch.
- **UV Mapping / UDIM**: Use UVs for hero assets with custom painted decals or `1001, 1002...` tiled UDIM sets for film-grade hero models.
- **Texture Baking**: Bake complex procedural node trees to image maps (`Base Color`, `Roughness`, `Normal`) before exporting to real-time engines, Eevee heavy scenes, or USD/glTF.
- **Surface Imperfections & Weathering**: Layer at least two scales of breakup:
  - *Macro*: Ambient Occlusion (`ShaderNodeAmbientOcclusion`) darkened in crevices + height gradient near ground for dirt/dampness.
  - *Micro*: Noise/scratch masks varying `Roughness` ±0.15 and slight `Bump`.
- **Wet Surfaces / Puddles**: Multiply `Base Color` by `0.5–0.7`, lower `Roughness` to `0.02–0.12`, raise `Coat Weight` (`0.6–1.0`), and flatten `Normal` inside puddle masks.

## Material Cheat Sheet

| Material | Key Recipe |
|----------|------------|
| Water | `Transmission Weight=1.0`, `Roughness=0.02`, `IOR=1.333`, `Base Color` white or subtle cyan absorption volume |
| Ice | `Transmission Weight=0.9`, `IOR=1.31`, `Roughness=0.08–0.35` (noise map), pale blue volume absorption + edge frost mask |
| Snow | `Base Color=(0.82, 0.85, 0.90)`, `Subsurface Weight=0.4–0.6`, `Roughness=0.5–0.7`, subtle Voronoi micro-glint specular |
| Glass | `Transmission Weight=1.0`, `IOR=1.5`, `Roughness=0.0–0.05` (Architectural: mix Transparent/Glossy via Fresnel for faster GI) |
| Bare Metal / Rust | Bare: `Metallic=1.0`, `Roughness=0.15–0.35`. Rust mask: `Metallic=0.0`, orange-brown albedo, `Roughness=0.7–0.9`, stronger bump |
| Wood | Stretched wave+noise grain, `Roughness=0.35–0.65`, slight `Coat Weight` if varnished |
| Stone / Concrete | Multi-scale FBM + Voronoi chips, `Roughness=0.6–0.9`, AO dirt in crevices |
| Fabric | `Metallic=0.0`, `Roughness=0.75–0.95`, `Sheen Weight=0.4–0.8`, weave bump |
| Skin / Foliage | Skin: `Subsurface Weight=0.2–0.4`, warm subsurface radius. Leaves: `Translucent BSDF` mixed or `Subsurface Weight=0.2–0.35` |

## Common Pitfalls

- Always set normal, roughness, metallic, height, and AO image textures to **`Non-Color`** colorspace (`img.colorspace_settings.name = 'Non-Color'`).
- Never leave `Roughness` constant on large hero surfaces—it screams CG immediately.
- On thin glass windows in Cycles, avoid thick refraction glass if light needs to pass cleanly indoors; use a thin Architectural Glass shader (`Light Path -> Is Shadow Ray` mixed with `Transparent BSDF`).
