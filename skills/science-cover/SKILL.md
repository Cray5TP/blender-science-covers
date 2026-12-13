---
name: science-cover
description: Build a new journal-cover style or graphical-abstract science illustration as a procedural Blender 5.x script (atoms, bonds, coordination polyhedra, glowing streaks, glassware) using the shared helpers in covers/_common/bl_common.py. Use when the user wants a cover-style concept render of a materials, chemistry, physics or biology idea, or asks for a new scene next to the existing ones in this repo.
---

# science-cover

Turn one scientific idea into one procedural Blender scene that renders from the command line. No downloaded assets.

## Before you start

1. Look at two finished scenes first: `covers/02_ceria_nanozyme/scene.py` (atoms + molecules + streaks) and `covers/09_gaa_nanosheet_transistor/scene.py` (device boxes + exploded layers + streaks). Copy the one closest to your idea.
2. Read `covers/_common/bl_common.py` (about 350 lines). Everything below is a function in it.
3. Find the Blender binary: `blender` on PATH or the full path to `blender.exe`. Needs Blender 5.2 or newer.

## Steps

1. **One idea, one hero.** Write the idea in one sentence ("overlapping electron clouds make a path through a disordered oxide"). Pick ONE hero object and one visual contrast (ordered/disordered, before/after, left/right).
2. **Use real numbers where they exist.** Lattice constants, bond lengths and angles come from a public source (COD entries are public domain; textbook values are fine). Put the source in the scene header and in `covers/CONCEPTS.md`. If the geometry is invented, say "illustration only".
3. **Create `covers/NN_short_name/scene.py`.** Start from this skeleton:

   ```python
   import os, sys, math
   import numpy as np
   sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_common"))
   import bpy
   import bl_common as C

   args = C.parse_args(res=(800, 1060), samples=48)      # default size and samples; --out/--samples/--res/--engine override
   sc = C.setup(args, bg=(0.003, 0.004, 0.010))          # dark background makes emission read as light
   # ... build geometry with C.spheres / C.bonds / C.hulls / C.instances / C.streaks / C.rounded_box ...
   C.area("key", (-6, -5, 6), (0, 0, 0), 500, (0.8, 0.85, 1.0), 4)
   C.camera((0, -10, 3), (0, 0, 0), 40, focus=(0, 0, 0), fstop=2.8)
   C.render(args.out)                                    # prints one STATS line with seconds and object counts
   ```

4. **Pick the helper for the job.**
   - Thousands of atoms: `C.spheres(name, points, radius, material)`. It uses geometry-node instances, so 25,000 atoms stay light.
   - Per-copy glow (a wavefront, "AA sites"): `C.instances(name, points, proto, attrs={"glow": array})` plus `C.inst_attr(node_tree, "glow")` in the material.
   - Bonds: `C.bonds(name, pairs, radius, material)`. Octahedra and tetrahedra: `C.hulls(name, vertex_groups, material)`.
   - Moving particles and beams: `C.streaks(name, [(head, direction, length, radius)], C.glow_mat(...))`.
   - Neighbour search: hash points into a grid of cells (see `03_zno_magnetic_polaron`), never an N x N loop above a few thousand points.
5. **Keep the frame readable.** One hero in focus (set `focus=`), dark ground, 2 to 3 lights with different colours, a rim light behind. If a title will go on top, keep the top 23% free (see `07_mof_co2_capture`, `TOPY`).
6. **Smoke test, then look.**

   ```sh
   blender -b --factory-startup --python covers/NN_short_name/scene.py -- --out /tmp/t.png --samples 8 --res 400 530 --engine eevee
   ```

   Open the PNG. Then render a real one with Cycles (`--samples 64 --res 1600 2120`). Check for overlapping atoms, a flat grey look (add emission or a rim light), noise in dark areas (more samples or fewer glossy bounces).
7. **Register it.** Add a row to `covers/CONCEPTS.md` and, if the idea comes from a paper, its DOI. Run `python tests/render_smoke.py --blender <path>`; the new scene must pass. Run `python analysis/measure.py --blender <path>` to add its render time to `analysis/results.json`.

## Rules for this repo

- Comments in English, no absolute paths, no environment-variable knobs: use `parse_args` flags.
- Only procedural geometry or public-domain data files stored next to the scene (`data/`). Do not download models, HDRIs or textures.
- No journal names, logos, mastheads or copied paper figures. Call it a "cover-style concept".
- Do not include real protein structures without the entry ID and a licence check, and do not include anyone's unpublished work.
- State the scale (`1 = 1 nm`) in the scene header.

## Common failures

- `KeyError` on a shader input name: use Blender 5.x input names (see `C.pmat`).
- Scene looks black: emission strength too low for the exposure, or the key light aims away from the hero. Increase energy by 10x steps.
- Eevee only approximates glass and volumes, so a passing Eevee smoke test says nothing about the look. Judge the look in Cycles.
