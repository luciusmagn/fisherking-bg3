"""Named treasures. Inventory lore, bonuses and the player's field guide share this record."""
from .Collections import collection,lines,houses
import re
sites={
 'Fordkeeper':('FOR_DeathOfATrueSoul_SeluneStash','Owlbear Nest','Open the gilded chest by the shrine of Selûne.'),
 'Whisper':('UND_Tower_AmuletDetectThoughts_Chest','Arcane Tower','Search the small gilded chest beside the basement lift for Uncovered Mysteries.'),
 'FirstCall':('GOB_Festivities_Trader','Goblin Camp','Buy the pieces from Grat the Trader in the courtyard.'),
 'Hedgewalker':('HAG_WoodWoad_Chest','Sunlit Wetlands','Search the chest by the wood woads and ancient tree.'),
 'Turnkey':('GOB_Minthara_Chest','Shattered Sanctum','Open Minthara’s chest near the war map.'),
 'WoundedCrown':('MOO_KethhericPersonalBelonging_Chest','Moonrise Towers','Search the personal chest in Ketheric’s quarters.'),
 'LastWord':('S_SHA_SilentLibrary_HiddenStash','Gauntlet of Shar','Solve the riddle in the Silent Library and search the hidden treasure behind the gate.'),
 'WarCry':('HAV_HarperQuarterMaster_Magic_Trade','Last Light Inn','Buy the pieces from Quartermaster Talli.'),
 'ThornGuard':('SCL_MasonGuild_Chest','Reithwin Town','Search the gilded chest in the secret chamber beneath the Masons’ Guild.'),
 'LivingPrison':('MOO_ConfiscatedGoods','Moonrise Towers Prison','Find the confiscated goods chest in the prison tower.'),
 'LivingCourt':('LOW_WQH_AllandraChest','Water Queen’s House','Find Allandra Grey’s chest in the temple.'),
 'SilverTongue':('LOW_Figaro_Trade','Facemaker’s Boutique','Buy the pieces from Figaro Pennygood in the Lower City.'),
 'GoldenHerald':('WYR_Danthelon_Trader','Wyrm’s Crossing','Buy the pieces from Entharl Danthelon at his Dancing Axe.'),
 'MayRevel':('WYR_Circus_KoboldMerchant','Circus of the Last Days','Buy the pieces from Popper before the circus leaves Rivington.'),
 'HighJustice':('LOW_StormshoreTabernacle_Tyr_Treasure','Stormshore Tabernacle','Find Tyr’s offering chest in the cellar. Taking offerings can bring a curse.')}
conditions={
 'Wayfarer':'As a Wayfarer with your household on duty and at least 1 essence in Royal Attendants, ',
 'Enthraller':'As an Enthraller with Blessed Land active and at least 1 essence invested in it, ',
 'Ruler':'As a Voice of the Ruler with at least 1 essence in a Voice veil, ',
 'May':'As a May King with your leaf spirit summoned and conscious, ',
 'Warden':'As a Warden with your Containment Field active and at least 1 essence invested in it, '}
# Body, boots, head. The chest's rider is conditioned on a live court status.
records={}
def suit(title,story,body,boots,head):
    p,line=collection[title]
    act=list(lines).index(line)+1
    label='The '+re.sub('([a-z])([A-Z])',r'\1 \2',title)
    for n,(part,row) in enumerate(zip(['','Boots','Head'],[(label,story,*body),boots,head])):
        name,lore,perk,effect,bonus=row
        tip=conditions[p]+effect[0].lower()+effect[1:] if not part else effect
        records[title+part]=dict(name=name,description=lore,perk=perk,tip=tip,boost=bonus,
            path=p,act=act,part=part,title=title,icon='insignia'+str(16*(21+act)+3*houses.index(p)+n),
            ac=[12,14,13][act-1] if not part else 0,
            value=([185,440,760] if not part else [80,190,340] if part=='Boots' else [105,240,395])[act-1],
            rarity=['Uncommon','Rare','VeryRare'][act-1])

suit('Fordkeeper','A kingfisher dives down the back of the mantle. A small boy stitched it there so his father could find the ford even in a flood.',
 ('Sound the Crossing','Gain +1 to Saving Throws and 1.5 m of movement.','RollBonus(SavingThrow,1);ActionResource(Movement,1.5,0)'),
 ('Stepping Stones','The soles bear the impressions of seven pebbles. The last is still lodged in the heel.','Sure Crossing','Gain +2 to Acrobatics and immunity to slipping on ice.','Skill(Acrobatics,2);StatusImmunity(PRONE_ICE)'),
 ('The River Pilot','The blue stone always feels cold, even by a winter fire.','Read the Current','Gain +2 to Perception and +1 to Survival.','Skill(Perception,2);Skill(Survival,1)'))
