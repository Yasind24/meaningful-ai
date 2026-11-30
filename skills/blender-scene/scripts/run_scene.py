"""Build a Blender scene from a script, render a preview, and report what was made.

Run with Blender:
    blender --background --factory-startup --python run_scene.py -- scene.py out_dir [--samples 32] [--size 800x600] [--no-render]
Or with the bpy Python module (pip install bpy, Python version must match):
    python run_scene.py scene.py out_dir

The scene script starts from an empty scene and may define its own camera and
lights. If it defines none, a camera and a key light are added and the camera is
framed on everything that was built, so the preview always shows the result.

Writes to out_dir: scene.blend, preview.png (unless --no-render), report.json.
"""
import argparse
import json
import math
import os
import runpy
import sys

import bpy
from mathutils import Vector


def parse_args():
    argv = sys.argv
    argv = argv[argv.index("--") + 1:] if "--" in argv else argv[1:]
    p = argparse.ArgumentParser()
    p.add_argument("scene")
    p.add_argument("out_dir")
    p.add_argument("--samples", type=int, default=32)
    p.add_argument("--size", default="800x600")
    p.add_argument("--no-render", action="store_true")
    return p.parse_args(argv)


def empty_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def world_bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def ensure_camera_and_light(scene, added):
    visible = [o for o in scene.objects if o.type in {"MESH", "CURVE", "SURFACE", "META", "FONT"}]
    if scene.camera is None:
        cams = [o for o in scene.objects if o.type == "CAMERA"]
        if cams:
            scene.camera = cams[0]
        else:
            cam = bpy.data.objects.new("PreviewCamera", bpy.data.cameras.new("PreviewCamera"))
            scene.collection.objects.link(cam)
            scene.camera = cam
            added.append("camera")
            if visible:
                lo, hi = world_bounds(visible)
                centre = (lo + hi) / 2
                radius = max((hi - lo).length / 2, 0.1)
            else:
                centre, radius = Vector((0, 0, 0)), 1.0
            direction = Vector((1.0, -1.2, 0.8)).normalized()
            fov = cam.data.angle
            dist = radius / math.sin(fov / 2) * 1.1
            cam.location = centre + direction * dist
            cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
            cam.data.clip_end = max(1000.0, dist * 4)
    if not any(o.type == "LIGHT" for o in scene.objects):
        sun = bpy.data.objects.new("PreviewSun", bpy.data.lights.new("PreviewSun", "SUN"))
        sun.data.energy = 3.0
        sun.rotation_euler = (math.radians(50), 0, math.radians(30))
        scene.collection.objects.link(sun)
        added.append("sun light")
    if scene.world is None:
        scene.world = bpy.data.worlds.new("PreviewWorld")
        added.append("world")


def report(scene, added):
    objs = []
    tris = 0
    deps = bpy.context.evaluated_depsgraph_get()
    for o in scene.objects:
        item = {"name": o.name, "type": o.type,
                "location": [round(v, 3) for v in o.location],
                "dimensions": [round(v, 3) for v in o.dimensions]}
        if o.type == "MESH":
            mesh = o.evaluated_get(deps).to_mesh()
            mesh.calc_loop_triangles()
            item["triangles"] = len(mesh.loop_triangles)
            item["materials"] = [m.name for m in o.data.materials if m]
            tris += item["triangles"]
            o.evaluated_get(deps).to_mesh_clear()
        objs.append(item)
    return {"blender": bpy.app.version_string, "objects": objs,
            "total_triangles": tris, "added_for_preview": added,
            "unit_scale": scene.unit_settings.scale_length}


def main():
    args = parse_args()
    scene_path = os.path.abspath(args.scene)
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)

    scene = empty_scene()
    runpy.run_path(scene_path, run_name="__main__")
    scene = bpy.context.scene

    added = []
    ensure_camera_and_light(scene, added)

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, "scene.blend"))

    if not args.no_render:
        w, h = (int(v) for v in args.size.lower().split("x"))
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = args.samples
        scene.render.resolution_x, scene.render.resolution_y = w, h
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = os.path.join(out_dir, "preview.png")
        bpy.ops.render.render(write_still=True)

    data = report(scene, added)
    with open(os.path.join(out_dir, "report.json"), "w") as f:
        json.dump(data, f, indent=2)
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
