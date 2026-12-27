# Advanced VFX and 3D Technologies

Use these formats and pipelines only when a project explicitly needs cross-tool exchange, real-world capture integration, or production-scale volumetric assets.

| Technology | What It Is | When to Use | Blender Support / Note |
|------------|------------|-------------|------------------------|
| **USD** (Universal Scene Description) | Interchange format preserving hierarchy, materials, lights, animation | Multi-app VFX pipelines, large studios | Native `bpy.ops.wm.usd_export()` / `usd_import()` |
| **Alembic (`.abc`)** | Baked animated mesh/point caches | Transferring cloth, fluid, destruction, or deforming rigs cleanly | Native `wm.alembic_export()` / `wm.alembic_import()` |
| **OpenVDB (`.vdb`)** | Sparse volumetric grid format | Pre-simulated hero clouds, explosions, fire, smoke | Native `Volume` object + `Principled Volume` shader |
| **Point Clouds / SDF** | Implicit surface / particle representations | Scans, organic metaball-like blending, procedural FX | Geometry Nodes points, `Mesh to SDF`, `Volume to Mesh` |
| **Photogrammetry / 3D Scanning** | Real-world mesh + PBR capture from photos | Hero rocks, ancient ruins, statues, real locations | Import glTF/OBJ/FBX; decimate + re-bake normal/roughness |
| **Gaussian Splatting** | Neural radiance point-splat scene capture | Fast photoreal real-world backgrounds | Requires external addon/conversion; verify before using |
| **Motion Tracking / Matchmoving** | Solving real camera path from live-action footage | Placing 3D CG objects/creatures into filmed video | Native Movie Clip Editor (`tracking`) + Camera Solver |
| **Green Screen / Chroma Key** | Keying live-action talent over 3D plates | Live presenter/actor inside a virtual 3D set | Compositor `CompositorNodeKeying` + spill suppression |
| **Asset Pipelines (glTF/FBX)** | Compact delivery/import formats | Bringing modular kits, rigs, characters into Blender | Native `import_scene.gltf` / `import_scene.fbx` |

## Selection Rule

For pure procedural Blender videos, native `.blend` + Geometry Nodes + procedural materials beat external conversions every time. Reach for USD/Alembic/OpenVDB only when transferring baked caches, hero volumetric clouds/explosions, or integrating real-world scans/footage.
