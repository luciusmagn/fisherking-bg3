# Fisherking • The travelling court

![Fisherking crown over the water](art/mod_publish_logo.png)

## Starting a game

**Keep Traders Drop All Loot 1.0.0.11 disabled for Fisherking.** With that mod active, a disappearing Royal Attendant repeatedly caused BG3 to write crash dumps. The tested setup keeps the other 46 mods in their original order with Fisherking last. If you want to try the existing test character, load **Fisherking Court → A Nautiloid in Hell – 0h 16m**. Three attendants will disappear as their timers run out. Take a short rest to summon them again.

The two earlier manual test saves expect the loot mod and can trigger a warning. For an older campaign without Fisherking, use its original mod selection. When returning to Fisherking, check that the loot mod is off again. The original profile is backed up locally as `backup/original.lsx` and the tested Fisherking profile as `backup/without-trader.lsx`.

On this laptop, start from **Steam Library → Baldur’s Gate 3 → Play**. Starting the executable directly and letting Steam relaunch it left the Installed Mods list unchecked in testing. If the list looks empty, exit the game and start from Steam before changing selections. The local Fisherking listing may show a blank thumbnail. The cover above is bundled with the mod. This build has no public mod.io listing.

Use the Windows Steam build with [BG3 Script Extender](https://github.com/Norbyte/bg3se/releases/tag/v33). The updater is installed beside bg3_dx11.exe on this machine. Enable Fisherking under Mod Manager → Installed. For ranks 13 through 20, enable **UnlockLevelCurve – Level 13–20 | Patch 8** too. No XP patch is necessary. Use a fresh campaign. Keep both mods enabled for that campaign. The earlier three-level build has a different spell and progression system and is archived separately.

The Larian launcher may show a **Data mismatch**. Before adding the optional movie skip, the launcher’s altered-file list identified only the Script Extender updater (`bin\DWrite.dll`). The separate [movie skip](https://www.nexusmods.com/baldursgate3/mods/295) also adds two files under `Data\Mods\Gustav\Localization\English\Video` and a splash clip under `Data\Video`. Check the list for unexpected changes.

Choose Fisherking, then a Sovereign Path. The new class uses light armour, simple weapons and a d6 Hit Die. Start with Charisma, Dexterity and Constitution. For May King, move the starting 17 from Charisma to Wisdom in Abilities. BG3 initially suggests Charisma for the parent class.

## Starting armour

The starter shirts and coats now follow the shoulders, chest and arms of each body fit. Each collar has an inner lining and a turned edge. Compare the [five tops](art/Starter-front.png) or see the [full outfits](art/Set-front.png). The same fitting changes apply to the equipment found during the campaign.

Start a new custom character, choose **Fisherking**, then open **Subclass**. The tunic and trousers share the body slot and grant 11 AC plus your Dexterity modifier. Each coat has a passive that requires its own path and a condition shown below. Boots and headwear grant their bonuses independently to any wearer. You can hide the headpiece in your inventory. Existing characters keep their equipment. Changing paths through a respec does not issue another outfit.

![Starter garments from left to right in the order below](art/Set-front.png)

| Path and armour | Coat benefit | Boots | Headwear |
|---|---|---|---|
| Wayfarer · [The Ferryman](art/Tailoring/Ferryman.png) | +1 to saves while your Royal Attendants are on duty with at least 1 essence | Ford Boots (+1 Acrobatics) | Reedwater Fillet (+1 Persuasion) |
| Enthraller · [The Murmur](art/Tailoring/Murmur.png) | +1 spell save DC while Blessed Land is active with at least 1 essence | Softstep Boots (+1 Stealth) | Veil of Whispers (+1 Deception) |
| Voice of the Ruler · [The Ranks](art/Tailoring/Ranks.png) | +1 to melee weapon attack rolls while a Voice veil holds at least 1 essence | Marching Wraps (+1 Athletics) | First Rank Headband (+1 Intimidation) |
| May King · [The Coppicer](art/Tailoring/Coppicer.png) | +1 AC while your leaf spirit is summoned and conscious | Hedgerow Boots (+1 Survival) | First Bloom Wreath (+1 Nature) |
| Warden · [The Watch](art/Tailoring/Watch.png) | Reduce slashing and piercing damage by 1 each while Containment Field is active with at least 1 essence | Gatekeeper’s Boots (+1 Athletics) | The Little Gate (+1 Perception) |

You can activate any of these effects at level 1. For example, as a Wayfarer use Hold Court to move your starting essence from Annexation to Royal Attendants. Dismissing your household or moving the point back ends the saving throw bonus.

[See the backs of the outfits](art/Set-back.png) or inspect the tunics from the [front](art/Starter-front.png) and [back](art/Starter-back.png). These previews are Blender renders. The red thorn repeats on the right thigh. The Murmur’s scarf stays at the neck when you hide the face veil. The May King’s pocket figure is decorative.

The hems and the loose end of The Murmur’s scarf use BG3 cloth physics at the three nearest levels of detail. Belts and collars follow the skeleton. All five outfits share four 4K texture maps. The normal map catches light on the weave and stitching. Roughness and metalness control how broad and bright the reflections look on brass, leather and cloth. The dye mask separates the colour regions. Dye behaviour still needs testing.

## The Fisherking’s Voice

Lead the conversation with a Fisherking of any path. Look for the Fisherking option when you meet Us, Lae’zel and Shadowheart aboard the nautiloid. The class can intervene in a trial, negotiate fees, defend prisoners and offer comfort. The [dialogue guide](RoyalVoice.html) keeps later chapters folded to conceal spoilers. Its branch labels show which original check or response a line follows. Your decisions, party and quest state still determine which choices appear.

This English build adds 260 choices across 228 compiled conversations. There are 247 distinct lines and 94 rolls. Open **Compare classes** in the [dialogue guide](RoyalVoice.html) for the other classes and the counting method. A mod that also edits one of those files can replace that conversation according to load order. Check the [file list](evidence/dialogue.json) if a choice goes missing.

## Armour beyond character creation

The [illustrated armour guide](Regalia.html) has front and back views, item descriptions and stats. Expand a location only when you want a hint. Each act offers a three-piece set for each path. Act I has an extra early Wayfarer outfit. Eleven sets are in chests and five are sold piece by piece. Merchants may leave or become hostile, so shop while you can. A fresh campaign gives all sixteen sources a chance to generate their stock. Hold Court never hands out these items.

**The Tattered Noble** is in the hidden chest on the ridge at the Ravaged Beach, near X 272, Y 275. The coat grants +1 to Initiative and Dexterity saves. The Last Good Soles add +1 to Athletics and the Hood of the Dispossessed adds +1 to Deception. See the [front](art/Noble-front.png), [back](art/Noble-back.png) and the [Thorn Guard’s new oak train](art/ThornGuard-back.png).

All three collections use light armour and add your Dexterity modifier to AC. Road gear starts at 12 AC, battle gear at 14 and court dress at 13. In Act III you can trade a point of base AC for stronger casting or leadership bonuses. The body perk needs the matching path and the same condition as its starter coat. Boots and headwear work independently. There is no extra bonus for wearing all three pieces.

Trousers, skirts and any draped mantle travel with the body item. The cloak slot stays free. Large cloaks, hair and horns can overlap the new silhouettes. The previews show the modelled garments under studio lighting. Colours and drape will vary in play.

## Your first morning

1. **Cast Hold Court on yourself.** If the action is missing from the hotbar, open the spellbook and look under Fisherking. Most powers granted by a veil, a hex or an office appear in **Common**. Expand the hotbar with the small **+** if the first two rows are full. Hold Court opens a mouse-driven Script Extender window. Close it without confirming to discard the draft.
2. **Choose a Voice.** Annexation pushes foes and lets allies disengage. Declaration of War rewards an ally striking your quarry. Your second slot at rank 2 can hold a physical veil. Try the spear for its melee and thrown forms. Enthrallers instead have Influence and Blended Training.
3. **Choose a land and office** where available. Flourish favours companions. Suffer weakens enemies. Pick the saving throw to influence. Set your household priority by clicking party names. Remove someone and add them again to move them to the end of the queue.
4. **Invest essence** with − and +. The investment limit applies to each row. Hover the selected veil to see its current powers. Keep some essence free if you plan to use a burn ability. Burn recovers on rest.
5. **Prepare court** locks your selections until a full long rest or a Fisherking level gain. Entering battle commits the default court if you have not prepared. Redistribution outside combat is free. In combat one bonus action covers all changes together, once on your own turn. Voice of the Ruler can pay with a shout.

## Paths

| Path | What changes |
|---|---|
| Wayfarer | The basic Fisherking with veils, land, royal attendants and access to all hex choices. |
| Enthraller | Gives up shaping and Peerless Hex for charm magic and three Blended Training choices at rank 1 and one each rank thereafter. Influence fuels mental powers. Capacity and essence advance more slowly. |
| Voice of the Ruler | Keeps veils and attendants. Trades land and Peerless Hex for rallying cries, fear and combat training. Choose two talents at rank 1 and one each even rank. |
| May King | Wisdom powers the veils. Gains scimitar, Nature and Survival proficiency and a leaf spirit. Trades the household and first hex for a verdant veil another party member can wear. Recall the veil before changing it. |
| Warden | Replaces Blessed Land with Containment Field and gives up attendants. Safe Passage protects chosen allies. Trades four hex choices for the curse, signet, glyph and prison progression. |

## Chakra and hex progression

The first slot is reserved for a Voice. The second Voice becomes available at rank 15 and uses a normal shaping slot. Each veil and each slot may appear once. Eligible veils bind by default. Click the bind label during preparation to leave one unbound. Physical binds unlock at ranks 2 Hands, 4 Feet, 6 Head, 8 Wrist, 10 Shoulders, 12 Headband, 14 Neck, 16 Belt, 18 Chest and 20 Body. Voice binds at rank 9.

You gain new slots at ranks 1, 2, 5, 8, 11, 14, 17 and 20. The usual hex choices come at 2, 4, 8, 12, 16 and 20. Major hexes enter the list at 12 and grand hexes at 20. Selecting a hex in the level-up screen learns it. To use Peerless Hex from rank 3, replace one physical veil in Hold Court with an eligible learned targeted hex. At rank 7 a shaped hex can gain a low, middle or high bind according to the slot. Your free Lashing Elements attack scales at ranks 5, 10 and 17.

## Charms and commands

**Enthraller** can learn 28 spells as they become available, three ways to alter voice charms and twelve martial techniques. Hushed Court stops reactions, Sow Doubt hinders attacks and Beckoning Voice pulls targets closer. At rank 3, use Sustain Voice to spend an action renewing your current voice charms within 12 m for two turns. Silenced creatures cannot hear you.

**Voice of the Ruler** chooses from twelve martial techniques and six talents for commands. Rally can help allies withdraw, remove fear or grant temporary HP. Strike Fear can also block reactions, push enemies away or deny invisibility.

## Passing on a veil

As **May King**, find **Leaf Spirit** on the **Common** hotbar or in **Spellbook → Common → Class Actions**. Look for the little green sprout with a face. Beloved by Nature shows a fox and bird. Fertile Mulch shows a sprout cupped in a hand. Summon the spirit on clear ground, then hover over your AC while wearing The Coppicer to see Living Wicker.

Open the **Illustrated index of court powers** at the top of the [offline Veilbook](Veilbook.html). Search by name or filter by category to find any of the 383 entries. Type “Evil Eye” to compare the basic, Peerless and Sanction variants. Type “Manifest Attendant” to see all seventeen summons in the sequence. A training choice and the spell it teaches use the same picture. Changing the strength of a power keeps its picture too.

BG3 can show the source item beside a perk in Notable Features. Hover to see the perk's own artwork. The Warden's boots grant Prison Patrol (+1 Athletics). The separate Stand Firm drill grants advantage on Strength saves and Athletics checks. The [full icon sheet](art/CourtIcons.png) follows the index order.

To lend a veil, mark a verdant veil or eligible shaped hex in Hold Court. Stand within 1.5 m of a party member you control and use Lend Verdant Veil. The recipient must stay in your land to use it. Walking away suspends the effect. Returning restores it. The two of you share limited uses. Use Reclaim Verdant Veil before changing the investment. If you send an ally to court with the Call to Court hex, that character can make a single return trip while their return condition lasts.

## Reactions

Open the spellbook’s **Reactions** tab. Thurston’s Bladewards reduces physical damage and Stay of Execution protects an ally. Eye of the Oracle aids a companion’s saving throw and, when bound, attack roll. The bound Interdiction veil offers Summary Prohibition against attacks on allies. Each defaults to **Ask** and shares a limit with its manual power. Check these settings again after changing your court.

## Royal Attendants

Each point in the household adds one attendant and increases each manifested spirit’s Strength by two. Normally you have one attendant per point of your Charisma modifier, with a minimum of one. Assignments operate within your current radius. Priorities can be changed outside combat. Dismiss Household recalls the spirits, suspends orders and removes assignments. Calling them back preserves spent powers.

* **Royal Procession** displays temporary figures from BG3’s race-specific illusion templates for ten turns outside combat. Calling it again dismisses the figures. These represent your following and have no independent combat turns. Custom races fall back to human figures.
* **Manifest Attendant** calls one spectral elven retainer for ten turns. Use the action again for each additional household member, up to 17. Each can be called once per short rest. Select individual portraits beside yours to give orders. Each has 6 HP, 10 base Strength, Help, Jump, Dash, Disengage and Throw. Reducing the household recalls excess spirits and immediately adjusts the others’ Strength.
* **Cupbearer** douses a charge and can pour water over an area. **Lamplighter** carries a lantern and summons dancing lights. **Valet** disguises a charge and reinforces armour. **Groom** aids movement. **King’s Mouthpiece** aids mental saves and grants a temporary mental link.
* **Most Trusted Servant** lets you prepare a second office. **Royal Feast** becomes available at rank 11.

## Adaptation notes

These mechanics are authored for BG3. The spellbook shows actual actions. The [offline Veilbook](Veilbook.html) previews veil effects at the chosen rank. The original paper design files are historical drafts. The game uses discrete combat turns and distances in metres. The land starts at 4.5 m, reaches 6 m at rank 9 and 9 m at rank 17. Investment adds 1.5 m per two points rounded up. Selected saving throw adjustments start at one, improve at ranks 5 and 13, and gain one per two essence. Basic ranged hexes reach 15 m from rank 9 and 18 m from rank 17.

Some tabletop effects are represented by different mechanics. The procession takes the ruler’s ancestry where supported. The controllable spirits share an elven appearance. There is no custom livery or rideable mount. May King uses a frog familiar. Warden’s signet is an ability and Iron Cell uses temporary banishment. Casting talents use a pool and a selection of BG3 spells and martial abilities. There is no general Spheres of Power interpreter. The hex list includes selected witch options. The veil catalogue covers the starter list and additional non-ring Vizier veils, not every third-party supplement. Binding a targeted hex uses the eligible list that appears in Hold Court. Other reaction-cost actions still require manual activation. Some scripted boundary and area saves use a d20 and the ability modifier, so equipment, advantage and reaction rerolls can differ from native saving throws. The window needs a mouse. The current localization is English.

## Sources and art

The five starter armours follow the supplied concept sheets, including the red stitching on the trousers, the leg wraps and the Enthraller’s veil. The four other headpieces take their motifs from the garments. The meshes, fabric maps and inventory renders were built locally. The original illustrations stay in the project folder.

James Ray’s [Fisherking](https://www.d20pfsrd.com/classes/3rd-party-classes/d20pfsrd-com-publishing/the-fisherking/), [May King](https://www.d20pfsrd.com/classes/3rd-party-classes/d20pfsrd-com-publishing/the-fisherking/may-king-fisherking-archetype/) and [Warden](https://www.d20pfsrd.com/classes/3rd-party-classes/d20pfsrd-com-publishing/the-fisherking/warden-fisherking-archetype/), d20pfsrd.com Publishing, 2020. See also Studio M— and Hal Kennette’s [Voice of the Ruler](https://www.d20pfsrd.com/classes/3rd-party-classes/d20pfsrd-com-publishing/the-fisherking/voice-of-the-ruler-fisherking-archetype/) and [Enthraller](https://www.d20pfsrd.com/classes/3rd-party-classes/d20pfsrd-com-publishing/the-fisherking/enthraller-fisherking-archetype/), plus the [akashic veil lists](https://www.d20pfsrd.com/magic/variant-magic-rules/akashic-magic/veils/). Wayfarer is the name used here for the base path.

The original crown supplied the class crest and the reference for a new widescreen cover made with ChatGPT image generation. The original five path emblems and 21 sheets of sixteen icons each cost $1.69 through OpenRouter. Three more sheets for the new armour perks cost $0.21. The original prompts and assets remain in the workspace art directory. The atlas layout follows [BG3 Community’s icon guide](https://bg3.community/en/Tutorials/Icons/Icon-Creation). The release excludes API keys, personal saves, diagnostic scripts and other mods.

