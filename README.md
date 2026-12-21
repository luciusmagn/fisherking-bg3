# Fisherking for Baldur’s Gate 3

![Fisherking crown over the water](art/mod_publish_logo.png)

A travelling sovereign whose realm takes root wherever they stand. Choose Wayfarer, Enthraller, Voice of the Ruler, May King or Warden. Shape veils, invest essence and call a royal court to your side.

The current playtest includes 21 outfits fitted to 14 body types and 260 dialogue choices across 228 conversations. See [the playtest report](COURT-TESTS.md) for what was checked in game, what was checked by script and what remains untested.

## Play

1. Download either [Fisherking.pak](Fisherking.pak) or the [playtest ZIP](release/Fisherking-Court-Playtest.zip) with the same package, guides and evidence. Use the download button on the file page. Extract the ZIP if you chose it.
2. Install [BG3 Script Extender](https://github.com/Norbyte/bg3se/releases/tag/v33) for Windows. Put `Fisherking.pak` in `%LOCALAPPDATA%\Larian Studios\Baldur's Gate 3\Mods`.
3. Enable Fisherking in the in-game Mod Manager. **Disable Traders Drop All Loot 1.0.0.11** before playing. It caused crashes when attendants disappeared during testing. The level 13–20 progression requires UnlockLevelCurve for Patch 8.
4. Start a new custom character and select Fisherking. Read [The travelling court](COURT.md) for starting abilities, equipment, compatibility and credits.

Open the downloaded HTML guides locally. [Veilbook](Veilbook.html) covers powers, [Regalia](Regalia.html) covers equipment and [The Fisherking’s Voice](RoyalVoice.html) covers dialogue by chapter.

## Project map

| Area | Where to start |
|---|---|
| Class and rules | [Source kit](Fisherking/README.md), [data](Fisherking/data), [generator](forge.py), [Script Extender runtime](runtime) |
| Dialogue | [Original lines](Dialogue/lines.json), [conversation integration](Dialogue/Voice.py), [class comparison](evidence/vanilla-choices.json) |
| Visual design | [Concept sheets and motif notes](art/Armour/Fisherking-Original-Motifs.md), [icons and cover](art), [icon generator](Iconography.py) |
| Equipment | [Modelling guide](ARMOUR-TOOLS.md), [tailoring scripts](Wardrobe), [materials of each outfit](Wardrobe/Looks.py), [items and locations](Wardrobe/Heirlooms.py), [meshes, scenes and maps](tools/armour/out) |
| Builds and QA | [Build](Build.ps1), [validation](Verify.py), [test records](evidence), [packaging](PackagePlaytest.py) |

![The five starter sets](art/Set-front.png)

## Check out the project

Git LFS stores the six packed Blender scenes, PAK and ZIP. To get all files with Git LFS installed, run the following in PowerShell.

```powershell
git lfs install
git clone git@github.com:luciusmagn/fisherking-bg3.git
Set-Location fisherking-bg3
git lfs pull
git lfs fsck
Get-FileHash -Algorithm SHA256 -LiteralPath Fisherking.pak
```

The tested PAK has SHA-256 `e2e76daf3b76df9eecc5e684baef8fc2d7153fc7c0cd5e17636a7b61f49faa82`. The playtest ZIP includes a checksum list for its contents.

Run `python CheckSnapshot.py` with Python 3.11 or newer to compare the checkout with the playtest ZIP, verify each exported model against its recorded hash and compare the dialogue choices. This check needs no game installation. It will report differences if you have edited the playtest files.

## Build on Windows

The checked-in meshes and texture maps let the packager reuse the current fits. A fresh build also needs local programs and data from an installed copy of BG3. These inputs live outside version control.

| Input | Expected location or version |
|---|---|
| PowerShell and Python | PowerShell 7 and Python 3.12 with Pillow, NumPy and Lupa. Some wardrobe helpers look for the local Python path shown in [the modelling guide](ARMOUR-TOOLS.md). |
| [LSLib](https://github.com/Norbyte/lslib) and .NET 8 | `tools/Packed/Tools/Divine.exe` and `tools/dotnet` |
| Equipment and class templates | `tools/roots.lsx` and the extracted `tools/Shared/Public` tree |
| Dialogue | `tools/dialog/bard.lsx` and the installed game’s compiled conversations under `tools/dialog/Mods`, preserving the paths in [lines.json](Dialogue/lines.json) |
| Verification | Shared stats and class descriptions, plus the game’s treasure tables under `tools/loot/Public` |
| New mesh fits | [Wardrobe/Prepare.ps1](Wardrobe/Prepare.ps1) prepares local body references. See [ARMOUR-TOOLS.md](ARMOUR-TOOLS.md) for Blender, Texconv, SciPy and the export steps. |

Run `./Build.ps1` from the repository root with these inputs in place. It stages a new build, packs and unpacks it, compares the contents and updates the root PAK. Check the build output for skipped reference checks. [CheckEvidence.py](CheckEvidence.py) and [PackagePlaytest.py](PackagePlaytest.py) expect a matching local build and test records.

The diagnostic scripts in `backup/` belong to specific test sessions. Profile snapshots, saves, extracted game archives, installed utilities and temporary build directories stay on the development machine.

## Credits

Based on James Ray’s Fisherking and the related Pathfinder archetypes. See [the source credits](COURT.md) for the designers, rules references and artwork notes.
