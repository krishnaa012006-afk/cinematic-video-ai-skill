# Three.js Performance & GPU Optimization

Target **60 FPS** interactively (or steady **24/30 FPS** for WebGL capture) by controlling draw calls, overdraw, texture VRAM, and shader complexity.

## Target Budgets (Interactive Web)

| Metric | Mobile / Low | Desktop Cinematic | Check How |
|--------|--------------|-------------------|-----------|
| Draw calls (`renderer.info.render.calls`) | < 100 | < 300–500 | `renderer.info.render.calls` |
| Triangles (`renderer.info.render.triangles`) | < 200k | < 1M–2M | `renderer.info.render.triangles` |
| Texture memory | < 128 MB | < 512 MB | KTX2 compression + max 2K maps |
| Pixel ratio cap | `1.5` | `2.0` | `Math.min(devicePixelRatio, 2)` |

## High-Impact Optimizations

1. **Instanced Rendering**: Merge repeated assets into `InstancedMesh` (biggest draw-call win).
2. **Texture Compression**: Use **`KTX2Loader`** (Basis Universal GPU-compressed textures) instead of huge PNGs—cuts VRAM 4–8×.
3. **Geometry Compression**: Export `.glb` with **Draco** (`DRACOLoader`) or `meshopt` to shrink download size 5–10×.
4. **Frustum Culling & LOD**: Keep `mesh.frustumCulled = true` (check bounding spheres after vertex displacement!). Use `LOD` for dense trees/architecture.
5. **Occlusion Culling**: WebGL lacks built-in automatic hardware occlusion queries—manually toggle rooms/sectors or use tight camera `far` clip + fog hiding.
6. **Shadow Tuning**: Only 1 shadow-casting `DirectionalLight`; freeze `shadowMap.autoUpdate = false` (`needsUpdate = true` on change) for static architecture scenes.
7. **Web Workers & `OffscreenCanvas`**: Offload heavy procedural noise terrain generation, asset decoding, or entire render loops to a worker so the main UI thread never freezes.
8. **Static Analysis**: Run `scripts/threejs_performance_check.js <path>` to scan JS/TS scenes for missing `dispose()`, unbounded `devicePixelRatio`, excessive lights, and non-instanced loops.
