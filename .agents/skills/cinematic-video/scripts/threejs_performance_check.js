#!/usr/bin/env node
/**
 * Static performance & compatibility scanner for Three.js JS/TS source files.
 * Flags common GPU/memory/compatibility traps without pretending to benchmark WebGL in Node.
 *
 * Usage:
 *   node threejs_performance_check.js <file-or-dir> [--json] [--self-test]
 */

'use strict';

const fs = require('fs');
const path = require('path');

const CHECKS = [
  {
    id: 'unclamped-dpr',
    severity: 'warn',
    regex: /setPixelRatio\(\s*window\.devicePixelRatio\s*\)/g,
    message: 'Unclamped devicePixelRatio can overload 4K/mobile GPUs; use Math.min(window.devicePixelRatio, 2).',
  },
  {
    id: 'legacy-encoding',
    severity: 'warn',
    regex: /outputEncoding\s*=\s*THREE\.sRGBEncoding/g,
    message: 'outputEncoding/sRGBEncoding was removed in modern Three.js; use outputColorSpace = THREE.SRGBColorSpace.',
  },
  {
    id: 'missing-output-pass',
    severity: 'warn',
    test: (src) => /new\s+EffectComposer\b/.test(src) && !/\bOutputPass\b/.test(src),
    message: 'EffectComposer used without OutputPass; tone mapping & sRGB output may be skipped.',
  },
  {
    id: 'webgpu-no-fallback',
    severity: 'warn',
    test: (src) => /\bWebGPURenderer\b/.test(src) && !/WebGLRenderer|navigator\.gpu/.test(src),
    message: 'WebGPURenderer used without navigator.gpu feature check or WebGLRenderer fallback.',
  },
  {
    id: 'raw-mesh-loop',
    severity: 'info',
    test: (src) => /for\s*\([^)]*\)\s*\{[\s\S]{0,240}new\s+THREE\.Mesh\s*\(/.test(src) && !/\bInstancedMesh\b/.test(src),
    message: 'Creating THREE.Mesh inside a loop; consider THREE.InstancedMesh to collapse draw calls.',
  },
  {
    id: 'no-dispose',
    severity: 'info',
    test: (src) => /new\s+THREE\.(BufferGeometry|ShaderMaterial|WebGLRenderTarget)\b/.test(src) && !/\.dispose\(\)/.test(src),
    message: 'Allocates GPU resources (BufferGeometry/ShaderMaterial/RenderTarget) with no .dispose() call found.',
  },
  {
    id: 'tiny-near-plane',
    severity: 'info',
    regex: /PerspectiveCamera\([^,]+,[^,]+,\s*0\.00\d+/g,
    message: 'Very small camera near plane (< 0.01) risks Z-fighting; raise to 0.1–0.5 if possible.',
  },
];

function collectFiles(target) {
  const stat = fs.statSync(target);
  if (stat.isFile()) return [target];
  const out = [];
  for (const entry of fs.readdirSync(target, { withFileTypes: true })) {
    if (entry.name === 'node_modules' || entry.name === '.git') continue;
    const full = path.join(target, entry.name);
    if (entry.isDirectory()) out.push(...collectFiles(full));
    else if (/\.(m?js|ts|tsx|jsx)$/.test(entry.name)) out.push(full);
  }
  return out;
}

function scanSource(src, fileLabel) {
  const findings = [];
  for (const chk of CHECKS) {
    if (chk.regex) {
      if (chk.regex.test(src)) findings.push({ file: fileLabel, id: chk.id, severity: chk.severity, message: chk.message });
      chk.regex.lastIndex = 0;
    } else if (chk.test && chk.test(src)) {
      findings.push({ file: fileLabel, id: chk.id, severity: chk.severity, message: chk.message });
    }
  }
  return findings;
}

function selfTest() {
  const bad = `
    renderer.setPixelRatio(window.devicePixelRatio);
    renderer.outputEncoding = THREE.sRGBEncoding;
    const composer = new EffectComposer(renderer);
    const gpu = new WebGPURenderer();
    const cam = new THREE.PerspectiveCamera(45, 1, 0.001, 1000);
    for (let i = 0; i < 100; i++) { scene.add(new THREE.Mesh(g, m)); }
  `;
  const hits = scanSource(bad, 'bad.js').map((f) => f.id);
  for (const expected of ['unclamped-dpr', 'legacy-encoding', 'missing-output-pass', 'webgpu-no-fallback', 'raw-mesh-loop', 'tiny-near-plane']) {
    if (!hits.includes(expected)) throw new Error(`Expected finding '${expected}' not triggered`);
  }

  const good = `
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    const cam = new THREE.PerspectiveCamera(45, 1, 0.2, 400);
  `;
  const cleanHits = scanSource(good, 'good.js');
  if (cleanHits.length !== 0) throw new Error(`Expected 0 findings on clean sample, got ${cleanHits.length}`);
  console.log('self-test passed (2/2)');
}

function main() {
  const args = process.argv.slice(2);
  if (args.includes('--self-test')) {
    selfTest();
    return;
  }
  const asJson = args.includes('--json');
  const target = args.find((a) => !a.startsWith('--'));
  if (!target) {
    console.error('Usage: node threejs_performance_check.js <file-or-dir> [--json] [--self-test]');
    process.exit(2);
  }
  const files = collectFiles(path.resolve(target));
  const findings = files.flatMap((f) => scanSource(fs.readFileSync(f, 'utf8'), f));

  if (asJson) {
    console.log(JSON.stringify({ filesScanned: files.length, findings }, null, 2));
    return;
  }
  console.log(`Scanned ${files.length} file(s), ${findings.length} finding(s):`);
  for (const f of findings) {
    console.log(`  [${f.severity.toUpperCase()}] ${f.id} (${path.basename(f.file)}): ${f.message}`);
  }
}

main();
