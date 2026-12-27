# Animation and Rigging

Combine **keyframe animation** for intentional storytelling beats with **procedural animation** (drivers, modifiers, shader time) for continuous environmental life.

## Core Animation Techniques

| Technique | Best For | Blender Implementation |
|-----------|----------|------------------------|
| Keyframe Animation & F-Curves | Camera moves, reveals, door opens, hero actions | `obj.keyframe_insert(data_path='location', frame=1)` + edit `fcurves` easing |
| Easing / Graph Editor | Natural acceleration/deceleration | `BEZIER` (smooth ease-in/out) for cameras/organic motion; `LINEAR` for steady drones/turntables/loops |
| Procedural Drivers | Flickering torches, bobbing buoys, spinning turbines, animated water `W` | `driver = prop.driver_add(...).driver`; expressions like `frame * 0.05` or `sin(frame * 0.1) * 0.2` |
| Constraints | Tracking, path following, mechanical linkages | `TRACK_TO`, `FOLLOW_PATH`, `COPY_ROTATION`, `LIMIT_LOCATION`, `DAMPED_TRACK` |
| Armatures / Rigging (IK & FK) | Characters, creatures, robotic arms, cranes | `ARMATURE` + `IK` constraint for grounded feet/hands; `FK` for arcs/arms/tails |
| Shape Keys / Morph Targets | Facial expressions, lip sync, blooming petals, subtle damage | `obj.shape_key_add()`, keyframe `key_block.value` (`0..1`) |
| Motion Capture / Retargeting | Realistic human locomotion (walk/run/idle) | Import BVH/FBX, retarget bones cleanly; clean foot sliding |
| Shader Animation | Flowing rivers, scrolling neon/holograms, breathing glows, drifting clouds | Keyframe or drive `Mapping` location/rotation or `4D Noise` `W` input |
| Environmental Animation | Swaying trees, grass waves, drifting fog, flickering practicals | GN noise offset or `DISPLACE` empty moving along world X |
| Secondary Motion & Follow-Through | Antennas, cables, cloaks, camera breathing | Lagging keyframes (+2–6 frames), noise F-Curve modifier, or light cloth/spring |
| Animation Loops & Time Remapping | Seamless social loops, slow-motion impacts | First/last keyframes matched with identical handles; `CYCLES` F-Curve modifier |

## Motion Quality Checklist

- **Never freeze the environment**: even a still establishing shot benefits from subtle cloud drift, wind sway, dust motes, or water shimmer.
- **Avoid robotic linear stops**: only use `LINEAR` for continuous loops or mechanical rotation; cameras and hero moves should ease smoothly (`BEZIER` / `SINE`).
- **Maintain continuity**: match camera direction, movement speed, and lighting direction across consecutive shots unless an intentional contrast cut is planned.
- **FPS standard**: `24 FPS` for cinematic film feel; `30 FPS` for clean social/web playback; `60 FPS` only when explicitly requested (doubles render time).
