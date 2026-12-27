---
name: cinematic-video
description: Dual-engine (Blender + Three.js) environment-aware cinematic 3D video production skill. Automatically analyzes video ideas, selects the right engine (Blender, Three.js, or Hybrid GLB workflow), and chooses appropriate procedural modeling, Geometry Nodes, PBR materials, shaders, lighting, atmosphere, physics, VFX, cinematography, animation, compositing/post-processing, rendering, optimization and QA techniques. Activate for text-to-3D, idea-to-video, scene creation, interactive 3D web experiences, environment generation, cinematic animation, procedural worlds, Blender automation and Three.js scenes.
---

# Cinematic Video AI

Turn a user's idea, script, scene description, or reference into a reproducible, hardware-aware Blender 3D cinematic video pipeline.

## When to Activate

Activate for: text-to-3D, idea-to-video, scene creation, procedural world/environment generation, cinematic animation, VFX, Blender Python (`bpy`) automation, rendering optimization, or video recreation/QA.

## Dual-Engine Architecture & Automatic Selection

Always choose the engine that matches the deliverable before writing code:

| Engine | Best For | Stack |
|--------|----------|-------|
| **Engine A: Blender** | High-quality offline cinematic video, complex Mantaflow fluid/smoke/cloth/rigid-body sims, high-poly procedural worlds, advanced compositing | `bpy`, Cycles / Eevee, Geometry Nodes, PBR, OpenEXR/FFmpeg |
| **Engine B: Three.js** | Interactive browser 3D, real-time rendering (30–60 FPS), lightweight procedural scenes, web embeds, shaders | JS/TS, `WebGLRenderer` (default), `WebGPURenderer` (feature-detected fallback), `InstancedMesh`, GLSL/`NodeMaterial`, `EffectComposer` |
| **Hybrid (Blender → Three.js)** | Complex hero models/baked textures + interactive real-time web playback | Blender bake → `.glb`/`.gltf` (Draco/KTX2) → `GLTFLoader` + `AnimationMixer` |

## Pre-Production Checklist

1. Understand the video/experience request (offline video vs interactive web).
2. Classify the environment(s) (primary, secondary, weather, time-of-day).
3. Select **Blender**, **Three.js**, or **Hybrid**.
4. Select `REQUIRED` / `USEFUL` / `OPTIONAL` / `EXCLUDED` techniques from the matching library.
5. Check available dependencies/runtime (`blender_system_check.py` and/or `threejs_system_check.js`).
6. Generate modular implementation.
7. Validate scene, performance, and output (`render_validator.py` and/or `threejs_performance_check.js`).

## Core Rules

1. **Never use every technique blindly.** Classify the scene environment(s) first, then assign every candidate technique to `REQUIRED`, `USEFUL`, `OPTIONAL`, or `EXCLUDED` with a one-line reason.
2. **Support mixed environments.** Merge profiles intelligently (e.g., forest + ocean, futuristic city + heavy rain, desert + ancient ruins). Do not force a single label.
3. **Never invent Blender or Three.js APIs.** Check installed versions first:
   - Blender: handle 4.0+ `Principled BSDF` renames, 4.1+ `ShaderNodeTexMusgrave`/`use_auto_smooth` removal, 4.2+ `BLENDER_EEVEE_NEXT`.
   - Three.js: distinguish browser-only APIs from Node.js; never assume `WebGPU` is available—default to `WebGLRenderer` with `navigator.gpu` fallback; use `outputColorSpace = THREE.SRGBColorSpace`, `ACESFilmicToneMapping`, and `OutputPass` with `EffectComposer`.
4. **Never delete/overwrite user files without permission.** Save generated `.blend`, scripts, and renders inside the project output directory.
5. **Never fake success.** Only report a render or execution as succeeded after verifying the output file exists, is non-empty, and matches target specs. If Blender is unavailable, generate runnable scripts and state clearly that execution requires Blender.

## 15-Phase Production Pipeline

