# Fisherking outfit tools

The [twenty-one reference sheets](art/Armour) are filed by path. Each folder’s `01` sheet is the starter. The [artist’s guide](art/Armour/Fisherking-Original-Motifs.md) links to the full sheets with placement notes. Left and right refer to the wearer. All twenty-one outfits have custom tops, trousers, footwear and head accessories. The [royal wardrobe](Regalia.html) lists the sixteen sets found in the world.

| Collection | Front | Back | Packed scene |
|---|---|---|---|
| Act I | [Road](art/Road-front.png) | [Reverse](art/Road-back.png) | [Roads.blend](tools/armour/out/Roads.blend) |
| Act II | [War](art/War-front.png) | [Reverse](art/War-back.png) | [Wars.blend](tools/armour/out/Wars.blend) |
| Act III | [Court](art/Court-front.png) | [Reverse](art/Court-back.png) | [Courts.blend](tools/armour/out/Courts.blend) |

![Complete outfits in path order](art/Set-front.png)

[Backs](art/Set-back.png) · [Packed Blender preview](tools/armour/out/Sets.blend) · [Fitting and tailoring code](Wardrobe/model.py) · [Trousers, footwear and headwear](Wardrobe/Equipment.py)

## One sheet per outfit

Each outfit has its own 4096 × 4096 texture sheet, shared by its coat, trousers, footwear and headpiece. Every panel is laid flat at its measured size, so the weave has one scale across the outfit and a cuff no longer receives the same square of cloth as a skirt. On the fitted meshes the median face used to stretch its texels 1.7 to 3.7 times, depending on the item. On the reference body it is now about 1.05 times, and about 1.3 times on the other body types, which share the reference layout.

| Step | Script | Writes under `tools/armour/out/sheets` |
|---|---|---|
| Turn round the panels the tailor wound facing in | [Outward.py](Wardrobe/Outward.py) | the freshly tailored GLB files, in place |
| Measure how much open sky each vertex sees, in front and behind | [Shade.py](Wardrobe/Shade.py), run in Blender | `<Title>.sky.npz` |
| Flatten the panels and pack them | [Layout.py](Wardrobe/Layout.py) | `<Title>.json` and `<Title>.npz` |
| Move every fitted model onto its sheet, convert it and rebuild the cloth links | [Reweave.py](Wardrobe/Reweave.py) | the GLB and GR2 files, in place |
| Paint colour, relief, roughness, occlusion and the dye mask | [Sheet.py](Wardrobe/Sheet.py) | `FK_<Title>_BM.png` and three more |
| Compress for the game | [Press.py](Wardrobe/Press.py) | `FK_<Title>_BM.dds` and three more |

[Looks.py](Wardrobe/Looks.py) says what each swatch is made of on each outfit: the kind of cloth or hide, its colour, the thread and how its edges are finished. Change a material there, then run `Sheet.py <Title>` and `Press.py <Title>`. [Fabric.py](Wardrobe/Fabric.py) holds the recipes. They work in millimetres on the flattened panel, so a hem, a row of stitches or a seam follows the real edge of the cloth at a fixed distance.

The game draws one side of every face, and the tailor's own previews draw both. A panel wound facing in therefore looks right in the previews and is missing in the game. The brass scales and the horn of the First Call, the gilt shoulder plates of the War Cry, the crest plates of four crowns, the buds on the Thorn Guard's bough and the gold centres of the wreath flowers were lost this way. [Outward.json](Wardrobe/Outward.json) lists 584 such panels on 13 outfits, and `Outward.py` reverses them on every body and level of detail. It recognises a panel by its place in the tailor's output and by which way its cells run, so a second run changes nothing and a panel corrected in the tailor's code is left alone. The list came from looking at each reference fit along 26 directions and counting which side of every triangle is met first: `blender -b --factory-startup --python Wardrobe/Outward.py -- --watch`, then `python Wardrobe/Outward.py --decide`. Both need freshly tailored models and the sky measured by `Shade.py`. After `Outward.py` has turned panels on an outfit whose sheet is already laid out, `python Wardrobe/Layout.py --mend <Title>` mirrors them back in their places and gives each its full room.