suit('Whisper','Three gold chains are sewn into the scarf. Hold them to your ear and you can hear the last promise made in its presence.',
 ('Between Breaths','Gain +1 to Spell Save DC and +2 to Stealth.','SpellSaveDC(1);Skill(Stealth,2)'),
 ('The Eavesdropper','Soft rose cord covers every metal eyelet. No buckle can betray a step.','Leave No Rustle','Gain Advantage on Stealth checks.','Advantage(Skill,Stealth)'),
 ('Pearls of Confidence','The pearls are hollow. A sliver of paper curls inside each one.','An Ear for Secrets','Gain +2 to Insight and +1 to Deception.','Skill(Insight,2);Skill(Deception,1)'))
suit('FirstCall','A dent mars the bell of the little horn. Its first owner beat it against a gate until the guard woke and let the refugees in.',
 ('Muster at Dawn','Gain +1 to melee weapon Attack Rolls and +1 to Initiative.','RollBonus(MeleeWeaponAttack,1);Initiative(1)'),
 ('Double Time','These marching wraps are knotted in pairs. A recruit learned to tie one while a veteran tied the other.','Quick March','Gain 1.5 m of movement and +1 to Athletics.','ActionResource(Movement,1.5,0);Skill(Athletics,1)'),
 ('The Vanguard','The three chevrons were struck from the brass of a broken horn.','Take the Van','Gain +2 to Initiative.','Initiative(2)'))
suit('Hedgewalker','A leaf spirit climbed into the wicker collar during a rainstorm. It has been offering directions ever since.',
 ('Green Counsel','Gain +1 to Armour Class and +1 to Saving Throws.','AC(1);RollBonus(SavingThrow,1)'),
 ('Briar Paths','A burr in the left cuff opens into a small white flower whenever its wearer loses the trail.','Through the Thicket','Gain 1.5 m of movement and +2 to Survival.','ActionResource(Movement,1.5,0);Skill(Survival,2)'),
 ('Crown of the Hedgerow','Two kinds of blossom grow on a single stem. Both smell faintly of rain.','Birdsong','Gain +2 to Nature and +2 to Animal Handling.','Skill(Nature,2);Skill(AnimalHandling,2)'))
suit('Turnkey','The ledger at the hip lists every prisoner who passed through the gate. In the last column, someone has written where each went home.',
 ('Under Lock and Key','Reduce Slashing, Piercing and Bludgeoning damage by 1.','DamageReduction(Slashing,Flat,1);DamageReduction(Piercing,Flat,1);DamageReduction(Bludgeoning,Flat,1)'),
 ('Doorstops','Heavy toes, scarred by the bottom edge of a hundred closing doors.','Brace the Door','Gain Advantage on Strength Saving Throws.','Advantage(SavingThrow,Strength)'),
 ('Keyholder’s Band','A tiny key hangs over the brow. The corresponding lock has never been found.','Locksmith’s Eye','Gain +2 to Sleight of Hand and +1 to Investigation.','Skill(SleightOfHand,2);Skill(Investigation,1)'))

suit('WoundedCrown','Red roots reach for the ground beneath a leafless tree. Where the embroidery crosses the old wound, the silk is warm.',
 ('The Land Endures','Gain +2 to Saving Throws and Resistance to Necrotic damage.','RollBonus(SavingThrow,2);Resistance(Necrotic,Resistant)'),
 ('Red Roots','The veins on these greaves descend from a single cut above the knee.','Stand in the Flood','Gain immunity to being knocked Prone and +2 to Athletics.','StatusImmunity(PRONE);Skill(Athletics,2)'),
 ('The Unhealed Thorn','A break in the blackened circlet keeps its points from ever touching.','Unbowed','Gain Advantage on Wisdom Saving Throws and +1 to Initiative.','Advantage(SavingThrow,Wisdom);Initiative(1)'))
