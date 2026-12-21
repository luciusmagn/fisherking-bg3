
-- Diagnostic build only. Refuse all actors except the separate Fisherking Court autosave.
local qaHost='10a45c13-b954-3269-127d-2f108059fd68'
local function qaReport(a,label)
 local f,p,h=class(a)
 local s=state(a)
 if not s then trace('QA '..label..' no court. class='..tostring(p)) return end
 local count,miss,actions,moves=0,0,0,{}
 local seen={}
 for k in pairs(s.effects or {}) do
  count=count+1
  if not has(a,k) then trace('MISSING '..k) miss=miss+1 end
  -- Check each granted spell against the character's actual learned spells
  for _,id in ipairs(QAByID[k] or {}) do
   if not seen[id] then
    seen[id]=true
    if O.HasSpell(a,id)~=1 then trace('MISSING action '..id) miss=miss+1
    else actions=actions+1 moves[#moves+1]=id:match('_FKX_(.-)_%x+$') or id end
   end
  end
 end
 if label~='fixture' then
  local pass={}
  for k in pairs(QAPassives) do if O.HasPassive(a,k)==1 then pass[#pass+1]=k end end
  table.sort(pass)
  trace('CHECK passives '..table.concat(pass,' '))
 end
 local projs=s.procession or {}
 local countR=0
 for _,r in ipairs(projs) do if entity(r.id) and has(r.id,'FK_RETAINER') then countR=countR+1 end end
 table.sort(moves)
 trace('QA '..label..' native='..tostring(p)..'/'..tostring(f)..' loaded='..s.p..'/'..s.f..' hexes='..table.concat(s.known,',')..' effects='..count..' actions='..actions..' misses='..miss..' assigned='..tostring(owned(a,'FK_ASSIGNED',a)~=nil)..' projections='..countR..' mana='..tostring(O.GetActionResourceValuePersonal(a,'FKInfluence',0))..' ['..table.concat(moves,' ')..']')
 for _,b in ipairs(party()) do
  local fx={}
  for _,st in pairs(entity(b).ServerCharacter.StatusManager.Statuses) do if st.StatusId:match('^FK[^V]') or st.StatusId:match('HEROES_FEAST') then fx[#fx+1]=st.StatusId end end
  trace('PARTY '..tostring(distance(a,b))..'m '..table.concat(fx,','))
 end
end
local function qaRun(a)
 local original=R.copy(sync(a,true))
 if not original then return end
 local i=0
 local samples={}
 local paths={'Wayfarer','Enthraller','Ruler','May','Warden'}
 for _,p in ipairs(paths) do
  for _,n in ipairs({1,3,9,12,20}) do
   local h={}
   if p~='May' and n>=2 then h[#h+1]='evil' end
   if n>=4 and p~='Warden' then h[#h+1]='heal' end
   if n>=8 and p~='Warden' then h[#h+1]='ward' end
   if n>=12 and p~='Warden' then h[#h+1]='castle' end
   if n>=16 then h[#h+1]='slumber' end
   if n>=20 and p~='Warden' then h[#h+1]='mien' end
   local s=R.new(n,p,h)
   s.office=R.offices[1+(#samples%5)]
   if n==3 and R.find(s,'spear') and p~='Ruler' and p~='May' then R.find(s,'spear').id='evil' end
   if n==9 then s.mode='Suffer' end
   if n==20 and R.find(s,'spear') then local r=R.find(s,'spear') r.id='war' r.slot='Voice2' end
   assert(R.validate(s))
   s.assigned=party()
   samples[#samples+1]=s
  end
 end
 local function step()
  if guid(O.GetHostCharacter())~=a then return end
  i=i+1
  local s=samples[i] or original
  s.effects=state(a).effects
  refresh(a,s)
  later(460,function()
   qaReport(a,samples[i] and 'fixture' or 'restored')
   if samples[i] then step() else trace('QA sweep complete') end
  end)
 end
 step()
end
local function qaSpell(a,kind)
 local s=state(a)
 if not s then return end
 for k in pairs(s.effects) do
  for _,id in ipairs(QAByID[k] or {}) do
   if id:match('_FKX_'..kind..'_') then return id end
  end
 end
end
local function qaShout(a,id)
 local pt=pos(a)
 O.UseSpellAtPosition(a,id,pt[1],pt[2],pt[3],1)
end
local function catalog(a)
 local s=R.new(20,'Wayfarer',{'sanction','evil','servant','will','heal'})
 local todo={}
 local function enqueue(name,key)
  todo[#todo+1]={name=name,key=key,id=power(key,s)}
 end
 for _,v in ipairs(D.veils) do
  for _,slot in ipairs(v.slots) do
   for _,unbound in ipairs({true,false}) do
    enqueue('veil '..v[1],R.effect(s,{id=v[1],slot=slot,e=unbound and 0 or 7,unbound=unbound}))
   end
  end
 end
 local special={sanction=':sanction',servant='office:'..s.second..':',will=':remote'}
 for _,v in ipairs(D.hexes) do
  local k=v[1]
  if special[k] then
   local found
   for _,key in ipairs(R.effects(s,{melee='target',pet=true})) do
    if key:find(special[k],1,true) then enqueue('hex '..k,key) found=true break end
   end
   assert(found,k)
  else enqueue('hex '..k,'hex:'..k..':4:0:none:normal') end
  if v[3]=='foe' or v[3]=='friend' then
   for _,bind in ipairs({'low','middle','high'}) do
    enqueue('hex '..k,'hex:'..k..':4:7:'..bind..':normal')
   end
  end
 end
 for _,office in ipairs(R.offices) do
  for _,n in ipairs({0,2,4,7}) do enqueue('office '..office,'office:'..office..':'..n) end
 end
 local idx,bad,spells=0,0,0
 local function step()
  if guid(O.GetHostCharacter())~=a then return end
  idx=idx+1
  local item=todo[idx]
  if not item then
   trace('QA catalog complete entries='..#todo..' spells='..spells..' misses='..bad)
   qaReport(a,'postcatalog')
   return
  end
  local id=item.id
  local own=has(a,id)
  if not own then apply(a,id) end
  local elapsed=0
  local function poll()
   elapsed=elapsed+160
   local ok=has(a,id)
   local list=QAByID[id] or {}
   if elapsed<1440 then
    for _,sp in ipairs(list) do
     if not ok or O.HasSpell(a,sp)~=1 then later(160,poll) return end
    end
   end
   for _,sp in ipairs(list) do
    if O.HasSpell(a,sp)~=1 then ok=false trace('MISSING '..sp) else spells=spells+1 end
   end
   trace((ok and 'PASS ' or 'FAIL ')..item.name..' '..item.key..' spells='..#list..' pollMs='..elapsed)
   if not ok then bad=bad+1 end
   if not own then remove(a,id) end
   later(75,step)
  end
  later(160,poll)
 end
 trace('QA catalog start '..#todo)
 step()
end
local qaEnemy,qaFriend
local function actorReport(a,b,name)
 if not entity(b) then trace('QA '..name..' absent') return end
 local list={}
 for _,st in pairs(entity(b).ServerCharacter.StatusManager.Statuses) do
  if not st.RequestDelete then list[#list+1]=st.StatusId end
 end
 trace('QA '..name..' hp='..O.GetHitpoints(b)..' range='..tostring(distance(a,b))..' enemy='..O.IsEnemy(a,b)..' ally='..O.IsAlly(a,b)..' party='..O.IsInPartyWith(a,b)..' player='..O.IsPlayer(b)..' ['..table.concat(list,',')..']')
end
local function spawnTestActor(a,friend)
 local p=pos(a)
 local x,y,z=O.FindValidPosition(p[1]+(friend and -1 or 1.4),p[2],p[3],1,a,1)
 local b=guid(O.CreateAt('c9aae03c-d00e-53ab-9ea6-d7e5009111fd',x,y,z,1,0,''))
 assert(entity(b))
 O.SetCanJoinCombat(b,0) O.SetHasDialog(b,0)
 if friend then
  qaFriend=b O.MakePlayer(b,a,0)
 else
  qaEnemy=b
  O.SetImmortal(b,1)
  O.SetRelationTemporaryHostile(b,a)
  O.AddBoosts(b,'RollBonus(SavingThrow,-20)','QA',a)
 end
 later(1200,function() actorReport(a,b,friend and 'friend' or 'enemy') end)
end
local function scenario(a,which)
 local paths={warden='Warden',may='May',voice='Ruler',mind='Enthraller',royal='Wayfarer',hostile='Wayfarer'}
 local p=paths[which]
 local known={'evil','slumber','misfortune','fortune','heal','agony'}
 if which=='royal' then known={'servant','ward','court','roads','castle','enmity'} end
 if which=='hostile' then known={'evil','slumber','misfortune','fortune','heal','agony'} end
 if p=='Warden' then known={'evil','slumber'} end
 if p=='May' then known={'evil','heal','ward','slumber','court'} end
 local current=state(a)
 local s=R.new(20,p,known)
 s.effects=current.effects
 s.assigned=party()
 if which=='hostile' then s.mode='Suffer' end
 if which=='royal' then
  s.office='Groom' s.second='Mouthpiece' R.find(s,'staff').e=4
 end
 assert(R.validate(s))
 refresh(a,s) around(a,s)
 later(1550,function() qaReport(a,which) end)
end
local qaseq=''
local function extraCheck(a,cmd)
 local s=state(a)
 if cmd=='join' then
  local b=assert(qaFriend)
  O.SetCanJoinCombat(b,1)
  O.SetCanFight(b,1)
  local ok=pcall(function() O.SetFaction(b,O.GetFaction(a)) end)
  trace('CHECK setfaction='..tostring(ok))
  later(650,function() actorReport(a,b,'friend') end)
  return true
 elseif cmd=='init' then
  local b=assert(qaFriend)
  O.SetCanJoinCombat(qaEnemy,1)
  O.SetRelationTemporaryHostile(qaEnemy,b)
  O.EnterCombat(a,qaEnemy)
  later(400,function()if O.IsInCombat(b)==0 then O.EnterCombat(b,qaEnemy) end end)
  return true
 elseif cmd=='study' then
  for _,name in ipairs({'withdraw','courage','bulwark','cow','yield','expose','hush','doubt','lure'}) do
   O.AddPassive(a,'FK_Drill_'..name)
  end
  return true
 elseif cmd=='sustain' then
  qaShout(a,assert(qaSpell(a,'sustain')))
  return true
 elseif cmd=='teststrike' or cmd=='testslash' then
  local b=cmd=='teststrike' and qaFriend or a
  O.ApplyDamage(b,4,'Slashing',qaEnemy)
  return true
 elseif cmd=='testbolt' then
  O.UseSpell(qaEnemy,'Projectile_FireBolt',qaFriend,'NULL_00000000-0000-0000-0000-000000000000',1)
  return true
 elseif cmd=='state' then
  local b=assert(qaFriend)
  trace('CHECK initiative owner='..O.IsInCombat(a)..' wearer='..O.IsInCombat(b)..' enemy='..O.IsInCombat(qaEnemy)..' ally='..O.IsAlly(a,b)..' ownerHP='..O.GetHitpoints(a)..' friendHP='..O.GetHitpoints(b)..' girdle='..R.e(s,'girdle')..' used='..tostring((s.spent or {}).girdle)..' stay='..tostring(has(a,'FKU_stay'))..' ward='..tostring(has(a,'FKL_wards')))
  return true
 elseif cmd=='seats' then
  local n=0
  for b,r in pairs(s.serving or {}) do
   if has(b,r.id) then n=n+1 trace('CHECK spirit seat='..r.seat..' str='..tostring(O.GetAbility(b,'Strength'))..' ally='..O.IsAlly(a,b)..' summon='..O.IsSummon(b)) end
  end
  trace('CHECK serving='..n..' nextSeat='..tostring(s.nextSeat))
  return true
 elseif cmd=='seat' then
  local seat=s.nextSeat or 1
  local id=assert(qaSpell(a,seat>1 and 'steward'..seat or 'steward'))
  local pt=pos(a)
  local x,y,z=O.FindValidPosition(pt[1]+(seat%2==0 and -2 or 2),pt[2],pt[3]+(seat>2 and 1 or -1),2,a,1)
  if x then O.UseSpellAtPosition(a,id,x,y,z,1) end
  return true
 elseif cmd=='lowerstaff' then
  R.find(s,'staff').e=0 refresh(a,s) around(a,s)
  return true
 elseif cmd=='girdle' or cmd=='react' or cmd=='loanhex' then
  if s.loan then release(a,s) end
  local t=R.new(20,'May',{'evil','heal','ward','court','mien'})
  t.effects=s.effects t.assigned=party()
  if cmd=='girdle' then
   t.verdant='girdle'
   local r=R.find(t,'spear')
   if not R.find(t,'girdle') then r.id='girdle' r.slot='Belt' end
  elseif cmd=='loanhex' then
   t.verdant='court' R.find(t,'spear').id='court'
  else
   R.find(t,'annex').id='stay'
   R.find(t,'earth').id='wards'
   local r=R.find(t,'spear') r.id='interdict' r.slot='Voice2'
   t.verdant='stay'
  end
  assert(R.validate(t))
  refresh(a,t) around(a,t)
  later(900,function()qaReport(a,cmd)end)
  return true
 elseif cmd=='interrupts' then
  local container=entity(a).InterruptContainer
  if container then
   for _,i in pairs(container.Interrupts) do
    if i.InterruptData then local k=i.InterruptData.Interrupt if k and k:find('Interrupt_FK') then trace('CHECK reaction '..k..' prepared='..tostring(i.InterruptPrepared~=nil)) end end
   end
  end
  return true
 elseif cmd=='loancheck' then
  local b=qaFriend
  trace('CHECK loan='..tostring(s.lent)..' owner='..tostring(has(a,s.loanPower or 'FK_RETURN'))..' target='..tostring(b and has(b,s.loanPower or 'FK_RETURN'))..' ownerhp='..tostring(has(a,'FKT_HP5'))..' targethp='..tostring(b and has(b,'FKT_HP5'))..' idmatch='..tostring(b and O.GetReservedUserID(a)==O.GetReservedUserID(b)))
  return true
 elseif cmd=='returntrip' then
  local b=qaFriend
  if not b then for _,id in ipairs(party()) do if id~=a then b=id end end end
  local origin=entity(b).Vars.FKCourtReturn
  trace('CHECK return stored='..tostring(origin~=nil)..' status='..tostring(has(b,'FK_RETURN')))
  if origin then
   for id,ev in pairs(E.events) do if ev[1]=='return' then qaShout(b,id) break end end
   later(2000,function()trace('CHECK return distance='..dist(pos(b),origin)..' status='..tostring(has(b,'FK_RETURN'))..' cleared='..tostring(entity(b).Vars.FKCourtReturn==nil))end)
  end
  return true
 end
end
local function qaCommand(a,cmd)
 if extraCheck(a,cmd) then return end

 if cmd=='report' then qaReport(a,cmd)
 elseif cmd=='cross' then
  local p=pos(a)
  local id
  for k,v in pairs(E.events) do if v[1]=='transit' then id=k end end
  local zone=state(a).roads
  trace('QA road center='..tostring(zone and dist(p,zone.center))..' owner='..tostring(has(a,'FK_ROAD_OWNER'))..' travel='..tostring(has(a,'FK_ROAD'))..' spell='..tostring(O.HasSpell(a,id)))
  if O.HasSpell(a,id)==1 then
   qaShout(a,id)
   later(2100,function()
    trace('QA travelled='..tostring(dist(p,pos(a)))..' endDistance='..tostring(dist(pos(a),zone.center))..' travel='..tostring(has(a,'FK_ROAD'))..' spell='..tostring(O.HasSpell(a,id)))
   end)
  end
 elseif cmd=='rest' then rest(a,true)
 elseif cmd=='friend' or cmd=='enemy' then spawnTestActor(a,cmd=='friend')
 elseif cmd=='actors' then actorReport(a,qaEnemy,'enemy') actorReport(a,qaFriend,'friend') actorReport(a,a,'host')
 elseif cmd=='warden' or cmd=='may' or cmd=='mind' or cmd=='voice' or cmd=='royal' or cmd=='hostile' then scenario(a,cmd)
 elseif cmd=='combat' then O.SetCanJoinCombat(qaEnemy,1) O.EnterCombat(a,qaEnemy)
 elseif cmd=='recall' then sync(a,true,true)
 elseif cmd=='valet' then local s=state(a) s.office='Valet' s.second='Lamplighter' refresh(a,s) around(a,s)
 elseif cmd=='mend' or cmd=='lamp' or cmd=='groom' or cmd=='stride' or cmd=='mindlink' or cmd=='page' then
  O.UseSpell(a,assert(qaSpell(a,cmd)),a,'NULL_00000000-0000-0000-0000-000000000000',0)
 elseif cmd=='war' or cmd=='charm' or cmd=='glory' or cmd=='cell' or cmd=='signet' or cmd=='slumber' or cmd=='misfortune' or cmd=='agony' or cmd=='evil' or cmd=='lash' then
  local id=assert(qaSpell(a,cmd))
  if cmd=='evil' or cmd=='lash' then
   local list=Ext.Stats.Get(id).ContainerSpells
   if type(list)=='string' then id=list:match('^[^;]+') else id=list[1] end
  end
  trace('CHECK attempt '..id)
  O.UseSpell(a,id,qaEnemy,'NULL_00000000-0000-0000-0000-000000000000',0)
  later(3000,function()actorReport(a,qaEnemy,'enemy')end)
 elseif cmd=='share' or cmd=='pass' or cmd=='ward' or cmd=='courtfriend' then
  O.UseSpell(a,assert(qaSpell(a,cmd=='courtfriend' and 'court' or cmd)),qaFriend,'NULL_00000000-0000-0000-0000-000000000000',0)
  later(3000,function()actorReport(a,qaFriend,'friend')end)
 elseif cmd=='annex' or cmd=='castle' or cmd=='rain' or cmd=='guards' or cmd=='roads' or cmd=='enmity' then
  local p=pos(a)
  local x,y,z=O.FindValidPosition(p[1]+1.8,p[2],p[3]+(cmd=='roads' and 6 or 1.5),2,a,1)
  O.UseSpellAtPosition(a,assert(qaSpell(a,cmd)),x,y,z,1)
  later(2300,function()actorReport(a,a,'host')end)
 elseif cmd=='reclaim' or cmd=='mass' or cmd=='mien' then qaShout(a,assert(qaSpell(a,cmd)))
 elseif cmd=='parade' then
  local s=state(a) parade(a,s) s.processionCount=mod(a,s)+R.e(s,'staff') store(a,s)
  later(500,function()qaReport(a,'parade')end)
 elseif cmd=='process' then O.UseSpell(a,qaSpell(a,'procession'),'NULL_00000000-0000-0000-0000-000000000000','NULL_00000000-0000-0000-0000-000000000000',0)
 elseif cmd=='lantern' then O.UseSpell(a,qaSpell(a,'lamp'),a,'NULL_00000000-0000-0000-0000-000000000000',0)
 elseif cmd=='staff' then
  local s=state(a) s.office='Lamplighter' refresh(a,s) around(a,s)
 elseif cmd=='handtest' then
  local s=state(a)
  local id=s.pet
  if id then trace('CHECK pet '..tostring(has(id,'FK_FAMILIAR'))) end
 elseif cmd=='raise' then
  local s=state(a)
  local v=R.find(s,'staff') if v then v.e=1 end
  local r=R.find(s,'annex') if r then r.e=0 end
  local land=R.find(s,'land') if land then land.e=0 end
  refresh(a,s) around(a,s)
 elseif cmd=='turnoff' then
  if has(a,'FK_FLAG_off') then remove(a,'FK_FLAG_off') else apply(a,'FK_FLAG_off') end
  refresh(a,state(a))
 elseif cmd=='catalog' then catalog(a)
 elseif cmd=='fortune' or cmd=='heal' then
  O.UseSpell(a,assert(qaSpell(a,cmd)),a,'NULL_00000000-0000-0000-0000-000000000000',0)
 elseif cmd=='respec' then O.StartRespec(a)
 elseif cmd=='xp' then O.AddExplorationExperience(a,520000)
 elseif cmd=='suite' then qaRun(a)
 elseif cmd=='court' then open(a,false)
 elseif cmd=='hold' then qaShout(a,'Shout_FK_HoldCourt')
 elseif cmd=='prepare' then local s=state(a) s.sealed=false store(a,s)
 elseif cmd=='dismiss' or cmd=='off' or cmd=='rally' or cmd=='lamp' or cmd=='procession' or cmd=='feast' or cmd=='speech' or cmd=='groom' then
  qaShout(a,assert(qaSpell(a,cmd),'unknown spell'))
 elseif cmd=='steward' or cmd=='leshy' then
  local pt=pos(a)
  local x,y,z=O.FindValidPosition(pt[1]+2,pt[2],pt[3],2,a,1)
  if x then O.UseSpellAtPosition(a,assert(qaSpell(a,cmd)),x,y,z,1) end
 elseif cmd=='preview' then
  local s=state(a)
  local p=R.new(20,s.p,{'evil','fortune','heal','slumber','castle','mien'})
  p.effects=s.effects p.assigned=party()
  refresh(a,p)
 end
end
local function qaPoll()
 if guid(O.GetHostCharacter())~=qaHost then return end
 later(420,qaPoll)
 local line=Ext.IO.LoadFile('Fisherking/QA_Test.txt') or ''
 if line==qaseq or line=='' then return end
 qaseq=line
 local cmd=line:match('^%d+ (%a+)')
 if cmd then trace('COMMAND '..cmd) qaCommand(qaHost,cmd) end
end
listen('LevelGameplayStarted',2,function(l)
 if l=='TUT_Avernus_C' then later(3200,function()
  local a=guid(O.GetHostCharacter())
  if a~=qaHost then return end
  trace('QA ready '..tostring(O.HasSpell(a,'Shout_FK_HoldCourt'))..' race '..tostring(O.GetRace(a,1)))
  later(300,qaPoll)
  qaReport(a,'initial')
 end) end
end)
listen('CastedSpell',5,function(a,sp)
 if guid(a)==qaHost then trace('CAST '..sp) later(1000,function()qaReport(qaHost,'cast')end) end
end)
listen('RespecCompleted',1,function(a)if guid(a)==qaHost then later(1200,function()qaReport(qaHost,'respec')end) end end)
listen('LeveledUp',1,function(a)if guid(a)==qaHost then later(1100,function()qaReport(qaHost,'level')end) end end)
listen('StatusApplied',4,function(b,k,a)
 if guid(a)==qaHost and guid(b)~=qaHost and k:match('^FK') then trace('ON OTHER '..k..' ally '..tostring(O.IsAlly(a,b))) end
 if k:match('^FK_STEWARD_') then
  later(650,function()
   local id=guid(b)
   trace('QA spirit template='..tostring(O.GetTemplate(id))..' summon='..O.IsSummon(id)..' ally='..O.IsAlly(qaHost,id)..' str='..O.GetAbility(id,'Strength')..' HP='..O.GetHitpoints(id))
   for _,sp in ipairs({'Target_Help','Throw_Throw','Projectile_Jump','Shout_Dash','Shout_Disengage'}) do
    trace((O.HasSpell(id,sp)==1 and 'PASS ' or 'FAIL ')..'spirit '..sp)
   end
  end)
 end
end)

