# Three.js Water Shaders & Environment Profiles

Compact real-time implementation blueprints for all 14 core Three.js environment profiles.

## Water & Ocean Shader Approach

- **Ocean / Sea**: High-subdivision `PlaneGeometry` with multi-directional **Gerstner waves** in the Vertex Shader (`position` + recomputed analytic normal). Fragment shader mixes deep teal/navy absorption with `envMap`/sky Fresnel reflection, crisp sun specular lobe, and crest foam driven by wave height.
- **Alternative Built-in**: `Water` (`three/addons/objects/Water.js`) uses planar mirror reflection + animated normal map—fast and convincing for calm lakes/seas; costs 1 extra reflection render pass.
- **Rivers / Lakes**: Scrolling dual-direction UV normal maps on flat ribbon mesh + transparent depth fade along banks.

## 14 Three.js Environment Profiles

| Environment | Geometry | Materials & Shaders | Lighting & Fog | Particles / Animation |
|-------------|----------|---------------------|----------------|-----------------------|
| **Ocean & Underwater** | Displaced wave plane + seabed plane (underwater) | Gerstner GLSL shader, Fresnel, foam crests; underwater caustic projection + exponential absorption | Sun `DirectionalLight` + HDRI; `FogExp2` blue-green underwater | Wave `uTime`, marine snow `Points`, sun ray cones |
| **Forest & Jungle** | Displaced terrain + `InstancedMesh` trunks/canopy/ferns | `MeshStandardMaterial` bark + alpha-tested foliage cards (`alphaTest: 0.5`, `DoubleSide`) | `HemisphereLight` + sun shadow map + `FogExp2` green haze | Vertex-shader wind sway, pollen `Points`, falling leaf quads |
| **Desert** | Ridged FBM `PlaneGeometry` dunes | Sand shader with directional `Wave` normal ripples + specular glint | Low-angle warm `DirectionalLight` + warm `Fog` | Horizontal wind-dust streaks across dune crests |
| **Snow & Ice** | Soft drifted terrain + faceted rock/icebergs | High-albedo snow (`#d8e2ee`, rough `0.6` + sparkle); ice `MeshPhysicalMaterial` (`ior: 1.31`, limited `transmission`) | Cool `HemisphereLight` + crisp sun + bright mist fog | Dual-layer vertex-loop snowfall `Points` |
| **Mountains** | Multi-octave ridged heightfield + `LOD` far ring | Custom triplanar/slope-height shader blending rock, scree, grass, snow | Raking sun + layered `FogExp2` aerial perspective | Slowly drifting cloud cards above ridges |
| **Futuristic Cities** | `InstancedMesh` tower blocks, `TubeGeometry` transit splines, skybridges | Dark glass/metal `MeshStandardMaterial` + emissive window atlas + wet road puddles | Cool night HDRI + selective `UnrealBloomPass` + distance fog | Moving light-trail spline meshes, billboard mist |
| **Historical Cities** | Modular `.glb` buildings instanced along street layout | Weathered brick/timber/plaster PBR + subtle AO map | Warm low sun or twilight `HemisphereLight` + lanterns | Chimney smoke cards, warm flickering `PointLight`s |
| **Interiors** | Baked Blender `.glb` room shell (lightmap/AO!) | `MeshStandardMaterial` wood/fabric sheen, thin transparent glass | `PMREMGenerator` HDRI + 1 key `SpotLight`/`DirectionalLight` | Dust motes `Points` inside fake window light-shaft cone |
| **Space & Planets** | High-seg `SphereGeometry` planet + slightly larger cloud sphere + atmosphere rim shell | Planet day/night shader + additive `BackSide` Fresnel atmosphere halo | Single unfiltered `DirectionalLight`, pure `#000000` background | Starfield `Points`, slow planet/cloud rotation |
| **Fantasy Environments** | Floating islands, rune arches, hero `.glb` landmarks | Controlled emissive runes + stylized PBR stone | Strong warm/cool split key + colored `FogExp2` | Swirling additive magic `Points`, soft `UnrealBloomPass` |
| **Horror Environments** | Tight corridor/graveyard geometry with obscured ends | Low-saturation damp PBR, dark puddle roughness | Single narrow `SpotLight` + heavy `FogExp2` | Flickering light intensity, drifting low mist planes |
| **Industrial Environments** | Modular pipes (`TubeGeometry`), trusses, tanks (`InstancedMesh`) | Rusted metallic PBR (roughness/metalness breakup maps) | Harsh cool/amber practicals + grey smog fog | Rising steam billboard cards, occasional spark burst |
| **Rain & Storm Environments** | Wet ground plane + darkened sky dome | Puddle mask shader lowering roughness (`0.04`) and darkening albedo | Overcast cool `HemisphereLight` + timed lightning flash spike | Camera-wrapped instanced rain streaks + puddle ring shader |
| **Volcanic Environments** | Basalt heightfield + glowing river channel mesh | Crust-vs-molten GLSL shader driven by scrolling 2D noise | Dark ash sky + warm orange under-glow + dark `FogExp2` | Rising additive ember `Points` + ash plume cards |
