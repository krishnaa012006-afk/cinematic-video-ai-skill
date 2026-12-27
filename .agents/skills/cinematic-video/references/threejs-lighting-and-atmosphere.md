# Three.js Lighting and Atmosphere

Real-time rendering has **no automatic global illumination** like Cycles. Combine HDRI environment maps (`PMREMGenerator`) with 1–2 shadow-casting key lights for cinematic results.

## Lights & Environment Maps

| Feature | API / Loader | Best For | Perf / Caveat |
|---------|--------------|----------|---------------|
| HDRI / Environment Mapping | `RGBELoader` + `PMREMGenerator` → `scene.environment` | Realistic PBR metal/water/glass reflections & cheap ambient bounce | Use 1K–2K `.hdr` files; dispose raw texture after `fromEquirectangular()` |
| Cube Maps | `CubeTextureLoader` → `scene.background` / `envMap` | Crisp static skyboxes & space backgrounds | Fast, fixed lighting |
| Directional Light | `DirectionalLight` (parallel sun/moon) | Exteriors, dramatic raking shadows | Tune shadow camera frustum tightly around hero! |
| Hemisphere Light | `HemisphereLight(skyColor, groundColor, intensity)` | Cheap sky-vs-ground bounce fill | Zero shadow cost |
| Point / Spot Lights | `PointLight`, `SpotLight` | Practical lamps, torches, headlights, neon pools | Limit active dynamic lights; shadows are expensive |
| Shadow Maps | `PCFShadowMap`, `PCFSoftShadowMap` (recommended), `VSMShadowMap` | Soft contact grounding shadows | `1024`–`2048` map size; tune `shadow.bias` (`-0.0004`) and `normalBias` (`0.02`) to eliminate shadow acne |

## Fog & Volumetric Effects

- **Distance Fog**: `scene.fog = new THREE.Fog(color, near, far)` or `new THREE.FogExp2(color, density)` — virtually free atmospheric perspective for mountains, cities, deserts, and horror.
- **Fake Volumetrics (Fast)**: additive cone meshes with Fresnel/vertical fade GLSL shader for god rays, headlights, streetlamp beams, and cave shafts.
- **Ground Mist / Horizon Haze**: layered large transparent planes with animated scrolling noise fading smoothly at edges (`smoothstep`).
- **True Volumetric Raymarching**: expensive custom fragment shader; only enable for short hero shots on capable GPUs.

## Quick HDRI Setup Pattern

```js
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';

const pmrem = new THREE.PMREMGenerator(renderer);
new RGBELoader().load('env.hdr', (hdrTex) => {
  const envMap = pmrem.fromEquirectangular(hdrTex).texture;
  scene.environment = envMap;
  hdrTex.dispose();
  pmrem.dispose();
});
```
