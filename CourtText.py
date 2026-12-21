"""English copy shared by the spellbook, character builder and the travelling court."""
# Adapted from the sources credited in COURT.md. Keep the mechanics in step with forge.py.
paths={
 'Wayfarer':('Wayfarer','A fisherking is at the core of their being a ruler. Carry your court from shore to shore. Shape veils, bless the land and command a royal household. From level 3 you can wear a hex as a veil.','shape'),
 'Enthraller':('Enthraller','The ear is a surer road to the throne than the sword. Give up veils to weave commands into the minds of others. Keep your land and attendants. Choose three talents at first level, then one each level.','charm'),
 'Ruler':('Voice of the Ruler','Make yourself heard over the din of battle. Rally your allies, cow your enemies and master martial talents. Keep veils and attendants. Forgo Blessed Land and Peerless Hex.','shout'),
 'May':('May King','Your court gathers in forests and fields, presiding over nature’s bounty. Weave with Wisdom. A leaf spirit and a veil you can lend take the place of attendants and your first hex.','leshy'),
 'Warden':('Warden','Where others bring weal or woe, you make the land about you a prison. Keep veils and Peerless Hex. Trade your land, attendants and four hex choices for powers of confinement.','jail')}

features=[
 (1,'Wayfarer Ruler May Warden','shape','Veilweaving','Draw essence into a veil and give it shape. Your first veil must be a Voice. At level 2, shape a second veil on a physical chakra. Use Hold Court to prepare after resting or gaining a level.'),
 (1,'Wayfarer Enthraller May','land','Blessed Land','Your fortunes are bound to the soil beneath your feet. Within 4.5 m, grant other allies 1.5 m movement and +1 to one saving throw, or impose the same penalties on enemies. Choose the saving throw in Hold Court.'),
 (1,'Wayfarer Enthraller Ruler','staff','Royal Attendants','A household follows you even into exile. Assign one attendant per point of your Charisma modifier, minimum one. Choose a daily office. Each essence adds an attendant and 2 Strength to your manifested spirit.'),
 (1,'May','leshy','Beloved by Nature','Speak with animals, call a frog as your leaf spirit and tend its wounds. Gain proficiency with scimitars, Nature and Survival. Use Wisdom for your veils and hexes.'),
 (1,'Enthraller','charm','Enthralling Voice','Charm a creature for two turns on a failed Wisdom save. Influence equals your Fisherking level plus your Charisma modifier, minimum +1. A long rest replenishes it. Gain one essence every three levels.'),
 (1,'Ruler','shout','The Voice of Command','Rally grants allies 3 m movement and +1 on attacks. Strike Fear can frighten a foe. Either cry lets you redistribute essence without spending another bonus action this turn.'),
 (1,'Warden','jail','Containment Field','Creatures within 4.5 m lose 1.5 m of movement and take −1 on ranged weapon attacks. Give allies Safe Passage to exempt them. Use Secure to bar a door or chest.'),
 (2,'May','share','Verdant Veil','Designate a veil or shaped Peerless Hex and lend it to an adjacent companion. Its powers follow the wearer within your land. It retains its investment and spent uses. Reclaim it as a bonus action.'),
 (3,'Wayfarer May Warden','evil','Peerless Hex','Set a learned targeted hex in place of one physical veil. Each two essence give friendly targets 4 temporary HP. Hostile hexes gain +1 to save difficulty at two essence and another +1 at six.'),
 (3,'Enthraller','charm','Enmassing Voice','Spend 3 Influence to charm enemies within 6 m for two turns. Wisdom resists. Use Sustain Voice to renew ongoing charms within 12 m as an action. Silenced creatures cannot hear you.'),
 (5,'Wayfarer Enthraller May','land','Bountiful Land','Your blessing now grants 3 m of movement and +2 to the chosen saving throw before investment. Turn it against your enemies to impose the same penalties.'),
 (5,'Warden','jail','Closing Walls','Before investment, your field now reduces movement by 3 m and imposes −2 on ranged weapon attacks.'),
 (7,'*','regal','Regal Presence','Choose Persuasion, Deception or Intimidation. Gain +1 to checks and another +1 per two invested essence. Outside combat, burn one free essence to gain advantage for ten turns.'),
 (7,'Wayfarer May Warden','retry','Bind Peerless Hex','Bind a shaped hex to an open chakra. Lower binds can reopen a spent petition, middle binds change individual effects and higher binds double temporary HP or hinder saving throws.'),
 (8,'Warden','signet','Warden’s Signet','Burn one free essence to bind a creature for two turns. It loses movement and reactions unless it succeeds on a Dexterity save.'),
 (9,'Wayfarer Enthraller May','land','The Realm Expands','The base radius of Blessed Land grows to 6 m. Invest essence to extend your reach even farther.'),
 (9,'Warden','jail','The Prison Gate','Your field grows to 6 m. A creature that tries to walk out on its turn risks being pulled back and shackled unless it succeeds on a Dexterity save.'),
 (11,'Wayfarer Enthraller Ruler','feast','Royal Feast','Once per long rest, have your household lay out a feast. Nearby party members gain the benefits of Heroes’ Feast until the next long rest.'),
 (11,'Warden','secure','Guards and Wards','Inscribe a thunder glyph to punish intruders. Renew the ward after a long rest.'),
 (13,'Wayfarer Enthraller May','land','Abundant Land','Your blessing now grants 4.5 m of movement and +3 to the chosen saving throw before investment. Turn it against your enemies to impose the same penalties.'),
 (13,'Warden','jail','Narrow Corridors','Before investment, your field now reduces movement by 4.5 m and imposes −3 on ranged weapon attacks.'),
 (15,'Wayfarer Ruler May Warden','twin','Twin Voice','Give a second decree the force of law. One of your ordinary veil slots can now hold a second, distinct Voice.'),
 (17,'Wayfarer Enthraller May Warden','land','Far Reaches','Your territory extends 9 m before investment. Basic ranged hexes now reach 18 m.'),
 (20,'Warden','cell','Iron Cell','Burn one free essence to banish a creature within 2 m for three turns. A successful Wisdom save resists imprisonment.')]
