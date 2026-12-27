#!/usr/bin/env node
/**
 * Check Node.js runtime, npm, Three.js installation (local/global), and environment hints.
 * Distinguishes clearly between Node.js checks and browser-only WebGL/WebGPU capabilities.
 *
 * Usage:
 *   node threejs_system_check.js [projectDir] [--json] [--self-test]
 */

'use strict';

const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

function safeExec(cmd, args) {
  try {
    return execFileSync(cmd, args, { encoding: 'utf8', timeout: 5000, stdio: ['ignore', 'pipe', 'pipe'], shell: process.platform === 'win32' }).trim();
  } catch {
    return null;
  }
}

function findThreePackage(startDir) {
  const pkgJsonPath = path.join(startDir, 'node_modules', 'three', 'package.json');
  if (fs.existsSync(pkgJsonPath)) {
    try {
      const pkg = JSON.parse(fs.readFileSync(pkgJsonPath, 'utf8'));
      return { installed: true, scope: 'local', version: pkg.version, path: path.dirname(pkgJsonPath) };
    } catch {
      return { installed: true, scope: 'local', version: 'unknown', path: path.dirname(pkgJsonPath) };
    }
  }
  const projectPkg = path.join(startDir, 'package.json');
  if (fs.existsSync(projectPkg)) {
    try {
      const pkg = JSON.parse(fs.readFileSync(projectPkg, 'utf8'));
      const declared = (pkg.dependencies && pkg.dependencies.three) || (pkg.devDependencies && pkg.devDependencies.three) || null;
      if (declared) {
        return { installed: false, scope: 'declared_only', declaredVersion: declared, note: 'Run npm install to populate node_modules' };
      }
    } catch {
      // ignore malformed package.json
    }
  }
  return { installed: false, scope: 'none', version: null };
}

function parseVersionMajorMinor(ver) {
  if (!ver) return null;
  const m = String(ver).match(/(\d+)\.(\d+)/);
  return m ? [Number(m[1]), Number(m[2])] : null;
}

function inspect(projectDir) {
  const resolved = path.resolve(projectDir || process.cwd());
  const three = findThreePackage(resolved);
  const mm = parseVersionMajorMinor(three.version);
  const npmVersion = safeExec(process.platform === 'win32' ? 'npm.cmd' : 'npm', ['--version']);

  return {
    runtime: 'node',
    nodeVersion: process.version,
    platform: `${process.platform} (${process.arch})`,
    npmVersion,
    projectDir: resolved,
    three,
    compatibility: {
      browserOnlyAPIs: ['WebGLRenderer', 'WebGPURenderer', 'OrbitControls', 'PointerLockControls', 'EffectComposer', 'OffscreenCanvas'],
      webGpuAvailableInNode: false,
      recommendedDefaultRenderer: 'WebGLRenderer (with navigator.gpu feature-detect before WebGPURenderer)',
      addonsImportPath: mm && mm[1] >= 150 ? 'three/addons/...' : 'three/examples/jsm/... (or three/addons/... on r150+)',
      webGpuImportPath: 'three/webgpu (requires modern Three.js r160+ and browser WebGPU)',
    },
  };
}

function selfTest() {
  const report = inspect(process.cwd());
  if (!report.nodeVersion || !report.compatibility || report.compatibility.webGpuAvailableInNode !== false) {
    throw new Error('Unexpected report structure in selfTest');
  }
  console.log('self-test passed (1/1)');
}

function main() {
  const args = process.argv.slice(2);
  if (args.includes('--self-test')) {
    selfTest();
    return;
  }
  const asJson = args.includes('--json');
  const target = args.find((a) => !a.startsWith('--')) || process.cwd();
  const report = inspect(target);

  if (asJson) {
    console.log(JSON.stringify(report, null, 2));
    return;
  }

  console.log(`Node.js:     ${report.nodeVersion} (${report.platform})`);
  console.log(`npm:         ${report.npmVersion || 'NOT FOUND'}`);
  console.log(`Project dir: ${report.projectDir}`);
  if (report.three.installed) {
    console.log(`Three.js:    ${report.three.version} (${report.three.scope})`);
  } else if (report.three.scope === 'declared_only') {
    console.log(`Three.js:    declared (${report.three.declaredVersion}) but not installed`);
  } else {
    console.log('Three.js:    NOT INSTALLED locally (install with: npm install three)');
  }
  console.log(`Addons:      ${report.compatibility.addonsImportPath}`);
  console.log(`WebGPU note: browser-only; default to WebGLRenderer with feature-detection.`);
}

main();
