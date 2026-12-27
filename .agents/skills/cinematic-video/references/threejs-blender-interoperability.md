# Blender ↔ Three.js Interoperability (Hybrid Workflow)

Use **Blender** for what it does best (hero sculpting, UV layout, baked lighting/AO, complex procedural meshes) and **Three.js** for real-time interactive rendering and web playback.

## Recommended Pipeline

1. **Model & UV in Blender**: Real-world scale (`METRIC`, 1 unit = 1m), apply scale/rotation (`Ctrl+A` / `transform_apply`), keep clean quads/tris, name objects clearly.
2. **Bake Unsupported Nodes**: Blender procedural nodes (`Noise`, `Voronoi`, `AO`, `Mix`) do **not** export natively to glTF. Bake them into `Base Color` (sRGB), `Roughness`/`Metallic` (ORM linear packed texture), and `Normal` (tangent-space linear) before export.
3. **Export `.glb` (Binary glTF 2.0)**:
   - Format: `GLB` (single self-contained file).
   - Enable `Apply Modifiers`, `UVs`, `Normals`, `Tangents`, `Materials -> Export`.
   - Optional Draco compression (`export_draco_mesh_compression_enable=True`) for web delivery.
4. **Load in Three.js**:
   - Use `GLTFLoader` (`three/addons/loaders/GLTFLoader.js`).
   - Attach `DRACOLoader` if Draco-compressed (with matching decoder path).
   - Attach `KTX2Loader` if Basis/KTX2 textures are embedded.
   - Play exported animations via `new THREE.AnimationMixer(gltf.scene)`.
   - Export modified scenes back out with `GLTFExporter` when needed.

## Validation Checklist

- Verify hero orientation (+Y up in Three.js; Blender glTF exporter converts Z-up → Y-up automatically).
- Confirm `gltf.scene` textures use `SRGBColorSpace` for color maps and `NoColorSpace` for normal/ORM maps (Three.js `GLTFLoader` handles this automatically for valid glTF).
- Confirm animations actually exist (`gltf.animations.length > 0`) before calling `clipAction(gltf.animations[0])`.
- Check `.glb` file size, triangle count, and texture dimensions before shipping.

## Common Export Pitfalls

| Pitfall | Fix |
|---------|-----|
| Flat untextured material in Three.js | Procedural Blender nodes weren't baked to image textures connected straight into `Principled BSDF` |
| Missing glass/water look | Replace Blender refractive glass with Three.js `MeshPhysicalMaterial` or custom water shader after load |
| Invisible back faces | Check flipped normals in Blender (`Shift+N`) instead of setting `DoubleSide` everywhere |
| Oversized `.glb` (>20 MB) | Downscale 4K maps to 1K–2K, enable Draco compression, use `KTX2` |
