# Blender Python API (`bpy`) Patterns

Always separate generated Blender automation into modular files: `modeling.py`, `materials.py`, `lighting.py`, `animation.py`, `render.py`, plus `build_scene.py` entrypoint.

## Version-Safe Compatibility Helpers

```python
import bpy

BLENDER_VER = bpy.app.version  # tuple, e.g. (4, 2, 0)

def set_eevee_engine(scene):
    scene.render.engine = "BLENDER_EEVEE_NEXT" if BLENDER_VER >= (4, 2, 0) else "BLENDER_EEVEE"

def set_view_transform(scene):
    try:
        scene.view_settings.view_transform = "AgX"
    except TypeError:
        scene.view_settings.view_transform = "Filmic"

def bsdf_input(bsdf, name_4x, name_3x=None):
    """Fetch Principled BSDF socket safely across Blender 3.x and 4.x."""
    if name_4x in bsdf.inputs:
        return bsdf.inputs[name_4x]
    if name_3x and name_3x in bsdf.inputs:
        return bsdf.inputs[name_3x]
    raise KeyError(f"Socket not found on Principled BSDF: {name_4x} / {name_3x}")

def set_smooth_shading(mesh_obj):
    for poly in mesh_obj.data.polygons:
        poly.use_smooth = True
```

## Safe API Rules

1. **Prefer direct data API over `bpy.ops` in headless scripts** (`bpy.data.meshes.new`, `bmesh`, `bpy.data.objects.new`, `collection.objects.link`). Operators fail unpredictably when context/active-object isn't set.
2. **Never use removed APIs**:
   - `ShaderNodeTexMusgrave` removed in **4.1** → use `ShaderNodeTexNoise` with `noise_type`.
   - `mesh.use_auto_smooth` removed in **4.1** → use `Smooth by Angle` modifier or `EdgeSplit`.
   - `Principled BSDF` socket renames in **4.0**: `Specular` → `Specular IOR Level`, `Transmission` → `Transmission Weight`, `Subsurface` → `Subsurface Weight`, `Clearcoat` → `Coat Weight`, `Sheen` → `Sheen Weight`, `Emission` → `Emission Color`.
   - `world.mist_settings` works, while `scene.eevee.use_bloom` was removed in **4.2** → use Compositor `Glare` (`BLOOM`/`FOG_GLOW`).
3. **Reset/verify scene deterministically** at script start, set explicit `unit_settings.system = 'METRIC'`, and save `.blend` to an explicit project path (`bpy.ops.wm.save_as_mainfile(filepath=...)`).
4. **Always validate** after building: confirm `scene.camera is not None`, every hero object has a material slot assigned, output path directory exists, and image texture paths exist on disk.

## Running Headless

```bash
blender --background --python build_scene.py -- --output ./renders/out.mp4 --preview
```

If Blender is **not** installed locally, write the complete modular scripts and tell the user plainly that execution requires Blender (or an active Blender MCP connection). Never claim a script ran or rendered if it wasn't executed.
