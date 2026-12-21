# Fisherking court playtest

Steam for Windows, game 4.1.1.7854485, DirectX 11, Balanced, Script Extender v33. The scripted mechanics tests used Fisherking and UnlockLevelCurve – Level 13–20 | Patch 8. The compatibility checks also used the regular mod selection. All play tests used separate campaigns. The earlier three-level prototype is archived and its saves are unsupported.

## The Fisherking’s Voice and The Tattered Noble

The combined package has SHA-256 `e2e76daf3b76df9eecc5e684baef8fc2d7153fc7c0cd5e17636a7b61f49faa82`.

**Dialogue.** The [dialogue manifest](evidence/dialogue.json) records 260 choices with 247 distinct wordings in 228 conversations. The [player guide](RoyalVoice.html) hides the lines by chapter. The choices follow 89 Bard, 46 Paladin, 41 Rogue, 26 Monk, 20 Fighter, 8 shared, 6 Wizard, 5 Sorcerer, 5 Druid, 5 Warlock, 5 Ranger and 4 Cleric branches. The 94 rolls include 40 Persuasion, 23 Deception, 12 Intimidation, 12 Performance, one each of Religion, History, Insight, Arcana and Medicine, and two ability checks using Intelligence and Charisma.

**Comparison.** I counted [base-class options](evidence/vanilla-choices.json) across 9,234 compiled files in the local English game. I counted each player question or active roll once if it had a menu parent, a direct positive class tag for the speaker and a path from a conversation root without another base class. The graph walk follows jumps and considers all outcomes. The count excludes 18 vanilla options without that route. It excludes subclass and deity options unless they also require the base class. The median of the twelve classes is 109 choices in 81 files. Distinct lines count the first English wording for each option once.

The earlier build had 88 choices but the beam at Waukeen’s Rest required a preceding Bard action. That left 87 accessible by this measure. The new option restores the missing route. All 260 choices pass the same root check in the packaged graphs. The original 88 entries and their localised strings are unchanged. Of the original 80 conversations, only the beam and Minsc’s doubts have additional options. The other 78 decoded graphs match the earlier version. The Elfsong question now follows Oloric’s greeting because his memory-loss menu had no path from a conversation root.

**Verification.** For each option I checked every incoming menu, the speaker, the class condition and the English text. Restoring just the changed fields gave the original option, including its conditions, flags, rolls and exits. Removing the additions gave the complete original dialogue in each of the 228 comparisons. These are structural checks. I also scanned the other 54 packages in the local Mods folder. None contained any of these 228 compiled conversation files. Other mods that replace the same scene can still override the choices.

**Equipment.** The [import results](evidence/armour.json) cover 1,176 models in 294 complete outfits across 21 designs and 14 body fits. There are 5,880 visible meshes and 882 cloth mappings. All 56 new Tattered Noble models passed reimport. A human male outfit has 162,174 triangles at the closest distance. The hood was checked against 101 neutral head shapes. Hair and animated extremes can still clip.

On the standard human male fit, the refitted hood narrows from about 300 to 229 mm at its widest point. The front peak sits 62 mm lower. The [close view](art/Tailoring/TatteredNoble.png) shows the repaired brow, scarf and turned lapels. The [back view](art/Noble-back.png) shows how the layers overlap. Three layers wrap the right shoulder and two cover the left. The longer side now reaches nearly to the elbow.

**Live equipment test.** On a level 1 human Wayfarer saved before this update, the game already reported the new class tag. A temporary diagnostic used the actual ridge chest treasure table in memory on the nautiloid. The [test log](evidence/noble-trial.txt) shows all three pieces generated, equipped and granted their passives. I have yet to open the chest on the beach itself.

**Earlier live dialogue test.** Earlier prototypes crashed as the camera moved in to meet Lae’zel. Wearing just the hood and boots with The Ferryman isolated the problem to the coat. I simplified the cloth simulation and separated overlapping strands. I could then enter the conversation on three successive versions of the complete outfit, including the final refit.

On the last test of the 88-choice build at 2560 × 1600, I used a temporary diagnostic to equip the set and move the Wayfarer to the outer deck. The Fisherking’s pardon appeared alongside the normal options. Selecting it brought up Lae’zel’s answer about being the party’s only chance of survival. The remaining choices were available and the party entered the imp battle. I quit without saving. The release omits the diagnostic. The 172 additional choices have had structural testing only.

**The Ferryman.** The two blue panels use the measured distance along the curved shoulder to space the weave. The [warp checks](evidence/weave.json) compare each edge’s share of the measured length against its share of the texture from hem to neck. At the shoulders, the median of the 28 panel-level 95th percentiles fell from 3.09× to 1.15× the average stretch. The test uses the finished neutral mesh. It does not measure distortion during animation.

