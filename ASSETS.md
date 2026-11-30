# Assets and licences

| asset | origin | licence |
|---|---|---|
| Godot Engine 4.7.2 (engine and export templates in the builds) | godotengine.org / GitHub releases | MIT (third-party components: see Godot's COPYRIGHT.txt) |
| Default UI font (built into Godot) | Open Sans, shipped with Godot | SIL Open Font License 1.1 (via Godot's bundled fonts) |
| Pictures `art/*.webp` (v0.3, since v0.3.0-demo): tower build stages, quarries, haul and lift vignettes, menu background | rendered by this project in Blender 5.2.5 (Cycles) from the project's own 3D film scene (`viz3d_prototype/blender/anim_v3.py`); per-image record in `render_v03/manifest.json` | this project (the renders are our own work; Blender's GPL does not cover its output) |
| Overlays drawn in code (inset frames, captions, haul dimension line) | `scripts/site_view.gd` | this project |
| App icons (`icons/*.png`) | drawn by `tools/make_icons.py` (Pillow) | this project |
| Texts and translations (`i18n/strings.csv`) | this project; citations from `viz3d_prototype/README.md` | this project |

## What is inside the rendered pictures
Only the rendered images ship with the game (no textures, models or .blend files). The scene that made them uses:

| input | used for | source | licence |
|---|---|---|---|
| rock_boulder_dry (2k textures) | stone of the tower blocks, outcrop, boulders, rubble | https://polyhaven.com/a/rock_boulder_dry | CC0 1.0 |
| withered_grass (2k) | dry-grass ground | https://polyhaven.com/a/withered_grass | CC0 1.0 |
| dry_ground_rocks (2k) | trodden earth (platform, haul track, yard, ramp) | https://polyhaven.com/a/dry_ground_rocks | CC0 1.0 |
| bark_brown_02 (1k) | levers, sledges, rollers, yoke, timber frame, tree trunks | https://polyhaven.com/a/bark_brown_02 | CC0 1.0 |
| rough_linen (1k) | tunic weave | https://polyhaven.com/a/rough_linen | CC0 1.0 |
| hessian_230 (1k) | rope fibre, ox hide grain | https://polyhaven.com/a/hessian_230 | CC0 1.0 |
| grass_medium_01, grass_medium_02 (glTF) | grass tufts | https://polyhaven.com/a/grass_medium_01, https://polyhaven.com/a/grass_medium_02 | CC0 1.0 |
| shrub_02, shrub_04, wild_rooibos_bush (glTF) | shrubs and low plants | https://polyhaven.com/a/shrub_02, https://polyhaven.com/a/shrub_04, https://polyhaven.com/a/wild_rooibos_bush | CC0 1.0 |
| Copernicus DEM GLO-30 | terrain heights around the site | ESA / Copernicus | free licence with attribution: © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA; all rights reserved (credited on the game's Sources page and here) |
| Sky | Blender's built-in Sky Texture | Blender | part of the software |
| People, oxen, sledges, rollers, levers, stair, ramp, timber frame, rough stones, trees, villages, walls | made procedurally in `viz3d_prototype/blender/` scripts | | this project |
| Block positions, placement times, people and sledges per frame | the project's own simulation replay (MR_P10, seed 1), exported by `viz3d_prototype/blender/export_scene_data.py` | | this project |
| Positions of neighbouring nuraghi (small distant cones) | site data from Nurnet, as in the film | | positions only; no Nurnet text, images or files are redistributed |

All Poly Haven assets are CC0 1.0 (public domain, https://polyhaven.com/license): redistribution in a public repository
is allowed and no attribution is required (authors listed in `viz3d_prototype/blender/ASSETS.md` as a courtesy).
No asset with a non-redistributable licence was used. No sounds or third-party fonts were added.

## FOR SHOW in the pictures (not simulated)
Stone shapes, people and their poses, villages, fields, flocks and plants. The menu picture also shows the curtain wall
and the low outer wall of a complex nuraghe, as in the film; the in-game pictures do not (the game builds towers only).
