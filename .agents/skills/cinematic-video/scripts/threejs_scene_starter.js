#!/usr/bin/env node
/**
 * Generate a clean, ready-to-edit Three.js browser ES-module scene starter file
 * tailored to an environment profile (ocean, forest, desert, futuristic-city, space, default).
 *
 * Usage:
 *   node threejs_scene_starter.js --env ocean --out scene.js [--bloom] [--self-test]
 */

'use strict';

const fs = require('fs');
const path = require('path');

const ENV_PRESETS = {
  ocean: {
    bg: '0x0a1c2e',
    fogColor: '0x18324a',
    fogDensity: 0.012,
    sunColor: '0xffb470',
    sunIntensity: 2.6,
    sunPos: '[30, 12, -40]',
    camPos: '[0, 3.5, 16]',
    geoBlock: `// Animated ocean surface (simple vertex wave displacement; swap for Gerstner GLSL for hero shots)
const geo = new THREE.PlaneGeometry(160, 160, 96, 96);
geo.rotateX(-Math.PI / 2);
const basePos = new Float32Array(geo.attributes.position.array);
const mat = new THREE.MeshPhysicalMaterial({ color: 0x0b3a53, roughness: 0.08, metalness: 0.05, clearcoat: 1.0, clearcoatRoughness: 0.04 });
const ocean = new THREE.Mesh(geo, mat);
scene.add(ocean);`,
    updateBlock: `  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = basePos[i * 3];
    const z = basePos[i * 3 + 2];
    pos.setY(i, Math.sin(x * 0.14 + elapsed * 1.4) * 0.45 + Math.cos(z * 0.18 + elapsed * 1.1) * 0.35);
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();`,
  },
  forest: {
    bg: '0x1d2b24',
    fogColor: '0x2d4235',
    fogDensity: 0.025,
    sunColor: '0xffe3b0',
    sunIntensity: 2.4,
    sunPos: '[25, 22, -20]',
    camPos: '[0, 2.5, 18]',
    geoBlock: `// Ground + instanced pine trunks/crowns (2 draw calls total)
const ground = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), new THREE.MeshStandardMaterial({ color: 0x2a3b22, roughness: 0.95 }));
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);

const count = 180;
const trunks = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.18, 0.28, 3.2, 7), new THREE.MeshStandardMaterial({ color: 0x4b3626, roughness: 0.9 }), count);
const crowns = new THREE.InstancedMesh(new THREE.ConeGeometry(1.5, 5.2, 8), new THREE.MeshStandardMaterial({ color: 0x1f472b, roughness: 0.85 }), count);
trunks.castShadow = true;
crowns.castShadow = true;
const dummy = new THREE.Object3D();
for (let i = 0; i < count; i++) {
  const x = (Math.random() - 0.5) * 90;
  const z = (Math.random() - 0.5) * 90;
  if (Math.abs(x) < 4 && z > 0) continue; // keep camera corridor clear
  const s = 0.75 + Math.random() * 0.7;
  dummy.position.set(x, 1.6 * s, z);
  dummy.scale.setScalar(s);
  dummy.updateMatrix();
  trunks.setMatrixAt(i, dummy.matrix);
  dummy.position.set(x, 4.6 * s, z);
  dummy.updateMatrix();
  crowns.setMatrixAt(i, dummy.matrix);
}
scene.add(trunks, crowns);`,
    updateBlock: `  // Subtle ambient camera drift
  camera.position.z = 18 - Math.sin(elapsed * 0.25) * 3.0;`,
  },
  'futuristic-city': {
    bg: '0x070a14',
    fogColor: '0x0c1324',
    fogDensity: 0.018,
    sunColor: '0x6aa8ff',
    sunIntensity: 1.2,
    sunPos: '[-20, 35, 10]',
    camPos: '[0, 2.2, 22]',
    geoBlock: `// Rain-slick wet street + instanced neon-accented towers
const road = new THREE.Mesh(new THREE.PlaneGeometry(140, 140), new THREE.MeshPhysicalMaterial({ color: 0x12151e, roughness: 0.09, metalness: 0.2, clearcoat: 1.0, clearcoatRoughness: 0.05 }));
road.rotation.x = -Math.PI / 2;
scene.add(road);

const count = 90;
const towerGeo = new THREE.BoxGeometry(1, 1, 1);
const towerMat = new THREE.MeshStandardMaterial({ color: 0x161b29, metalness: 0.65, roughness: 0.28, emissive: 0x0b2a4a, emissiveIntensity: 0.55 });
const towers = new THREE.InstancedMesh(towerGeo, towerMat, count);
const dummy = new THREE.Object3D();
for (let i = 0; i < count; i++) {
  const side = i % 2 === 0 ? -1 : 1;
  const x = side * (9 + Math.random() * 28);
  const z = (Math.random() - 0.5) * 90;
  const h = 8 + Math.random() * 26;
  const w = 3 + Math.random() * 5;
  dummy.position.set(x, h / 2, z);
  dummy.scale.set(w, h, w);
  dummy.updateMatrix();
  towers.setMatrixAt(i, dummy.matrix);
}
scene.add(towers);

const cyanStrip = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.18, 90), new THREE.MeshBasicMaterial({ color: 0x00f0ff }));
cyanStrip.position.set(-6.5, 0.15, 0);
const magentaStrip = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.18, 90), new THREE.MeshBasicMaterial({ color: 0xff2ec4 }));
magentaStrip.position.set(6.5, 0.15, 0);
scene.add(cyanStrip, magentaStrip);`,
    updateBlock: `  camera.position.z = 22 - ((elapsed * 1.8) % 24);`,
  },
  desert: {
    bg: '0xd9a066',
    fogColor: '0xd9a066',
    fogDensity: 0.011,
    sunColor: '0xffd28a',
    sunIntensity: 3.0,
    sunPos: '[40, 10, -25]',
    camPos: '[0, 4.5, 18]',
    geoBlock: `// Directional sand dunes
const duneGeo = new THREE.PlaneGeometry(180, 180, 96, 96);
duneGeo.rotateX(-Math.PI / 2);
const dp = duneGeo.attributes.position;
for (let i = 0; i < dp.count; i++) {
  const x = dp.getX(i);
  const z = dp.getZ(i);
  dp.setY(i, Math.sin(x * 0.08 + z * 0.03) * 2.2 + Math.abs(Math.sin(z * 0.05)) * 1.6);
}
duneGeo.computeVertexNormals();
const dunes = new THREE.Mesh(duneGeo, new THREE.MeshStandardMaterial({ color: 0xc28a52, roughness: 0.88 }));
dunes.receiveShadow = true;
scene.add(dunes);`,
    updateBlock: `  camera.position.x = Math.sin(elapsed * 0.18) * 6.0;`,
  },
  space: {
    bg: '0x000000',
    fogColor: '0x000000',
    fogDensity: 0.0,
    sunColor: '0xffffff',
    sunIntensity: 3.2,
    sunPos: '[30, 8, 20]',
    camPos: '[0, 2.5, 12]',
    geoBlock: `// Planet + additive Fresnel atmosphere rim + starfield
const planet = new THREE.Mesh(new THREE.SphereGeometry(3.5, 64, 64), new THREE.MeshStandardMaterial({ color: 0x2f5f8f, roughness: 0.72 }));
scene.add(planet);

const atmo = new THREE.Mesh(
  new THREE.SphereGeometry(3.75, 48, 48),
  new THREE.ShaderMaterial({
    side: THREE.BackSide,
    blending: THREE.AdditiveBlending,
    transparent: true,
    depthWrite: false,
    vertexShader: 'varying vec3 vN; void main(){ vN = normalize(normalMatrix * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
    fragmentShader: 'varying vec3 vN; void main(){ float i = pow(0.65 - dot(vN, vec3(0.0,0.0,1.0)), 3.0); gl_FragColor = vec4(0.3,0.65,1.0,1.0) * i; }',
  })
);
scene.add(atmo);

const starPos = new Float32Array(1200 * 3);
for (let i = 0; i < starPos.length; i++) starPos[i] = (Math.random() - 0.5) * 180;
const starsGeo = new THREE.BufferGeometry();
starsGeo.setAttribute('position', new THREE.BufferAttribute(starPos, 3));
scene.add(new THREE.Points(starsGeo, new THREE.PointsMaterial({ color: 0xffffff, size: 0.35 })));`,
    updateBlock: `  planet.rotation.y = elapsed * 0.08;`,
  },
};

