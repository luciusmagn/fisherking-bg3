# Fisherking 0.2 on Windows

Extract the archive into a normal writable folder, open that folder as a local Codex project in the Windows desktop app, and start with the request below. The class design, source and project history needed for this step are in the archive. Do not rely on any previous chat being available.

> Read README.md, docs/Fisherking.md, docs/Integration.md and the Lua tests. Implement the first playable level 1 to 3 Fisherking build for my installed PC version of BG3. Use native Windows PowerShell. Inspect the game version, current Script Extender, LSLib/Divine availability and existing mod setup using read-only checks first. Keep generated files in this project. Build a repeatable packaging command and create a real .pak. Target UnlockLevelCurve for the eventual 20 levels but keep this first test independent. Use a test profile or separate save. Ask before changing my profile, load order or installed game files. Verify a new character, save/load, combat and a Withers respec. Tell me exactly what was tested in game and what still needs my input.

## First acceptance run

1. Confirm that the class appears in creation, can finish creation and always has its minor attack. Log the actual detected class rank.
2. At rank 1, use Annexation and move the free allocation between Voice and Blessed Land. Validate range. Save, reload and verify the allocation.
3. Pick Cupbearer. At zero investment, douse Burning without spending the bonus action. Confirm a second order is denied this turn. Dismiss and recall. Confirm no refresh. Issue a normal redistribution on the same turn.
4. At ranks 2 and 3, exercise the spear, Evil Eye and Peerless Hex. Test a new game and an existing character via Withers. Skip cosmetics until the state, targeting and action economy work reliably.
5. Collect the Script Extender runtime log if enabled, screenshots and a description of any in-game failure. A successful package build alone does not establish a playable class.

## Tools and file boundaries

The Windows app can run local tools in PowerShell subject to permissions. Approve access to the project, tools and game data as needed. Visual testing depends on Computer Use availability and game input support. Open the game yourself if the app cannot drive it. Keep the current profile intact and use a separate test save.

The source kit includes no proprietary assets, user save, installed tool, finished game bootstrap or packaged mod. Only the rule model and tests can run immediately. The rulebook is already included. Optional PDF regeneration on Windows uses ReportLab, Segoe UI and Times New Roman. The class build is independent of those fonts.
