# Procedural Modeling and Geometry

Use procedural geometry when scenes need variation, scalability, non-destructive tweaks, or rapid iteration via `bpy` and Geometry Nodes.

## Technique Matrix

| Technique | Meaning & How It Works | Use When | Avoid When | Blender Implementation | Perf |
|-----------|------------------------|----------|------------|------------------------|------|
| Geometry Nodes | Node-based non-destructive mesh/point/curve generation and instancing | Scattering, parametric assets, wind sway, city blocks | One-off organic hero sculpting | `GeometryNodeTree` modifier (`node_group`) | Low–Med |
| Procedural / Parametric Modeling | Driving dimensions, floors, stairs, arches from numeric inputs | Architecture, sci-fi corridors, modular props | Unique irregular anatomy | Python `bpy` / `bmesh` + GN inputs | Low |
| Subdivision Surfaces | Catmull-Clark smoothing over a clean quad control cage | Hero hard-surface, smooth hulls, characters | Vast distant terrain or raw voxels | `SUBSURF` modifier | Med |
| Bevel Modeling | Chamfering sharp edges so specular highlights catch realistically | **Almost every** architectural/prop edge | Flat background billboards | `BEVEL` modifier (`limit_method='ANGLE'`) | Low |
| Boolean Operations | Union/difference/intersect CSG cuts | Panel cutouts, windows, caves, rock carving | Uncleaned thin overlapping meshes | `BOOLEAN` modifier (`solver='EXACT'` or `'FAST'`) | Med–High |
| Extrusion / Inset / Loop Cuts | Core polygonal topology shaping | Custom architecture, props, interiors | High-count repetitive foliage | `bmesh.ops` in scripts | Low |
| Sculpting / Remeshing / Retopology | Organic detailing + quad/voxel topology rebuilding | Characters, creatures, hero boulders | Clean parametric towers | `REMESH` modifier (`VOXEL`), sculpt mode | High |
| Displacement Geometry | Pushing real vertices via height texture | Hero terrain, ocean swells, dunes, snow drifts | Micro-grain (use bump/normal) | `DISPLACE` modifier or Cycles Adaptive Subdiv | Med–High |
| Curve / Spline Modeling | Sweeping profiles along Beziers/NURBS | Roads, bridges, cables, rivers, pipes, rails | Dense amorphous rocks | `CURVE` data + `bevel_depth` / `bevel_object` or GN `Curve to Mesh` | Low |
| Modular Modeling / Kitbashing | Reusing small detailed sub-assets to assemble large worlds | Cities, factories, castles, ruins | Empty desert dunes | Collection instancing + transform jitter | Low |
| Instancing / Object Scattering | Sharing one mesh datablock across thousands of transforms | Forests, grass, rocks, debris, buildings | Unique hero centerpieces | GN `Instance on Points` + `Poisson Disk` | Low RAM |
| Asset Variation | Randomizing scale, rotation, seed, and material attributes per instance | Preventing tiled/cloned CG look | Precision mechanical assemblies | GN `Random Value` + `Store Named Attribute` | Low |
| Mesh Optimization / LOD / Decimation | Lowering polycount by camera distance | Large open worlds, memory-constrained GPUs | Hero close-ups | `DECIMATE` modifier, camera-frustum culling | Saves RAM |
| Procedural Destruction / Fracturing | Pre-splitting meshes along Voronoi cells for collapse/impact | Battlefield/explosion hero beats | Static intact architecture | Cell Fracture addon / GN Voronoi split | High |
| Voxel / SDF Modeling | Volume-grid or signed-distance-field implicit shapes | Organic melting, cavern blobs, clouds, stylized fluid | Crisp planar architecture | `Volume to Mesh` / `REMESH` (`VOXEL`) | High |

## Key Compatibility Notes

- **Auto Smooth**: `mesh.use_auto_smooth` was removed in Blender 4.1. Use `bmesh` smooth flags + `EdgeSplit` or `Smooth by Angle` modifier instead.
- **Mesh shading**: `bpy.ops.object.shade_smooth()` works across versions, or assign `poly.use_smooth = True` directly in `bpy` without operator context issues.
- **Instancing rule**: Always instance before duplicating geometry data (`bpy.data.objects.new(name, shared_mesh)` or Geometry Nodes `Instance on Points`).
- **Topology & normals**: Apply scale (`object.scale = (1, 1, 1)` after baking transform) before `BEVEL`, `DISPLACE`, or physics sims.

## Best Combinations

- **Terrain**: Subdivided plane + `DISPLACE` (or GN noise) + height/slope masks + `DECIMATE` for far LOD.
- **City**: Modular kits + GN grid/spline scatter + `Random Value` height/rotation + instanced rooftop greebles.
- **Hero prop**: Clean `bmesh` base + `BEVEL` (2 segments, angle-limited) + `SUBSURF` if organic.
