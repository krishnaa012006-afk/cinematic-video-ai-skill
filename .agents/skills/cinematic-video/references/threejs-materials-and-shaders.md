# Three.js Materials and Shaders

Choose the simplest material that delivers the target look—`MeshPhysicalMaterial` costs noticeably more fragment shader math than `MeshStandardMaterial`.

## Material Library

| Material | Use Case | Key Properties | Perf / Caveat |
|----------|----------|----------------|---------------|
| `MeshStandardMaterial` | Default PBR surface (stone, wood, metal, concrete, asphalt) | `color`, `roughness`, `metalness`, `map`, `normalMap`, `roughnessMap`, `metalnessMap`, `aoMap`, `emissive` | Best quality/speed balance |
| `MeshPhysicalMaterial` | Glass, water, ice, wet coat, fabric sheen, thin film, iridescent | Adds `transmission`, `ior`, `thickness`, `clearcoat`, `clearcoatRoughness`, `sheen`, `iridescence` | `transmission > 0` triggers an extra background render pass! Use sparingly |
| `ShaderMaterial` | Custom GLSL effects with Three.js built-in uniforms/chunks | `vertexShader`, `fragmentShader`, `uniforms`, `transparent`, `depthWrite` | WebGLRenderer only; pair with TSL for WebGPU |
| `RawShaderMaterial` | Full control with zero injected Three.js GLSL preamble | Manual `projectionMatrix`, `modelViewMatrix`, `attribute` declarations | Easy to break across versions; use only when needed |
| `NodeMaterial` | Three.js Shading Language (TSL) node-based material | Cross-compiles to WGSL (WebGPU) and GLSL (WebGL) | Requires `three/webgpu` (`WebGPURenderer`) |

## Custom GLSL Essentials

- **Uniforms**: values shared by all vertices/pixels (`uTime`, `uColor`, `uSunDir`, `uFogColor`).
- **Varyings**: values interpolated from **Vertex Shader** to **Fragment Shader** (`vUv`, `vNormal`, `vWorldPos`).
- **Procedural Shaders & Noise Functions**: inline 2D/3D simplex or value noise FBM in GLSL for seamless animated waves, lava, clouds, sand ripples, and dissolve edges without extra texture fetches.
- **Fresnel**: `float fresnel = pow(1.0 - max(dot(N, V), 0.0), 5.0);` — core cue for water reflections, planetary atmosphere rims, ice, glass, and energy shields.
- **Color Management**: Color textures (`map`, `emissiveMap`) **must** set `tex.colorSpace = THREE.SRGBColorSpace`. Data textures (`normalMap`, `roughnessMap`, `metalnessMap`, `aoMap`) must remain `THREE.NoColorSpace` (linear).

## Limitations & Compatibility

- Do not assume `ShaderMaterial` custom GLSL works in `WebGPURenderer`—use `NodeMaterial` / TSL or keep `WebGLRenderer` for GLSL-heavy scenes.
- Always set `transparent: true` and `depthWrite: false` for additive glows, smoke cards, fog planes, and soft particles to prevent sorting artifacts.
- Dispose materials and textures (`mat.dispose()`, `tex.dispose()`) on teardown.