function generateStarter(envName, enableBloom) {
  const key = ENV_PRESETS[envName] ? envName : 'ocean';
  const p = ENV_PRESETS[key];
  const fogLine = p.fogDensity > 0 ? `scene.fog = new THREE.FogExp2(${p.fogColor}, ${p.fogDensity});` : '// No fog in vacuum';

  const postImports = enableBloom
    ? `import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';`
    : '';

  const postSetup = enableBloom
    ? `const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
composer.addPass(new UnrealBloomPass(new THREE.Vector2(window.innerWidth, window.innerHeight), 0.35, 0.4, 1.0));
composer.addPass(new OutputPass());`
    : 'const composer = null;';

  return `// Auto-generated Three.js scene starter (env: ${key})
// Requires browser runtime + three package (npm install three).
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
${postImports}

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(${p.bg});
${fogLine}

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.2, 400);
camera.position.set(...${p.camPos});

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;

const sun = new THREE.DirectionalLight(${p.sunColor}, ${p.sunIntensity});
sun.position.set(...${p.sunPos});
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
scene.add(sun);
scene.add(new THREE.HemisphereLight(0x8fb3d9, 0x2b2620, 0.5));

${p.geoBlock}

${postSetup}

window.addEventListener('resize', () => {
  const w = window.innerWidth;
  const h = window.innerHeight;
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  renderer.setSize(w, h);
  if (composer) composer.setSize(w, h);
});

const clock = new THREE.Clock();
let elapsed = 0;
function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  elapsed += dt;
${p.updateBlock}
  controls.update();
  if (composer) composer.render();
  else renderer.render(scene, camera);
}
animate();
`;
}

function selfTest() {
  for (const env of Object.keys(ENV_PRESETS)) {
    const code = generateStarter(env, env === 'futuristic-city');
    if (!code.includes('ACESFilmicToneMapping') || !code.includes('Math.min(window.devicePixelRatio, 2)')) {
      throw new Error(`Starter missing required best practices for env: ${env}`);
    }
  }
  console.log(`self-test passed (${Object.keys(ENV_PRESETS).length}/${Object.keys(ENV_PRESETS).length})`);
}

function main() {
  const args = process.argv.slice(2);
  if (args.includes('--self-test')) {
    selfTest();
    return;
  }
  const envIdx = args.indexOf('--env');
  const outIdx = args.indexOf('--out');
  const env = envIdx >= 0 ? args[envIdx + 1] : 'ocean';
  const out = outIdx >= 0 ? args[outIdx + 1] : null;
  const bloom = args.includes('--bloom');

  const code = generateStarter(env, bloom);
  if (out) {
    fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
    fs.writeFileSync(out, code, 'utf8');
    console.log(`Generated Three.js starter (${env}) -> ${path.resolve(out)}`);
  } else {
    process.stdout.write(code);
  }
}

main();
