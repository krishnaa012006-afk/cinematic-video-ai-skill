# Video Quality Assurance

A render is **not done** until technical integrity and visual quality both pass. Run `scripts/render_validator.py` on every final output.

## Technical Checks (Automated)

```bash
# Validate final video against preset
python scripts/render_validator.py output.mp4 --preset landscape --fps 24 --json

# Validate frame sequence for gaps and 0-byte files
python scripts/render_validator.py renders/frames --expected-frames 120 --json
```

Verify:
- File exists and size > 0 bytes.
- Resolution matches target preset (`1080×1920`, `1920×1080`, `1080×1080`, or user override).
- Even pixel dimensions (required by `yuv420p` H.264/H.265).
- Frame rate matches requested FPS (`24` or `30`, tolerance ±0.1).
- Duration matches storyboard frame count (`frames / fps`).
- Container/codec: MP4 + H.264 (`libx264`) or H.265 (`libx265`) + AAC audio (if audio track expected).
- Zero missing frame gaps and zero 0-byte frames in intermediate sequences.
- FFmpeg exit code `0` with no decode errors.

## Visual Inspection Checklist (Manual / Vision)

Inspect start, middle, and end frames (plus any cut boundaries):
- **Composition**: hero unobstructed, balanced rule-of-thirds, straight horizon (unless intentional Dutch angle).
- **Scale & Grounding**: no floating props, no obvious interpenetration, believable relative sizes.
- **Materials**: no pink missing-texture errors, no flat uniform plastic roughness, believable wet/dry response.
- **Lighting & Color**: clear silhouette separation, no blown white clipped sky/neon, no muddy crushed shadows under `AgX`.
- **Temporal Stability**: no heavy denoiser boiling/flicker, no popping particles, smooth camera easing.
- **Audio Sync** (when audio exists): hits, ambience, and voiceover align cleanly with visual cuts and duration.
