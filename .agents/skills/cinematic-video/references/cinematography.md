# Cinematography and Camera Systems

Every camera move must have a **narrative motivation**: reveal scale, isolate a subject, build tension, or follow action. Avoid aimless floating cameras.

## Lens Selection Guide (35mm Full-Frame Sensor)

| Focal Length | Look & Feel | Best For |
|--------------|-------------|----------|
| 14–21mm | Ultra-wide, dramatic perspective stretch, deep DoF | Interiors, mega-cities, canyons, vast alien/fantasy landscapes |
| 24–28mm | Wide cinematic, strong parallax, immersive | Establishing shots, drone flythroughs, action tracking |
| 35–50mm | Natural human perspective | Medium shots, storytelling, everyday interiors, walk-and-talks |
| 70–100mm | Compressed depth, flattering separation | Close-ups, hero reveals, portraits, detail shots |
| 135–200mm+ | Strong telephoto compression, stacked layers | Distant mountains, monoliths, sunsets behind silhouettes, desert heat waves |

## Shot Types & Camera Moves

- **Establishing / Wide / Aerial / Drone**: Slow forward push or sweeping crane rise to ground geography and scale.
- **Dolly / Push-In**: Smooth move toward the subject along a straight axis or `FOLLOW_PATH` Bezier curve to heighten focus.
- **Tracking / Orbit**: Lateral or curved parallax around a hero object (`TRACK_TO` constraint aimed at an Empty target).
- **Low-Angle**: Looks upward to make architecture, cliffs, or characters feel monumental/threatening.
- **High-Angle / Bird's-Eye**: Shows layout, isolation, or vulnerability.
- **Dutch Angle**: Subtle roll (`5°–15°`) for tension/unease (horror, cyberpunk action)—use sparingly.
- **Handheld / Camera Shake**: Subtle layered `Noise` F-Curve modifier on camera rotation/location (`strength=0.002–0.01`, `scale=15–35`). Heavy shake only on impacts.
- **Macro / Extreme Close-Up**: Tight subject + shallow aperture (`f/1.8–2.8`) for droplets, embers, runes, textures.

## Depth of Field, Shutter & Motion Blur

- **Aperture (`f-stop`)**: `f/1.4–2.8` shallow cinematic separation; `f/5.6–8` sharp landscapes and architecture. Always lock `focus_object` to the hero target Empty for smooth **rack focus** animation.
- **Motion Blur**: Set `scene.render.use_motion_blur = True`, `motion_blur_shutter = 0.5` (classic 180° shutter angle at 24 FPS). Lower slightly (`0.25–0.35`) for crisp action/rain; raise (`0.7`) for dreamy streaks.
- **Composition**: Enable viewport guides (`show_composition_thirds`). Place hero elements on thirds intersections, use **leading lines** (roads, rivers, light rails, beams) pointing at the focal subject, and leave **negative space** for scale or mood.
- **Parallax**: Place at least 3 depth planes (foreground framing element, midground hero, background silhouette/horizon) so even a slow 2-second dolly reads as rich 3D space.

## Blender Camera Rig Pattern

1. Create an `Empty` named `CAM_Target` placed at the hero focal point.
2. Create camera `CAM_Main` with a `TRACK_TO` constraint (`track_axis='TRACK_NEGATIVE_Z'`, `up_axis='UP_Y'`) targeting `CAM_Target`.
3. Optionally parent `CAM_Main` to a Bezier curve via `FOLLOW_PATH` (or keyframe location cleanly with Bezier easing).
4. Set `camera.data.clip_start = 0.1` and `clip_end = 1000–5000` (match world size; never leave `clip_end` unnecessarily huge or Z-fighting occurs).
