# Error Recovery and Diagnostics

Never abort the entire production pipeline on the first recoverable error, and never retry the exact same failing call endlessly.

## Recovery Loop

1. Capture the **full error/traceback** and exact failing phase.
2. Classify root cause using the diagnostic matrix below.
3. Determine if **recoverable** (fallback exists) or **fatal** (missing Blender/disk full/corrupt source asset).
4. Apply **one** safe targeted correction, log the change, and retry once.
5. Verify the output (object exists, material linked, frame non-empty, exit code `0`).
6. If retry fails, degrade gracefully or stop that branch and report exact error + attempted fix.

## Diagnostic Matrix

| Error / Symptom | Likely Cause | Safe Fallback / Fix |
|-----------------|--------------|---------------------|
| `KeyError: 'Specular'` / `'Transmission'` / `'Subsurface'` | Blender 4.0+ `Principled BSDF` socket rename | Use `bsdf_input()` helper mapping 4.x ↔ 3.x names |
| `RuntimeError: Node type ShaderNodeTexMusgrave undefined` | Blender 4.1+ removed Musgrave node | Replace with `ShaderNodeTexNoise` (`noise_type='MULTIFRACTAL'`) |
| `AttributeError: 'Mesh' object has no attribute 'use_auto_smooth'` | Blender 4.1+ API removal | Use `poly.use_smooth = True` + `EdgeSplit` / `Smooth by Angle` |
| `TypeError: enum "BLENDER_EEVEE" not found` | Blender 4.2+ renamed engine ID | Use `"BLENDER_EEVEE_NEXT"` when `bpy.app.version >= (4, 2, 0)` |
| `CUDA/OptiX out of memory` | VRAM exceeded (4K/8K textures, subdiv, unbounded volume) | Reduce texture cap (4K→2K→1K), enable `use_simplify`, clamp volumes, or fallback to `CPU` + OIDN |
| `Pink/magenta objects in render` | Missing external image texture | Relink texture path, call `find_missing_files()`, or swap to procedural fallback |
| `Completely black frame` | Missing camera, camera inside mesh, `sun_elevation < 0`, clipped volume, or 0 light energy | Verify `scene.camera`, check world volume distance clamp, add diagnostic sky/sun test |
| `Missing / 0-byte frames in sequence` | Crash mid-render or disk full | Check `free_disk_gb`; re-render only missing frame range (`render_validator.py` reports exact gap list) |
| `FFmpeg non-zero exit code` | Bad pixel format, odd resolution, or missing frame pattern | Force even dimensions (`yuv420p` requires even W/H), verify `%04d` padding, inspect stderr |
| `Simulation explodes / jitters` | Unapplied object scale, intersecting colliders, too few substeps | Apply scale `(1,1,1)`, separate colliders, double substeps, switch to `CONVEX_HULL` |

## Hard Stop Conditions

Stop and ask the user when: free disk < 1 GB, Blender is missing and execution is required, an overwrite would destroy existing user files, or two distinct recovery attempts fail on the same blocking step.