**Oak mantle.** The [Thorn Guard](art/ThornGuard-back.png) has 42 overlapping oak leaves on the train and 14 across the shoulders. The train uses the cape’s cloth simulation. Across 14 fits, 84 shoulder poses had a minimum sampled clearance of 1.54 mm. All 70 collar tests passed. The [mantle checks](evidence/mantles.json) across 16 reward sets and five distances found zero intersections at the sampled back panels. These checks cover selected poses and regions only.

## Earlier armour fit, materials and insignia

The revised PAK has SHA-256 `390acc32b41fce1e8e39b96a6edb4654236ddf14521468a08836d3b4a44c7c1d`. The [fitting report](evidence/fitting.json) covers the 280 upper garments at all five distances and compares the five starting patterns with the preceding release across 14 body fits. The lining faces inward, the shell faces outward and the rim closes the gap between them. The lower facing extends into the shirt. The turned edge measures 2.95 to 4.72 mm across the different sizes.

The table shows median changes in the dimensions of each starter. I cut sections through the meshes in their rest pose, at the neck just above the joint, halfway up the torso and about a third of the way from shoulder to wrist. The sleeve measurement uses the geometric mean of the two perpendicular diameters, including armour over the upper arm. Each percentage compares the same path and body fit before and after the change.

| Garment | Width at neck | Chest depth | Upper sleeve |
|---|---:|---:|---:|
| The Ferryman | −18.8% | −14.0% | −39.0% |
| The Murmur | −22.5% | −12.8% | −45.9% |
| The Ranks | −27.0% | −12.2% | −39.1% |
| The Coppicer | −21.2% | −12.6% | −37.3% |
| The Watch | −20.8% | −12.3% | −41.5% |

The male Dragonborn has a wider neck join than the human reference. On that body The Ferryman, The Coppicer and The Watch are 2–5% wider at the measured neck section than previously. The [model report](evidence/armour.json) lists the current geometry. Shared cloth, leather, stitching and ornament maps were rebuilt. A broken repeat on the new damask once caused black stripes in renders of several later outfits. The generator now rejects invalid values before encoding, and the verifier checks the decoded BC7 base colour maps.

The installed archive matched the built package byte for byte. Of 1,120 converted models, the changes relative to the preceding fitting build were 280 upper garments and 70 head accessories. All 770 remaining models were identical, including the trousers and boots. Shared material changes also affect the appearance of unchanged models. Complete outfits range from 113,366 to 185,174 triangles at the closest distance. Each has five detail levels and the top has three cloth mappings.

### Details to inspect

The starter outfits use ochre embroidery on the left breast. Compare the [Ferryman’s seal](art/Tailoring/Ferryman-seal.png), [Murmur’s scarf](art/Tailoring/Murmur.png), [three chevrons](art/Tailoring/Ranks.png), [Coppicer’s woven band](art/Tailoring/Coppicer.png) and [Watch’s coat](art/Tailoring/Watch.png). Later clasps have a shaped bowl, three tapering reeds and a shank fitted against the coat. The High Justice uses judicial tablets. The clasp test projects the metal against the fabric in the rest pose.

The cloth maps distinguish canvas, linen, rose gauze and quilting from the waxed leathers and buckskin. The Ferryman and Coppicer wear rolled sleeves. The Watch’s quilted coat falls over dark sleeves. The Murmur’s leather jack and cloth scarf use different surface relief. The eyespot sits on the hanging end of the scarf. The [front](art/Set-front.png) and [rear](art/Set-back.png) previews show the unmoving clothes under studio lights.

The [veil](art/Tailoring/Veil.png) is bound to the head. It moves with the skull and does not deform with individual lip shapes. On 101 neutral head references the upper edge was at least 28.0 mm below the eye joint. At the sampled centre of the face there was at least 9.4 mm of clearance. The four other starter headpieces cleared the central brow by at least 6.8 mm across 44 Dragonborn fittings. These checks exclude beards, custom heads and the sides of horns.

### Travel and formal dress

The [travel outfits](art/Road-front.png) have separate hems, cowls and fittings. [The First Call](art/Tailoring/FirstCall.png) has overlapping brass scales and an open horn bell. The [Hedgewalker](art/Tailoring/Hedgewalker.png) carries the little leshy on the left shoulder. The [Turnkey](art/Tailoring/Turnkey.png) has a hinged-looking cover on the ledger and a key with a double bit. The book, horn and leshy move with the clothing.

The [court outfits](art/Court-front.png) use individual skirt shapes and pleat spacing. [The Living Court](art/Tailoring/LivingCourt.png) has dark blue undersleeves and an orange and ivory underskirt. Two panels frame the garnet skirt of [The Silver Tongue](art/Tailoring/SilverTongue.png). The [Golden Herald](art/Tailoring/GoldenHerald.png) wears a laurel sash with a sun at the shoulder. The [May Revel](art/Tailoring/MayRevel.png) has fern scrolls and four ribbons attached to the mantle. The [High Justice](art/Tailoring/HighJustice.png) carries four small seals and two long gate stoles. The flared outer sleeves have a lining and follow the arm. The cloth simulation drives the skirt and train.

