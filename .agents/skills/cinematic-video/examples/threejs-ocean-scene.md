# Three.js Example: Real-Time Ocean Scene

**Goal**: Interactive browser ocean at sunset running smoothly at 60 FPS with zero external assets.

1. **Generate starter**:
   ```bash
   node scripts/threejs_scene_starter.js --env ocean --out ocean_scene.js
   ```
2. **Upgrades for hero realism**:
   - Move vertex wave math from JS loop into a custom `ShaderMaterial` **Gerstner wave** vertex shader driven by `uTime` (zero CPU vertex upload per frame).
   - Mix deep ocean color + sky reflection via Fresnel (`pow(1.0 - max(dot(N, V), 0.0), 5.0)`) and white foam on crest height (`smoothstep`).
   - Add HDRI sunset environment map via `RGBELoader` + `PMREMGenerator`.
3. **Performance & Check**:
   - Single mesh = 1 draw call. Run `node scripts/threejs_performance_check.js ocean_scene.js`.
