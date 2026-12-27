# Compositing and Color Grading

Finishing happens in **linear scene-referred color** before final display encoding. Always start with **AgX** view transform in Blender 4.x (`Filmic` fallback in 3.x) so bright highlights roll off smoothly instead of clipping to harsh white.

## Color Management & Tone Mapping

| Setting | Recommended Value | Note |
|---------|-------------------|------|
| `view_transform` | `'AgX'` (4.x) / `'Filmic'` (3.x) | Wide dynamic range; preserves bright neon, lava, sun |
| `look` | `'AgX - Medium High Contrast'` or `'AgX - Punchy'` | Start neutral, add contrast deliberately |
| `exposure` | `0.0` (adjust ±0.5–1.5 EV before tweaking every light) | Global exposure balance |
| `sequencer_colorspace` / Output | `sRGB` (MP4 delivery) or `Linear Rec.709` (OpenEXR intermediate) | Never double-apply gamma |
| ACES / OCIO | Custom `OCIO` config only when delivering into a VFX studio pipeline | Avoid unless explicitly requested |

## Essential Compositor Passes & Nodes

| Node / Pass | Purpose | Practical Setting |
|-------------|---------|-------------------|
| `CompositorNodeGlare` (`FOG_GLOW` / `BLOOM`) | Soft halation around neon, sun, lava, magic | High `threshold` (`1.5–4.0`), low `mix` (`-0.6` to `-0.8`) so whites don't wash out |
| `CompositorNodeColorBalance` (3-tuple `lift`, `gamma`, `gain`) | Cinematic mood grading (e.g., teal shadows + warm highlights) | Keep subtle: ±0.03–0.08 shifts |
| `CompositorNodeLensdist` | Subtle optical distortion & chromatic aberration | `dispersion` ≤ `0.005–0.01`; zero on architectural shots |
| Vignette (`EllipseMask` + `Blur` + `Mix Multiply`) | Draws eye toward center subject | Factor `0.15–0.30` |
| Mist / Z-Depth Pass | Cheap atmospheric perspective and post depth haze | Enable `view_layer.use_pass_mist = True`; tune `world.mist_settings.start/depth` |
| Cryptomatte | Clean object/material ID masks for targeted color tweaks | OpenEXR MultiLayer intermediate |
| Motion Vectors | Post-render motion blur or optical flow | Only when Cycles blur isn't used |
| Film Grain | Breaks digital banding in dark skies/fog | Subtle monochrome noise overlaid at `0.03–0.07` |

## Compositing Order

1. Denoised `Image` pass (or `Combined`)
2. Atmospheric Mist blend (if enabled)
3. `Glare` (`FOG_GLOW` / streaks)
4. `Color Balance` / Exposure / Saturation / Contrast
5. Optical finishing (`Lens Distortion`, subtle `Vignette`, subtle `Film Grain`)
6. `Composite` output

## Compatibility Note

In Blender 4.2+, the `Compositor` can use real-time GPU mode (`scene.render.compositor_device = 'GPU'`), and `Glare` gained the `'BLOOM'` glare type replacing Eevee Legacy's built-in Bloom checkbox.
