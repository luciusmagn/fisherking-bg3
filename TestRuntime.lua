-- Standalone regression test. Drive the actual client, rules and server in Lua.
-- Only the engine, status store and network transport are test doubles.
local actors={}
local actor,companion,other
local session,queue,listeners,log={}, {}, {}, {}
local client,server,win
local function spawn(n,level,path)
 local id=('00000000-0000-0000-0000-%012d'):format(n)
 local list={}
 for k,p in pairs(Data.paths) do if p==path then list[1]={ClassUUID=Data.classid,SubClassUUID=k,Level=level} end end
 actors[id]={Classes={Classes=list},ServerCharacter={StatusManager={Statuses={}}},Vars={},TurnBased={IsActiveCombatTurn=true},Name=n,party=n<4}
 return id
end
local function effects(a)return actors[a].ServerCharacter.StatusManager.Statuses end
local function count(a,k,owner)
 local n=0
 for _,st in ipairs(effects(a)) do
  if st.StatusId==k and not st.RequestDelete and (not owner or actors[owner]==st.StatusSource) then n=n+1 end
 end
 return n
end
local function emit(k,...)
 for _,f in ipairs(listeners[k] or {}) do f(...) end
end
local function advance()
 local old=queue queue={}
 for _,f in ipairs(old) do f() end
end
local function open()emit('CastedSpell',actor,'Shout_FK_HoldCourt') advance() assert(win and win.Open,table.concat(log,' / ')) end
local view={}
local function add(self,label)
 local v=setmetatable({Children={},Label=label},{__index=view})
 if self then table.insert(self.Children,v) end
 return v
end
for _,k in ipairs({'AddButton','AddText','AddSeparator','AddCombo','Tooltip','AddImage'}) do view[k]=add end
function view:SetSize()end
function view:SetPos()end
function view:SetColor()end
function view:Destroy()self.dead=true end
local function find(id)
 for _,w in ipairs(win.Children) do if not w.dead and w.Label and w.Label:find(id,1,true) then return w end end
 error('Missing UI control '..id..' '..table.concat(log,' / '))
end
local function click(id)
 local w=find(id)
 assert(not w.Disabled,id)
 w.OnClick(w)
 advance()
end
local function choose(id,n)
 local w=find(id)
 assert(w.Options[n] and not w.Disabled)
 w.SelectedIndex=n-1 w.OnChange(w) advance()
