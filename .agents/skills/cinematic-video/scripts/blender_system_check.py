#!/usr/bin/env python3
"""Inspect host hardware, Blender version, FFmpeg availability, and recommend render settings.

Stdlib-only. Never claims a tool is installed unless actually found and executed.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import platform
import re
import shutil
import subprocess
from pathlib import Path
from typing import Dict, Optional, Tuple


def _run(cmd: list[str], timeout: int = 8) -> Tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return proc.returncode, (proc.stdout + proc.stderr).strip()
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError) as exc:
        return -1, str(exc)


def _total_ram_gb() -> Optional[float]:
    sys_name = platform.system()
    if sys_name == "Windows":
        try:
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]
            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
                return round(stat.ullTotalPhys / (1024 ** 3), 2)
        except Exception:
            return None
    elif sys_name == "Linux":
        try:
            with open("/proc/meminfo", "r", encoding="utf-8") as fh:
                for line in fh:
                    if line.startswith("MemTotal:"):
                        kb = int(line.split()[1])
                        return round(kb / (1024 ** 2), 2)
        except Exception:
            return None
    elif sys_name == "Darwin":
        code, out = _run(["sysctl", "-n", "hw.memsize"])
        if code == 0 and out.isdigit():
            return round(int(out) / (1024 ** 3), 2)
    return None


def _detect_gpu() -> Dict[str, object]:
    # Try NVIDIA first (gives exact VRAM in MiB).
    if shutil.which("nvidia-smi"):
        code, out = _run([
            "nvidia-smi",
            "--query-gpu=name,memory.total",
            "--format=csv,noheader,nounits",
        ])
        if code == 0 and out:
            line = out.splitlines()[0]
            parts = [p.strip() for p in line.split(",")]
            name = parts[0]
            vram_gb = round(float(parts[1]) / 1024, 2) if len(parts) > 1 and parts[1].replace(".", "", 1).isdigit() else None
            return {"vendor": "nvidia", "name": name, "vram_gb": vram_gb, "cuda_likely": True}

    # Windows fallback via PowerShell CIM query.
    if platform.system() == "Windows":
        code, out = _run([
            "powershell",
            "-NoProfile",
            "-Command",
            "Get-CimInstance Win32_VideoController | Select-Object -First 1 -ExpandProperty Name",
        ])
        if code == 0 and out:
            return {"vendor": "unknown", "name": out.splitlines()[0].strip(), "vram_gb": None, "cuda_likely": False}

    return {"vendor": "unknown", "name": None, "vram_gb": None, "cuda_likely": False}


def _detect_blender() -> Dict[str, object]:
    blender = shutil.which("blender")
    if not blender:
        return {"installed": False, "path": None, "version": None, "major_minor": None}
    code, out = _run([blender, "--version"])
    if code != 0:
        return {"installed": True, "path": blender, "version": None, "major_minor": None, "error": out}
    m = re.search(r"Blender\s+(\d+)\.(\d+)(?:\.(\d+))?", out)
    if not m:
        return {"installed": True, "path": blender, "version": out.splitlines()[0] if out else None, "major_minor": None}
    major, minor = int(m.group(1)), int(m.group(2))
    ver = f"{major}.{minor}.{m.group(3) or '0'}"
    return {
        "installed": True,
        "path": blender,
        "version": ver,
        "major_minor": [major, minor],
        "eevee_engine_id": "BLENDER_EEVEE_NEXT" if (major, minor) >= (4, 2) else "BLENDER_EEVEE",
        "musgrave_removed": (major, minor) >= (4, 1),
        "principled_v2": (major, minor) >= (4, 0),
    }


def _detect_ffmpeg() -> Dict[str, object]:
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    version = None
    if ffmpeg:
        code, out = _run([ffmpeg, "-version"])
        if code == 0 and out:
            version = out.splitlines()[0]
    return {"installed": bool(ffmpeg), "path": ffmpeg, "ffprobe_path": ffprobe, "version": version}


def _recommend(ram_gb: Optional[float], gpu: Dict[str, object]) -> Dict[str, object]:
    vram = gpu.get("vram_gb")
    cuda = bool(gpu.get("cuda_likely"))
    if cuda and isinstance(vram, (int, float)) and vram >= 10:
        tier = "high"
        device = "GPU (OptiX/CUDA)"
        samples = 128
        preview_scale = 50
        tex_cap = "4K"
        vol_step = 1.0
    elif cuda and isinstance(vram, (int, float)) and vram >= 5:
        tier = "medium"
        device = "GPU (CUDA)"
        samples = 64
        preview_scale = 50
        tex_cap = "2K"
        vol_step = 2.0
    elif isinstance(ram_gb, (int, float)) and ram_gb >= 16:
        tier = "medium"
        device = "CPU (with OpenImageDenoise)"
        samples = 48
        preview_scale = 40
        tex_cap = "2K"
        vol_step = 2.5
    else:
        tier = "low"
        device = "CPU (low-budget fallback)"
        samples = 24
        preview_scale = 33
        tex_cap = "1K"
        vol_step = 4.0

    return {
        "hardware_tier": tier,
        "recommended_device": device,
        "recommended_engine": "CYCLES" if tier != "low" else "BLENDER_EEVEE_NEXT / BLENDER_EEVEE",
        "cycles_samples_final": samples,
        "denoising": True,
        "preview_resolution_pct": preview_scale,
        "max_texture_resolution": tex_cap,
        "volumetric_step_rate": vol_step,
    }


def inspect_system(target_path: str = ".") -> Dict[str, object]:
    ram_gb = _total_ram_gb()
    gpu = _detect_gpu()
    disk_path = Path(target_path).resolve()
    try:
        usage = shutil.disk_usage(disk_path)
        free_gb = round(usage.free / (1024 ** 3), 2)
    except OSError:
        free_gb = None

    return {
        "os": platform.platform(),
        "cpu_count": os.cpu_count(),
        "ram_gb": ram_gb,
        "free_disk_gb": free_gb,
        "gpu": gpu,
        "blender": _detect_blender(),
        "ffmpeg": _detect_ffmpeg(),
        "recommendations": _recommend(ram_gb, gpu),
    }


def _self_test() -> None:
    report = inspect_system(".")
    assert "os" in report and "blender" in report and "ffmpeg" in report
    assert report["recommendations"]["hardware_tier"] in ("low", "medium", "high")
    print("self-test passed (1/1)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check hardware, Blender, and FFmpeg for cinematic rendering.")
    parser.add_argument("--path", default=".", help="Path used to check free disk space.")
    parser.add_argument("--json", action="store_true", help="Output JSON.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in assertions.")
    args = parser.parse_args()

    if args.self_test:
        _self_test()
        return 0

    report = inspect_system(args.path)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        rec = report["recommendations"]
        bl = report["blender"]
        ff = report["ffmpeg"]
        print(f"OS:           {report['os']}")
        print(f"CPU cores:    {report['cpu_count']} | RAM: {report['ram_gb']} GB | Free disk: {report['free_disk_gb']} GB")
        print(f"GPU:          {report['gpu']['name'] or 'unknown'} (VRAM: {report['gpu']['vram_gb'] or 'unknown'} GB)")
        print(f"Blender:      {bl['version'] if bl['installed'] else 'NOT FOUND'}")
        print(f"FFmpeg:       {'found' if ff['installed'] else 'NOT FOUND'} (ffprobe: {'found' if ff['ffprobe_path'] else 'missing'})")
        print(f"Tier:         {rec['hardware_tier']} -> {rec['recommended_device']}, {rec['cycles_samples_final']} samples, max tex {rec['max_texture_resolution']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