The tailor still writes texture coordinates into the sixteen shared swatches. Run `Wardrobe/Outward.py` and then `Wardrobe/Reweave.py` once after any refit and before `Build.ps1`. It skips models it has already moved, and `items.py` refuses to package one that it has not. Moving changes texture coordinates and tangents only. Positions, weights and vertex order stay as fitted, and Reweave checks that each rebuilt set of cloth links equals the previous one.

After a change to the cut of a garment, start from freshly tailored models and run all six steps for that outfit. `Layout.py` needs the tailor's coordinates and stops if the reference model has already been moved. Beads, single stitches and end caps keep their old coordinates inside a 1024-pixel copy of the shared swatches in the corner of each sheet, so `textiles.py` still supplies those PNG maps.

The colour map is stored as sRGB and every dye tint in `items.py` is white, so the game shows a sheet as painted and as the previews render it. The shared swatches were compressed as if their PNG files held linear light. That lifted the darks and about halved the contrast of the painted shading, and the tints were dark greys chosen to bring the brightness back down. Check the first build in character creation. To darken or warm one class of material, lower its tint.

The painted PNG maps are not kept in the repository. `Sheet.py` rebuilds one outfit in a few minutes, and the previews need them. Each run needs about 3 GB of memory.

## Outfits cut from their own concept sheet

The fifteen later outfits were all drawn by one pattern in [Vestments.py](Wardrobe/Vestments.py) and the five starters by one in [model.py](Wardrobe/model.py): sleeves, a wrapped torso, skirt tabs and a mantle, varied by tables of numbers. Trousers, boots and headpieces came from one pattern each in [Equipment.py](Wardrobe/Equipment.py) and [Finery.py](Wardrobe/Finery.py). None was cut from its sheet, so the silhouettes, layers and whole garments differed from the concept art. Each outfit is being cut again on its own: its upper garment, its trousers, its footwear and its headpiece. Nothing is shared between sets except the fitting tools.

| Outfit | Pattern | Neck | Footwear hides |
|---|---|---|---|
| The Hedgewalker | [Hedge.py](Wardrobe/Hedge.py) | open | feet, shins and the trouser legs inside |
| The May Revel | [Revel.py](Wardrobe/Revel.py) | open | the feet only |
| The Coppicer | [Copse.py](Wardrobe/Copse.py) | open | feet, shins and the trouser legs inside |
| The Thorn Guard | [Thorn.py](Wardrobe/Thorn.py) | open | feet, shins and the trouser legs inside |
| The First Call | [Call.py](Wardrobe/Call.py) | open | feet, shins and the trouser legs inside |
| The Turnkey | [Turnkey.py](Wardrobe/Turnkey.py) | open | feet, shins and the trouser legs inside |
| The Whisper | [Whisper.py](Wardrobe/Whisper.py) | open | feet, shins and the trouser legs inside |
| The Living Court | [Court.py](Wardrobe/Court.py) | open | the feet only |
| The War Cry | [Cry.py](Wardrobe/Cry.py) | open | feet, shins and the trouser legs inside |
| The Watch | [Watch.py](Wardrobe/Watch.py) | open | the feet only |
| The Murmur | [Murmur.py](Wardrobe/Murmur.py) | open | feet, shins and the trouser legs inside |
| The Ferryman | [Ferry.py](Wardrobe/Ferry.py) | open | feet, shins and the trouser legs inside |
| The Ranks | [Ranks.py](Wardrobe/Ranks.py) | open | feet, shins and the trouser legs inside |
| The Fordkeeper | [Ford.py](Wardrobe/Ford.py) | open | feet, shins and the trouser legs inside |

[Cuts.py](Wardrobe/Cuts.py) lists the outfits that have their own pattern. `cuts` builds the upper garment in place of the shared one, for a starter as well. `trousers` draws the trousers on the measured legs and `shoes` the footwear round the measured feet; only the line that a tall boot hides on the trousers is still common. `heads` builds the headpiece on its band.

[Masks.py](Wardrobe/Masks.py) says which skin each outfit hides. The game does not draw hidden skin, so whatever is hidden must lie under cloth. An outfit with an open neckline is listed in `bare` and leaves the top of the chest to be drawn. An outfit whose shoes end at the ankle is listed in `low` and hides only the feet. `items.py` reads the file when the mod is built.