hex_text={
 'evil':'Weaken an enemy’s attacks or Armour Class by 2 for two turns. A successful Wisdom save reduces this to 1 for one turn.',
 'fortune':'Bless a party member with advantage on attacks and saving throws for two turns.',
 'misfortune':'Curse an enemy with disadvantage on attacks for two turns unless it succeeds on a Wisdom save.',
 'slumber':'Send a foe to sleep for one turn on a failed Wisdom save. Damage wakes it. Only one creature can sleep under your spell at a time.',
 'heal':'Restore 1d8 HP plus your casting modifier to a living party member by touch. Add another die at levels 5, 10 and 17.',
 'ward':'Give another party member +2 Armour Class for three turns or until they take damage.',
 'prerog':'Once per long rest, exchange one veil for another that fits the same chakra. Keep its essence investment. This costs an action in combat.',
 'flight':'Use a bonus action to gain Feather Fall for ten turns. From level 5, concentrate to fly for three turns once per short rest.',
 'cup':'Serve a living companion a draught. Cure poison and heal 1d6 HP plus your casting modifier, or grant poison resistance and temporary hit points for ten turns.',
 'cackle':'As a bonus action, prolong Evil Eye, Ward and Misfortune within your realm by one turn. Each application can be extended once.',
 'sanction':'Choose Evil Eye, Slumber or Misfortune from your learned hexes. After a qualifying veil strike, deliver it to the same foe as a bonus action.',
 'servant':'Entrust a second office to your royal household. Choose two different offices when you prepare your court. Both share the same attendants.',
 'castle':'Establish a sanctuary for three rounds. Within 4.5 m companions gain +2 AC against distant attacks and 12 temporary HP on first entry. Requires concentration.',
 'roads':'Lay a road to a visible spot within 18 m. For two turns each party member may travel once between its ends without spending an action.',
 'court':'Bring another party member to your side from up to 18 m away. They can return to their starting place without spending an action.',
 'agony':'Deal 4d8 psychic damage. On a failed Constitution save, the target loses reactions and suffers 2d8 more next turn. Success halves the first blow and prevents the rest.',
 'dominion':'Set a watch on the border. Burn free essence and spend your reaction to deliver a learned hostile hex when an enemy crosses on its turn.',
 'mien':'Enemies within 12 m who fail a Wisdom save cannot move or act for two turns. Damaging one affected creature ends the audience for all.',
 'legacy':'When a nearby ally falls, spend a reaction to summon a guardian for three turns. You can call a guardian once per long rest.',
 'enmity':'Curse a 6 m circle for three rounds. Enemies starting a turn there suffer 4d8 necrotic damage and cannot heal that turn. A Constitution save halves damage and allows healing.',
 'coven':'Lend another Fisherking the force of your will. Raise their spell save difficulty by 1 for one turn.',
 'will':'While your spectral hound or leaf spirit is present, your Healing hex reaches living party members up to 9 m away.'}
for key in ('evil','fortune','misfortune','slumber','heal','ward'):
    hex_text[key]+=' Once per target per long rest.'
offices={
 'Cupbearer':'Douse a burning charge or pour water over an area. At two essence, Douse also removes Acid. At four, grant resistance to fire.',
 'Lamplighter':'Give a charge a spectral lantern or call Dancing Lights. At two essence the lantern grows brighter. At four, use Flare to expose hidden creatures.',
 'Valet':'Disguise a charge or mend their armour for three turns. At four essence grant +2 Armour Class instead of +1.',
 'Groom':'Speed a charge for one turn or bless their road with Longstrider. Each essence adds half a metre to Ride the Wind.',
 'Mouthpiece':'Carry a message granting advantage on Wisdom and Intelligence saves. Form a mental link to improve Insight and Perception.'}
