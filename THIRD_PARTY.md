# Third-party material

This repo ships code (MIT) and two small data files. No downloaded models, textures, HDRIs, fonts or generated images are used:
every shape, material and light is built by the Python scripts, and the sky in scene 04 is Blender's procedural Sky Texture.

| What | Where | Source | License |
|---|---|---|---|
| MOF-5 crystal structure (CIF) | `covers/07_mof_co2_capture/data/cod_1516287_MOF5.cif` | Crystallography Open Database entry 1516287, https://www.crystallography.net/cod/1516287.html | The file header says: "All data on this site have been placed in the public domain by the contributors." |
| P2-type Na2/3(Ni1/3Mn2/3)O2 structure (CIF) | `covers/08_sodium_cathode_p2/data/cod_4002260_P2_NaNiMnO2.cif` | Crystallography Open Database entry 4002260, https://www.crystallography.net/cod/4002260.html | Public domain, same COD statement |
| Lattice constants and atom positions for scenes 01, 02, 03 | numbers typed into the scripts | COD entries 1533063, 9009008, 9008877 (entry numbers only; those files are not bundled) | Facts, public domain COD data |
| Molecule geometry (H2O2, H2O, O2) | numbers in scene 02 | textbook gas-phase values | Facts |
| Source papers of the bundled CIFs | their headers cite the original publications (MOF-5: Lock et al., entry 1516287; P2 oxide: Chemistry of Materials 2000, entry 4002260). Journal names there are bibliographic citations of the data source, not branding | | Not copied: only structure coordinates are used |
| Blender | runtime only, not bundled | https://www.blender.org | GPL (the scripts only call its Python API) |
| NumPy, Pillow | runtime dependencies | | BSD-style |
| Inter and JetBrains Mono fonts | README images only (`assets/src/common.css` loads them from Google Fonts) | | SIL Open Font License 1.1 |

Papers named in `covers/CONCEPTS.md` are cited as inspiration only. No figure, text or layout of any paper or journal cover is reproduced.
Journal names, logos and mastheads do not appear in any render.

Not included on purpose: protein structures (PDB). If you add one, PDB data is CC0, but cite the entry ID and the authors.

Licence check: both bundled CIF headers contain the COD statement quoted above. I could not reach crystallography.net from the build sandbox, so the website page itself was not re-read; check https://www.crystallography.net/cod/ before relying on this.
