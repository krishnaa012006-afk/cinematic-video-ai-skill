# Three.js Architecture & Dual-Engine Selection

Three.js is **Engine B** of this skill: real-time, browser-based 3D rendering in JavaScript/TypeScript.

## Core Scene Graph & Objects

| Class | Role | Runtime |
|-------|------|---------|
| `Scene` | Root scene graph node holding objects, lights, `background`, `environment`, `fog` | Browser / Node |
| `Object3D` | Base transform node (`position`, `rotation`, `quaternion`, `scale`, hierarchy) | Browser / Node |
| `Group` | Logical container `Object3D` for modular assemblies and rigs | Browser / Node |
| `Mesh` | Renderable pair of `BufferGeometry` + `Material` | Browser / Node |
| `Points` | Point cloud / particle system geometry rendered as screen-space sprites | Browser / Node |
| `Line` / `LineSegments` | Wireframes, splines, light trails, trajectories | Browser / Node |
| `PerspectiveCamera` / `OrthographicCamera` | Camera projections (`fov`, `aspect`, `near`, `far`) | Browser / Node |

## Renderers: WebGL vs WebGPU

| Renderer | Import | Support & Status | Fallback Rule |
|----------|--------|------------------|---------------|
| `WebGLRenderer` | `three` | Universal browser support (WebGL 2) | Default safe choice |
| `WebGPURenderer` | `three/webgpu` | Modern Chromium/Safari/opt-in browsers; supports TSL `NodeMaterial` & GPU compute | **Always** feature-detect `navigator.gpu` and fall back to `WebGLRenderer` |

```js
// Feature-detected WebGL default with explicit color management
import * as THREE from 'three';

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
```

## Browser vs Node.js Boundary

- **Browser-only**: `WebGLRenderer`, `WebGPURenderer`, `window`, `document`, `requestAnimationFrame`, `OrbitControls`, `PointerLockControls`, `EffectComposer`, DOM textures, `OffscreenCanvas` (browser worker context).
- **Node.js compatible**: pure math (`Vector3`, `Matrix4`, `Quaternion`), `Scene`/`Object3D`/`BufferGeometry` construction, procedural vertex generation, validation scripts, and GLTF/GLB binary inspection. Do **not** assume WebGL/WebGPU runs in plain Node without a browser or headless Chromium (Playwright/Puppeteer).

## Engine Selection Matrix

| Requirement | Recommended Engine |
|-------------|--------------------|
| Feature-film offline render, path-traced GI, caustics | **Blender (Cycles)** |
| Complex Mantaflow fluid/smoke/fire, cloth, rigid-body destruction | **Blender** |
| High-poly procedural worlds & advanced compositing | **Blender** |
| Interactive browser experience, camera controls, web embed | **Three.js** |
| Real-time 30–60 FPS previews, lightweight procedural scenes | **Three.js** |
| Hero sculpted/baked assets + real-time interactive playback | **Hybrid** (Blender → `.glb` → Three.js) |