### Battle dress and mantles

The [battle outfits](art/War-front.png) have separate patterns for their breastplates, belts and skirt panels. The Wounded Crown wears a high split over oxblood folds. The Last Word has a scalloped cuirass with pearl drops and two pointed hip panels with a moth eye on each. The War Cry has alternating red and black skirt strips with gold grain embroidery. The Thorn Guard layers leaves over diagonal bark. Silver ribs and a striped tabard pick out the bars on The Living Prison.

The [rear view](art/War-back.png) shows the willow, bare centre of the scalloped backplate, two forked pennants, leaf mantle and barred arch. The first rear view showed metal through two chevrons. The revised pattern uses a depth map of the assembled armour to support the cloak. Additional rows preserve the bend over the shoulder at long range. The May Revel now wears its extra blossoms above the front of the shoulders.

### Fit checks

The [shoulder measurements](evidence/shoulders.json) cover 20 garments, 14 fits, both arms and five mesh detail levels. A second grid sampled the skin and finished surfaces at 2,888,100 points. Clearance over the shoulder in the rest pose reached a minimum of 1.55 mm on the close mesh and 0.83 mm across all five. The rolled edge and lower facing also passed the seam and winding checks on 1,400 collars.

The [arm rotation test](evidence/poses-all.json) moved the arms by −44°, −22° and +28° from the reference pose, using each mesh’s skin weights. Of 932,719 covered sample points, none showed skin above the garment. On The Ranks, 21 additional samples fell beyond the deliberately short right sleeve when the arm was raised. The tightest clearance was 0.53 mm on The Murmur fitted to the male Dragonborn at −44°. That fit warrants particular attention during a live playtest.

The [mantle checks](evidence/mantles.json) cover 980 back panels. In the central area of the back the test found 13,131,316 samples with both coat and mantle present. No coat projected through the outer layer there. The smallest measured gap was 1.37 mm. For The Last Word the remaining 70 checks verified two separate hip panels without triangles crossing between them. The test included each of the three simulation meshes as well as all five levels of visible geometry.

The [waist check](evidence/waists.json) compares tucked shirt layers against the front of the sash at the closest distance. It covers the five formal suits, The First Call, The Hedgewalker and The Turnkey on all fourteen body fits. None of the 338,762 sampled points projected through the belt. The closest clearance in that central band was 6.62 mm.

The checks sample the rest pose and selected arm rotations. Actual animation can also move the shoulder blade, bend the torso, twist the upper arm and simulate the fabric. The test does not check every point or every pose.

### Character creation

I ran two new-game checks at 2560 × 1600 on the NVIDIA RTX 2000 Ada with DirectX 11. Both new-game movies skipped. I left character creation without saving. The first run used Fisherking alone (f960fae9). All five paths showed their portraits, descriptions, features and starting equipment on a High Elf with body type 1. I also checked The Watch, The Ferryman and The Coppicer on body type 2.

I repeated the five body type 1 checks after the second fitting (2ba6363d), with Fisherking loaded after the other 46 enabled mods. I could see the three chevrons, the moth print, the folded edges of the collars and the woven band. The veil sat below the eyes and moved with the head. I saw no exposed skin on top of the shoulders of The Watch or The Ferryman at the tested camera angles. A short strip of piping stood clear of the seam on four of the five starters. The final fitting removes that strip. The latest changes to the shoulder joins and the later outfits have passed offline checks. They still need a live animation pass.

Traders Drop All Loot remains installed and disabled following the earlier crash. The public profile matches the saved selection without that mod. The launcher reported the Script Extender loader and three replacement movies. The local mod manager still shows a placeholder for the cover. The [cover artwork](art/mod_publish_logo.png) is available separately.

### Differences from the illustrations

The cloth has opaque lining in places where the paintings show translucent gauze. Some of the finer threadwork, handheld props and free-floating magic from the illustrations still differ or are absent. Dye appearance, full dialogue, extreme poses and interactions with other mods’ equipment need further playtesting.

## Earlier royal wardrobe

The first royal wardrobe PAK had SHA-256 `2f6bbb43cda7c97f4a11719a08d2d53d06e513ec9c2215628735aaa23a7bbb28`. The [armour guide](Regalia.html) shows the 15 sets added after character creation. Each act offers one set for each path. The 45 new items are split between ten chests and five merchants. Only the matching path can activate a coat’s special effect. The boots and headwear work independently.

### In the game

