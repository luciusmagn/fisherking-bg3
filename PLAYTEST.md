# Fisherking • levels 1–3

Based on James Ray’s Fisherking and the supplied 0.2 conversion. This PC playtest uses BG3’s native class and spell systems. It needs neither Script Extender nor a level cap mod. [See the in-game test results](TEST-REPORT.md).

**On this laptop** the package is already in Mods. The previous load order is active and Fisherking is disabled. Choose **Load Game** for an existing campaign. **Continue** may take you to Fisherking QA. The two test campaigns used accelerated levelling and are for testing only.

## Start a fresh character

In the in-game Mod Manager, open **Installed** and tick **Fisherking**. For the tested setup, disable the other gameplay mods for this session. Keep a record of your load order first. Choose **New Game** and create a custom character. Scroll **inside the class grid** past Wizard to find the [gold crown](Crown.png). Choose two skills. The suggested ability scores give 17 Charisma, 16 Dexterity and 14 Constitution. Use a separate campaign. When you return to your main game, disable Fisherking and re-enable your usual mods first.

You start with leather armour and a quarterstaff. On the Nautiloid the tutorial moves your Light Crossbow to a dead thrall. After fighting the imps, climb the Arterial Mesh and loot the body by the next climb near X −44, Y −367. You can attack at range with Lashing Elements from the start.

The Fisherking tab has preparation and redistribution. Powers granted by the current court may land on the Common side. Click the small **+** on the right of the hotbar to show a third row. Check the spellbook (K) if an action is missing.

1. Your court starts at **Voice 1**. To change it, choose **Shape Court** outside combat, select an allocation and click your character to confirm. A single choice moves every point. Reapply after levelling if needed.
2. Aim **Annexation** at the ground. It needs your voice, pushes enemies on a failed Strength save and grants allies Disengage. At **Voice 1**, the circle has a 3 m radius. **Land 1** trades 1 m of that radius for 1.5 m of aura reach. The BG3 area field takes whole metres, so the three radii are 2, 3 and 4 m.
3. **Lashing Elements** always offers acid, cold or fire. **Redistribute Essence** is the in-combat version of Shape Court and costs a bonus action.
4. **My People Will Flourish** aids allies. **My Enemies Will Suffer** hinders enemies. Choose Dexterity, Constitution or Wisdom outside combat and reapply the court.
5. The **Cupbearer** removes Burning without making a puddle. The **Lamplighter** grants ten turns of light. In combat you get one free household order per turn. Dismissing and recalling the household leaves that limit in place.
6. At level 2 learn **Evil Eye**, **Slumber** or **Healing**. Shape again for **Spear of Light**, its thrown form and your hex. Evil Eye can affect attack rolls or AC. Both versions share one use per target per Fisherking until a long rest, even on a successful save. Healing can target living party members, including the caster. Summons, undead and constructs are excluded.

## Try this at level 3

Take Evil Eye at level 2. Before battle, choose **Suffer · Wisdom** and shape **Land 1 · Hex 2**. Stand close enough for the enemy to receive My Enemies Will Suffer. Use Evil Eye against Armour Class. Then spend your bonus action on **Redistribute Essence** and choose **Land 1 · Spear 2**. On your next turn, follow up with the melee spear. At 17 Charisma the hit deals **1d10 + 5 radiant**. If the target moves away, hurl it for **1d10 + 2**.

| Investment | What it changes |
| --- | --- |
| Voice 0 / 1 / 2 | Annexation reaches 2 / 3 / 4 m around the chosen point. |
| Land 0 / 1 / 2 | Blessed Land reaches 4.5 / 6 / 6 m. The configured movement change is 1.5 / 1.5 / 3 m. The chosen save changes by 1. |
| Spear 0 / 1 / 2 | Add 0 / 1 / 2 damage to either spear attack. Only the melee attack adds Charisma. |
| Hex 2 | Trade both spear actions for +1 to the hostile hex save DC or 4 temporary hit points on Healing. |

## Scope

The 14 presets spend all essence. You have two choices at level 1, three at level 2 and nine at level 3. The Voice is fixed to Annexation. Stances and the second veil can be changed more freely than in the draft. Each Fisherking tracks hex uses separately for each target. Both household orders are available from the start. Attendants have no followers or assignments yet. The package references game effects and ability icons by name and includes an original class crest.

Free reserve, burn, the complete veil and hex lists, a dedicated editor, daily preparation rules, attendant visuals, full multiclass behaviour and higher-rank powers remain future work. Progressions above level 3 retain the kit’s hit points and feat schedule without additional powers. No XP changes. Multiplayer and controller behaviour are unverified.

## Build locally

Run `./Build.ps1` from PowerShell in this directory. The script uses the local Python runtime with Pillow and project-local LSLib 1.20.4 with .NET 8. It stages each build separately, compiles English into LOCA, creates Fisherking.pak and checks every extracted file byte for byte. It does not install or activate anything. The generator is forge.py. The project-local tools and extracted Shared data are for private development only. Only Fisherking.pak belongs in Mods.

The original design, Lua tests and offline editor remain in Fisherking/. The TestProfile and RestoreTest scripts are specific to the original test computer and load order. They are not part of the mod. Never restore an old load order over a newer one. Keep the backup and extracted game data private.
