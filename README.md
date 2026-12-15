<p align="center"><img src="assets/hero.png" alt="Ten science cover illustrations rendered from Python scripts, each in 14 seconds or less" width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/Blender-5.2%20%7C%205.3-e76624?style=flat-square" alt="Blender 5.2 and 5.3">
  <img src="https://img.shields.io/badge/smoke_renders-20%2F20_passing-00a888?style=flat-square" alt="smoke renders passing">
  <img src="https://img.shields.io/badge/assets-none_downloaded-338ced?style=flat-square" alt="no downloaded assets">
</p>

<h1 align="center">🔬 10 science covers, each rendered in 5 to 14 seconds<br>from a plain Python script.</h1>

<h3 align="center">Procedural Blender 5 scenes in the style of journal covers and graphical abstracts, plus a Claude Code skill to make new ones.<br>Timed on one machine at 1600 px, 64 samples, not estimated.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>⏱️ 8.6 s</h2><b>median render time</b><br><sub>5.4 s to 14.4 s, Cycles + OptiX, 1600 px long side</sub></td>
<td align="center" width="33%"><h2>🧱 914 lines</h2><b>for all 10 scenes</b><br><sub>plus 306 lines of shared helpers</sub></td>
<td align="center" width="33%"><h2>✅ 20 / 20</h2><b>tiny-render checks pass</b><br><sub>10 scenes x Blender 5.2.4 and 5.3.0</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="#-make-your-own-cover">🛠️ Make your own</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Render time, code lines and instance count for each cover" width="100%"></p>

> [!NOTE]
> These are **cover-style concepts**, made-up illustrations of scientific ideas. They are not official journal covers, carry no journal names or logos, and copy no paper figure. Papers that inspired a scene are listed with their DOI in [covers/CONCEPTS.md](covers/CONCEPTS.md).

<p align="center"><img src="assets/flow.gif" alt="A scene.py file is typed, the blender command runs, and the finished cover fades in" width="88%"></p>

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: the plain Python scene file, the only input. Right: the cover `blender -b` renders from it (low-resolution CPU test render). Regenerate with `python analysis/before_after.py --blender <path to blender>`.

## 🤔 Why

Making a "paper cover" image by hand means hours in a 3D editor. These scripts build the atoms, bonds, glass, light streaks and camera from numbers, so the picture is reproducible, diffable and changeable by editing one line. Every scene is 60 to 140 lines of Python on top of one shared helper module.