I ran a temporary diagnostic version twice on the Nautiloid with a level 1 female Black Dragonborn, Voice of the Ruler. Fisherking loaded after the other 46 enabled mods. Traders Drop All Loot remained disabled. The [game log](evidence/regalia.txt) records both runs. In each one the game generated all 45 items, equipped the three pieces of each set in turn and registered their 45 passives.

An initial attempt to roll separate tables in the same inventory yielded only the first set. The test now calls `GenerateTreasure` once with a temporary table that references the 15 game tables. It checks each generated item's stats identifier, then calls `IsEquipped` and `HasPassive`. The installed package omits the diagnostic code and test table. The three generated stats files and all 60 new Dragonborn models for this body matched the test build byte for byte.

Examine crashed twice with the earlier, denser meshes. I reduced the nearest detail level and simplified the two cloth surfaces on each garment across all body fits. The precise crash threshold remains unknown. Both repeat runs finished without a crash. I inspected The High Justice at rest and checked the Chain of Judgement tooltip for Impartial Mind, including +1 to Spell Save DC, immunity to Charmed and +2 to Insight. In the second run I watched Examine switch between The Silver Tongue, The Golden Herald, The May Revel and The High Justice, then walked across the deck in The High Justice. I quit without saving and restored the original graphics settings.

I checked each treasure table against its assigned map object or merchant in the game data. I have yet to open all ten chests, trade with the five merchants or test every bonus in combat. Other body fits passed file checks. Hair, horns, dye colours, cloth motion and clipping in different poses still need visual testing.

### Package checks

The [model report](evidence/armour.json) covers all 1,120 distinct GR2 files for 20 designs on 14 body fits. The 15 new designs account for 840 files and 210 complete outfits. The build checked 5,600 visible meshes and 840 cloth mappings across the wardrobe. Each new outfit has a coat with attached drapery, trousers with boot masks, boots and headwear bound to the head joint. The three closest levels use cloth simulation. The material uses 4,096 × 4,096 colour, normal, physical and dye maps.

| Detail level | Triangles per new outfit, before masking |
|---|---:|
| 0 | 111,284–132,744 |
| 1 | 45,954–60,790 |
| 2 | 16,794–25,274 |
| 3 | 6,822–8,352 |
| 4 | 3,098–4,484 |

The [Veilbook](Veilbook.html) lists 383 player-facing symbols, including 60 equipment perks. The atlas has 450 distinct tiles. The build checked 8,588 stat records, 112 progression records, 6,243 court configurations and 2,064 English strings. Automated tests covered all five paths through rank 20, lending veils, spending actions, rest, respec, the court interface and the illustrated index.

## Earlier complete starter sets

The previous starter build had SHA-256 `1706599973aba6214e2c3ec8462a3bfc95f435d682d3fc1640f525ea8eb67752`. The [model report](evidence/starter-armour.json) covers all 280 GR2 files reimported from the package. Across the 70 path and body combinations, each character has four custom models in three equipment slots. The body item includes the trousers. Each pair of boots and each headpiece has its own stats record, template, icon, name and description. The build checked all 15 items and their starting assignments.

That version of the [Veilbook](Veilbook.html) indexed 338 distinct player-facing symbols. The count includes 112 actions, 50 veils, 49 training choices, 41 conditions, 39 features, 22 hexes, 15 equipment perks, five paths and five offices. Each power keeps its picture through numerical upgrades, passive unlocks, reactions and cooldowns. Separately named choices have their own symbols. The Warden boot perk is now Prison Patrol to distinguish it from Stand Firm.

That atlas had 357 distinct tiles. In addition to the index it holds 15 items, the parent crest, one hidden Influence marker and two spare designs. The build tests compare decoded pixels at 64, 144 and 380 pixels, audit named assignments in the extracted stats and check unique sprite positions in the index. Every stat identifier from the previous complete-set build is still present. That package contained 1,884 English strings.

The build checked 8,543 stat records, 112 progression records and 6,243 court configurations. Each of the 15 equipment records links to a named passive with a tooltip and an item icon. Only the coats require an active court condition. The ten accessory passives are independent of class. The Lua tests checked the level 1 on and off conditions for every coat, dismissal, lowered fields, redistribution and respec. They also simulated a war hound without a leaf spirit, a summoned leaf spirit, a downed spirit, recovery and dismissal. The class, loans, UI and Veilbook tests passed.

The first prototype stretched trouser fabric between the boots and the floor. Every face of all 350 trouser meshes now has three identical boot mask values. The revised Enthraller veil has a folded underside. Tests on 101 neutral heads measured at least 8.4 mm of central panel clearance and 26.8 mm below the eye joint. The fronts of the four other headpieces cleared 11 Dragonborn heads by at least 6.8 mm across 44 fits. These measurements exclude horns, hair, expressions and the sides of each head.

