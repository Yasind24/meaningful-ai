---
name: blender-scene
description: Build or change a 3D scene in Blender from a plain-language description by writing a re-runnable bpy Python script, running it headless, rendering a preview, and checking the result before handing it over. Use whenever someone asks to model, generate, block out, procedurally create or script something in Blender, or asks for a bpy script, even if they do not say "skill".
---

# Blender scene

Asking an AI for "a Blender script that makes X" usually goes wrong in quiet ways: the script calls an API that changed between Blender versions, it only works in the UI, it piles objects into an existing file, or nobody ever looked at what it produced. This skill closes that loop. The script is the source of truth, every run starts from an empty scene, and nothing is handed over until a rendered preview has been looked at.

The person stays in charge of the art. You build what they describe, show it, and ask before guessing at taste.

## Files

- `scripts/run_scene.py`: runs a scene script from an empty scene, adds a camera and light only if the script made none, saves `scene.blend`, renders `preview.png` and writes `report.json` (objects, sizes, triangle counts, materials).
- `references/bpy-notes.md`: version differences and pitfalls. Read it before writing the first script in a session.
- `examples/low_poly_tree.py`: a complete scene script in the expected style.

## Step 1: Pin down the brief

Before writing code, get or assume (and say what you assumed):
- **What and how big:** the object or scene, and its real-world size in metres.
- **Style:** low-poly, realistic, stylised, game-ready (triangle budget), or print-ready (watertight).
- **Where it goes:** a new file, or an addition to their existing `.blend`. Never write into their file; build a separate scene they can append or link.
- **Blender version:** ask, or check with `blender --version`. APIs differ between 3.x, 4.x and 5.x.

## Step 2: Find a way to run Blender

Try in this order and use the first that works:
1. `blender` on the PATH, or the person's install (macOS: `/Applications/Blender.app/Contents/MacOS/Blender`; Windows: `C:\Program Files\Blender Foundation\Blender <version>\blender.exe`).
2. The `bpy` Python module: `pip install bpy` in a Python version that matches it (bpy 5.0 needs Python 3.11).
3. Neither available: write the script anyway, say clearly that it has not been run, and give the person the exact command to run it themselves.

## Step 3: Write the scene script

Save it as `<name>.py` next to the outputs. Follow the example's shape:
- Parameters at the top in capitals with units in a comment, so the person can tweak and re-run.
- Use the data API (`bpy.data`, `bmesh`) rather than `bpy.ops` where possible. Operators depend on UI context and break in background mode.
- Real-world scale in metres, origin at the base of the object, Z up.
- Named objects and materials (`Trunk`, `Bark`), never `Cube.001`.
- Materials through the Principled BSDF, looked up by input name. Check names against `references/bpy-notes.md`.
- Add your own camera and lights when composition matters; otherwise the runner frames everything automatically.

## Step 4: Run, look, fix

```bash
blender --background --factory-startup --python <skill-dir>/scripts/run_scene.py -- <name>.py <out-dir>
# or, with the bpy module:
python <skill-dir>/scripts/run_scene.py <name>.py <out-dir>
```

Options: `--samples 32` (render quality), `--size 800x600`, `--no-render` (just build and report).

Then actually check it:
1. **Errors:** fix any traceback and re-run. Do not hand over a script that failed.
2. **Look at `preview.png`.** Is it the thing they asked for? Are proportions right? Is anything floating, sunk into the ground, inside out or black?
3. **Read `report.json`.** Dimensions should match the brief in metres, triangle counts should fit the budget, every mesh should have a material.
4. Iterate until it passes. Two or three rounds is normal.

## Step 5: Hand over

Give the person:
- the scene script, `scene.blend` and `preview.png`;
- one line on what was assumed (size, style, version);
- the parameters worth tweaking;
- anything you could not verify, said plainly (for example, "not run: no Blender here").

## Boundaries

- Do not download or embed third-party models, textures or HDRIs unless the person supplies them or asks, and then note their licence.
- Do not recreate a copyrighted character or a specific product's design on request without saying so; offer an original take instead.
- A preview is a check, not a final render. Leave lighting, look development and final renders to the person unless they ask.