[Drape.py](Wardrobe/Drape.py) holds the tools a pattern uses:

* `Envelope` is the body and whatever lies on it so far, as points with outward normals. A loose piece such as a basket or a mantle is drawn where it looks right, then `clear` moves it out until it is a set distance from everything beneath. `settle` smooths a grid and clears it again.
* `hull` and `reach` give the shape that bridges the chest and the tops of the arms, for anything that sits on the shoulders.
* `table`, `sheet` and `slab` sample and draw a panel; a slab has a back and turned edges, for felt and strap leather. `sampler` and `normals` turn a drawn panel into something to lay other things on.
* `Neck` cuts an open neckline. `floor(a)` is the lowest the edge of the cloth may come at each angle on this body without uncovering skin that the outfit hides. `vee` gives a V as deep as the body allows; it closes at the two farthest levels of detail. `finish` clears the root of the neck and adds the lip that runs in to the skin. A pattern with an open neck does not call `g.neckband`.
* `Leg` and `Foot` measure the legs and feet. `Leg.at(side, angle, y, ease)` is a point round a leg and `Leg.cloth` draws each leg as a front and a back panel with a separate seat, which keeps the sheet from being stretched. `Foot.section(f)` is the foot's cross-section along its length.
* `couch` lays a cord along a path on a panel and is how embroidery is worked: a design drawn this way does not bend with the sheet. `blanket` whips an edge with uneven hand stitches. `turnup` gives a hem its under side.
* `group` marks what is drawn as fitted (0), hanging from the waist (1), hanging from the shoulders (2) or fitted and worn over the mantle (3). Groups 1 and 2 follow the simulated skirt and mantle, which the pattern supplies as `g.skirt` and `g.mantle`. [CheckMantles.py](Wardrobe/CheckMantles.py) compares the mantle with the coat beneath it and leaves group 3 out.
* `outward` winds a piece so that it faces away from a given point.

The game draws one side of every face. Check each new piece with `Outward.py --watch` and `--decide`; they should find nothing. Three things have left holes that the previews did not show, because they draw both sides. A lining that faces inwards must lie deeper than every fold of the cloth in front of it. A hem turned up at a slope of its own comes out through pleats steeper than it is, so use `turnup`. A leaf or petal drawn on one side is gone when seen from the other, so draw both sides wherever the far one can be seen.

A pattern has to set `g.after_sleeves`, and `g.tucked` and `g.band_range` if the outfit has a sash, because the fitting checks read them. With a closed collar it calls `g.neckband` once. With an open neck [CheckNeck.py](Wardrobe/CheckNeck.py) looks instead for hidden skin that shows in the opening, on every body and level of detail; `FitAudit.py` calls it.

An outfit listed in `Looks.OWN` takes nothing from the shared swatches. Its beads, stitches and caps are painted in the plain colour of their own material, in a quarter of the sheet's corner for each of the four items. Each of the sixteen swatches means one material of that outfit, named at the top of its pattern and described in its block of [Looks.py](Wardrobe/Looks.py). Options added for these outfits: `vine` embroiders a fern scroll along the free edges of a cloth, `ferns` works ferns in rows up a cloth, the `wicker` kind paints woven rods and `plait` plaited rush with `tones` and a `gap` colour, and `share` gives plain pieces less room on the sheet.

To work on one outfit, sketch it on its reference body first, then run the whole chain:

```powershell
$python = "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
& $python Wardrobe/Refit.py Hedgewalker --draft --isolate
& $python Wardrobe/Refit.py Hedgewalker
& $python Wardrobe/MakeRegalia.py Hedgewalker --accessories --all --force
& $python Wardrobe/CheckPins.py
./Open-Blender.cmd -b --factory-startup --python Wardrobe/Shade.py -- Hedgewalker
./Open-Blender.cmd -b --factory-startup --python Wardrobe/Outward.py -- --watch Hedgewalker
& $python Wardrobe/Outward.py --decide Hedgewalker
& $python Wardrobe/Layout.py Hedgewalker
& $python Wardrobe/Reweave.py Hedgewalker
& $python Wardrobe/Sheet.py Hedgewalker
& $python Wardrobe/Press.py Hedgewalker
```