suit('LastWord','Pearls sewn along the fan of the collar tremble at each syllable. When the wearer falls silent, the last pearl continues to shake.',
 ('Closing Argument','Gain +1 to Spell Save DC and Advantage on Concentration Saving Throws.','SpellSaveDC(1);Advantage(Concentration)'),
 ('Mothwing Treads','A moth’s eye stares out from either tongue. Each blink leaves the impression of a step in the wrong direction.','Slip the Net','Gain 1.5 m of movement and Advantage on Dexterity Saving Throws.','ActionResource(Movement,1.5,0);Advantage(SavingThrow,Dexterity)'),
 ('Needle of Doubt','A red glass needle pierces the central pearl without leaving a crack.','Proof Against Flattery','Gain immunity to being Charmed and +2 to Insight.','StatusImmunity(CHARMED);Skill(Insight,2)'))
suit('WarCry','The red command mantle splits into two tails like a swallow’s. Even a soldier who could hear nothing over the clash of arms could follow it home.',
 ('Battle Refrain','Gain +2 to melee weapon Attack Rolls and immunity to being Frightened.','RollBonus(MeleeWeaponAttack,2);StatusImmunity(FRIGHTENED)'),
 ('Greaves of the Charge','Three ridges reinforce the front of each greave. The lowest is black with sparks struck from paving stones.','Running Volley','Gain 3 m of movement.','ActionResource(Movement,3,0)'),
 ('The Red Crest','Each soldier in the company tied one scarlet strand into the plume.','First into Battle','Gain +2 to Initiative and Advantage on Intimidation checks.','Initiative(2);Advantage(Skill,Intimidation)'))
suit('ThornGuard','Amber wells up between overlapping plates of bark. The peculiar little cuts along the edges are the tooth marks of a very small carpenter.',
 ('Oakheart','Gain +1 to Armour Class and Resistance to Poison and Necrotic damage.','AC(1);Resistance(Poison,Resistant);Resistance(Necrotic,Resistant)'),
 ('Oakhewn Sabatons','Even the nails have sprouted fine green shoots.','Deep Taproot','Gain immunity to being knocked Prone and +2 to Survival.','StatusImmunity(PRONE);Skill(Survival,2)'),
 ('The Briar Watch','A thorn twists back on itself wherever a sparrow might land.','Thorn Sight','Gain +2 to Perception and Advantage on Constitution Saving Throws.','Skill(Perception,2);Advantage(SavingThrow,Constitution)'))
suit('LivingPrison','The gate on the back of this cloak can only be opened from within. At night, a thin blade of light shines beneath it.',
 ('Walls Within Walls','Reduce Slashing, Piercing and Bludgeoning damage by 2.','DamageReduction(Slashing,Flat,2);DamageReduction(Piercing,Flat,2);DamageReduction(Bludgeoning,Flat,2)'),
 ('The Anchor Chain','Two short links are all that remain of the chain that once held the prison barge to the quay.','Mooring','Gain +1 to Armour Class and +2 to Athletics.','AC(1);Skill(Athletics,2)'),
 ('The Iron Circuit','Each bar on this crown was filed from a key surrendered at the end of a sentence.','Bars of the Mind','Gain Resistance to Psychic damage and +2 to Investigation.','Resistance(Psychic,Resistant);Skill(Investigation,2)'))

suit('LivingCourt','A village gave its last measure of wheat to a wounded traveller. Every autumn since, another golden stalk has appeared in the blue silk.',
 ('Every Seat Filled','Gain +2 to Saving Throws and +1 to Spell Save DC.','RollBonus(SavingThrow,2);SpellSaveDC(1)'),
 ('Silken Fords','Silver ripples spread across the soles with each step, then fade before the next.','Walk the River','Gain 3 m of movement and Advantage on Acrobatics checks.','ActionResource(Movement,3,0);Advantage(Skill,Acrobatics)'),
 ('Crown of Plenty','Three golden ears bend beneath the weight of an impossible harvest.','Fair Division','Gain +1 to Spell Save DC and +2 to Persuasion.','SpellSaveDC(1);Skill(Persuasion,2)'))
suit('SilverTongue','The last tailor to mend the velvet found a list of names embroidered inside. Each was signed in a different hand and in the same red thread.',
 ('An Offer Remembered','Gain +2 to Spell Save DC and Advantage on Persuasion checks.','SpellSaveDC(2);Advantage(Skill,Persuasion)'),
 ('The Second Dance','The heels have worn smooth from a single turn repeated over and over in an empty ballroom.','A Step Ahead','Gain +3 to Initiative and +2 to Performance.','Initiative(3);Skill(Performance,2)'),
 ('Aureole of Pearls','When two people speak at once, the pearls sway towards the better liar.','Courtly Intrigue','Gain Resistance to Psychic damage and Advantage on Deception and Insight checks.','Resistance(Psychic,Resistant);Advantage(Skill,Deception);Advantage(Skill,Insight)'))
