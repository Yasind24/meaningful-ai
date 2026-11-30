# blender-scene

A Claude skill that turns a description into a Blender scene you can open, tweak and re-run.

![Low-poly tree rendered by the skill's example script](examples/low_poly_tree.png)

## Why

AI-written Blender scripts often look right and fail quietly: an API name from the wrong Blender version, an operator that only works with the UI open, objects dumped into your file, and nobody ever looking at the result. This skill writes a re-runnable script, runs it headless from an empty scene, renders a preview, reads a size and triangle report, and fixes what is wrong before handing it over.

## What you get

For each request: `<name>.py` (the scene script, with tweakable parameters at the top), `scene.blend`, `preview.png` and `report.json`.

## Install

- **Claude Code:** copy the `blender-scene` folder to `~/.claude/skills/` or `.claude/skills/` in your project.
- **Claude apps:** upload `blender-scene.skill` under Settings → Capabilities → Skills.

It needs Blender on your computer, or the `bpy` Python module (`pip install bpy`, with a matching Python version). Without either, it still writes the script and tells you it has not been run.

## Use

> Make a low-poly pine tree about 3 m tall for a game, under 500 triangles

> Block out a 4 x 5 m bedroom with a door, a window and a bed so I can check the layout

> Write a script that scatters 200 rocks on a plane, and let me change the count

## Try the example

```bash
blender --background --factory-startup --python scripts/run_scene.py -- examples/low_poly_tree.py out
```

## Principles

- The script is the source of truth. Every run starts from an empty scene, so results are reproducible.
- Your `.blend` files are never modified.
- Nothing is handed over unrun without saying so.
