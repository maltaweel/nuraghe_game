# Build a Nuraghe (prototype v0.3.0)

A phone game for public outreach: gather builders and ox teams, choose a quarry and hauling and lifting methods
(each tagged MODEL / DEMONSTRATED / HYPOTHESIS / WHAT-IF), ask neighbouring villages for help, and finish the nuraghe
before the seasons run out. Labour numbers and the help/trust rule come from the simulation (see DESIGN.md).
Prototype.

- `DESIGN.md`: rules, game variable -> model parameter table, every number with its source or "game rule", balance.
- `ASSETS.md`: assets, licences and what is inside the rendered pictures.

**Play:** open the game's web page on a phone (or computer) and, if you like, "Add to Home Screen" to install it. No data is collected and it works offline once loaded.

**Village game (prototype v0.1.1):** [`docs/village/`](docs/village/), live at https://maltaweel.github.io/nuraghe_game/village/

## Layout
```
project.godot, main.tscn, export_presets.cfg   Godot 4 project (GL Compatibility renderer, portrait)
scripts/numbers.gd      every constant (MODEL or GAME rule), the levels and the evidence tags
scripts/sim.gd          game state, daily step, help/trust rule, strategy record
scripts/main.gd         screens and touch UI (all text through tr())
scripts/site_view.gd    the site: rendered tower stages (crossfade), quarry and haul insets, haul distance label
art/                    the pictures (WebP), rendered in Blender from the project's 3D film scene
render_v03/manifest.json  record of every picture (scene, camera, film frame / build stage, samples, device, time)
i18n/strings.csv        strings table: en, it (Italian is a draft)
icons/                  app / PWA icons
tools/                  scripts that derive the labour numbers from the simulation's config and build the strings
tools/render_v03/       the picture pipeline (make_shots.py, game_render.py for Blender, convert.py); it needs the
                        film's Blender scene from the simulation project, which is not part of this repository
tests/                  headless balance run and phone-browser tests
docs/                   the web (PWA) build served as the game's web page
```

## Changes in v0.3.0
Pictures only: every rule, number, source card, evidence tag and the strategy record are unchanged from v0.2.0.
- The site is shown with pre-rendered pictures from the project's 3D film scene (Blender, Cycles): the tower at
  its build stage (level 1: 9 stages; level 2: central tower, then the lateral towers rising), crossfading when a
  new stage is reached and never ahead of the numbers.
- Insets of the chosen quarry and haul method; the haul distance label ("200 m" / "1 km") is kept.
- Each method card shows its picture (quarries, sledge, rollers, oxen, lever, stair, earth ramp, timber frame with pulley).
- Menu: the finished complex nuraghe behind the title.
- The Sources page (EN and IT) credits the renders, the CC0 textures and plants (Poly Haven) and the Copernicus DEM terrain.
- Download: about 13 MB with gzip (the pictures add 3 MB); after the first load it works offline.

## Changes in v0.2.0
- Hauling keeps the audited island-model speed (0.27 m/s), now stated on the sledge card, About and Sources.
- Refusing a neighbour's request costs trust only with the village you refused (trust is kept per village).
- Oxen fodder is a game rule and was lowered from 2 to 1.6 kg per team per day, so a far quarry with oxen can be won with help (marked GAME RULE on the oxen card).
- The haul distance label no longer overlaps the stone pile on phones.

Details and the balance table: `DESIGN.md`.

## Build
Godot 4.7 (MIT): open `project.godot`, then Project > Export > Web (or Android). The web build in `docs/` was exported with the preset in `export_presets.cfg`.

## Credits
Site data: Nurnet. Based on an agent-based simulation of nuraghe construction (Repast4Py; Collier & Ozik 2022, WSC, doi:10.1109/WSC57314.2022.10015389). Engine: Godot (MIT).

Pictures: rendered by this project in Blender (Cycles) from its own 3D scene; the renders are the project's own work.
Textures and plants in that scene: Poly Haven (rock_boulder_dry, withered_grass, dry_ground_rocks, bark_brown_02,
rough_linen, hessian_230, grass_medium_01/02, shrub_02, shrub_04, wild_rooibos_bush), CC0 1.0
(https://polyhaven.com/license). Terrain heights: Copernicus DEM GLO-30, © DLR e.V. 2010-2014 and © Airbus Defence
and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA; all rights reserved. Only the
rendered images are distributed (no textures, models or terrain data). People, villages and walls in the pictures are
for show. Full list: `ASSETS.md`.

Prototype v0.3.0. Licence: to be set by the repository owner.
