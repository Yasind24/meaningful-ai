"""Example scene: a low-poly tree on a round patch of grass.

Re-runnable from an empty scene. All sizes are in metres.
"""
import math

import bmesh
import bpy

# --- parameters: change these, re-run, compare previews --------------------
TRUNK_HEIGHT = 1.2
TRUNK_RADIUS = 0.12
CROWN_LAYERS = 3
CROWN_RADIUS = 0.9
GROUND_RADIUS = 2.5
SEED = 7


def material(name, rgb, roughness=0.8):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def mesh_object(name, build, mat, location=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    build(bm)
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = False  # keep the faceted low-poly look
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(obj)
    return obj


bark = material("Bark", (0.25, 0.14, 0.07))
leaves = material("Leaves", (0.13, 0.45, 0.16))
grass = material("Grass", (0.30, 0.55, 0.20), roughness=1.0)

mesh_object("Ground", lambda bm: bmesh.ops.create_circle(
    bm, cap_ends=True, segments=10, radius=GROUND_RADIUS), grass)

mesh_object("Trunk", lambda bm: bmesh.ops.create_cone(
    bm, cap_ends=True, segments=6, radius1=TRUNK_RADIUS, radius2=TRUNK_RADIUS * 0.7,
    depth=TRUNK_HEIGHT), bark, location=(0, 0, TRUNK_HEIGHT / 2))

for i in range(CROWN_LAYERS):
    r = CROWN_RADIUS * (1 - i / (CROWN_LAYERS + 1))
    z = TRUNK_HEIGHT + i * r * 0.7
    crown = mesh_object(f"Crown.{i}", lambda bm, r=r: bmesh.ops.create_cone(
        bm, cap_ends=True, segments=7, radius1=r, radius2=0, depth=r * 1.4),
        leaves, location=(0, 0, z + r * 0.5))
    crown.rotation_euler.z = math.radians((SEED * 37 * (i + 1)) % 360)

sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sun.data.energy = 4.0
sun.rotation_euler = (math.radians(45), math.radians(10), math.radians(40))
bpy.context.scene.collection.objects.link(sun)

world = bpy.data.worlds.new("Sky")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.7, 0.9, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
bpy.context.scene.world = world
