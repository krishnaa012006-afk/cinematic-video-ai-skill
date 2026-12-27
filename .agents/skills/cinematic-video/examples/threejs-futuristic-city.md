# Three.js Example: Futuristic City at Night

**Goal**: Rain-slick neon city canyon with reflections and selective bloom at 60 FPS in WebGL 2.

1. **Generate starter with post-processing**:
   ```bash
   node scripts/threejs_scene_starter.js --env futuristic-city --bloom --out city_scene.js
   ```
2. **Key Three.js decisions**:
   - Towers rendered with 1 `InstancedMesh`; emissive cyan/magenta strips trigger `UnrealBloomPass` (`threshold: 1.0`, `strength: 0.35`).
   - `OutputPass` runs last to apply `ACESFilmicToneMapping` + `SRGBColorSpace` cleanly.
   - Add camera-wrapped instanced rain streak quads for heavy storm atmosphere.
3. **Validation**:
   - `node scripts/threejs_performance_check.js city_scene.js` flags any missing `OutputPass` or unclamped `devicePixelRatio`.
