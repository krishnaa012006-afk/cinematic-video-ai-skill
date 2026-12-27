# Three.js Particles and VFX

Keep particle systems camera-bounded and GPU-driven so frame rates stay smooth at 60 FPS.

## Particle Tiers

| Approach | API | Capacity | Best For |
|----------|-----|----------|----------|
| CPU `Points` | `THREE.Points` + `BufferGeometry` + `PointsMaterial` | `1k–20k` | Simple dust, stars, snow, floating motes |
| Custom Vertex-Shader `Points` | `Points` + `ShaderMaterial` (`uTime` attribute loop) | `20k–200k` | Rain, snow, embers, rising sparks, magic swirls (zero CPU loop!) |
| `InstancedBufferGeometry` Cards | Instanced quad billboards / stretched streaks | `2k–20k` | Slanted rain streaks, drifting smoke wisps, falling leaves |
| WebGPU Compute Particles | TSL compute shader (`WebGPURenderer` only) | `100k–1M+` | Interactive physics particles, huge swarms (requires WebGL fallback) |

## Common VFX Recipes

- **Rain**: Instanced thin stretched quads or tall lines inside a wrapped box around the camera; modulo Y position in vertex shader by `uTime * speed`.
- **Snow / Pollen / Dust**: `Points` with soft radial alpha sprite (`smoothstep(0.5, 0.1, length(gl_PointCoord - 0.5))`), slow sinusoidal X/Z drift in vertex shader.
- **Embers / Sparks / Ash**: Additive blending (`THREE.AdditiveBlending`, `depthWrite: false`), rising Y wrap + curl/sine sway, random orange→red tint attribute.
- **Smoke / Steam Plumes**: Soft billboard cards fading scale up and opacity down across lifetime (`age`).
- **Holograms / Energy Beams**: Fresnel rim + horizontal scanline `sin(vWorldPos.y * freq + uTime)` + additive glow.
