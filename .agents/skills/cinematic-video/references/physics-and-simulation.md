# Physics and Simulation

Only run physics simulations when **keyframed or procedural motion cannot convincingly sell the interaction**. Simulated motion adds bake time, cache storage, and reproducibility complexity.

## Physics Systems Overview

| System | Use For | Blender Setup | Key Settings / Pitfalls |
|--------|---------|---------------|-------------------------|
| Rigid Body | Falling rocks, collapsing walls, shattered debris, collisions | `rigidbody.type='ACTIVE'/'PASSIVE'`, `collision_shape='CONVEX_HULL'` or `'MESH'` | Apply scale (`1,1,1`) first! Avoid `'MESH'` shape on high-poly dynamic objects—use `'CONVEX_HULL'` or compound primitives |
| Cloth Simulation | Flags, banners, capes, curtains, tents | `CLOTH` modifier + pinned vertex group (`vertex_group_mass`) | Needs even quad topology; pair with `WIND` + `TURBULENCE` force fields; enable self-collision only on close-ups |
| Soft Body | Organic wobble, cables, jelly, rubbery vegetation | `SOFT_BODY` modifier (or simpler `CLOTH` pressure/spring) | Slow on dense meshes; use low-poly cage + `SURFACE_DEFORM` |
| Fluid / Gas (Mantaflow) | Hero splashes, smoke plumes, fire, steam | `FLUID` modifier (`domain` + `flow` + `effector`) | Scale domain tightly around action; cache to disk (`cache_type='ALL'`) |
| Fracture / Destruction | Pre-broken concrete, glass, wood breaking on impact | Voronoi cell fracture + Rigid Body + `use_deactivation=True` (`use_start_deactivated`) | Keep pieces asleep until impact to prevent pre-explosion jitter |
| Rope / Spring / Secondary Motion | Hanging chains, cables, antennas, dangling signs | Rigid Body `POINT`/`HINGE` constraints, `HOOK` curve, or spring driver | Keyframe or procedural sine sway is often 10× cleaner and faster |
| Particle Collision | Bouncing sparks, dripping rain hits | Collision modifier on floor mesh (`damping`, `stickiness`) | Keep collider simplified |

## Cache & Bake Discipline

1. Set explicit `scene.frame_start` and `scene.frame_end` **before** baking.
2. Point every cache directory inside the project folder (e.g., `//cache/<sim_name>/`).
3. Bake at lower resolution first (e.g., Mantaflow `resolution_max=32–48` or cloth quality `3–5`) to verify timing, silhouette, and collision penetration.
4. Once approved, bump quality (`64–128` liquid/gas as VRAM allows), bake once, and disable live recalculation before final rendering.
5. **Re-bake triggers**: changing frame rate, moving colliders, changing scale, or changing substeps.

## When to Fake It Instead

- Distant banners/trees → simple wave/noise displacement shader or GN vertex offset driven by `#frame`.
- Background explosions/smoke → volumetric noise shader or pre-rendered OpenVDB asset.
- Flowing rivers → animated normal map rather than liquid sim.
