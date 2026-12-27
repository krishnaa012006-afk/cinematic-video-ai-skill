# Three.js Post-Processing

Use `EffectComposer` (`three/addons/postprocessing/EffectComposer.js`) sparingly—every full-screen pass adds fill-rate cost, especially on high-DPI mobile screens.

## Common Pass Stack

| Pass | Import (`three/addons/postprocessing/...`) | Purpose | Perf Cost / Note |
|------|--------------------------------------------|---------|------------------|
| `RenderPass` | `RenderPass.js` | Base scene render into composer buffer | Required first pass |
| `UnrealBloomPass` | `UnrealBloomPass.js` | Cinematic halation around emissives, neon, sun, magic | Set `threshold: 1.0–1.5`, `strength: 0.25–0.6` so non-emissive surfaces don't glow |
| `SSAOPass` / `GTAOPass` | `SSAOPass.js` / `GTAOPass.js` | Real-time contact ambient occlusion | Expensive; use only for interiors/architecture where baked AO isn't available |
| `BokehPass` | `BokehPass.js` | Shallow camera Depth of Field | High cost; subtle `aperture` only on hero close-ups |
| `SMAAPass` / `FXAA` | `SMAAPass.js` / `ShaderPass(FXAAShader)` | Post anti-aliasing (`EffectComposer` bypasses hardware MSAA by default) | Prefer `SMAAPass` over `FXAA` for sharper edges; `TAA` is heavier/ghosty on fast motion |
| `OutputPass` | `OutputPass.js` | Applies `ACESFilmicToneMapping` + `SRGBColorSpace` at end of chain | **Required** at end of modern Three.js `EffectComposer` chains! |

## Minimal Recommended Stack

```js
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(w, h), 0.35, 0.4, 1.1));
composer.addPass(new OutputPass());
```

## Limitations

- Keep `renderer.toneMapping = THREE.ACESFilmicToneMapping`, and put `OutputPass` **last** so bloom operates in linear HDR before tone mapping.
- Cap pixel ratio (`Math.min(window.devicePixelRatio, 2)`) before creating the composer to prevent 4× GPU overload on Retina/4K phones.