end
local funcs={Server=1,Client=2}
local side=1
local R=Rules(Data)
local channel={}
function channel:SetHandler(fn) if side==1 then server=fn else client=fn end end
function channel:SendToClient(d,u) assert(u==65537) client(R.copy(d)) end
function channel:SendToServer(d) server(R.copy(d),65537) end
Ext={
 Require=function(n)if n=='Rules.lua' then return Rules end return assert(_G[n:gsub('%.lua','')]) end,
 Net={CreateChannel=function()return channel end},
 Entity={Get=function(a)return actors[a] end},
 Timer={WaitFor=function(ms,f)queue[#queue+1]=f end},
 Vars={RegisterUserVariable=function()end},
 Events={SessionLoaded={Subscribe=function(_,f)session=f end}},
 Utils={Print=function(s)log[#log+1]=s end},
 Loca={GetTranslatedString=function(id)return 'Party '..id end},
 Osiris={RegisterListener=function(k,n,when,f) listeners[k]=listeners[k] or {} table.insert(listeners[k],f) end},
 IMGUI={NewWindow=function(label)win=add(nil,label) return win end}
}
local function zero()return 0 end
local function one()return 1 end
local function host()return actor end
local function owner()return 65537 end
local function known(a,k)
 if a==actor and k=='FK_Learn_evil' and actors[a].Classes.Classes[1].Level>=2 then return 1 end
 return 0
end
local serial=10
local combat=false
Osi={
 GetReservedUserID=owner,GetHostCharacter=host,IsSummon=zero,IsPartyMember=function(a)return actors[a].party and 1 or 0 end,
 GetAbility=function()return 16 end,GetDistanceTo=one,GetPosition=function()return 0,1,2 end,
 HasPassive=known,HasActiveStatus=function(a,k)return count(a,k)>0 and 1 or 0 end,
 ApplyStatus=function(a,k,d,_,b)
  local v=effects(a)
  v[#v+1]={StatusId=k,StatusSource=actors[b],duration=d}
  emit('StatusApplied',a,k,b,0)
 end,
 RemoveStatus=function(a,k,b)
  for _,s in ipairs(effects(a)) do if s.StatusId==k then s.RequestDelete=true end end
  emit('StatusRemoved',a,k,b,0)
 end,
 IsDead=zero,IsInCombat=function()return combat and 1 or 0 end,
 IsInForceTurnBasedMode=zero,GetActionResourceValuePersonal=one,GetDisplayName=function(a)return actors[a].Name end,
 DB_PartyMembers={Get=function()return {{actor},{companion},{other}} end},
 GetRace=function()return 'ELF' end,FindValidPosition=function(x,y,z)return x,y,z end,
 CreateAt=function(template) serial=serial+1 local id=spawn(serial) actors[id].template=template return id end,
 GetTemplate=function(a)return actors[a].template end,RequestDeleteTemporary=function(a)assert(actors[a].template) actors[a]=nil end,
 SetCanJoinCombat=zero,SetCanFight=zero,SetCanSpotSneakers=zero,SetCanBePickpocketed=zero,SetCharacterLootable=zero,SetHasDialog=zero,SetFollowCharacter=zero
}
-- End of shared engine fixture
actor=spawn(1,1,'Wayfarer') companion=spawn(2) other=spawn(3,3,'Ruler')
ServerBootstrap() side=2 ClientBootstrap()
session() advance()
local function state()return actors[actor].Vars.FKCourtV2 end
assert(state() and state().p=='Wayfarer',table.concat(log,' / '))
assert(count(companion,'FK_ASSIGNED')==2)
assert(count(actor,'FK_Ready_Ferryman')==0 and count(other,'FK_Ready_Ranks')==1)
open()
choose('##office',2)
choose('##veil3',2)
click('##dec3') click('##inc1')
click('Prepare court')
assert(not win.Open and state().office=='Lamplighter' and state().rows[3].id==Data.veils[2][1],table.concat(log,' / '))
assert(R.e(state(),'land')==1)
open() assert(find('##veil3').Disabled) click('Close')
combat=true
emit('EnteredCombat',actor,'combat')
open() click('##dec1') click('##inc2') click('Invest essence')
assert(not win.Open and count(actor,'FK_PAID')==1)
assert(count(actor,'FK_Ready_Ferryman')==1)
open() click('##dec2') click('##inc1') click('Invest essence')
assert(win.Open and R.e(state(),'staff')==1)
click('Close')
combat=false
emit('LeftCombat',actor,'combat')
emit('UserCharacterLongRested',actor,1)
assert(not state().sealed)
actors[actor].Classes.Classes[1].Level=20
emit('LeveledUp',actor) advance()
open() assert(find('##veil11') and state().known[1]=='evil') click('Close')
local spell
for id,evt in pairs(Effects.events) do if evt[1]=='procession' then spell=id end end
assert(spell)
emit('CastedSpell',actor,spell)
assert(#state().procession==4)
emit('CastedSpell',actor,spell)
assert(not state().procession and not actors[11])
-- Each active summon must retain its own place on a player's roster.
local spirits={}
Osi.IsSummon=function(b)return actors[b].retainer and 1 or 0 end
for n=1,4 do
 local b=spawn(50+n)
 spirits[n]=b actors[b].retainer=true
 local key=n==1 and 'steward' or 'steward'..n
 local cast
 for id,v in pairs(Effects.events) do if v[3]==key then cast=id break end end
 assert(cast and state().nextSeat==n)
 Osi.ApplyStatus(b,'FK_STEWARD_1',60,1,actor)
 emit('CastedSpell',actor,cast)
 advance()
 assert(state().spent[key]=='short' and state().serving[b].seat==n)
end
assert(R.household(state(),3)==4 and R.seat(state(),3)==4)
R.find(state(),'staff').e=0
advance()
assert(count(spirits[4],'FK_SPIRIT_RECALL')==1 and not state().serving[spirits[4]])
for n=1,3 do assert(count(spirits[n],'FK_STEWARD_0')==1 and count(spirits[n],'FK_STEWARD_1')==0) end
Osi.ApplyStatus(actor,'FK_FLAG_dismiss',-1,1,actor)
advance()
assert(not next(state().serving))
for n=1,4 do assert(count(spirits[n],'FK_SPIRIT_RECALL')==1) end
Osi.RemoveStatus(actor,'FK_FLAG_dismiss',actor)
advance()
assert(state().nextSeat==3)
emit('ShortRested',actor) advance()
assert(state().nextSeat==1)
local road,transit
for id,evt in pairs(Effects.events) do
 if evt[1]=='roads' then road=id elseif evt[1]=='transit' then transit=id end
end
assert(road and transit)
emit('UsingSpellAtPosition',actor,8,1,2,road,'','',77)
emit('CastedSpell',actor,road,'','',77)
advance()
assert(count(actor,'FK_ROAD_OWNER')==1 and count(actor,'FK_ROAD')==1 and count(companion,'FK_ROAD')==1)
local travelled=0
Osi.TeleportToPosition=function(a,x,y,z) assert(a==companion and x==8) travelled=travelled+1 end
emit('CastedSpell',companion,transit)
emit('CastedSpell',companion,transit)
assert(travelled==1 and count(companion,'FK_ROAD')==0)
Osi.RemoveStatus(actor,'FK_ROAD_OWNER',actor)
advance()
assert(not state().roads and count(actor,'FK_ROAD')==0)
actors[actor].Classes.Classes={}
emit('RespecCompleted',actor) advance()
assert(not state() and count(companion,'FK_ASSIGNED')==1 and count(companion,'FK_ASSIGNED',other)==1)
assert(count(actor,'FK_Ready_Ferryman')==0)
actors[actor].Classes.Classes=actors[spawn(88,1,'May')].Classes.Classes
emit('RespecCompleted',actor) advance()
local leaf,hound=spawn(89),spawn(90)
Osi.ApplyStatus(hound,'FK_HOUND',18,1,actor) advance()
assert(count(actor,'FK_Ready_Coppicer')==0)
Osi.ApplyStatus(leaf,'FK_FAMILIAR',-1,1,actor) advance()
assert(count(actor,'FK_Ready_Coppicer')==1)
Osi.ApplyStatus(leaf,'DOWNED',6,1,leaf) advance()
assert(count(actor,'FK_Ready_Coppicer')==0)
Osi.RemoveStatus(leaf,'DOWNED',leaf) advance()
assert(count(actor,'FK_Ready_Coppicer')==1)
Osi.RemoveStatus(leaf,'FK_FAMILIAR',actor) advance()
assert(count(actor,'FK_Ready_Coppicer')==0)
for _,message in ipairs(log) do assert(not message:find('%.lua:') and not message:find('attempt to'),message) end
print('Client/server simulation passed for UI edits, shared party, action costs, resting, rank 20, projection cleanup and respec.')

