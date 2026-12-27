# Three.js Example: Interactive Misty Forest

**Goal**: Real-time pine forest with ~180 trees, fog depth, and gentle camera drift in just a handful of draw calls.

1. **Generate starter**:
   ```bash
   node scripts/threejs_scene_starter.js --env forest --out forest_scene.js
   ```
2. **Key Three.js decisions**:
   - `InstancedMesh` collapses 180 trunks + 180 crowns into **2 draw calls** instead of 360.
   - `FogExp2(0x2d4235, 0.025)` provides cheap atmospheric depth.
   - Add `Points` pollen motes inside a camera-centered box driven by `uTime` in vertex shader.
3. **Validation**:
   - Check `renderer.info.render.calls < 100` in browser DevTools and run `node scripts/threejs_performance_check.js forest_scene.js`.