The 1,400 visible meshes passed file checks for dimensions, skin weights, material boundaries, triangle counts and level selection data. All headpieces are bound to Head_M and carry the hair visibility tag. All trouser legs contain the mask for tall boots. Numbers below describe a single set including all four models, before masking.

| Detail level | Triangles per set |
|---|---:|
| 0 | 104,710–126,996 |
| 1 | 31,586–41,202 |
| 2 | 11,574–15,714 |
| 3 | 4,840–5,650 |
| 4 | 2,488–2,710 |

### In-game checks on the complete sets

On that build I selected all five paths in character creation with 46 other mods active. The Warden's gate and the Voice of the Ruler's chevrons were visible above the brow on both default Black Dragonborn body types. The bands recede into the scales near the horns. Other horn and face combinations still need a visual check. The Enthraller preview showed separate mask, hand and whisper icons for the three default spells. The full set of 338 icons passed automated checks. I did not cast every power in game.

Two new campaigns skipped both long cinematics and reached the playable Nautiloid. The short in-engine pod animation still plays. The movie replacements are a separate local installation.

On the first icon build (`039f8876afb1fb16aac74ee555dc51cfab76a68e004f36f46b67b415b294f37c`), all five paths displayed their starting sets and features. The three default Enthraller spells had distinct icons, and Healing Word displayed its new art in the training tooltip. The veil moved with the High Elf head during the backward tilt. The underside covered the previous gap. Both default Black Dragonborn fits kept their scales behind the central veil panel. The veil follows the head rigidly. Dialogue, lip motion, distance transitions, dyes and combat clipping remain open.

A Black Dragonborn Voice of the Ruler changed Cupbearer to Lamplighter and Annexation to Divine Mandate in Hold Court. Both pictures changed. The spellbook showed the newly illustrated orders and Lamplighter powers. With one essence in the Voice, the melee tooltip credited Lead the Charge with +1 for a total of +2. Its passive tooltip showed the three red spearheads. Notable Features displayed the source item beside the perk. Two separate 6 HP spectral attendants appeared together and the third summon became available. All three summons had different hotbar art.

On the earlier circlet build (`30761bd6bcd58e2758aa6d27d5c675882eb6d55d0e3d680edb2304e1a6b2ec79`), an Enthraller showed DC 14 with +1 credited to A Captive Audience. Moving the essence from Blessed Land to Royal Attendants reduced the DC to 13, shrank the radius from 6 m to 4.5 m and increased the household from three to four.

On the original complete-set build, a fresh Gold Dwarf May King started on the Nautiloid with all three icons, item descriptions and bonuses visible. The character sheet showed 14 AC before calling Leaf Spirit from Common. The summoned frog had Leaf Spirit and My People Will Flourish. Armour Class rose to 15 and the tooltip showed 11 from armour, +3 from Dexterity and +1 from Living Wicker. With the wreath and boots equipped, the sheet showed Nature +2 and Survival +3. Wayfarer and Warden coat triggers have automated tests only.

## Earlier tunic build

The preceding tunic build had SHA-256 `e100232b8f76d35b6b768de7317045a0f9cdc1bdabc0a99a25053a1af3d1d899`. It used the game’s trousers and shoes.

All five tunics were fitted to 14 body types each. Divine reimported every GR2 from a copy extracted from the package. Bounds and bind positions matched within 1 mm. The check compares the triangle count for each of the 16 fabric and trim swatches with the source model, checks the margin around the UVs and rejects faces crossing between swatches.

The package contains 350 visible meshes and 210 cloth surfaces. The checks regenerate the cloth links from the finished GR2 files. Each row gives the triangle range across all 70 fits for one visible upper garment. The game selects one level at a time.

| Detail level | Triangles | Cloth surfaces |
|---|---:|---|
| 0, nearest | 54,932–61,358 | Hems and loose scarf end |
| 1 | 13,494–19,542 | Hems and loose scarf end |
| 2 | 5,358–7,782 | Hems and loose scarf end |
| 3 | 2,300–3,062 | Skeleton only |
| 4, farthest | 1,168–1,436 | Skeleton only |

The character-creation tests used fresh custom characters without loading the earlier campaign. Early test packages revealed an invisible torso, black fabric, then overly pale dye colours. Correcting the internal model name, adding a fabric mask and adjusting the tints resolved these issues. The intermediate colour build displayed The Watch on a Gold Dwarf and a Black Dragonborn. The deeper colours were checked on all five paths on a High Elf with 46 other mods enabled. Strong body types exposed the open backs of the cuffs. The next revision added inner faces to cuffs and hems.

The lined build closed the visible gaps on High Elf body type 4. A comparison with the starting Rogue in the same scene showed how flat the fabric looked. The subsequent tailoring pass added folds at the waist and elbows, topstitching, laces, metal fittings, scuffs and shading around the seams. The four shared 4096 × 4096 material maps have 13 mip levels each. The five close-ups in [the guide](COURT.md) are Blender renders, so the colour and lighting differ from the game.

