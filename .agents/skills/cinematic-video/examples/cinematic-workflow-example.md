# Example: End-to-End 15-Phase Cinematic Workflow

A short walkthrough showing how all 15 phases connect for:
**"Ancient stone temple half-buried in a desert dune field, 8-second reveal at sunset (16:9)."**

| Phase | Concrete Output |
|-------|-----------------|
| 1. Idea Analysis | Hero = weathered temple entrance; mood = epic/mysterious; 8s @ 24 FPS (`192` frames), `1920×1080`. |
| 2. Environment Classification | `environment_detector.py` → `ancient_civilization` + `desert_dunes` + `sunset` (`is_mixed=True`). |
| 3. Storyboard | **Shot 1 (f1–96)**: 28mm wide low push across dune ridge revealing temple peak. **Shot 2 (f97–192)**: 50mm slow arc around half-buried columns with wind-blown sand. |
| 4. Technical Planning | `blender_system_check.py` (check tier) + `keyword_selector.py` (REQUIRED: modular ruins, weathered stone PBR, procedural dunes, sand ripple shader, golden-hour light; EXCLUDED: ocean, snow, neon, vegetation, FLIP fluid). |
| 5. Procedural Modeling | `modeling.py`: dune field + modular stepped blocks, beveled columns, lintel, broken rubble scatter. |
| 6. Material Creation | `materials.py`: sandstone PBR with AO crevice dirt + world-Z/slope mask blending accumulated sand onto flat tops and lower bases. |
| 7. Lighting | `lighting.py`: `NISHITA` sky (`elevation=6°`, `dust_density=1.8`), cross-lit grazing angle, warm `Mist Pass`. |
| 8. Physics & VFX | Wind-blown dust motes across foreground crest only. No heavy sims needed. |
| 9. Cinematography | `CAM_Target` Empty + `TRACK_TO` rig for Shot 1 & Shot 2; `f/5.6`, `motion_blur_shutter=0.5`. |
| 10. Animation | Smooth `BEZIER` eased camera moves + slow drifting dust/sand wisps. |
| 11. Preview Render | 50% res, 24 samples, stills at frames `1, 48, 97, 144, 192`. |
| 12. Visual Inspection | Check temple grounding into dunes (no floating columns), silhouette clarity, exposure under `AgX`. |
| 13. Correction | Lower temple slightly (`-0.3m`) if any base gap shows; nudge sun azimuth `10°` for deeper relief shadows. |
| 14. Final Render | Render PNG sequence `renders/frames/frame_%04d.png` at full hardware-tier samples, then encode H.264 MP4 via FFmpeg (`crf 18`, `yuv420p`). |
| 15. Quality Assurance | Run `python scripts/render_validator.py renders/frames --expected-frames 192` and `python scripts/render_validator.py renders/temple_reveal.mp4 --preset landscape --fps 24`. |
