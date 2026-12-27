# Lighting and Atmosphere

Lighting determines mood, scale, and realism faster than geometry density. Always motivate every light source and shape contrast before adding detail.

## Lighting Techniques

| Technique | Meaning & Use | Blender Setup | Performance |
|-----------|---------------|---------------|-------------|
| Physical Sky (Nishita) | Physically based sun + Rayleigh/Mie sky scattering | World `ShaderNodeTexSky`, `sky_type='NISHITA'`, tune `sun_elevation`, `sun_rotation`, `air_density`, `dust_density`, `ozone_density` | Very fast, photoreal exteriors |
| HDRI / IBL | 360° image environment lighting + crisp reflections | World `ShaderNodeTexEnvironment` + `Mapping` Z-rotation | Fast, natural reflections |
| Sun Light | Parallel directional rays (distant sun/moon) | `SUN` light, `angle` (`0.5°` sharp noon → `3–6°` soft overcast) | Fast |
| Area Light | Soft broad bounce/window/studio key | `AREA` light (`RECTANGLE`/`DISK`), `size` controls shadow softness | Low–Med |
| Point / Spot Lights | Practical bulbs, streetlamps, flashlights, stage cones | `POINT`/`SPOT` (`spot_size`, `spot_blend`) | Low |
| Three-Point Lighting | Key (main form), Fill (lifts shadows), Rim/Backlight (separates silhouette) | Classic character, product, and hero asset setup | Low |
| Practical & Emissive Lighting | Visible lamps, neon signs, lava, fire, windows | Emissive mesh + optional matched `AREA`/`POINT` light for cleaner sampling | Med (mesh lights are noisier in Cycles) |
| Global Illumination (GI) & Bounces | Indirect light bounce + color bleeding | Cycles default; tune `max_bounces=8`, `diffuse_bounces=4`, `glossy_bounces=4`, `volume_bounces=0–2` | Med–High |
| Contact Shadows | Tight darkening where objects meet surfaces | Cycles automatic; in Eevee enable raytracing/contact shadows | Low |

## Sky, Atmosphere & Weather

| Effect | When to Use | Implementation | Avoid / Risk |
|--------|-------------|----------------|--------------|
| Volumetric Fog / Haze | Separating depth planes, god rays, cyberpunk smog, forest shafts | World `Volume Scatter` **clamped** by distance (`Geometry -> Position` distance → `Map Range` → `0` beyond far clip!) or a bounded cube mesh | **Never** leave unbounded world `Volume Scatter` in Cycles—it kills sky light and explodes render times |
| Height Fog / Ground Mist | Low valley mist, waterfall spray, morning meadows | World/domain `Volume Scatter` multiplied by Z height falloff (`Map Range` clamping above mist top) | Too dense turns distant silhouettes grey mush |
| God Rays / Light Shafts | Sun through forest canopy, broken roofs, cave holes, underwater | Low-angle strong key light + low anisotropy (`0.4–0.75`) bounded volume | High anisotropy makes noisy fireflies |
| Atmospheric Perspective | Mountains, cities, deserts, aerial shots | `Mist Pass` compositing blend (cheapest & cleanest) or clamped world volume | Prefer Mist Pass on low-budget hardware |
| Volumetric Clouds | Aerial/mountain/dramatic sky shots | Bounded flat box + 3D noise `Principled Volume` (heavy) or layered cloud cards/planes | High GPU/render cost |
| Storm Clouds / Lightning | Storm/battlefield beats | Dark overcast sky + keyframe brief high-energy `SUN`/`AREA` flash spikes (2–4 frames) | Over-flashing looks cartoonish |
| Day / Night / Golden Hour | Time-of-day mood | Sunrise/sunset: `sun_elevation` `2°–10°`. Twilight: cool blue sky + warm practicals. Night: low cool moonlight (`#6E93D6`) + warm motivated practicals | Pure black night with no rim loses silhouette |

## Color & Contrast Ratios

- **Warm vs Cool separation**: Classic cinematic look—warm key (3200–4500K) against cool ambient/fill (6500–9000K), or cool moonlight against warm lantern/window practicals.
- **Avoid flat lighting**: Place the key light `45°–130°` off the camera axis (side-key or ¾ backlight) so terrain ridges, faces, and facades show clear form.
- **Cycles sampling tip**: For interiors with small windows, place `AREA` lights set to `is_portal = True` outside window openings to dramatically cut GI noise.