### In-game checks on the earlier tunic build

The final character creation session used Fisherking with 46 other mods. All five path selections equipped the expected designs. The table counts 25 distinct outfit and body combinations seen in BG3, including all 14 fits for The Watch. The other 45 fits passed file checks only.

| Character | Body types | Garments seen |
|---|---|---|
| High Elf | 1 and 4 | All five |
| High Elf | 2 and 3 | The Watch |
| Black Dragonborn | 1 and 2 | The Watch and The Murmur |
| Gold Dwarf | 1 | The Watch and The Murmur |
| Gold Dwarf | 2 | The Watch |
| Rock Gnome, Lightfoot Halfling and Githyanki | 1 and 2 each | The Watch |

During the idle and body-change animations the hems stayed attached and no tearing was visible. The cuff linings held up on the strong High Elf. The scarf sat below the Dragonborn’s jaw. Long hair covered part of the collar on the Gold Dwarf. It was difficult to distinguish independent cloth motion from skeletal animation in these poses. Running, combat, sitting, cutscenes, distant transitions, dye effects and interactions with other equipment still need a gameplay test. No campaign was saved in this session.

The armour build adds five item records, ten English strings, five equipment lists and five new illustrations. The atlas now has 123 distinct icons. The build unpacks the finished PAK and checks the five class assignments, all 70 race and body mappings, four DDS texture resources and the 12 colour parameters.

## Earlier class build

The release PAK has SHA-256 `dfbebf98c82c6fad24a953430acabb88eb86e7199b1cafd70a3094726f5e88ec`. It contains 8,523 stats including 56 variants of four reactions, 112 progression records, 1,825 English strings, 6,238 court configurations and a 1280 × 720 cover. The clean package excludes the diagnostic listener. The household and combat tests below used an instrumented copy of build `743f1f21…`. Subsequent changes replaced the cover and changed the attendant template’s expiry settings. Scripts, progression, stats and localization matched between the two releases.

* **Royal Attendants.** In [the household test](evidence/verdant.txt), four consecutive summons appeared together in game with four individual portraits and the five expected actions each. With one essence invested, each had 6 HP and 12 Strength. Removing the essence recalled the fourth spirit and reduced the others to 10 Strength. Dismiss Household recalled all three. The new simulation also checks that dismissing and recalling the household preserves spent uses until rest.
* **Paths and catalogue.** In a separate Nautiloid campaign, the level 1 Wayfarer temporarily received each of five paths at ranks 1, 3, 9, 12 and 20. All 25 expected loadouts passed. The catalogue check covered 120 veil, 46 hex and 20 office configurations with 212 spell grants and zero misses. These checks cover allocation. They do not measure targeting, damage or balance for every possible combination.
* **May King.** A companion received the shaped Call to Court hex and then the girdle in separate tests. The lender lost each power while it was lent. In the first trial the companion could not join initiative. In [the repeat combat test](evidence/combat.txt) both characters entered combat. With one essence, the wearer went from 6 to 11 HP while the owner stayed at 8. The game applied the limited use to the owner.
* **Call to Court.** The server recorded a return position. Casting Return landed within 0.01 m of the stored point and cleared both the condition and the destination. TestLoans.lua also reinitializes both Lua environments while retaining character variables to simulate reloading a save. It covers both normal and lent versions, expiration, range, charge sharing, robe, girdle, spikes and Declaration of War. The active return window has yet to be tested through a real save and reload.
* **Voice of the Ruler and Enthraller.** The combat test granted the new talents directly. Rally produced Disengage and 9 temporary HP at rank 20. Strike Fear frightened the target, blocked reactions and invisibility, and pushed it from 1.46 to 6.11 m away. A voice charm pulled it back to 3.21 m, blocked reactions and applied Jinx. Sustain Voice renewed the charm. Removing an existing fear with Rally and every training combination remain unverified.
* **Reactions.** BG3 displayed all four with their artwork, enabled and set to Ask. The diagnostic field called `prepared` only checks for the presence of a component and read false even on the working reaction. Direct scripted damage did not prompt. A hostile Fire Bolt did prompt for Stay of Execution. Accepting it applied Death Ward and the shared use lock, and the target kept 7 HP. The other three prompts still need individual combat trials.

### Attendant expiry and compatibility

The original mod list plus Fisherking loaded, but a controllable attendant reaching the end of its ten turns produced repeated native crash dumps. The engine reported an access violation at `bg3_dx11.exe+0x31b7a40`. Changing the expiry template alone did not resolve this on the 0h 12m save. In an [isolated diagnostic run](evidence/expiry.txt), two short-duration spirits expired normally with Fisherking and UnlockLevelCurve.

