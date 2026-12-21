# Fisherking playtest report

Steam on Windows, BG3 4.1.1.7854485, DirectX 11, mouse and keyboard, Balanced. I used separate Fisherking Test and Fisherking QA campaigns on the Nautiloid. I did not load a pre-existing campaign. See [the play guide](PLAYTEST.md) for controls and design compromises.

The table combines observations from successive builds. To reach level 3 on the ship, I temporarily lowered the first two XP thresholds in a test build. In later sessions a separate add-on supplied those thresholds and testing shortcuts. It could open the respec screen, grant Peerless Healing directly and apply Silence. I exited those sessions without saving. The delivered package has standard XP progression and contains no testing scripts. Start a fresh character to play with the normal XP curve.

## What worked in BG3

| Check | Observation |
| --- | --- |
| New character | The custom crest appeared below Wizard. The high elf finished creation with 8 HP, 17 CHA, 16 DEX, 14 CON and Voice 1. The sheet showed light armour, simple weapons and WIS / CHA save proficiency. |
| Save and reload | Changed Voice 1 to Land 1, saved and loaded. The new allocation persisted. Repeated with Land 1 and Spear 1 at level 2. |
| Lashing Elements | Acid killed an imp for 6 damage. Cold fired in an early build. Fire fired after changing back into Fisherking. |
| Annexation | Targeting empty ground worked. A cast pushed an imp and granted Disengage to both party members. I did not measure the push distance. |
| Household | Cupbearer removed Burning in turn-based exploration, leaving both actions available. In combat Lamplighter granted 10 turns of light. Dismissing, recalling and redistributing did not allow a second order that turn. Redistributing used the bonus action. Both restrictions lifted on the next turn. |
| Blessed Land | With Lae’zel and the Fisherking stationary, changing Land 1 / Hex 2 to Voice 1 / Hex 2 removed Flourish from Lae’zel. Returning to Land restored it. The Dexterity save breakdown showed +1 from Flourish on an ally. Suffer affected an enemy. Exact boundary distances and movement accounting remain unmeasured. |
| Level 2 | 14 HP. The Royal Hex picker offered three choices. Evil Eye reduced AC for two turns on a failed save. The attack-roll variant then rejected the same target. Spear 1 hit for 13 radiant in melee and 6 thrown. |
| Level 3 | 20 HP. Land 1 / Hex 2 replaced both spear actions. The displayed chance for Evil Eye against the same cultist increased from 65% to 70%. Spear 2 showed 1d10 + 5 and hit for 9 radiant. |
| Companion | Fighter 1 / Fisherking 2 Lae’zel chose Slumber and put a cultist to sleep for one turn. Another enemy shoved it awake. |
| Healing | On a separate reload, Peerless Healing rolled 9, raising HP from 15/20 to 20/20 and adding 4 temporary HP. A second cast on the same target failed. A new target received 4 temporary HP at full health. |
| Respec | A temporary Osiris add-on called the native [StartRespec](https://docs.baldursgate3.game/index.php?title=StartRespec) function used by Withers. Changing a level 3 Fisherking to Barbarian removed the court, Suffer stance, light and class hotbar. The nearby companion’s Flourish reapplied. Changing back restored Voice 1 and all three elements at level 1. Withers’ dialogue and the gold transaction were outside this test. |
| Equipment | The vanilla tutorial moves the spare weapon. I opened the thrall by the Arterial Mesh near X −44, Y −367 and confirmed the Light Crossbow tooltip. |

## Checks repeated on the delivered package

- **Class summary**. The first version showed the elf’s racial weapon proficiencies alone in the picker. After adding a progression description, the respec summary listed Simple Weapons and Light Armour. The character sheet confirmed the proficiencies.
- **Annexation**. With Silenced active the action was grey and clicking it did not enter targeting. After Silence expired I targeted the ground and both allies gained Disengage. The initial prototype’s half-metre area values prevented targeting. The working version uses whole metres.
- **Two Fisherkings**. The test add-on granted both party members Peerless Healing. The player healed from 15 to 20 HP and gained 4 temporary HP. Repeating on self was denied. Healing Lae’zel worked. Lae’zel then healed the player, who showed two Royal Mercy marks and still had 4 temporary HP. Both casters’ attempts to heal the player again were denied. Both marks survived a respec to level 1, which also restored Voice 1. This checks targeting separately from the level-up picker.
- **Evil Eye**. The Sapped cultist could not be hexed while neutral. After the console made him hostile he saved against the AC version, received the one-turn effect and kept Under the Eye after that effect expired. The attack-roll version rejected him on the next turn. It worked on the other cultist, who failed his save and received the two-turn effect.

## Save evidence

The linked JSON files contain the main character’s actual class and level plus selected ability identifiers found across the party in the save. Those identifiers alone cannot prove which conditions were active. The paired images are BG3’s save previews with the interface hidden. The combat results above come from watching the game, its tooltips and its combat log.

| Fisherking QA save | Record | Image |
| --- | --- | --- |
| Level 1, Voice 1 | [Default](evidence/Default.json) | [Preview](evidence/Default.webp) |
| Level 1, Land 1 | [Land](evidence/Land.json) | [Preview](evidence/Land.webp) |
| Level 2, first hex | [Level 2](evidence/Level2.json) | [Preview](evidence/Level2.webp) |
| Level 2, Land 1 and Spear 1 | [Spear](evidence/Level2Spear.json) | [Preview](evidence/Level2Spear.webp) |
| Level 3, two Fisherkings | [Party](evidence/Level3.json) | [Preview](evidence/Level3.webp) |

## Package and profile

The installed copy and [workspace package](Fisherking.pak) matched at handoff. The SHA-256 digest was `2F7A5AEAEE5EF80504A537F2E64240199B0A2EB87C012D3E25CB0E83557F081F`. The round trip checked 19 package files and 246 English strings. [Verify.py](Verify.py) checks game references, icon and equipment names, integer fields, spell and status rules, action costs, progression and all 14 allocations. The original Lua suite reported 5,277 checks and the separate household, actions and workbench tests passed. These offline tests cover the design model beyond the playable levels.

The original 47-mod load order and graphics settings matched their backups after exit. The launcher was returned to Vulkan. BG3 downloaded seven existing subscriptions during setup. Fisherking is installed and disabled. FisherkingCheck was removed from Mods. The game uploaded the test saves to Steam Cloud. Use **Load Game** to select a normal campaign.

## Remaining tests

The next playthrough should level from 1 to 3 at ordinary XP, use a long rest to check hex resets, test Healing on a downed character, measure aura boundaries and movement after a mid-turn change, then pay Withers for a respec. Other open questions include overlapping auras, Slumber on successive targets, hirelings, controllers, multiplayer and compatibility with the original 47 mods. Levels above 3 retain the kit’s hit points and feat schedule without further Fisherking powers.

## Art direction

The [original crest](Crown.png) appears in the class picker, sheet and hotbar. Abilities currently reference existing BG3 icons and effects. For a first set of custom icons, I would start with Annexation, Blessed Land and Spear of Light. Those silhouettes also distinguish the allocations. Test them at hotbar size before generating variants.

My first choice for a limited budget is [Nano Banana 3 on OpenRouter](https://openrouter.ai/google/gemini-nano-banana-3). It supports transparent PNGs and separate layers, useful for reusing a base silhouette with different glows or accents. [GPT Image 2](https://openrouter.ai/openai/gpt-image-2) is another option for a painted concept, though its listing marks that endpoint for retirement. This comparison uses published model capabilities. No OpenRouter credits were spent.
