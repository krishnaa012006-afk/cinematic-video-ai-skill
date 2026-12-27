# Hybrid Workflow: Blender → GLB → Three.js

Best of both worlds: **Blender** builds and bakes complex hero assets; **Three.js** renders them interactively in the browser at 60 FPS.

## Step-by-Step

1. **Blender (Asset & Bake)**:
   - Model hero temple/vehicle/character in metric scale, apply transforms (`scale = 1,1,1`).
   - Bake procedural Cycles shaders (`Base Color` sRGB, `Roughness`/`Metallic` linear ORM, `Normal` tangent-space linear) into 1K–2K image textures.
   - Export `.glb` (`Apply Modifiers`, `UVs`, `Normals`, `Tangents`, optional **Draco** compression).
2. **Three.js (Load & Stage)**:
   - Attach `GLTFLoader` + `DRACOLoader` (if Draco-enabled).
   - Set up `PMREMGenerator` HDRI lighting + 1 shadow-casting `DirectionalLight` + `ACESFilmicToneMapping`.
   - Play baked rig/object motion using `new THREE.AnimationMixer(gltf.scene)` and `clipAction(gltf.animations[0]).play()`.
   - Layer real-time atmosphere (`FogExp2`, `Points` dust/rain, `UnrealBloomPass` + `OutputPass`).
3. **Validate Both Ends**:
   - Run `python scripts/blender_system_check.py` before baking/exporting.
   - Run `node scripts/threejs_system_check.js` and `node scripts/threejs_performance_check.js <scene.js>` before shipping.
   - Confirm `.glb` loads with zero console errors, proper Y-up orientation, and crisp PBR roughness/normal response.
