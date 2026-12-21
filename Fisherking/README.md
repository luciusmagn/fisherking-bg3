# The Fisherking for Baldur's Gate 3

PC design draft 0.2 · Fisherking ranks 1 to 20 · mouse and keyboard

This source kit accompanies a proposed adaptation of James Ray's Pathfinder class. Start with **docs/Fisherking.md** or the companion PDF. Open **Fisherking.html** in a desktop browser for an offline build and essence editor. It sends nothing over the network. The workbench resets when you close or reload it. Export writes a JSON snapshot for inspection. It does not import BG3 saves or resolve combat.

**This is a design kit, not an installable mod.** The XML files are partial build inputs. The Lua modules implement an executable subset of the rules, using ordinary tables. There is no game bootstrap, project metadata, compiled localisation, art, live UI binding, finished passive/ability data, or PAK. No BG3 build, multiplayer session or cap provider was available for integration tests.

## Start with the hardest decision

Load **The spear and the hound** at rank 7. Select the spear and press 1. Select the Voice and press 3. Confirm once. The spear loses two damage and the next declaration gains two. Advance the turn and move one point out of Land. Burn the free point, then take a short rest. Check that the reserve returns and the allocation stays put. The hound only becomes available when Voice binds at rank 9.

For rank 20, load **The last crossing**. The build leaves two free points, a Belt-bound Evil Eye, two Voices and a 13.5 m radius. Change the eighth veil in the Shape view, change the payload or move points from Land into attacks. Shape is a sandbox that also permits editing permanent hex picks. In-game those choices should be locked at level-up.

## Layout

- `data/*.psv` contains the authoritative pipe-delimited level table, powers and presets. IDs are stable. Keep names and English descriptions separate from IDs.
- `build.py` compiles the tables to JSON, Lua, an offline single-file prototype and an XML progression scaffold. It requires only the standard library from Python 3.9 or newer. The template is `workbench.template.html`. Edit the template, then build. The generated copy contains the catalogue.
- `lua/Court.lua` validates loadouts, handles assignment, rests, target locks, burn, Prerogative and effect-key diffs. `lua/Actions.lua` computes selected combat snapshots, capped saves and candidate Dominion outcomes. `lua/Catalogue.lua` is generated.
- `engine/` contains example native resource files. See **docs/Integration.md** before touching a project.
- `docs/Design.src` and the four tables are the editorial source. `manual.py` expands those into Markdown and PDF, including the navigation links. PDF generation uses ReportLab with Segoe UI and Times New Roman on Windows, or Open Sans and Liberation Serif on Linux.
- `tests/` includes offline regressions. Use the root of this kit as the working directory. No downloaded dependencies are required for the tests.

## Rebuild and test

```sh
python3 build.py
lua tests/test.lua
lua tests/actions.lua
lua tests/household.lua
node tests/workbench.cjs
python3 manual.py Fisherking.pdf
```

Lua 5.3 or 5.4 should suffice. The original smoke tests used the Lua 5.3 runtime in texlua. On Windows use `py -3` in place of `python3` if using the Python launcher. The Node test runs the embedded JavaScript with a minimal DOM double. It checks state transitions and generated content. Browser rendering and focus behaviour still need a real client test. The tests execute local source only.

## Rules ownership

The design uses public references listed in the book. It does not reproduce the paid manuals or contain Larian game assets. Mechanics and values are proposed conversions. Consult the owned books when reviewing the precise Voice list, kingdom effects and licensing scope with the class author. The name and method of each power matter more here than literal text equivalence.

## Changes in 0.2

For local development on Windows read START-WINDOWS.md. Royal Attendants now remain with the party, have the full radius of Blessed Land at zero essence, and use one free order per active office per turn. See page 8. The workbench simulates order costs, recall and count. The Lua model additionally tracks individual assignments, distance checks and office effects. Run `lua tests/household.lua` alongside the original tests.