| Phase | Action | Key Reference / Tool |
|-------|--------|----------------------|
| 1. Idea Analysis | Extract subject, mood, duration, aspect ratio, FPS, realism target, and references. | `references/ai-scene-intelligence.md` |
| 2. Environment Classification | Detect primary, secondary, weather, and time-of-day environments. | `scripts/environment_detector.py`, `references/environment-classification.md` |
| 3. Storyboard | Split into scenes/shots with duration, framing, camera move, and continuity. | `references/cinematic-storytelling.md` |
| 4. Technical Planning | Select `REQUIRED`/`USEFUL`/`OPTIONAL`/`EXCLUDED` techniques and check hardware budget. | `scripts/keyword_selector.py`, `scripts/blender_system_check.py`, `references/keyword-selection-engine.md` |
| 5. Procedural Modeling | Build terrain, architecture, props, and hero assets cleanly with separated modules. | `references/procedural-modeling.md` |
| 6. Material Creation | Build PBR shaders, procedural textures, masks, and weathering. | `references/materials-and-shaders.md`, `references/procedural-textures.md` |
| 7. Lighting & Atmosphere | Set physical sky/HDRI, key/fill/rim, volumetrics, fog, and weather. | `references/lighting-and-atmosphere.md` |
| 8. Physics & VFX | Add only visually justified fluids, particles, cloth, rigid bodies, or destruction. | `references/water-and-fluid-simulation.md`, `references/particles-and-vfx.md`, `references/physics-and-simulation.md` |
| 9. Cinematography | Place camera rigs, focal lengths, DoF, composition, and motivated motion paths. | `references/cinematography.md` |
| 10. Animation | Keyframe/rig/drive cameras, objects, characters, shaders, and ambient motion. | `references/animation-and-rigging.md` |
| 11. Preview Render | Render low-res/low-sample stills or clay/Eevee playblast first. | `references/rendering-and-optimization.md` |
| 12. Visual Inspection | Check framing, clipping, scale, lighting, continuity, and missing textures/materials. | `references/error-recovery.md` |
| 13. Correction | Fix root causes, log adjustments, and re-render affected previews only. | `references/error-recovery.md` |
| 14. Final Render | Render frames (OpenEXR/PNG) or video at target resolution/FPS/codec with AgX grading. | `references/compositing-and-color-grading.md`, `references/rendering-and-optimization.md` |
| 15. Quality Assurance | Verify resolution, FPS, duration, codec, audio sync, frame completeness, and integrity. | `scripts/render_validator.py`, `references/video-quality-assurance.md` |

## Quick Workflow

```bash
# 1. Inspect system, Blender, GPU/VRAM, RAM, disk, FFmpeg
python scripts/blender_system_check.py --json

# 2. Classify environment(s) from prompt text
python scripts/environment_detector.py "futuristic city during heavy rain at night" --json

# 3. Select REQUIRED / USEFUL / OPTIONAL / EXCLUDED techniques
python scripts/keyword_selector.py "futuristic city during heavy rain at night" --realism cinematic --json

# 4. Validate rendered output (MP4/MOV/MKV or frame sequence directory)
python scripts/render_validator.py path/to/output.mp4 --preset landscape --fps 24

# Three.js engine checks & starter generation (Node.js)
node scripts/threejs_system_check.js --json
node scripts/threejs_scene_starter.js --env ocean --out ocean_scene.js
node scripts/threejs_performance_check.js ocean_scene.js --json
```

## Output Presets

| Preset | Resolution | Aspect | Default FPS | Recommended Format |
|--------|------------|--------|-------------|--------------------|
| `portrait` | 1080×1920 | 9:16 | 24 or 30 | MP4 (H.264 / AAC) |
| `landscape` | 1920×1080 | 16:9 | 24 or 30 | MP4 (H.264 or H.265 / AAC) |
| `square` | 1080×1080 | 1:1 | 24 or 30 | MP4 (H.264 / AAC) |

Always allow user overrides for resolution, FPS, codec, container, bitrate, and color space.

## Blender Automation & Error Recovery

- Split generated Blender projects into modular scripts: `modeling.py`, `materials.py`, `lighting.py`, `animation.py`, `render.py`, plus `build_scene.py` entrypoint.
- Wrap risky `bpy` calls in `try/except`, capture the full traceback, diagnose cause, apply **one** safe fallback (e.g., GPU → CPU, reduce volumetric steps, lower particle count, disable unsupported node), verify, and continue unaffected steps. Never loop infinitely on the same failure.
- See `references/blender-python-api.md` for version-safe patterns and `references/error-recovery.md` for the diagnostic playbook.

## Reference Index

Load only the references relevant to the detected environment and phase:

- Classification & Selection: `environment-classification.md`, `environment-profiles.md`, `keyword-selection-engine.md`, `ai-scene-intelligence.md`, `cinematic-storytelling.md`
- Creation: `procedural-modeling.md`, `materials-and-shaders.md`, `procedural-textures.md`, `lighting-and-atmosphere.md`
- Motion & VFX: `water-and-fluid-simulation.md`, `particles-and-vfx.md`, `physics-and-simulation.md`, `cinematography.md`, `animation-and-rigging.md`, `advanced-vfx-technologies.md`
- Finishing & Ops (Blender): `compositing-and-color-grading.md`, `rendering-and-optimization.md`, `blender-python-api.md`, `error-recovery.md`, `video-quality-assurance.md`
- Three.js Engine & Hybrid: `threejs-architecture.md`, `threejs-modeling-and-geometry.md`, `threejs-materials-and-shaders.md`, `threejs-lighting-and-atmosphere.md`, `threejs-cameras-and-animation.md`, `threejs-particles-and-vfx.md`, `threejs-water-and-environments.md`, `threejs-postprocessing.md`, `threejs-performance.md`, `threejs-blender-interoperability.md`
- Worked Examples: `examples/ocean-scene-example.md`, `examples/forest-scene-example.md`, `examples/futuristic-city-example.md`, `examples/desert-scene-example.md`, `examples/cinematic-workflow-example.md`, `examples/threejs-ocean-scene.md`, `examples/threejs-forest-scene.md`, `examples/threejs-futuristic-city.md`, `examples/hybrid-blender-threejs-workflow.md`