With the same release PAK and 0h 12m save, disabling only **Traders Drop All Loot 1.0.0.11** stopped the crash. That mod’s death event moves inventory on non-player deaths. This comparison identifies a load-order conflict on this computer. The exact internal fault remains unknown. The loot mod is still installed. All 46 other mods kept their relative order.

The original spirit expired, then three fresh manifestations each appeared with 6 HP. We saved to a new slot, **Fisherking Court → A Nautiloid in Hell – 0h 16m**, and let all three disappear. The [save inventory](evidence/household-save.json) shows three unclassed party members and the three summon actions. The saved module IDs matched the active profile in order. Reloading the new slot restored three portraits without a warning. Selecting a spirit showed My People Will Flourish, a remaining duration and its own actions. After all three expired, Hold Court still showed the prepared Wayfarer, Lamplighter, Declaration of War and one essence invested in a four-member household. A short rest cleared all four usage locks and the first spirit could be summoned again. That spirit also expired. The game stayed responsive and produced no new crash dumps during this session.

### Steam startup and cover

The original 47 enabled mods and Fisherking loaded together from the Steam Library. Starting the executable and letting it redirect through Steam had left all mods unchecked even with the original profile. Reselecting them in BG3 preserved all 48 mod IDs but changed their order, so the original order was restored with Fisherking last. Subsequent Steam Library launches loaded the client script at startup and accepted the test campaign without a missing-mod warning.

The installed archive contains [the cover](art/mod_publish_logo.png) at the mod’s own `mod_publish_logo.png` path. Its bytes match the source graphic. The in-game Installed Mods list still showed a blank placeholder for this local package, as it did for several other local mods. The class and spell icons are separate. No mod was published.

## Prior playtests

The observations below describe earlier versions up to `f41a2fa1…`. The current release adds separate manifestations, more talents, native reactions and fixes for shared powers. In particular, a new Enthraller now chooses three talents at rank 1.

### Character creation and native levels

BG3 displayed the class crown, all five custom path emblems and the English descriptions. An original high elf Wayfarer entered the Nautiloid. See the [earlier autosave inventory](evidence/new-creation.json) for the initial class and spell references. We used the game's respec and level-up screens on the test character with additional test XP. The [native log](evidence/native.txt) covers the build before the controllable spirit replaced the hand, four more progression tips and distinct path icons were added.

| Path | Observed through the game UI and server |
| --- | --- |
| Wayfarer | Levels 1–20. Evil Eye, Most Trusted Servant, Fortune, Castle, Misfortune and Spiritual Dominion. Both offices granted powers. Royal Feast unlocked at 11 and raised HP from 122 to 134 when cast at 20. Six spirits appeared with 18 Charisma and two invested essence. |
| Enthraller | Level 1. One Blended Training pick, Hideous Laughter and four Influence at 17 Charisma. No veil rows. |
| Voice of the Ruler | Level 1. Sure Aim and Shield Wall, no aura. Rally granted both attack support and permission to redistribute essence. |
| May King | Levels 1–2. Leaf Spirit and Beloved by Nature cast. The frog received the blessing. Verdant Veil and the Hands bind unlocked at 2. |
| Warden | Levels 1–4. Containment Field, Safe Passage, Secure, Evil Eye, Peerless Hex, Jailer and Jail with Lame, and a feat. |

Hold Court accepted changes to the first Voice investment, land and office. Lamplighter's lantern lit the character. Dismiss Household removed the assignment and lantern. Calling back the household preserved spent powers. Lower Aura and Raise Aura changed the blessing on an allied summon. The small hotbar and court icons and larger Evil Eye tooltip displayed after correcting the texture bank.

### Controllable spirit and Blessed Land

In the updated build the elven Royal Attendant appeared with her own portrait and name, 6 HP and 12 Strength at one invested essence. The server identified the Fisherking template, ally and summon flags, Help, Jump, Throw, Dash and Disengage. Selecting the portrait and walking her out of range removed My People Will Flourish. Walking her back restored it. She remained present while four additional procession figures appeared and dispersed. Only the manifested spirit receives independent orders.

### How to read the evidence

The diagnostic copy of the package added a listener restricted to the test character on the Nautiloid. Lines marked **native** report actual class levels. **Loaded** identifies the active test loadout. Rows marked **fixture** temporarily substitute a court while leaving character levels unchanged. Each of five paths was checked at 1, 3, 9, 12 and 20. Both the earlier and updated builds had all 25 sets of expected active conditions and learned actions. These checks cover what the court grants. They cannot establish every spell's damage, AI response, range and targeting.

The [early probe](evidence/early-probe.txt) includes the spirit, both blessings on entry, Fortune and Healing. It also documents 142 failed checks when the test removed powers after only 160 ms. The [repeat run](evidence/catalog.txt) polls at 160 ms intervals for up to 1.44 seconds. Both probes use the same mod rules and data. A PASS requires an active status and every spell it grants to be on the server character. A zero-spell row covers an effect carried by a passive status. The three conditional hex checks cover the bonus-action Evil Eye, second office and extended-range Healing grants.