suit('GoldenHerald','The eagle on the train holds its wings open. In the old court that meant the herald carried terms of peace.',
 ('The King’s Peace','Gain +2 to melee weapon Attack Rolls, +2 to Initiative and +2 to Persuasion.','RollBonus(MeleeWeaponAttack,2);Initiative(2);Skill(Persuasion,2)'),
 ('Embassy Spurs','The blunt spurs ring like small bells on a marble floor.','Safe Conduct','Gain 3 m of movement and immunity to being knocked Prone.','ActionResource(Movement,3,0);StatusImmunity(PRONE)'),
 ('Laurels of Office','An olive leaf from every province has been beaten into the circlet.','By Royal Writ','Gain +1 to Attack Rolls and immunity to being Frightened.','RollBonus(Attack,1);StatusImmunity(FRIGHTENED)'))
suit('MayRevel','The ribbons were cut from the clothes of five generations of dancers. A sixth child has tied a scrap of green to the hem.',
 ('Return of Spring','Gain +2 to Spell Save DC and Advantage on Concentration Saving Throws.','SpellSaveDC(2);Advantage(Concentration)'),
 ('Maypole Ribbons','Each lace comes undone on the last beat of the dance.','The Turning Year','Gain 3 m of movement and Advantage on Dexterity Saving Throws.','ActionResource(Movement,3,0);Advantage(SavingThrow,Dexterity)'),
 ('The Longest Day','Flowers open on the shady side first, as if a little sun were hidden in the leaves.','Full Bloom','Gain +1 to Saving Throws and immunity to being Poisoned.','RollBonus(SavingThrow,1);StatusImmunity(POISONED)'))
suit('HighJustice','The silver gates on the stole swing in opposite directions. A judge must hear the case for liberty as clearly as the case for confinement.',
 ('The Final Appeal','Gain +2 to Spell Save DC and +1 to Armour Class.','SpellSaveDC(2);AC(1)'),
 ('The Bench of Stone','The soles were cut from the leather binding of a law repealed by unanimous vote.','Firm Precedent','Gain +1 to Armour Class and Advantage on Strength Saving Throws.','AC(1);Advantage(SavingThrow,Strength)'),
 ('Chain of Judgement','At the centre of the chain hangs an open lock, a reminder that a sentence can be overturned.','Impartial Mind','Gain +1 to Spell Save DC, immunity to being Charmed and +2 to Insight.','SpellSaveDC(1);StatusImmunity(CHARMED);Skill(Insight,2)'))

sites['TatteredNoble']=('WLD_CRA_RidgeSecretChest','Ravaged Beach',
    'Look for the hidden chest on the ridge by the nautiloid wreck, near X 272, Y 275. All three pieces are inside.')
suit('TatteredNoble','The seamstress mended the coat for a copper. When she turned down the collar, she found the little gold crown she had sewn there as an apprentice.',
 ('A Stitch in Time','Gain +1 to Initiative and +1 to Dexterity Saving Throws.','Initiative(1);RollBonus(SavingThrow,1,Dexterity)'),
 ('The Last Good Soles','The road has claimed six heels and three sets of buckles. The leather still bears the stamp of the royal cobbler.','Cobbler’s Iron','Gain +1 to Athletics checks.','Skill(Athletics,1)'),
 ('Hood of the Dispossessed','The tailor cut this hood from a curtain in the great hall. It has seen its owner beg for bread on both sides of the gate.','Cut from Common Cloth','Gain +1 to Deception checks.','Skill(Deception,1)'))
for part,price,icon in [('',105,367),('Boots',36,383),('Head',42,399)]:
    records['TatteredNoble'+part].update(value=price,icon=f'insignia{icon}')

def treasure():
    rows=['treasure itemtypes "Common","Uncommon","Rare","Epic","Legendary","Divine","Unique"']
    for title,(table,*_) in sites.items():
        rows.extend([f'new treasuretable "{table}"','CanMerge 1'])
        for suffix in ('','Head','Boots'):
            rows.extend(['new subtable "1,1"',f'object category "I_ARM_FK_{title}{suffix}",1,0,0,0,0,0,0,0'])
    return '\n'.join(rows)+'\n'