A starter is tailored by its path instead: `Wardrobe/Refit.py May` for the Coppicer, then `Wardrobe/Equipment.py`, which makes the trousers, boots and headpieces of all five starters.

Keep the full-detail upper garment under about 93,000 triangles and every mesh under 65,535 vertices. The largest garment tested in the game has 95,368 triangles. None of the outfits cut again since the Hedgewalker's first cut has been seen in the game yet: their open necklines and low shoes rest on `Masks.py`, which is new.

## The Tattered Noble and the Thorn Guard

The [Wayfarer reference](art/Armour/Wayfarer/The%20Tattered%20Noble.jpg) shows three separate items. The coat includes its trousers. Compare the [front](art/Noble-front.png), [back](art/Noble-back.png) and [detail](art/Tailoring/TatteredNoble.png). The scarf, hood edge, tattered layers and overcoat are built in [Noble.py](Wardrobe/Noble.py). Keep the hood on its head bone.

Run `Wardrobe/textiles.py --noble`, `Wardrobe/Refit.py TatteredNoble`, `Wardrobe/MakeRegalia.py TatteredNoble --accessories --all --force` and `Wardrobe/CheckHood.py` with the project Python. Render using `./Open-Blender.cmd -b -t 5 --python-exit-code 1 --python Wardrobe/show.py -- --sets --Noble --front`. Substitute `--rear`, `--detail` or `--icons`.

The Thorn Guard is cut in [Thorn.py](Wardrobe/Thorn.py) now, like the other outfits in the table above: its cloak is a cloth with a fern worked down the middle and oak leaves, drawn on both sides, shingled over the rest. [Oak.py](Wardrobe/Oak.py) and the Thorn Guard's parts of [Battle.py](Wardrobe/Battle.py) built its earlier train and are no longer used for it. Use `--sets --War --rear --oak` in the preview script to inspect the cloak from behind.

## Open Blender

The [fitting room](Fitting.html) links to the twenty close-ups. The [travel patterns](Wardrobe/Road.py) include the folded cowl, ledger, key, leshy and dished shoulder scales. The [formal patterns](Wardrobe/CourtDress.py) cut the sleeves, stoles and overskirts. The skirt simulation follows the underdress, including the waist gathers.

Use `Wardrobe/Refit.py Fordkeeper Whisper FirstCall Hedgewalker Turnkey --draft --isolate` with the project Python to sketch a set in `tools/armour/out/sketch`. Pass `--sets --Road --draft --isolate` to `Wardrobe/show.py` through Blender. This keeps preview geometry separate from the conversion inputs. After a full export, `./Wardrobe/RefreshViews.ps1 -Only Road -TopsOnly` rebuilds the five coat icons, two outfit views and five close-ups. The other collection names are `Court` and `War`.

Double-click [Open-Wardrobe.cmd](Open-Wardrobe.cmd) to inspect the five garments together. In the 3D viewport press **Numpad 0** for the front camera. Press **Z** and choose **Material Preview** for the textures. Save a separate copy before editing. The build regenerates the preview from the fitting code.

Double-click [Open-Blender.cmd](Open-Blender.cmd) in the Fisherking folder. It starts the project’s portable Blender with the local .NET runtime available to the model converter. Its preferences live in the Blender folder. Moving the project will require updating **Divine Path** in the add-on preferences.

