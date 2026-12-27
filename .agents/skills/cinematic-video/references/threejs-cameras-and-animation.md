# Three.js Cameras, Controls, and Animation

## Camera Controls & Interaction

| Control / Tool | Import | Use Case |
|----------------|--------|----------|
| `OrbitControls` | `three/addons/controls/OrbitControls.js` | Product turntables, inspecting scenes, establishing orbits (`enableDamping = true`) |
| `PointerLockControls` | `three/addons/controls/PointerLockControls.js` | First-person walkthroughs inside interiors, alleys, forests |
| `TransformControls` | `three/addons/controls/TransformControls.js` | Editor gizmos for positioning lights/hero props interactively |
| `Raycaster` | `THREE.Raycaster` | Mouse picking, hover highlights, ground-height snapping, interactive hotspots |

## Animation Systems

| System | Use For | Key API |
|--------|---------|---------|
| `AnimationMixer` + `KeyframeTrack` | Playing baked glTF animations from Blender (characters, vehicles, doors) | `mixer.clipAction(gltf.animations[0]).play()`, `mixer.update(delta)` |
| Procedural Frame Loop | Continuous wind, waves, orbiting cameras, floating particles, pulsing lights | `const clock = new THREE.Clock();` clamp `dt = Math.min(clock.getDelta(), 0.05)` |
| Camera Path Rigs | Smooth cinematic flythroughs, dollies, crane arcs | `CatmullRomCurve3.getPointAt(t)` + smooth `camera.lookAt(targetCurve.getPointAt(t))` |

## Frame-Loop Rules

- Always clamp `delta` (`<= 0.05s`) so switching browser tabs never explodes animations or physics.
- Handle viewport resize cleanly (`camera.aspect = w / h; camera.updateProjectionMatrix(); renderer.setSize(w, h); composer?.setSize(w, h);`).
- Set `camera.near` as large as practical (e.g. `0.2–0.5`, never `0.001`) and `camera.far` tight (`500–3000`) to prevent depth-buffer Z-fighting.
- For offline-quality deterministic frame export from Three.js, step `t` by a fixed `1 / fps` instead of wall-clock `requestAnimationFrame`.
