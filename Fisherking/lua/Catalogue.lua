return {["schema"]=1,["levels"]={
{["level"]=1,["veils"]=1,["capacity"]=1,["feat"]=0,["hex"]=0,["bind"]="",["feature"]="Voice, Blessed Land, attendants, minor veil"},
{["level"]=2,["veils"]=2,["capacity"]=1,["feat"]=0,["hex"]=1,["bind"]="Hands",["feature"]="First hex"},
{["level"]=3,["veils"]=2,["capacity"]=2,["feat"]=0,["hex"]=0,["bind"]="",["feature"]="Peerless Hex, improved capacity I"},
{["level"]=4,["veils"]=2,["capacity"]=2,["feat"]=1,["hex"]=1,["bind"]="Feet",["feature"]="Sanction and Servant available"},
{["level"]=5,["veils"]=3,["capacity"]=2,["feat"]=0,["hex"]=0,["bind"]="",["feature"]="Land improves, T rises to 2"},
{["level"]=6,["veils"]=3,["capacity"]=3,["feat"]=0,["hex"]=0,["bind"]="Head",["feature"]="Base capacity rises"},
{["level"]=7,["veils"]=3,["capacity"]=3,["feat"]=0,["hex"]=0,["bind"]="",["feature"]="Regal Presence, Peerless binding"},
{["level"]=8,["veils"]=4,["capacity"]=3,["feat"]=1,["hex"]=1,["bind"]="Wrist",["feature"]="First middle bind for a hex"},
{["level"]=9,["veils"]=4,["capacity"]=3,["feat"]=0,["hex"]=0,["bind"]="Voice",["feature"]="Land expands, hex reach"},
{["level"]=10,["veils"]=4,["capacity"]=3,["feat"]=0,["hex"]=0,["bind"]="Shoulders",["feature"]="T rises to 3"},
{["level"]=11,["veils"]=5,["capacity"]=4,["feat"]=0,["hex"]=0,["bind"]="",["feature"]="Improved capacity II, Royal Feast"},
{["level"]=12,["veils"]=5,["capacity"]=5,["feat"]=1,["hex"]=1,["bind"]="Headband",["feature"]="Major hexes available"},
{["level"]=13,["veils"]=5,["capacity"]=5,["feat"]=0,["hex"]=0,["bind"]="",["feature"]="Land gains an opening effect"},
{["level"]=14,["veils"]=6,["capacity"]=5,["feat"]=0,["hex"]=0,["bind"]="Neck",["feature"]="Sixth shaping slot"},
{["level"]=15,["veils"]=6,["capacity"]=5,["feat"]=0,["hex"]=0,["bind"]="",["feature"]="Twin Voice"},
{["level"]=16,["veils"]=6,["capacity"]=5,["feat"]=1,["hex"]=1,["bind"]="Belt",["feature"]="First high bind for a hex"},
{["level"]=17,["veils"]=7,["capacity"]=5,["feat"]=0,["hex"]=0,["bind"]="",["feature"]="Land expands, T rises to 4"},
{["level"]=18,["veils"]=7,["capacity"]=6,["feat"]=0,["hex"]=0,["bind"]="Chest",["feature"]="Base capacity rises"},
{["level"]=19,["veils"]=7,["capacity"]=7,["feat"]=1,["hex"]=0,["bind"]="",["feature"]="Improved capacity III"},
{["level"]=20,["veils"]=8,["capacity"]=7,["feat"]=0,["hex"]=1,["bind"]="Body",["feature"]="Grand hexes available"}
},["veils"]={
{["id"]="annex",["name"]="Annexation",["slot"]={
"Voice"
},["activation"]="Action / at will / 12 m",["base"]="Claim a point. Foes in a 2 m circle make a Strength save. On failure push them 1.5 m straight away from its centre. Allies caught inside may leave threatened spaces freely until their next turn ends.",["invest"]="Add 0.5 m to radius per E. At E3 the push becomes 3 m. At E6 failed saves also cost reactions for one turn.",["bind"]="Once per short rest, declare the point a border for two rounds. Enemies treat the circle as difficult terrain. Allies entering it gain the escape benefit once each.",["ref"]="Aziz"},
{["id"]="war",["name"]="Declaration of War",["slot"]={
"Voice"
},["activation"]="Action / at will / 18 m",["base"]="Name one enemy for two rounds. The first weapon hit by another party member against it each round deals +1d4 force. Keep one quarry per sovereign. Repeating the order replaces the mark without resetting the round limit.",["invest"]="Add E to that damage. At E4 the limit becomes two different attackers per round. Each gets one trigger.",["bind"]="Once per short rest while a quarry lives, spend a bonus action to call one spectral war hound for three turns. Its bite never consumes the mark. See the companion rules.",["ref"]="Aziz"},
{["id"]="interdict",["name"]="Interdiction",["slot"]={
"Voice"
},["activation"]="Action / at will / 12 m",["base"]="An enemy makes a Wisdom save. Failure denies reactions and subtracts 1 from its next attack before the end of its next turn. Success only denies opportunity attacks against you for that interval.",["invest"]="Subtract an additional H on failure. Increase reach by 1 m per E. At E5 the penalty affects its first two attacks.",["bind"]="Once per short rest, issue this order as a reaction before a visible enemy attacks an ally in your Land. Its current attack qualifies. No retroactive cancellation.",["ref"]="Playtest"},
{["id"]="mandate",["name"]="Divine Mandate",["slot"]={
"Voice"
},["activation"]="Action / short rest / 12 m",["base"]="Choose Halt or Approach. A failed Wisdom save costs the enemy its next action. Approach also directs safe movement toward you. Mental compulsion. No repeat against the same target this fight.",["invest"]="Add 1 m range per E. Choose a second distinct target at E3 and a third at E6. Roll separately.",["bind"]="Add Drop as a third order. On failure drop one held weapon instead of losing an action. A creature that cannot drop one suffers Halt. All orders share the same use.",["ref"]="Playtest"},
{["id"]="overture",["name"]="Diplomatic Overture",["slot"]={
"Voice"
},["activation"]="Action / at will / 12 m",["base"]="An ally disengages and gains +1.5 m movement until its next turn ends. Outside combat give a willing party member +1 Persuasion for their next check within ten turns. Only one pending introduction per source.",["invest"]="Add 1 m to movement per E. Social bonus becomes +2 at E3. The bonus ends on reshaping and cannot affect its creator.",["bind"]="Once per short rest extend the combat effect to all other allies in your Land and end Frightened on them. This still costs an action.",["ref"]="Playtest"},
{["id"]="stay",["name"]="Stay of Execution",["slot"]={
"Voice"
},["activation"]="Reaction / short rest / 9 m",["base"]="When a positive damage packet would down another conscious party member, reduce that packet by 1d8 + CHA. Use the resolved damage preview. Cannot answer falling into a chasm or instant death.",["invest"]="Add 2 per E to the reduction. Range grows by 1 m per E. Show the survival estimate before accepting.",["bind"]="If the packet still downs the recipient, immediately stabilise them. If this hook proves unreliable, use the pre-emptive ward described in the engineering notes.",["ref"]="Playtest"},
{["id"]="patent",["name"]="Royal Patent",["slot"]={
"Voice"
},["activation"]="Bonus action / at will / 12 m",["base"]="Commission another party member for two rounds. The next time they hit with a weapon they grant a different nearby ally 2 temporary HP. Choose the closest eligible ally within 6 m, then lowest stable ID. One patent pending.",["invest"]="Add E temporary HP and 1 m search radius per E. At E3 the attacker also gains half as many, rounded down.",["bind"]="Once per short rest the bearer may immediately move up to 3 m without provoking, using a free reposition button before expiry. This consumes no new attack.",["ref"]="Playtest"},
{["id"]="song",["name"]="Songstress's Voice",["slot"]={
"Voice"
},["activation"]="Action / short rest / concentration",["base"]="Sing for up to three rounds. In a 4.5 m radius allies suppress Charmed and Frightened. On first entry per performance, foes failing a Wisdom save lose reactions for one turn. Silence ends this song.",["invest"]="Expand by 1 m per E. At E3 a failed save also reduces speed by 3 m for one turn. At E6 give allies advantage against new fear effects.",["bind"]="On beginning the song cleanse existing Charmed and Frightened from affected allies. Once during the song spend a bonus action to move the centre to one visible ally within 12 m.",["ref"]="Ray"},
{["id"]="spear",["name"]="Loyal Paladin's Spear of Light",["slot"]={
"Hands"
},["activation"]="Action / at will / 2 m",["base"]="Form a spear for a single melee spell attack. Deal Td10 + CHA radiant on hit. It qualifies for Malefic Sanction. No equipped weapon, off-hand rider or Extra Attack is required.",["invest"]="Add E radiant to the same packet. The attack ignores mundane disarm. The spear disappears after the strike.",["bind"]="Throw the spear as a ranged spell attack at 12 m with the same dice and E, omitting CHA and Sanction. It returns immediately.",["ref"]="Vizier"},
{["id"]="darts",["name"]="Riven Darts",["slot"]={
"Hands"
},["activation"]="Action / at will / 18 m",["base"]="One ranged spell attack sends a fan of darts into a single target for Td8 force. One hit check and one damage packet protect against stacking damage riders.",["invest"]="Add 2 per E to the packet. At E4 ignore penalties imposed solely by low ground.",["bind"]="Once per short rest choose two different targets and make a separate attack against each for the normal damage. An unused second shot expires.",["ref"]="Vizier"},
{["id"]="storm",["name"]="Storm Gauntlets",["slot"]={
"Hands",
"Wrist"
},["activation"]="Action / at will / 2 m",["base"]="Make a melee spell attack for Td8 lightning. On a hit the target cannot make opportunity attacks against you for the rest of this turn. Qualifies for Sanction.",["invest"]="Add E to the damage. At E3 choose lightning or thunder on each cast. Match the damage type for splash.",["bind"]="Hands grants +CHA to the strike. Wrist unlocks a short-rest fork to one different enemy within 3 m of the target for Td6 of the chosen type, Dexterity save halves.",["ref"]="Vizier"},
{["id"]="web",["name"]="Lashing Spinnerets",["slot"]={
"Hands",
"Wrist"
},["activation"]="Action / at will / 12 m",["base"]="Launch a thread at one creature. On a failed Dexterity save reduce its speed by 3 m for one turn. Allies may instead accept a 1.5 m pull toward you. Stop before a hazard or occupied cell.",["invest"]="Add 1 m range per E and 1.5 m to the friendly pull per H, maximum 6 m.",["bind"]="Hands adds a bonus action self-pull up to 6 m to a visible floor once per short rest. Wrist adds a once per short rest enemy variant that Enwebs for one turn on failure.",["ref"]="Vizier"},
{["id"]="boots",["name"]="Coward's Boots",["slot"]={
"Feet"
},["activation"]="Passive / self",["base"]="Increase movement by 1.5 m. The first time you leave melee reach on your turn, the nearest threatening creature has disadvantage on that opportunity attack.",["invest"]="Add 0.5 m per E. Changing speed never replenishes distance already travelled.",["bind"]="Disengage as a bonus action. Once per short rest this Disengage also grants Dash. Use distinct buttons so the limited use is intentional.",["ref"]="Vizier"},
{["id"]="snow",["name"]="Polar Snowshoes",["slot"]={
"Feet"
},["activation"]="Passive / toggle / self",["base"]="You ignore ice slip checks. While enabled, enemies beginning their turn within 1.5 m lose 1.5 m movement for that turn. It never creates an ice surface.",["invest"]="Expand the radius by 0.5 m per E. At E4 slow by 3 m instead. A target takes only the stronger movement penalty from these shoes or Suffer.",["bind"]="Once per short rest spend an action to pulse cold within the current radius. Enemies take Td6 + E cold, Constitution save halves.",["ref"]="Vizier"},
{["id"]="helm",["name"]="Sentinel's Helm",["slot"]={
"Head"
},["activation"]="Passive / self",["base"]="Gain +1 Perception and Insight. Once per short rest spend a bonus action to mark a visible enemy within 12 m. It cannot turn invisible for two turns on a failed Wisdom save.",["invest"]="Add H to both skills and E metres to marking range. Never reveal unobserved actors through geometry.",["bind"]="Gain advantage on checks to resist being Surprised where a roll exists. Otherwise grant +1 initiative as the fixed BG3 adaptation. Snapshot initiative at combat entry.",["ref"]="Vizier"},
{["id"]="gaze",["name"]="Stare of the Ghaele",["slot"]={
"Head"
},["activation"]="Action / at will / 12 m",["base"]="A visible foe makes a Wisdom save. On failure it is Shaken for one turn, taking -1 to attack rolls. This counts as fear. An immune enemy ignores the entire effect.",["invest"]="Add H to the penalty, capped at -3, and E metres to reach. Use the stronger of Shaken and Interdiction on each attack.",["bind"]="Once per short rest replace Shaken with Frightened for one turn on failure. A successful save still applies Shaken for one turn to a fear-susceptible target.",["ref"]="Vizier"},
{["id"]="earth",["name"]="Ditchdigger's Armlets",["slot"]={
"Wrist"
},["activation"]="Action / short rest / 15 m",["base"]="Break the ground in a 3 m radius. All creatures there take (T+1)d6 bludgeoning, Dexterity save halves. Ground remains difficult for two rounds. No terrain mesh changes.",["invest"]="Add 2 per E to the damage before halving. At E3 choose to spare allies the damage. Terrain still affects everyone.",["bind"]="Enemies failing the save also fall Prone for one turn. Flight and immunity to prone still work. A successful save never knocks down.",["ref"]="Vizier"},
{["id"]="wards",["name"]="Thurston's Bladewards",["slot"]={
"Wrist"
},["activation"]="Reaction / once per round / self",["base"]="When hit by slashing damage, reduce that packet by 2. Resolve at the damage interrupt and consume your reaction only when accepted.",["invest"]="Add E to reduction. At E3 it also accepts piercing and at E6 bludgeoning.",["bind"]="Extend the reaction to another party member within 6 m. Do not combine with Stay on the same packet from this source.",["ref"]="Vizier"},
{["id"]="brooch",["name"]="Bralani's Brooch",["slot"]={
"Shoulders",
"Neck"
},["activation"]="Passive / self",["base"]="Reduce the first instance of lightning damage suffered each round by 2. Track the round on the actor even if the brooch is replaced.",["invest"]="Add 2 per E to the reduction. At E3 choose lightning or thunder when shaping for the day.",["bind"]="Shoulders adds a reaction to push a melee attacker back 3 m on a failed Strength save, once per short rest. Neck grants the reduction to one other nearby ally of your choice within 6 m at round start.",["ref"]="Vizier"},
{["id"]="gorget",["name"]="Gorget of the Wyrm",["slot"]={
"Shoulders",
"Neck"
},["activation"]="Action / short rest / 6 m cone",["base"]="Choose acid, fire or cold when shaping. Breathe that element at all creatures in the cone for (T+2)d6. Dexterity save halves. Uses no equipment slot.",["invest"]="Add 2 per E before the save. At E4 gain an optional 9 m cone.",["bind"]="Shoulders grants resistance to the chosen type. Neck lets you use a 12 m line instead and adds CHA to the damage once per target. Both shapes use one cooldown.",["ref"]="Vizier"},
{["id"]="eye",["name"]="Eye of the Oracle",["slot"]={
"Headband"
},["activation"]="Reaction / short rest / 12 m",["base"]="When another party member fails a save, offer 1d4 to add to that roll. The original die stands. A natural failure or impossible rescue suppresses the prompt.",["invest"]="Add H to the die result and E metres to reach. Spend the use even if the improved roll fails.",["bind"]="Allow failed attack rolls as a trigger too. All triggers draw from the same charge. This cannot intervene in dialogue.",["ref"]="Vizier"},
{["id"]="crown",["name"]="Crown of Inevitable Command",["slot"]={
"Headband"
},["activation"]="Action / at will / 12 m",["base"]="Expose one enemy. Subtract 1 from its next Intelligence, Wisdom or Charisma save against another party member before your next turn. One outstanding mark. The first qualifying roll consumes it.",["invest"]="Reach increases by E metres. At E3 subtract 2 instead. No stacking with the save penalty from Suffer. Apply the larger penalty.",["bind"]="Once per short rest when the mark is consumed and the save fails, deny that creature reactions for one turn and deal Td6 psychic.",["ref"]="Vizier"},
{["id"]="collar",["name"]="Collar of Skilled Instruction",["slot"]={
"Neck"
},["activation"]="Bonus action / at will / 9 m",["base"]="Coach another active party member. Give +1 to the next attack roll it makes before the end of its next turn. It loses the bonus after that roll. One pupil at a time.",["invest"]="Add E metres to range. At E3 give +2 instead. Never add to a roll that already used Fortune from this source.",["bind"]="Once per short rest, use an action to Help one downed party member inside the current range. Use ordinary Help restrictions and no healing riders.",["ref"]="Vizier"},
{["id"]="pendant",["name"]="Pack Binder's Pendant",["slot"]={
"Neck"
},["activation"]="Passive / self and companion",["base"]="Your controlled summons within 4.5 m gain +1 AC. You gain +1 Animal Handling even with no summon. Summons of other casters receive nothing.",["invest"]="Add E metres to range and H to Animal Handling. Replacing a summon grants no new activation.",["bind"]="Once per short rest, as a bonus action, exchange places with your spectral hound or a willing controlled summon in range. Both destinations must be safe and reachable.",["ref"]="Playtest"},
{["id"]="girdle",["name"]="Stone Giant's Girdle",["slot"]={
"Belt",
"Body"
},["activation"]="Passive / combat entry",["base"]="When initiative begins gain 3 temporary HP once per short rest. No reset from moving points, re-entering combat or cycling veils. Keep only the larger temporary pool.",["invest"]="Add 2 per E at trigger time. Changing E afterwards never refreshes this grant.",["bind"]="Belt grants advantage on Strength saves against forced movement. Body additionally prevents one involuntary push each short rest via an optional reaction.",["ref"]="Vizier"},
{["id"]="cinch",["name"]="Cerebral Catastrophe Cinch",["slot"]={
"Belt"
},["activation"]="Reaction / short rest / 12 m",["base"]="After a visible enemy completes a levelled spell, strike it for (T+1)d6 psychic. An Intelligence save halves damage. This does not cancel the original spell.",["invest"]="Add E to damage and E metres to reach. Normal concentration checks may follow the damage.",["bind"]="On a failed save prevent the enemy from taking reactions until its next turn ends. Ignore scrolls and powers without a spell level if classification is uncertain.",["ref"]="Vizier"},
{["id"]="heart",["name"]="Heart of the Wight",["slot"]={
"Chest"
},["activation"]="Passive / self",["base"]="Gain advantage against Frightened and reduce the first packet of necrotic damage you suffer each round by 2. Remain a living creature.",["invest"]="Add 2 per E to that reduction. At E4 become immune to Frightened instead of having advantage.",["bind"]="Once per long rest when reduced to zero by damage, drop to 1 HP instead. Offer only if an earlier death-prevention effect did not fire. Cannot stop scripted death.",["ref"]="Vizier"},
{["id"]="vest",["name"]="Vestments of the Maharaja",["slot"]={
"Chest"
},["activation"]="Passive / self",["base"]="Gain +1 Persuasion and Intimidation. On entering combat, the nearest conscious ally within 6 m gains 2 temporary HP once per short rest.",["invest"]="Add H to the skill bonuses and E to temporary HP. Use only the greater skill bonus where Regal Presence overlaps.",["bind"]="Once per long rest spend an action to rally other party members within your Land. They gain 10 + CHA + E temporary HP and end Frightened.",["ref"]="Vizier"},
{["id"]="shroud",["name"]="Bloody Shroud",["slot"]={
"Body"
},["activation"]="Passive / toggle / 3 m",["base"]="When a hostile Bleeding creature starts its turn nearby it suffers 1d4 necrotic. Once per target turn across all shrouds. Cannot apply its own Bleeding trigger.",["invest"]="Add E to damage and 0.5 m per E to radius. Exclude constructs, undead and bloodless actors.",["bind"]="Once per short rest spend an action to rend enemies in the radius for 5d6 necrotic. A Constitution save halves and prevents two turns of Bleeding. The burst itself has no pulse.",["ref"]="Vizier"},
{["id"]="robe",["name"]="Robe of the Forgotten Deity",["slot"]={
"Body"
},["activation"]="Passive / self",["base"]="Gain +1 Stealth. At combat start the first ranged attack against you has disadvantage until the end of round one. Break concealment early by attacking or harming a creature.",["invest"]="Add H to Stealth. At E3 the protection covers the first two ranged attacks. Changing tiers cannot restore a consumed defence.",["bind"]="Once per long rest as an action become Invisible for two turns and shed enemy marks created by this mod. Normal invisibility breaks apply. No extra turn or forced combat exit.",["ref"]="Vizier"}
},["hexes"]={
{["id"]="evil",["name"]="Evil Eye",["min"]=2,["tag"]="foe",["activation"]="Action / 12 m / target",["effect"]="Choose attack rolls or AC. The enemy takes -2 to that statistic for two turns on a failed Wisdom save. Success gives -1 until its next turn starts. Both choices share the target limit.",["middle"]="Extend failure by one turn."},
{["id"]="fortune",["name"]="Fortune",["min"]=2,["tag"]="friend",["activation"]="Action / 12 m / target",["effect"]="Give one ally advantage on their next attack or save, whichever comes first within two turns. Ineligible rolls do not consume it. Can target yourself.",["middle"]="Protect two rolls in that window."},
{["id"]="misfortune",["name"]="Misfortune",["min"]=2,["tag"]="foe",["activation"]="Action / 12 m / target",["effect"]="Wisdom save or suffer disadvantage on the next two attack rolls within two turns. Count actual attack rolls, including attacks of opportunity. Does not penalise saving throws.",["middle"]="Affect three rolls instead."},
{["id"]="slumber",["name"]="Slumber",["min"]=2,["tag"]="foe",["activation"]="Action / 12 m / target",["effect"]="Wisdom save or Sleep for one turn, ending on damage or Help. Applies standard sleep immunities. One sleeping target per caster. Using Slumber again releases the first.",["middle"]="After waking, lose reactions until the next turn ends."},
{["id"]="heal",["name"]="Healing",["min"]=2,["tag"]="friend",["activation"]="Action / touch / target",["effect"]="A living party member recovers Td8 + CHA HP. May revive a downed ally. No undead, constructs or summons. This is magical healing for item triggers.",["middle"]="Add 1d8 to the heal."},
{["id"]="ward",["name"]="Ward",["min"]=2,["tag"]="friend",["activation"]="Action / 12 m / target",["effect"]="One other party member gains +2 AC for three turns or until hit. Maintain one Ward at a time. A new one ends the first.",["middle"]="The first hit also deals 1d8 less damage."},
{["id"]="prerog",["name"]="Royal Prerogative",["min"]=2,["tag"]="utility",["activation"]="Action / long rest",["effect"]="Outside combat replace one shaped veil, preserving a legal Voice count. In combat pay an action on your turn. Keep the same slot and its points. End old ongoing effects. No refresh of uses, no changing Peerless Hex.",["middle"]="-"},
{["id"]="flight",["name"]="Flight",["min"]=2,["tag"]="utility",["activation"]="Bonus action / self",["effect"]="Grant yourself Feather Fall for ten turns at will. From level 5 also Fly for three turns once per short rest. Only the flight mode requires concentration.",["middle"]="-"},
{["id"]="cup",["name"]="King's Cup",["min"]=2,["tag"]="utility",["activation"]="Action / touch / short rest",["effect"]="Serve one living party member. Choose either cure Poisoned and restore 1d6 + CHA HP, or grant poison resistance and 2T temporary HP for ten turns. Creates no inventory item.",["middle"]="-"},
{["id"]="cackle",["name"]="Cackle",["min"]=2,["tag"]="utility",["activation"]="Bonus action / at will",["effect"]="Extend your active failed Evil Eyes, Wards and Misfortunes inside Blessed Land by one turn each. Once per application. Never replenish trigger counts. Silence prevents use.",["middle"]="-"},
{["id"]="sanction",["name"]="Malefic Sanction",["min"]=4,["tag"]="utility",["activation"]="Bonus action / after your hit",["effect"]="Choose one known hostile basic target hex at preparation. After your spear or melee Storm hit, deliver it to the same living enemy on this turn, with the usual save and lock. Once per turn. Requires an eligible hex.",["middle"]="-"},
{["id"]="servant",["name"]="Most Trusted Servant",["min"]=4,["tag"]="utility",["activation"]="Passive / attendant upgrade",["effect"]="Choose a second distinct office at dawn. Your existing attendants provide both standing services. In combat you can issue one free order per office on your turn. The orders cannot both be spent on the same office. The roster and any rest charges remain shared.",["middle"]="-"},
{["id"]="castle",["name"]="Castle",["min"]=12,["tag"]="major",["activation"]="Action / long rest / concentration",["effect"]="Establish a safe point within 12 m for three rounds. Allies in 4.5 m gain +2 AC against ranged attacks and ignore difficult terrain. Grant 12 temporary HP once per ally on first entry. The castle stays where placed, even if your Land moves.",["middle"]="-"},
{["id"]="roads",["name"]="Builder of Roads",["min"]=12,["tag"]="major",["activation"]="Bonus action / short rest",["effect"]="Lay a straight road to a visible floor within 18 m for two rounds. Each conscious party member can make one free transit between its endpoints on their own turn. No blocked lines, walls, combat exits or changes of region.",["middle"]="-"},
{["id"]="court",["name"]="Call to Court",["min"]=12,["tag"]="friend",["activation"]="Action / 18 m / short rest",["effect"]="Bring one willing party member onto safe ground beside you. Consent applies to other players. Once, before their next turn ends, they may return for free to the original legal spot. Peerless grants +1 m initial reach per E and 2E temporary HP on arrival.",["middle"]="Return remains available for a second turn."},
{["id"]="agony",["name"]="Agony",["min"]=12,["tag"]="foe",["activation"]="Action / 15 m / short rest",["effect"]="Constitution save or become wracked for two turns. Take 4d8 psychic now and 2d8 at the end of the first affected turn. While wracked, cannot take reactions. Success halves the initial packet and prevents the rest.",["middle"]="Add 1d8 to the delayed damage."},
{["id"]="dominion",["name"]="Spiritual Dominion",["min"]=20,["tag"]="grand",["activation"]="Reaction / once per round",["effect"]="A foe crossing your Land on its own move may receive a known basic hostile target hex. Burn 1 free essence. Respect its save and target limit. Once per long rest burn a second point to add a different eligible hex to that same crossing. See trigger rules.",["middle"]="-"},
{["id"]="mien",["name"]="Divine Mien",["min"]=20,["tag"]="grand",["activation"]="Action / long rest / concentration",["effect"]="Foes already in your Land make a Wisdom save. Failure incapacitates and sets movement to zero for up to two turns. Repeat at end of turn. Damaging ANY affected foe ends this entire audience. Mental compulsion. No new entrants.",["middle"]="-"},
{["id"]="legacy",["name"]="Legacy",["min"]=20,["tag"]="grand",["activation"]="Reaction / long rest",["effect"]="When another party member inside your Land is downed, create two stationary sentinels beside them for three rounds. At the end of your turns each grants the nearest injured party member within 6 m 10 temporary HP. Once per recipient per round. See sentinel rules.",["middle"]="-"},
{["id"]="enmity",["name"]="Enmity Unending",["min"]=20,["tag"]="grand",["activation"]="Action / long rest",["effect"]="Curse a 6 m radius within 12 m for three rounds. Hostiles beginning their turn there take 4d8 necrotic, Constitution save halves. Failure also prevents healing for that turn. No entry damage. Once per actor turn across all such zones.",["middle"]="-"}
},["presets"]={
{["id"]="ford",["name"]="At the ford",["level"]=1,["mode"]="Flourish",["save"]="Dexterity",["social"]="Persuasion",["office"]="Lamplighter",["known"]={

},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=0},
{["id"]="staff",["slot"]="Attendants",["e"]=0}
},["intent"]="Keep the bridge clear. Shift the single point from the push radius to the aura when the rear guard needs cover.",["affinity"]="fire",["ward"]="lightning",["sanction"]="",["second"]=""},
{["id"]="iron",["name"]="First audience",["level"]=3,["mode"]="Suffer",["save"]="Wisdom",["social"]="Intimidation",["office"]="Cupbearer",["known"]={
"evil"
},["positions"]={
{["id"]="interdict",["slot"]="Voice",["e"]=1},
{["id"]="evil",["slot"]="Hands",["e"]=2},
{["id"]="land",["slot"]="Land",["e"]=0},
{["id"]="staff",["slot"]="Attendants",["e"]=0}
},["intent"]="The hex takes a shaping slot. Its save rises at E2 but it cannot gain a low bind until level 7.",["affinity"]="fire",["ward"]="lightning",["sanction"]="",["second"]=""},
{["id"]="aziz",["name"]="The spear and the hound",["level"]=7,["mode"]="Suffer",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["known"]={
"evil",
"sanction"
},["positions"]={
{["id"]="war",["slot"]="Voice",["e"]=1},
{["id"]="spear",["slot"]="Hands",["e"]=3},
{["id"]="evil",["slot"]="Feet",["e"]=2},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=0},
{["id"]="regal",["slot"]="Presence",["e"]=0}
},["intent"]="Attack in melee and spend the bonus action on Sanction, or move two points from the spear to the Voice for an ally's turn. The hound arrives at level 9.",["affinity"]="fire",["ward"]="lightning",["sanction"]="evil",["second"]=""},
{["id"]="haven",["name"]="A moving refuge",["level"]=12,["mode"]="Flourish",["save"]="Constitution",["social"]="Persuasion",["office"]="Cupbearer",["known"]={
"heal",
"fortune",
"prerog",
"castle"
},["positions"]={
{["id"]="stay",["slot"]="Voice",["e"]=3},
{["id"]="heal",["slot"]="Shoulders",["e"]=2},
{["id"]="wards",["slot"]="Wrist",["e"]=1},
{["id"]="boots",["slot"]="Feet",["e"]=1},
{["id"]="eye",["slot"]="Headband",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=4},
{["id"]="staff",["slot"]="Attendants",["e"]=0},
{["id"]="regal",["slot"]="Presence",["e"]=0}
},["intent"]="Protect a concentrating ally. Before a dangerous crossing, move two points from Healing to Stay, or keep the bonus action for Disengage.",["affinity"]="fire",["ward"]="lightning",["sanction"]="",["second"]=""},
{["id"]="twin",["name"]="Two proclamations",["level"]=15,["mode"]="Suffer",["save"]="Dexterity",["social"]="Deception",["office"]="Valet",["known"]={
"evil",
"misfortune",
"cackle",
"roads"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=3},
{["id"]="war",["slot"]="Voice2",["e"]=4},
{["id"]="earth",["slot"]="Wrist",["e"]=3},
{["id"]="helm",["slot"]="Head",["e"]=0},
{["id"]="brooch",["slot"]="Shoulders",["e"]=0},
{["id"]="evil",["slot"]="Feet",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=3},
{["id"]="staff",["slot"]="Attendants",["e"]=0},
{["id"]="regal",["slot"]="Presence",["e"]=0}
},["intent"]="One point stays free for a low bind. Spread out around the breach or focus the party on a single quarry.",["affinity"]="fire",["ward"]="lightning",["sanction"]="",["second"]=""},
{["id"]="dusk",["name"]="The last crossing",["level"]=20,["mode"]="Suffer",["save"]="Wisdom",["social"]="Intimidation",["office"]="Lamplighter",["known"]={
"evil",
"sanction",
"slumber",
"agony",
"court",
"dominion"
},["positions"]={
{["id"]="war",["slot"]="Voice",["e"]=4},
{["id"]="interdict",["slot"]="Voice2",["e"]=1},
{["id"]="spear",["slot"]="Hands",["e"]=3},
{["id"]="evil",["slot"]="Belt",["e"]=2},
{["id"]="wards",["slot"]="Wrist",["e"]=1},
{["id"]="heart",["slot"]="Chest",["e"]=0},
{["id"]="robe",["slot"]="Body",["e"]=0},
{["id"]="eye",["slot"]="Headband",["e"]=2},
{["id"]="land",["slot"]="Land",["e"]=5},
{["id"]="staff",["slot"]="Attendants",["e"]=0},
{["id"]="regal",["slot"]="Presence",["e"]=0}
},["intent"]="The two spare points can power a double crossing response. Move them into the spear instead if the enemy has stopped moving.",["affinity"]="fire",["ward"]="lightning",["sanction"]="evil",["second"]=""}
},["bind"]={["Hands"]=2,["Feet"]=4,["Head"]=6,["Wrist"]=8,["Voice"]=9,["Shoulders"]=10,["Headband"]=12,["Neck"]=14,["Belt"]=16,["Chest"]=18,["Body"]=20,["Voice2"]=15},["examples"]={
{["level"]=1,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="",["known"]={

},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=0},
{["id"]="staff",["slot"]="Attendants",["e"]=0}
}},
{["level"]=2,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="",["known"]={
"evil"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=1},
{["id"]="spear",["slot"]="Hands",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=0},
{["id"]="staff",["slot"]="Attendants",["e"]=0}
}},
{["level"]=3,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="",["known"]={
"evil"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=1},
{["id"]="spear",["slot"]="Hands",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=0}
}},
{["level"]=4,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=1},
{["id"]="spear",["slot"]="Hands",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=1}
}},
{["level"]=5,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=1},
{["id"]="spear",["slot"]="Hands",["e"]=1},
{["id"]="boots",["slot"]="Feet",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=1}
}},
{["level"]=6,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=1},
{["id"]="boots",["slot"]="Feet",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=1}
}},
{["level"]=7,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=1},
{["id"]="boots",["slot"]="Feet",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=1},
{["id"]="regal",["slot"]="Presence",["e"]=1}
}},
{["level"]=8,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction",
"fortune"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=1},
{["id"]="boots",["slot"]="Feet",["e"]=1},
{["id"]="eye",["slot"]="Headband",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=1},
{["id"]="regal",["slot"]="Presence",["e"]=1}
}},
{["level"]=9,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction",
"fortune"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=2},
{["id"]="boots",["slot"]="Feet",["e"]=1},
{["id"]="eye",["slot"]="Headband",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=1},
{["id"]="regal",["slot"]="Presence",["e"]=1}
}},
{["level"]=10,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction",
"fortune"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=2},
{["id"]="boots",["slot"]="Feet",["e"]=2},
{["id"]="eye",["slot"]="Headband",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=1},
{["id"]="regal",["slot"]="Presence",["e"]=1}
}},
{["level"]=11,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction",
"fortune"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=2},
{["id"]="boots",["slot"]="Feet",["e"]=2},
{["id"]="eye",["slot"]="Headband",["e"]=1},
{["id"]="helm",["slot"]="Head",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=1},
{["id"]="regal",["slot"]="Presence",["e"]=1}
}},
{["level"]=12,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction",
"fortune",
"court"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=2},
{["id"]="boots",["slot"]="Feet",["e"]=2},
{["id"]="eye",["slot"]="Headband",["e"]=2},
{["id"]="helm",["slot"]="Head",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=1},
{["id"]="regal",["slot"]="Presence",["e"]=1}
}},
{["level"]=13,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction",
"fortune",
"court"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=2},
{["id"]="boots",["slot"]="Feet",["e"]=2},
{["id"]="eye",["slot"]="Headband",["e"]=2},
{["id"]="helm",["slot"]="Head",["e"]=2},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=1},
{["id"]="regal",["slot"]="Presence",["e"]=1}
}},
{["level"]=14,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction",
"fortune",
"court"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=2},
{["id"]="boots",["slot"]="Feet",["e"]=2},
{["id"]="eye",["slot"]="Headband",["e"]=2},
{["id"]="helm",["slot"]="Head",["e"]=2},
{["id"]="wards",["slot"]="Wrist",["e"]=1},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=1},
{["id"]="regal",["slot"]="Presence",["e"]=1}
}},
{["level"]=15,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction",
"fortune",
"court"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=2},
{["id"]="boots",["slot"]="Feet",["e"]=2},
{["id"]="eye",["slot"]="Headband",["e"]=2},
{["id"]="helm",["slot"]="Head",["e"]=2},
{["id"]="wards",["slot"]="Wrist",["e"]=2},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=1},
{["id"]="regal",["slot"]="Presence",["e"]=1}
}},
{["level"]=16,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction",
"fortune",
"court",
"agony"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=2},
{["id"]="boots",["slot"]="Feet",["e"]=2},
{["id"]="eye",["slot"]="Headband",["e"]=2},
{["id"]="helm",["slot"]="Head",["e"]=2},
{["id"]="wards",["slot"]="Wrist",["e"]=2},
{["id"]="land",["slot"]="Land",["e"]=2},
{["id"]="staff",["slot"]="Attendants",["e"]=1},
{["id"]="regal",["slot"]="Presence",["e"]=1}
}},
{["level"]=17,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction",
"fortune",
"court",
"agony"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=2},
{["id"]="boots",["slot"]="Feet",["e"]=2},
{["id"]="eye",["slot"]="Headband",["e"]=2},
{["id"]="helm",["slot"]="Head",["e"]=2},
{["id"]="wards",["slot"]="Wrist",["e"]=2},
{["id"]="gorget",["slot"]="Shoulders",["e"]=2},
{["id"]="land",["slot"]="Land",["e"]=1},
{["id"]="staff",["slot"]="Attendants",["e"]=1},
{["id"]="regal",["slot"]="Presence",["e"]=1}
}},
{["level"]=18,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction",
"fortune",
"court",
"agony"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=2},
{["id"]="boots",["slot"]="Feet",["e"]=2},
{["id"]="eye",["slot"]="Headband",["e"]=2},
{["id"]="helm",["slot"]="Head",["e"]=2},
{["id"]="wards",["slot"]="Wrist",["e"]=2},
{["id"]="gorget",["slot"]="Shoulders",["e"]=2},
{["id"]="land",["slot"]="Land",["e"]=2},
{["id"]="staff",["slot"]="Attendants",["e"]=1},
{["id"]="regal",["slot"]="Presence",["e"]=1}
}},
{["level"]=19,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction",
"fortune",
"court",
"agony"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=2},
{["id"]="boots",["slot"]="Feet",["e"]=2},
{["id"]="eye",["slot"]="Headband",["e"]=2},
{["id"]="helm",["slot"]="Head",["e"]=2},
{["id"]="wards",["slot"]="Wrist",["e"]=2},
{["id"]="gorget",["slot"]="Shoulders",["e"]=2},
{["id"]="land",["slot"]="Land",["e"]=2},
{["id"]="staff",["slot"]="Attendants",["e"]=2},
{["id"]="regal",["slot"]="Presence",["e"]=1}
}},
{["level"]=20,["mode"]="Flourish",["save"]="Wisdom",["social"]="Persuasion",["office"]="Lamplighter",["second"]="",["ward"]="lightning",["affinity"]="fire",["sanction"]="evil",["known"]={
"evil",
"sanction",
"fortune",
"court",
"agony",
"dominion"
},["positions"]={
{["id"]="annex",["slot"]="Voice",["e"]=2},
{["id"]="spear",["slot"]="Hands",["e"]=2},
{["id"]="boots",["slot"]="Feet",["e"]=2},
{["id"]="eye",["slot"]="Headband",["e"]=2},
{["id"]="helm",["slot"]="Head",["e"]=2},
{["id"]="wards",["slot"]="Wrist",["e"]=2},
{["id"]="gorget",["slot"]="Shoulders",["e"]=2},
{["id"]="heart",["slot"]="Chest",["e"]=2},
{["id"]="land",["slot"]="Land",["e"]=2},
{["id"]="staff",["slot"]="Attendants",["e"]=1},
{["id"]="regal",["slot"]="Presence",["e"]=1}
}}
}}
