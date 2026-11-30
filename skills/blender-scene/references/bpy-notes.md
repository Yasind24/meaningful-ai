# bpy notes and pitfalls

Checked against Blender 5.0 (bpy 5.0.1). Older versions differ where noted.

## Running headless

- `--background --factory-startup` gives a clean, predictable environment with no user add-ons.
- Everything after `--` belongs to your script: read it from `sys.argv[sys.argv.index("--") + 1:]`.
- Most `bpy.ops` calls need a UI context and fail or misbehave in background mode. Prefer `bpy.data` and `bmesh`. If you must use an operator, use `bpy.context.temp_override(...)`.
- EEVEE may need a GPU or display. Cycles on the CPU always works headless, so previews use it.

## Building geometry

- `bmesh.ops.create_cube / create_cone / create_circle / create_uvsphere / create_icosphere` cover most primitives without operators.
- After `bm.to_mesh(mesh)`, call `bm.free()`.
- `obj.dimensions` is in world units (metres by default); `obj.scale` multiplies on top. Apply scale before export: set mesh data directly rather than scaling the object.
- Flat-shaded look: set `poly.use_smooth = False`. Smooth: `True`, plus a weighted-normal or subdivision modifier.

## Materials (Principled BSDF)

Input names changed in Blender 4.0:

| Purpose | 4.0 and later | 3.x |
| --- | --- | --- |
| Specular amount | `Specular IOR Level` | `Specular` |
| Emission colour | `Emission Color` | `Emission` |
| Subsurface amount | `Subsurface Weight` | `Subsurface` |
| Transmission | `Transmission Weight` | `Transmission` |

`Base Color`, `Metallic`, `Roughness`, `Alpha` and `Normal` did not change. Look inputs up by name and fail loudly if one is missing.

`Material.use_nodes` still works in 5.0 but warns that it is expected to be removed in 6.0. Keep it for 3.x/4.x compatibility and ignore the warning.

## Look of the preview

- Blender 4.0 and later use the AgX view transform by default, which looks soft and slightly washed out. For punchier previews set `scene.view_settings.view_transform = "Standard"`.
- A world background colour also lights the scene. Keep its strength around 0.3 to 1.0.

## Export

- glTF for games and the web: `bpy.ops.export_scene.gltf(filepath=..., export_format="GLB")`.
- STL for 3D printing: Blender 4.x and later use `bpy.ops.wm.stl_export(filepath=...)`; the old `export_mesh.stl` add-on is gone. Check the mesh is manifold first.
- FBX: `bpy.ops.export_scene.fbx(filepath=..., apply_scale_options="FBX_SCALE_ALL")`.