| Component | Purpose |
|---|---|
| [Blender 4.5.18 LTS](https://download.blender.org/release/Blender4.5/) | Meshes, UVs, sculpting, materials and animation weights |
| [Norbyte’s Blender add-on 3.0.0](https://github.com/Norbyte/dos2de_collada_exporter/tree/f049a5a11b6462350971053cdcb9884b8e852e02) | GR2 through either glTF or Collada, configured for the local Divine executable |
| [LSLib](https://github.com/Norbyte/lslib) | Model conversion, resources and packaging through `tools/Packed/Tools/Divine.exe` |
| [Microsoft Texconv](https://github.com/microsoft/DirectXTex/wiki/Texconv) | DDS texture compression and mipmaps through `tools/armour/texconv.exe` |

## Repeat the local test

After exporting all the upper garments, run `Wardrobe/CheckSash.py` with the project Python. It reads the 112 comparisons of the tucked shirt and sash. Finish exports before running `Build.ps1`. Its verification step compares all packed cloth mappings against the current files on disk.

Run these commands from the Fisherking directory in PowerShell.

```powershell
.\Open-Blender.cmd -b --python-exit-code 1 --python tools/armour/CheckTools.py -- gltf
.\Open-Blender.cmd -b --python-exit-code 1 --python tools/armour/CheckTools.py -- collada
```

Both routes exported a synthetic rigged mesh to GR2 and read it back with the expected world bounds, a UV layer, two named bones, armature modifier and vertex weights. Texconv produced BC7 sRGB and BC5 DDS test files with five mip levels. The test only writes under `tools/armour/smoke`. It does not open BG3 or change a save.

## Rebuild locally

To rebuild the fitted coats, veil and revised circlets while keeping the existing trousers and boots, run the commands below with BG3 closed. The local [fitting comparison](Fitting.html) puts the original concept sheets beside each outfit and lets you compare the silhouettes before and after the refit.

```powershell
$python = "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
& $python Wardrobe/textiles.py
& $python Wardrobe/textiles.py --regalia
& $python Wardrobe/Refit.py
& $python Wardrobe/HeadFittings.py
& $python Wardrobe/CheckVeil.py
& $python Wardrobe/CheckShoulders.py
& $python Wardrobe/CheckMantles.py
& $python Wardrobe/PoseAudit.py --all
& $python Wardrobe/CheckPins.py
& $python Wardrobe/FitAudit.py build/c6f8bb21-0722-4795-a133-010d3cea0821/check
& $python Wardrobe/Outward.py
& $python Wardrobe/Reweave.py
& $python Wardrobe/Sheet.py
& $python Wardrobe/Press.py
./Wardrobe/RefreshViews.ps1
./Build.ps1
& $python Wardrobe/CheckModels.py
& $python CheckEvidence.py
```

[Tailor.py](Wardrobe/Tailor.py) takes horizontal sections through the chest and cross sections along the arm. The inner and outer faces of each collar meet at a rolled edge. A strip turns under the bottom of the collar into the shirt. [FitAudit.py](Wardrobe/FitAudit.py) checks seam positions, facing direction and thickness at all five detail levels. Omit its build argument to check the seams without comparing to the previous version.

[Battle.py](Wardrobe/Battle.py) cuts the five cuirasses, skirt strips and hip panels. [Vestments.py](Wardrobe/Vestments.py) samples the back of the assembled armour and uses the resulting depth map to shape the cloak and its simulation surface. [CheckMantles.py](Wardrobe/CheckMantles.py) measures the overlap in the central back region. The Last Word has separate hip tails, so the script checks that the left and right sides remain separate on both the visible and simulation meshes. Use `-Regalia -TopsOnly` with `RefreshViews.ps1` to refresh only the later sets and their coat icons.

[Yoke.py](Wardrobe/Yoke.py) adjusts the shoulders before calculating normals and skin weights. It preserves the neckband and compensates for long edges on the simplified meshes. [CheckShoulders.py](Wardrobe/CheckShoulders.py) measures both sides at every detail level using a finer grid. [PoseAudit.py](Wardrobe/PoseAudit.py) uses the exported weights to compare the arm and sleeve at three angles. Its output lists the number of shoulders checked, the number with intersections and the tightest fit per garment. Check points outside a short sleeve separately from points where the skin is above the fabric.

[Insignia.py](Wardrobe/Insignia.py) shapes the chased cup and sets its height above the finished coat. [CheckPins.py](Wardrobe/CheckPins.py) checks for exposed fabric through the metal from the front of the pin and tests that its vertices share one set of bone weights. These checks cover rest poses. Check the idle animation at portrait distance after each change.

The project already has the tools, unpacked game data and 14 rig references. To regenerate missing body references, run `./Wardrobe/Prepare.ps1` on this machine with PowerShell 7. It reads Models.pak and keeps extracted game data under tools. Keep references local.

The starter seals use [Woven.py](Wardrobe/Woven.py) to lay ochre stitches on each jacket. [Prints.py](Wardrobe/Prints.py) sets colour, relief and dye channels for the printed sections of the atlas. The angular weave, scarves and capes have separate UV regions in the last swatch. Leave the centre clear for pearls and petals. The 14 metal clasp designs use shared skin weights, and The High Justice uses four judicial tablets. CheckPins also checks that the 70 starter seals are on the wearer's left and that no extra clasp has been added to the judicial chain.

Run `./Wardrobe/RefreshViews.ps1 -Starters` to refresh only the first five sets. [Closeup.py](Wardrobe/Closeup.py) uses the packed Sets.blend preview to frame the embroidered seals and three head accessories.

```powershell
$python = "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
& $python Wardrobe/textiles.py
& $python Wardrobe/textiles.py --regalia
& $python Wardrobe/Refit.py
./Wardrobe/Equip.ps1 -Render
& $python Wardrobe/MakeRegalia.py --accessories --all --force
& $python Wardrobe/Outward.py
& $python Wardrobe/Reweave.py
& $python Wardrobe/Sheet.py
& $python Wardrobe/Press.py
./Wardrobe/ShowRegalia.ps1 -Accessories
./Wardrobe/RefreshViews.ps1
./Build.ps1
& "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe" Wardrobe/CheckModels.py
```

Bake.ps1 rebuilds the first fabric maps, fits all 70 starter tunics and renders their icons and Blender preview. Equip.ps1 fits the 210 other starter models. MakeRegalia.py generates the remaining 896 models including the new travel set from [Vestments.py](Wardrobe/Vestments.py) and [Finery.py](Wardrobe/Finery.py). Save edits to the preview scenes separately before running the commands. Build.ps1 packages the mod and checks an extracted copy. CheckModels.py reimports all 1,176 models and checks bone positions, geometry bounds, weights and triangle counts. Identical conversions with identical sources and validation code can reuse their import reports. Installation is separate.

The skirt and train share a hidden simulation mesh with two disconnected panels. Keep the high-detail model close to the starter meshes in size. The first dense export passed conversion but crashed BG3 when viewed in Examine. Its replacement keeps the thread patterns, uses fewer triangles around fine trim and drives both panels with 333 simulation points at the closest distance. After a substantial change, test the actual character in Examine as well as walking at full zoom.

[Heirlooms.py](Wardrobe/Heirlooms.py) defines prices, item names, text, effects and world sources. [Lookbook.py](Lookbook.py) renders these records in the guide. The gear uses the game's [treasure table format](https://bg3.wiki/wiki/Modding:Items#TreasureTable) and merges three guaranteed drops into each designated source. The local level index lives in `tools/loot/list.json`. CheckEvidence.py compares it with the loot entries and the two recorded test runs.

* [model.py](Wardrobe/model.py) constructs surfaces, UVs and trims. The local body references provide dimensions, bind poses and bone influences. A model must expose `Dummy_Root` as its internal model name. The mesh name and resource name are separate.
* [textiles.py](Wardrobe/textiles.py) generates 16 fabric and trim swatches per collection. The tailor's texture coordinates point into them, and a small copy sits in the corner of every outfit sheet for beads, stitches and caps. The panels themselves are painted by [Sheet.py](Wardrobe/Sheet.py), which uses the same seams, creases and needle holes to calculate colour, roughness, occlusion and surface normals. The shader receives the horizontal normal in alpha and the vertical normal in green.
* [show.py](Wardrobe/show.py) sets up the Blender preview and inventory renders. The arm wraps on The Ranks appear separately until equipped. [Detail.py](Wardrobe/Detail.py) renders five close views from the packed front scene. To refresh just these views, use `./Open-Blender.cmd -b tools/armour/out/Court.blend --python-exit-code 1 --python Wardrobe/Detail.py`.
* [Distance.py](Wardrobe/Distance.py) exports five levels of detail per body fit. The distance thresholds are 7.5, 13, 25 and 41 metres. The three nearest levels each have a separate, hidden simulation surface. Two rings anchor the waist. The red vertex channel allows progressively more movement towards the hem. The Murmur has an extra panel for the scarf tail. The two farthest levels use skeletal animation alone.
* [Cloth.py](Wardrobe/Cloth.py) rebuilds the cloth bindings from each exported GR2. Changing vertex order can invalidate those links. Regenerate the bindings and check the package after any edit to a mesh or its weights. See [Nico’s cloth mapping code](https://github.com/nicoco007/lslib/blob/add-cloth-proxy-mapping-utils/LSLib/Granny/ClothUtils.cs) and [the BG3 mesh export notes](https://bg3.wiki/wiki/Modding:Creating_and_Exporting_Meshes_in_Blender).
* [items.py](Wardrobe/items.py) assigns each path a starting equipment list and each body key four custom models. It registers the visible models, cloth surfaces and their bindings, the base colour, normal, packed material and dye maps, and the colour parameters. The packed material map carries metalness, roughness and ambient occlusion in red, green and blue respectively. The shader uses these values to control reflections and shading.
* [Equipment.py](Wardrobe/Equipment.py) measures the leg and foot on each fitted skeleton. A green vertex value of 20 marks the section of each trouser leg beneath the boots. Headpieces follow Head_M and use the Never Hide Hair tag. The brow dimensions and nose clearances are in millimetres. See [Larian’s equipment guidance](https://docs.baldursgate3.game/Adding_Armour) and the [vertex mask table](https://bg3.wiki/wiki/Modding:VertexColorMaskSlots).

## Fitting checks

The circlet export in `Equipment.py` starts with Head_M, follows the ancestor chain and sets the LSLib rigid flag. The earlier full body skeleton with a single weighted head joint left the face covering stationary during idle poses. The revised veil followed head movement on High Elf and Black Dragonborn in character creation. It is rigid and does not deform with lip movements. Dialogue remains untested. Run `Wardrobe/CheckVeil.py` after fitting to check the folded underside and central panel on 101 neutral heads and the fronts of the four other headpieces on 11 Dragonborn heads.

To check the packed scene and render the four reduced levels of detail, run `./Open-Blender.cmd -b tools/armour/out/Sets.blend --python-exit-code 1 --python Wardrobe/DistancePreview.py`. The output is [level 1](tools/armour/out/Range1.png), [level 2](tools/armour/out/Range2.png), [level 3](tools/armour/out/Range3.png) and [level 4](tools/armour/out/Range4.png). These previews use a fixed camera to make the changes easy to see. The game also applies distance scaling, vertex masks, tints and cloth simulation.

Keep the two sides of the trouser cut separate. Each triangle must have either three green values of 20 or three zeros. A triangle that crosses the boundary stretches from the boot cuff to the floor in character creation. The model check tests this after conversion at every detail level.

Use the character creator to switch paths, rotate the character and compare all body types against the front and back renders. Check the underarms, cuffs, waist, neck, the veil’s clearance over the nose and the opening of each boot. In a separate playtest, check the icon, examine text, equipping and removing the item, crouching, sitting, casting, cutscenes, distance and glove or boot overlap. Retest after changing the skeleton, export settings or shader.

See [Larian’s armour guide](https://docs.baldursgate3.game/Adding_Armour) and the [texture map reference](https://bg3.wiki/wiki/Modding:Armor/Clothing_Texture_Maps).

After testing, update COURT-TESTS.md and run `PackagePlaytest.py` with the project Python. It matches the package to the model report and verifies the contents before replacing the local ZIP. The zip excludes the concept sheets and local game references.

## Optional new-game movie skip

This laptop uses clintmich’s [Splash Screen and New Game Videos Be Gone v1.1](https://www.nexusmods.com/baldursgate3/mods/295). Each of the two new-game movies and the Larian logo is replaced with a one-second video. The playable Nautiloid remains available. With BG3 closed, run [Skip](Skip-New-Game-Movies.cmd) or [Restore](Restore-New-Game-Movies.cmd). These shortcuts apply to the whole game and leave the mod list alone. The Fisherking ZIP excludes the videos and shortcuts.

`NewGameMovies.ps1` installs the three files from the extracted download in `backup/Movies-295-1.1` and records their creation times in `backup/new-game-movies.json`. Restore checks the paths, creation times and SHA-256 hashes before removing them. The original game archives remain intact. Installation, removal and reinstallation passed on the Steam installation. All three installed files matched the download. Two fresh campaigns skipped both long movies automatically. The short in-engine pod animation still plays.