| Scene | What it shows | Real structure data |
|---|---|---|
| `01_perovskite_supercrystal` | collective emission wave in an array of CsPbBr3 nanocrystals | COD 1533063 |
| `02_ceria_nanozyme` | CeO2 particle with glowing Ce3+ vacancies and passing H2O2 | COD 9009008 |
| `03_zno_magnetic_polaron` | overlapping polarons line up Co spins in ZnO | COD 9008877 |
| `04_electrochromic_wo3` | Li+ turns a WO3 network, and a window, blue | simplified from COD 1528915 |
| `05_twisted_bilayer_graphene` | moire pattern, AA sites glow | textbook values |
| `06_magnetron_sputtering` | plasma racetrack in a vacuum chamber | none |
| `07_mof_co2_capture` | CO2 spiralling into MOF-5 | COD 1516287 (bundled) |
| `08_sodium_cathode_p2` | cracked P2 oxide plate, Na+ erupting | COD 4002260 (bundled) |
| `09_gaa_nanosheet_transistor` | exploded gate-all-around transistor | public ratios |
| `10_glassware_still_life` | lab glassware with coloured liquids | none |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="Running the smoke test and one cover from the terminal, with real output" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/blender-science-covers
cd blender-science-covers
blender -b --python covers/02_ceria_nanozyme/scene.py -- --out cover.png --samples 64 --res 1600 2120
```

You need Blender 5.2 or newer on your PATH (or the full path to the executable). Nothing else for rendering: NumPy ships with Blender. `pip install pillow` is only needed for the tests and `post_fx.py`.

| Flag | Meaning |
|---|---|
| `--out` | output PNG (default: `preview.png` next to the scene) |
| `--samples` | Cycles samples or Eevee TAA samples |
| `--res W H` | image size in pixels |
| `--engine cycles\|eevee` | default `cycles`; `eevee` is fast and only approximates glass and volumes |
| `--device cpu` | force CPU; default picks OptiX, CUDA, HIP, oneAPI or Metal if found |

Each run prints one `STATS {...}` line with render seconds, object count and instance count. `python covers/_common/post_fx.py in.png out.png` adds an optional film-style grade, bloom and grain.

## 📊 Results

Measured on 2026-12-14 with Blender 5.2.4 on Windows 11, Ryzen 9 7950X3D, RTX 4070 SUPER 12 GB. Each cover was rendered once at 1600 px on the long side, 64 samples, Cycles with OptiX and denoising. All ten finished in well under the 3-minute budget I set, so none fell back to Eevee. "Render time" is Blender's own time for the render; opening Blender and building the scene adds 1.7 to 24 s (`wall_seconds` in the JSON; the ZnO scene takes 24 s in total, the sodium cathode 30 s).

- **Median 8.6 s, range 5.4 s (ceria) to 14.4 s (glassware).** The slowest is the scene with real glass and volume liquids, not the one with the most atoms.
- **Atom count is cheap.** The ZnO scene draws 146,264 instanced spheres in 10.6 s. The glassware scene has zero instances and takes longer.
- **Small code.** 63 to 139 code lines per scene (comments and blank lines not counted).

<table><tr>
<td width="50%"><img src="renders/02_ceria_nanozyme.png" alt="Fig. 1 ceria nanozyme"><br><sub><b>Fig. 1</b> <code>02_ceria_nanozyme</code>: 25,256 instances, 5.4 s.</sub></td>
<td width="50%"><img src="renders/05_twisted_bilayer_graphene.png" alt="Fig. 2 twisted bilayer graphene"><br><sub><b>Fig. 2</b> <code>05_twisted_bilayer_graphene</code>: 92,816 instances, 9.3 s.</sub></td>
</tr><tr>
<td><img src="renders/06_magnetron_sputtering.png" alt="Fig. 3 magnetron sputtering"><br><sub><b>Fig. 3</b> <code>06_magnetron_sputtering</code>: 15 objects, 11.3 s.</sub></td>
<td><img src="renders/09_gaa_nanosheet_transistor.png" alt="Fig. 4 GAA transistor"><br><sub><b>Fig. 4</b> <code>09_gaa_nanosheet_transistor</code>: 21,526 instances, 7.6 s.</sub></td>
</tr></table>

Reproduce: `python analysis/measure.py --blender <path-to-blender> --machine "your CPU, your GPU"` rewrites [analysis/results.json](analysis/results.json) and the PNGs in `renders/`. The previews here are raw 64-sample renders, not post-processed. Check that your machine can render all scenes with `python tests/render_smoke.py --blender <path> [<path2> ...]`: it renders each scene at 256x320 with Eevee and 4 samples and fails if a PNG is missing or blank. Output of my run is in [analysis/smoke.log](analysis/smoke.log); the terminal GIF shortens the Blender paths and skips lines of that log, nothing else is edited.

## ⚙️ How it works

- **One helper module.** [covers/_common/bl_common.py](covers/_common/bl_common.py) has scene setup, a Principled material shortcut, `spheres` (geometry-node instances), `bonds`, `hulls` (octahedra and tetrahedra), `instances` with per-copy attributes, `streaks` (light tails), lights and camera.
- **One scene per folder.** `covers/NN_name/scene.py` builds everything from numbers; scenes 07 and 08 also read a CIF from their own `data/` folder with the small reader in `covers/_common/cif.py`.
- **No downloads.** Shapes, materials and lights are code. The sky in scene 04 is Blender's procedural Sky Texture. See [THIRD_PARTY.md](THIRD_PARTY.md).

## 🛠️ Make your own cover

The repo includes a Claude Code skill, [skills/science-cover/SKILL.md](skills/science-cover/SKILL.md). Copy `skills/science-cover` into `~/.claude/skills/` (or your project's `.claude/skills/`) and ask for "a cover-style concept of X". The skill walks through picking one hero and one contrast, using real structure numbers, writing the scene, smoke-testing it and registering it. You can also read it as a plain checklist without Claude.

## ⚠️ Limits

- One machine, one run per cover, so times will move by a second or two between runs; a different GPU will differ a lot. CPU-only was not timed.
- Only Blender 5.2.4 was timed. Blender 5.3.0 was checked with the tiny-render test, not benchmarked.
- The smoke test checks "renders and is not blank", not "looks good". I looked at the renders myself (a contact sheet of all ten, full-size views of several); I did not compare Eevee and Cycles output, and Eevee only approximates glass and volumes.
- Structures are simplified for readability: WO3 is drawn pseudo-cubic, amorphous or disordered parts are random illustrations, device sizes are arbitrary units. Do not use a scene as a scientific figure.
- Scenes lay out an empty band at the top in 07, 08 and 09 for a title; there is no text rendering here.
- The COD licence statement was read from the bundled file headers; I could not re-read the COD website from my build environment.

## ⭐ If this helped

Star the repo so others find it, and post your render times (machine and GPU) in an issue.

## 📄 License

MIT, (c) 2026 Cray5TP. Third-party notes in [THIRD_PARTY.md](THIRD_PARTY.md).
