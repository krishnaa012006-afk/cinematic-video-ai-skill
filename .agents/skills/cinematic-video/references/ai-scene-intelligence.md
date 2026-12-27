# AI Scene Intelligence and Automation

Before writing a single line of `bpy`, decompose the user's request into a structured **Scene Plan JSON**. This eliminates missing props, mismatched lighting, and wasted simulations.

## Decomposition Checklist

1. **Intent & Format**: core story beat, mood/emotion, realism tier (`stylized` / `balanced` / `cinematic` / `photoreal`), duration (seconds), FPS (`24`/`30`), aspect preset (`portrait` / `landscape` / `square`), audio intent.
2. **Environment(s)**: primary, secondary, weather, time-of-day (via `scripts/environment_detector.py`).
3. **Scene Graph**:
   - **Hero subjects** (focal point, real-world dimensions in meters, placement).
   - **Midground context** (architecture, trees, terrain ridges, props grounding the hero).
   - **Background / horizon** (distant mountains, skyline, ocean horizon, planet, sky).
   - **Foreground framing** (optional silhouettes, branches, railings for parallax).
4. **Physical & Material cues**: wet vs dry, dusty vs clean, emissive practicals, translucent organics.
5. **Consistency rules** (multi-shot videos): lock shared seed values, character rigs/materials, world lighting angle, color management (`AgX` look), and palette across every shot in the sequence.
6. **Technique Selection**: run `scripts/keyword_selector.py` and keep the `REQUIRED`/`USEFUL`/`OPTIONAL`/`EXCLUDED` table attached to the plan.

## Reference Image / Video Reverse-Engineering

When the user supplies an image or reference video:
- Extract: dominant color palette (shadows vs highlights), horizon height & camera pitch, estimated focal length (wide vs telephoto compression), key light azimuth/elevation & softness, fog/atmosphere density, and motion tempo.
- Match **lighting ratio and silhouette** first; only add micro-surface detail after the clay/preview render matches the reference composition.

## Automated Self-Inspection Loop

After every preview render:
1. Verify file integrity & size.
2. Inspect framing (hero clipped? horizon crooked? empty dead space?).
3. Inspect grounding (floating props? intersecting meshes?).
4. Inspect exposure & contrast (crushed pure-black? blown white highlights?).
5. Inspect materials (missing pink textures? uniform plastic roughness?).
6. Fix the highest-impact defect first, log the fix, and re-render only the affected shot/frame.
