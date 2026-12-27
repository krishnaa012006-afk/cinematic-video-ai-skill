# Three.js Modeling and Geometry

Use lightweight GPU-friendly geometry. Every extra vertex multiplies per-frame vertex shader work.

## Geometry Types

| Class / Feature | Meaning & Use | Performance Note |
|-----------------|---------------|------------------|
| `BufferGeometry` | Base typed-array GPU mesh container (`position`, `normal`, `uv`, `index`) | Low overhead; always prefer indexed buffers |
| `BufferAttribute` | Typed array (`Float32Array`, `Uint16Array`/`Uint32Array`) backing geometry streams | Call `attr.needsUpdate = true` only when mutated |
| `InstancedMesh` | Draws hundreds/thousands of identical meshes in **1 draw call** with per-instance matrix & color | Essential for forests, grass, rocks, city props, debris |
| `InstancedBufferGeometry` | Custom per-instance attributes (phase, height, tint, velocity) for custom shaders | Best for wind-swaying grass, rain streaks, GPU particles |
| Built-in primitives | `PlaneGeometry`, `BoxGeometry`, `SphereGeometry`, `CylinderGeometry`, `TubeGeometry`, `LatheGeometry`, `ExtrudeGeometry` | Fast parametric blocks, terrain grids, splines, pipes |
| Procedural Geometry | Displacing `PlaneGeometry` vertices with layered FBM/ridged noise in JS or vertex shader | Terrain, dunes, mountains, ocean planes |
| `LOD` | Distance-based mesh swapping (`lod.addLevel(mesh, distance)`) | Keeps dense meshes close to camera and cheap cards far away |

## Best Practices

1. **Always call `computeVertexNormals()`** after procedurally displacing vertex positions in JS.
2. **Use `InstancedMesh` over cloned `Mesh` loops**: 5,000 trees as `Mesh` = 5,000 draw calls (stutters); as `InstancedMesh` = 1 draw call (60 FPS).
3. **Dispose unused geometry**: `geometry.dispose()` frees GPU buffers when rebuilding scenes or unloading shots.
4. **Curve-based roads/cables**: build `THREE.CatmullRomCurve3` and feed into `THREE.TubeGeometry` or a custom ribbon `BufferGeometry`.
5. **Avoid rebuilding `BufferGeometry` per frame**: animate displacement in the vertex shader via a `uTime` uniform instead.
