#!/usr/bin/env python3
"""Validate a rendered video file (via ffprobe) or an image frame sequence directory.

Stdlib-only. Checks existence, non-zero size, resolution, FPS, codec, duration,
audio stream presence, and missing frame gaps in sequences.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Dict, List, Optional

PRESETS: Dict[str, tuple[int, int]] = {
    "portrait": (1080, 1920),
    "landscape": (1920, 1080),
    "square": (1080, 1080),
}

FRAME_EXTS = {".png", ".exr", ".jpg", ".jpeg", ".tif", ".tiff"}


def _parse_fps(rate_str: Optional[str]) -> Optional[float]:
    if not rate_str:
        return None
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        try:
            d = float(den)
            return round(float(num) / d, 3) if d != 0 else None
        except ValueError:
            return None
    try:
        return round(float(rate_str), 3)
    except ValueError:
        return None


def validate_sequence(directory: Path, expected_count: Optional[int] = None) -> Dict[str, object]:
    files = sorted(p for p in directory.iterdir() if p.is_file() and p.suffix.lower() in FRAME_EXTS)
    errors: List[str] = []
    warnings: List[str] = []

    if not files:
        return {"ok": False, "type": "sequence", "path": str(directory), "frame_count": 0, "errors": ["No image frames found."], "warnings": []}

    empty = [p.name for p in files if p.stat().st_size == 0]
    if empty:
        errors.append(f"Empty (0-byte) frames: {empty[:10]}")

    numbered = []
    for p in files:
        m = re.search(r"(\d+)$", p.stem)
        if m:
            numbered.append(int(m.group(1)))

    gaps: List[int] = []
    if len(numbered) >= 2:
        numbered_sorted = sorted(set(numbered))
        expected = set(range(numbered_sorted[0], numbered_sorted[-1] + 1))
        gaps = sorted(expected - set(numbered_sorted))
        if gaps:
            errors.append(f"Missing frame numbers: {gaps[:20]} (total {len(gaps)})")

    if expected_count is not None and len(files) != expected_count:
        errors.append(f"Expected {expected_count} frames, found {len(files)}")

    return {
        "ok": not errors,
        "type": "sequence",
        "path": str(directory),
        "frame_count": len(files),
        "extensions": sorted({p.suffix.lower() for p in files}),
        "gaps": gaps[:20],
        "errors": errors,
        "warnings": warnings,
    }


def validate_video(
    file_path: Path,
    preset: Optional[str] = None,
    width: Optional[int] = None,
    height: Optional[int] = None,
    fps: Optional[float] = None,
    require_audio: bool = False,
) -> Dict[str, object]:
    errors: List[str] = []
    warnings: List[str] = []

    if not file_path.exists():
        return {"ok": False, "type": "video", "path": str(file_path), "errors": ["File does not exist."], "warnings": []}

    size_bytes = file_path.stat().st_size
    if size_bytes == 0:
        return {"ok": False, "type": "video", "path": str(file_path), "size_bytes": 0, "errors": ["File is 0 bytes."], "warnings": []}

    if preset and preset in PRESETS:
        pw, ph = PRESETS[preset]
        width = width or pw
        height = height or ph

    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        warnings.append("ffprobe not found; verified file existence and non-zero size only.")
        return {
            "ok": True,
            "type": "video",
            "path": str(file_path),
            "size_bytes": size_bytes,
            "errors": errors,
            "warnings": warnings,
        }

    cmd = [
        ffprobe, "-v", "error",
        "-show_format", "-show_streams",
        "-print_format", "json",
        str(file_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        return {
            "ok": False,
            "type": "video",
            "path": str(file_path),
            "size_bytes": size_bytes,
            "errors": [f"ffprobe failed (exit {proc.returncode}): {proc.stderr.strip()}"],
            "warnings": warnings,
        }

    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    fmt = data.get("format", {})
    vstream = next((s for s in streams if s.get("codec_type") == "video"), None)
    astream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    if not vstream:
        errors.append("No video stream found.")
        actual_w = actual_h = actual_fps = None
        vcodec = None
    else:
        actual_w = vstream.get("width")
        actual_h = vstream.get("height")
        actual_fps = _parse_fps(vstream.get("avg_frame_rate") or vstream.get("r_frame_rate"))
        vcodec = vstream.get("codec_name")

        if width and actual_w != width:
            errors.append(f"Width mismatch: expected {width}, got {actual_w}")
        if height and actual_h != height:
            errors.append(f"Height mismatch: expected {height}, got {actual_h}")
        if fps and actual_fps and abs(actual_fps - fps) > 0.1:
            errors.append(f"FPS mismatch: expected {fps}, got {actual_fps}")

    if require_audio and not astream:
        errors.append("Audio stream required but missing.")
    elif not astream:
        warnings.append("No audio stream present.")

    duration = float(fmt["duration"]) if "duration" in fmt and fmt["duration"] not in (None, "N/A") else None
    if duration is not None and duration <= 0:
        errors.append(f"Invalid duration: {duration}")

    return {
        "ok": not errors,
        "type": "video",
        "path": str(file_path),
        "size_bytes": size_bytes,
        "duration_s": round(duration, 3) if duration is not None else None,
        "video": {"codec": vcodec, "width": actual_w, "height": actual_h, "fps": actual_fps},
        "audio": {"codec": astream.get("codec_name"), "sample_rate": astream.get("sample_rate")} if astream else None,
        "errors": errors,
        "warnings": warnings,
    }


def _self_test() -> None:
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        for i in (1, 2, 4):  # intentional gap at frame 3
            (d / f"frame_{i:04d}.png").write_bytes(b"x")
        res = validate_sequence(d)
        assert res["ok"] is False and 3 in res["gaps"]

        d2 = d / "clean"
        d2.mkdir()
        for i in (1, 2, 3):
            (d2 / f"frame_{i:04d}.png").write_bytes(b"x")
        res2 = validate_sequence(d2, expected_count=3)
        assert res2["ok"] is True

        missing = validate_video(d / "does_not_exist.mp4")
        assert missing["ok"] is False
    print("self-test passed (3/3)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a rendered video or frame sequence.")
    parser.add_argument("target", nargs="?", help="Video file or frame sequence directory.")
    parser.add_argument("--preset", choices=sorted(PRESETS.keys()))
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    parser.add_argument("--fps", type=float)
    parser.add_argument("--expected-frames", type=int)
    parser.add_argument("--require-audio", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        _self_test()
        return 0
    if not args.target:
        parser.error("target path is required unless --self-test is used")

    p = Path(args.target)
    if p.is_dir():
        res = validate_sequence(p, expected_count=args.expected_frames)
    else:
        res = validate_video(p, preset=args.preset, width=args.width, height=args.height, fps=args.fps, require_audio=args.require_audio)

    if args.json:
        print(json.dumps(res, indent=2))
    else:
        status = "PASS" if res["ok"] else "FAIL"
        print(f"[{status}] {res['path']} ({res['type']})")
        if res.get("video"):
            v = res["video"]
            print(f"  Video: {v['width']}x{v['height']} @ {v['fps']} fps ({v['codec']}), duration={res.get('duration_s')}s")
        if res.get("frame_count") is not None:
            print(f"  Frames: {res['frame_count']}")
        for e in res["errors"]:
            print(f"  ERROR: {e}")
        for w in res["warnings"]:
            print(f"  WARN:  {w}")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
