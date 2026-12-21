-- Run with TestRuntime's engine fixture. Reload discards Lua locals but keeps
-- character variables and statuses, including those on ordinary companions.
actor=spawn(1,2,'May') companion=spawn(2) other=spawn(3)
local enemy=spawn(4)
local knownHex={}
local range=1
local coords={[actor]=0,[companion]=7,[other]=12}
Osi.IsInPartyWith=one
Osi.HasPassive=function(a,k)return a==actor and knownHex[k] and 1 or 0 end
Osi.GetDistanceTo=function(a,b) return a==b and 0 or range end
Osi.GetPosition=function(a) return coords[a] or 0,1,2 end
local travels=0
Osi.TeleportToPosition=function(a,x,y,z) coords[a]=x travels=travels+1 end
local function reload()
 listeners={} queue={} side=1 ServerBootstrap() side=2 ClientBootstrap()
 session() advance()
end
local function state() return actors[actor].Vars.FKCourtV2 end
local function use(who,tag,whom)
 local sp
 for id,evt in pairs(Effects.events) do
  if evt[1]==tag and (who==actor or tag=='return' or (Effects.loans[state().loanPower] or {})[id]) then sp=id break end
 end
 assert(sp,tag)
 emit('UsingSpellOnTarget',who,whom,sp,'','',77)
 emit('CastedSpell',who,sp,'','',77)
 advance()
end
local function equip(id,slot)
 local s=state()
 s.rows[3]={id=id,e=1,slot=slot}
 s.verdant=id
 assert(R.validate(s))
 emit('LeveledUp',actor) advance()
 use(actor,'share',companion)
 assert(state().lent==id and count(companion,state().loanPower)==1 and count(actor,state().loanPower)==0)
end
reload()
equip('girdle','Belt')
reload()
emit('EnteredCombat',actor,'combat')
emit('EnteredCombat',companion,'combat')
assert(count(actor,'FKT_HP5')==0 and count(companion,'FKT_HP5')==1)
use(actor,'reclaim',actor)
emit('EnteredCombat',actor,'combat')
assert(count(actor,'FKT_HP5')==0)
emit('ShortRested',actor)
emit('EnteredCombat',actor,'combat')
assert(count(actor,'FKT_HP5')==1)
equip('robe','Body')
range=9 advance()
assert(count(companion,state().loanPower)==0)
emit('EnteredCombat',companion,'combat')
assert(count(companion,'FK_HIDDEN')==0)
range=1 advance()
emit('EnteredCombat',companion,'combat')
assert(count(companion,'FK_HIDDEN')==1 and count(actor,'FK_HIDDEN')==0)
use(actor,'reclaim',actor)
equip('spike','Shoulders')
local hit={}
Osi.ApplyDamage=function(target,n,t,a) hit[#hit+1]={a,target,n,t} end
for _,target in ipairs({actor,companion,companion}) do
 emit('AttackedBy',target,enemy,enemy,'Piercing',1,'Hit',4)
 advance()
end
assert(#hit==1 and hit[1][1]==companion and hit[1][2]==enemy and hit[1][3]==2)
emit('CombatRoundStarted','combat')
emit('AttackedBy',companion,enemy,enemy,'Piercing',1,'Hit',5)
advance() assert(#hit==2)
use(actor,'reclaim',actor)
local s=state() s.rows[2]={id='war',slot='Voice',e=1} s.verdant='war'
emit('LeveledUp',actor) advance()
use(actor,'share',companion)
Osi.IsAlly=one Osi.IsPlayer=one
Osi.ApplyStatus(enemy,'FK_WAR1',12,1,companion)
assert(count(companion,'FK_QUARRY')==1)
emit('AttackedBy',enemy,companion,companion,'Piercing',1,'Hit',5)
advance() assert(#hit==2)
emit('AttackedBy',enemy,actor,actor,'Piercing',1,'Hit',6)
advance() assert(#hit==3 and hit[3][1]==companion and hit[3][4]=='Force')
use(actor,'reclaim',actor)
knownHex.FK_Learn_court=true
actors[actor].Classes.Classes[1].Level=12
emit('LeveledUp',actor) advance()
s=state() s.rows[4]={id='court',slot='Shoulders',e=1} s.verdant='court'
assert(R.validate(s))
emit('LeveledUp',actor) advance()
use(actor,'share',companion)
local power=state().loanPower
assert(count(companion,power)==1 and count(actor,power)==0)
Osi.ApplyStatus(other,'FK_RETURN',6,1,companion)
use(companion,'court',other)
assert(coords[other]==7 and count(actor,'FKU_court')==1 and count(companion,'FKU_court')==1)
reload()
use(other,'return',other)
assert(coords[other]==12 and travels==2 and count(other,'FK_RETURN')==0)
use(other,'return',other) assert(travels==2)
use(actor,'reclaim',actor)
assert(count(actor,power)==1 and count(actor,'FKU_court')==1 and count(companion,'FKU_court')==0)
use(actor,'share',companion)
assert(count(companion,'FKU_court')==1)
emit('ShortRested',actor)
assert(count(companion,'FKU_court')==0 and count(actor,'FKU_court')==0)
emit('UserCharacterLongRested',actor,1)
assert(not state().lent and count(companion,power)==0)
Osi.ApplyStatus(companion,'FK_RETURN',6,1,actor)
use(actor,'court',companion)
reload() use(companion,'return',companion)
assert(coords[companion]==7 and travels==4)
Osi.ApplyStatus(companion,'FK_RETURN',6,1,actor)
use(actor,'court',companion)
Osi.RemoveStatus(companion,'FK_RETURN',actor)
assert(not actors[companion].Vars.FKCourtReturn)
reload() use(companion,'return',companion)
assert(travels==5)
for _,message in ipairs(log) do assert(not message:find('%.lua:') and not message:find('attempt to'),message) end
print('Passed shared veils, triggers, range, charge accounting, Peerless Hex and normal/borrowed Call to Court reloads.')