The repeat, combat and release runs each passed all 186 samples. The server granted all 212 expected actions across 120 veil, 46 hex and 20 office configurations. These samples cover 50 named veils, 22 hexes and five offices.

### Spell and combat tests

In the [actor tests](evidence/actors.txt), BG3 executed casts through its scripting API on temporary court loadouts. This bypasses some UI targeting and cost checks. The hostile target was immortal with reduced saves so we could observe failed-save effects. One additional test character was a party member, initially neutral and later hostile by faction. This tests effect application on a second character. Friendly targeting still needs a campaign companion.

* Cupbearer created water and applied Wet. Groom granted Longstrider and Ride the Wind. King's Mouthpiece granted Royal Message and Mindlink. Valet reinforced armour. Lamplighter's lantern lit the host.
* Ward applied its seal and protection. Castle gave the host ranged defence and 12 temporary HP. Call to Court applied its return power. May King transferred Annexation to the other character, lost those actions and regained them on recall.
* Hostile Blessed Land applied to enemies. Evil Eye applied the penalty and its mark. Misfortune caused Jinx and Slumber caused Sleep. Agony applied its delayed damage condition. Containment Field affected both test characters. Safe Passage removed it on one. Warden's Signet shackled the other, then Iron Cell banished it. Strike Fear frightened the target and both Enthraller charm actions produced Charmed.
* One rapid change from Enthraller into the Wayfarer fixture initially lacked 12 spell grants. The follow-up on that loadout found all 27 actions. These changes inject new states directly, without the normal respec process.
* In initiative, confirming a transfer from Annexation to Royal Attendants consumed the bonus action on the native level 1 Wayfarer. We selected Lashing Elements → Fire on the hotbar and hit the practice target for 7 damage. The attack consumed the action.
* The first Builder of Roads cast spent its charge without establishing the road. A ground-only cast sometimes omitted the caster status. The server now establishes the marker on cast completion and clears unused crossings on expiry.

### Release checks

The [release test](evidence/release.txt) uses the previous package with the test-only logging and exercise script attached. Builder of Roads granted Travel the Road. It moved the caster 6.30 m and landed 0.67 m from the chosen point. The travel action disappeared after use. Castle granted protection and temporary HP. Enmity Unending established its area.

Build.ps1 packs and extracts the game files, compares the full file set and English text, and runs Verify.py, TestCourt.lua, TestRuntime.lua and TestGuide.js. The tests include both coexisting rulers in a simulated party, the level-up from Lamplighter into Most Trusted Servant, costs, resting, projection cleanup, the road crossing and its expiry, and all five paths at levels 1–20. CheckEvidence.py checks the logs against the current veil, hex and office lists.

The previous build contained 8,035 spell, passive and status records, one custom character stat block, 112 progression records, 1,696 English strings and 6,110 configurations. Each spell, passive and status has a title, description and icon reference. All 118 atlas tiles are distinct and have 144 px controller and 380 px tooltip art. Related powers can share artwork. The offline Veilbook has 3,840 veil previews.

### Installed package and save tests

The previous check used the installed Fisherking.pak without the diagnostic listener. All 47 previously enabled mods were back in the original order, with Fisherking added last. Both manual saves are in the separate **Fisherking Court** campaign on the Nautiloid.

* **0h 10m** — After loading the save, Hold Court showed a rank 1 Wayfarer with Declaration of War, Flourish targeting Dexterity, Lamplighter, one essence in Royal Attendants and four household members. Preparation was still locked and essence could be moved.
* **0h 12m** — We cast the lantern on the Wayfarer, manifested an elven attendant and called the four figures of the Royal Procession. All five figures and the light returned on reload. Selecting the attendant's portrait showed 6 HP, My People Will Flourish and five turns remaining. The attendant expired first. The four figures disappeared together when Royal Procession ended. The lantern stayed on.

The [clean save inventory](evidence/clean-save.json) lists the class and action identifiers found in the second save. The observations above come from playing the save. The image below is BG3's own save preview. No save files are in the package.

![Four procession figures and one manifested attendant surround a Wayfarer lit by the lantern](evidence/procession.webp)

## Remaining coverage

Only Wayfarer was levelled manually to 20. The other paths combine native lower-level tests, scripted higher-level effects and automated progression checks. Multiplayer, long rests in camp, repeated save and reload after late-game feature use, full encounter balance, equipment interactions and wider compatibility with third-party mods remain open. The game UI was sampled at 1280 × 720 with mouse and keyboard. Use a fresh campaign. See [the guide](COURT.md) for tabletop adaptations.

