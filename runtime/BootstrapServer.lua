local D=Ext.Require("Data.lua")
local R=Ext.Require("Rules.lua")(D)
local E=Ext.Require("Effects.lua")
local A=Ext.Require("Retainers.lua")
local channel=Ext.Net.CreateChannel("a4d76e62-b18c-46c1-8bf2-54571171d449","RoyalCourt")
local O=Osi
local function trace(s) Ext.Utils.Print('[Fisherking] '..s) end
local function protect(name,fn)
 return function(...)
  local ok,err=pcall(fn,...)
  if not ok then trace(name..' '..tostring(err)) end
 end
end
local function listen(name,n,fn) Ext.Osiris.RegisterListener(name,n,'after',protect(name,fn)) end
local function later(ms,fn) Ext.Timer.WaitFor(ms,protect('deferred',fn)) end
Ext.Vars.RegisterUserVariable('FKCourtV2',{Server=true,Persistent=true,WriteableOnServer=true})
-- The person called to court can be a companion with no Fisherking levels.
Ext.Vars.RegisterUserVariable('FKCourtReturn',{Server=true,Persistent=true,WriteableOnServer=true})
local active,requests,pending,combatants={}, {}, {}, {}
local serial=0
local function guid(a) return type(a)=='string' and a:sub(-36) or '' end
local function entity(a) if a and #a>=36 then return Ext.Entity.Get(guid(a)) end end
local function state(a)
 local e=entity(a)
 if e and e.Vars then return e.Vars.FKCourtV2 end
end
local function store(a,s)
 local e=entity(a)
 if e then e.Vars.FKCourtV2=s end
end
local function has(a,k) return entity(a) and O.HasActiveStatus(a,k)==1 end
local function apply(a,k,d,owner)
 if entity(a) and k then O.ApplyStatus(a,k,d or -1,1,owner or a) end
end
local function owned(a,k,owner)
 if not has(a,k) then return end
 local e=entity(a).ServerCharacter
 if not e then return end
 local source=entity(owner)
 for _,st in pairs(e.StatusManager.Statuses) do
  if st.StatusId==k and not st.RequestDelete and ((source and st.StatusSource==source) or guid(tostring(st.CauseGUID))==guid(owner)) then return st end
 end
end
local assignedAt={}
local function remove(a,k,owner)
 if owner and k=='FK_ASSIGNED' then assignedAt[owner..a]=nil end
 if not k or not has(a,k) then return end
 if owner and (k=='FK_ASSIGNED' or k=='FK_PASS' or k=='SLEEP') then
  local st=owned(a,k,owner)
  if st then st.RequestDelete=true end
 else O.RemoveStatus(a,k,owner or a) end
end
local function down(a) return O.IsDead(a)==1 or has(a,'DOWNED') or has(a,'KNOCKED_OUT') end
local function distance(a,b)
 if entity(a) and entity(b) then return O.GetDistanceTo(a,b) or 999 end return 999
end
local function pos(a)
 local x,y,z=O.GetPosition(a)
 if x then return {x,y,z} end
end
local function dist(x,y)
 if not x or not y then return 999 end
 return math.sqrt((x[1]-y[1])^2+(x[2]-y[2])^2+(x[3]-y[3])^2)
end
local function transport(a,to)
 if not to or not entity(a) or down(a) or dist(pos(a),to)>25 then return end
 local x,y,z=O.FindValidPosition(to[1],to[2],to[3],2,a,1)
 if x then O.TeleportToPosition(a,x,y,z,'',0,0,0,0,1) return true end
end
local function party()
 local out,seen={},{}
 local function take(a)
  local id=guid(a)
  if #id==36 and not seen[id] and entity(id) and O.IsPartyMember(id,1)==1 and O.IsSummon(id)~=1 then seen[id]=true out[#out+1]=id end
 end
 take(O.GetHostCharacter())
 for _,row in pairs(O.DB_PartyMembers:Get(nil)) do take(row[1]) end
 return out
end
local function mod(a,s)
 return math.max(1,math.floor(((O.GetAbility(a,s.p=='May' and 'Wisdom' or 'Charisma') or 10)-10)/2))
end
local function class(a)
 local e=entity(a)
 if not e or not e.Classes then return end
 for _,c in pairs(e.Classes.Classes) do
  if tostring(c.ClassUUID)==D.classid then
   local p=D.paths[tostring(c.SubClassUUID)] or 'Wayfarer'
   local h={}
   for _,v in ipairs(D.hexes) do if O.HasPassive(a,'FK_Learn_'..v[1])==1 then h[#h+1]=v[1] end end
   return c.Level,p,h
  end
 end
end
local function power(k,s)
 local id=assert(E.powers[k],'Unknown power '..k)
 return (id:gsub('%?',s.p=='May' and 'W' or 'C'))
end
local function leafReady(s)
 -- Older saves only store pet, which a war hound can also occupy.
 local id=s.leaf or s.pet
 return s.p=='May' and id~=nil and has(id,'FK_FAMILIAR') and not down(id)
end
local function refresh(a,s)
 local x={off=has(a,'FK_FLAG_off'),dismiss=has(a,'FK_FLAG_dismiss'),down=down(a),
  lent=s.lent,pet=s.pet and entity(s.pet) and not down(s.pet),leaf=leafReady(s),melee=s.melee,mod=mod(a,s)}
 if R.find(s,'staff') then s.nextSeat=R.seat(s,x.mod) end
 local need={}
 for _,k in ipairs(R.effects(s,x)) do need[power(k,s)]=true end
 if s.p=='Enthraller' then need['FK_INFLUENCE_'..math.min(10,mod(a,s))]=true end
 if R.free(s)>0 then need.FK_RESERVE=true end
 for k in pairs(s.effects or {}) do if not need[k] then remove(a,k) end end
 for k in pairs(need) do if not has(a,k) then apply(a,k) end end
 s.effects=need
 store(a,s)
end
-- Essence and limited uses stay with the owner. The current wearer receives
-- both the native power and any event-driven effects belonging to that power.
local function wearer(a,s,k)
 if not R.find(s,k) then return end
 if s.lent~=k then return a end
 if s.loan and has(s.loan,s.loanPower) and not down(a) and distance(a,s.loan)<=R.rad(s) then return s.loan end
end
local function lender(actor,key,spell)
 for owner in pairs(active) do
  local s=state(owner)
  if s and s.loan==actor and (not key or key==s.lent)
   and (not spell or (E.loans[s.loanPower] or {})[spell]) and wearer(owner,s,s.lent)==actor then
   return owner,s
  end
 end
end
local function detach(a,s)
 if not s.loan then return end
 local other=state(s.loan)
 if not (other and other.effects and other.effects[s.loanPower]) then remove(s.loan,s.loanPower,a) end
 for k in pairs(s.loanLocks or {}) do
  if not (other and other.spent and other.spent[k]) then remove(s.loan,'FKU_'..k,a) end
 end
 s.loanLocks=nil
end
local function release(a,s)
 detach(a,s)
 s.loan=nil s.loanPower=nil s.lent=nil
end
local function loanLocks(a,s)
 local changed=false
 for _,k in pairs(E.loans[s.loanPower] or {}) do
  if s.spent and s.spent[k] and not has(s.loan,'FKU_'..k) then
   apply(s.loan,'FKU_'..k,-1,a)
   s.loanLocks=s.loanLocks or {} s.loanLocks[k]=true changed=true
  end
 end
 return changed
end
-- The projections are temporary noncombatants. Only remove actors created here,
-- with a matching template and the marker that we attached at creation.
local function disperse(a,s)
 for _,r in ipairs(s.procession or {}) do
  if has(r.id,'FK_RETAINER') and guid(O.GetTemplate(r.id))==r.template then
   O.RequestDeleteTemporary(r.id)
  end
 end
 s.procession=nil
 remove(a,'FK_PROCESSION')
end
local function parade(a,s)
 if s.procession then disperse(a,s) return end
 if O.IsInCombat(a)==1 or has(a,'FK_FLAG_dismiss') or not R.find(s,'staff') then return end
 local race=O.GetRace(a,1) or ''
 local kin=race:upper():match('^[^_]+')
 local forms=A.forms[A.races[guid(race)] or kin] or (kin=='DROW' and A.forms.DROWELF) or A.forms.HUMAN
 s.procession={}
 apply(a,'FK_PROCESSION',60)
 store(a,s)
 local center=pos(a)
 local count=math.max(1,mod(a,s)+R.e(s,'staff'))
 for i=1,count do
  local theta=2*math.pi*i/count
  local radius=math.min(R.rad(s)-.5,1.7+.17*count)
  local x,y,z=O.FindValidPosition(center[1]+radius*math.cos(theta),center[2],center[3]+radius*math.sin(theta),1.2,a,1)
  if x then
   local template=i%2==0 and forms.MALE or forms.FEMALE
   local id=O.CreateAt(template,x,y,z,1,0,'')
   if id then
    s.procession[#s.procession+1]={id=id,template=template}
    apply(id,'FK_RETAINER',-1,a)
    store(a,s)
    O.SetCanJoinCombat(id,0) O.SetCanFight(id,0) O.SetCanSpotSneakers(id,0)
    O.SetCanBePickpocketed(id,0) O.SetCharacterLootable(id,0) O.SetHasDialog(id,0)
    O.SetFollowCharacter(id,a)
   end
  end
 end
end
local function maintainSpirits(a,s,count)
 local changed=false
 local n=R.e(s,'staff')
 for b,spirit in pairs(s.serving or {}) do
  if not entity(b) or not has(b,spirit.id) or down(b) then
   s.serving[b]=nil changed=true
  elseif spirit.seat>count then
   s.serving[b]=nil changed=true
   if O.IsSummon(b)==1 then apply(b,'FK_SPIRIT_RECALL',1,a) end
  elseif spirit.id~='FK_STEWARD_'..n then
   local old=spirit.id
   spirit.id='FK_STEWARD_'..n
   remove(b,old,a) apply(b,spirit.id,-1,a) changed=true
  end
 end
 if changed then store(a,s) end
end
local function cleanup(a,s)
 maintainSpirits(a,s,0)
 disperse(a,s)
 release(a,s)
 for k in pairs(s.effects or {}) do remove(a,k) end
 for _,b in ipairs(s.assigned or {}) do remove(b,'FK_ASSIGNED',a) end
 for b,k in pairs(s.lights or {}) do remove(b,k,a) end
 for _,b in ipairs(s.exempt or {}) do remove(b,'FK_PASS',a) end
 active[a]=nil store(a,nil)
end
local function sync(a,force,reset)
 a=guid(a)
 if not entity(a) then return end
 local f,p,h=class(a)
 local s=state(a)
 if reset and s then cleanup(a,s) s=nil end
 if not f or f<1 or f>20 then if s then cleanup(a,s) end return end
 if not s or s.f~=f or s.p~=p or table.concat(s.known,'/')~=table.concat(h,'/') then
  local old=s
  if old and old.procession then disperse(a,old) end
  if old and (old.p~=p or old.f>f) then cleanup(a,old) old=nil end
  if old and old.loan then release(a,old) end
  s=R.new(f,p,h,old)
  s.assigned=old and old.assigned or party()
  s.effects=old and old.effects or {}
  if old then
   for _,k in ipairs({'pet','leaf','serving','lights','exempt','spent','expire','retry','timing','paid','war','roads','castle','enmity','locks','customRoster','pair','legacy','armed','patent','ward','sleeping','sleepCaster','audience'}) do s[k]=old[k] end
  end
  local ok,why=R.validate(s)
  assert(ok,why)
  trace(('Rank %d · %s · %d hexes'):format(f,p,#h))
  force=true
 end
 active[a]=true
 if force then refresh(a,s) end
 return s
end
local function around(a,s)
 local able=not down(a)
 if s.p=='May' then
  local ready=able and leafReady(s) or false
  if ready~=(s.effects[power('kit:May',s)]==true) then refresh(a,s) end
 end
 local rad=R.rad(s)
 if s.loan then
  if able and distance(a,s.loan)<=rad and O.IsPartyMember(s.loan,1)==1 then
   if not has(s.loan,s.loanPower) then apply(s.loan,s.loanPower,-1,a) end
   if loanLocks(a,s) then store(a,s) end
  elseif has(s.loan,s.loanPower) or s.loanLocks then detach(a,s) store(a,s) end
 end
 if R.find(s,'staff') then
  local ready=able and not has(a,'FK_FLAG_dismiss')
  local count=R.household(s,mod(a,s))
  if s.nextSeat~=R.seat(s,mod(a,s)) then refresh(a,s) end
  maintainSpirits(a,s,has(a,'FK_FLAG_dismiss') and 0 or count)
  if s.procession and (not ready or not has(a,'FK_PROCESSION') or O.IsInCombat(a)==1 or s.processionCount~=count) then
   disperse(a,s) store(a,s)
  end
  for i,b in ipairs(s.assigned) do
   if entity(b) then
    if ready and i<=count and distance(a,b)<=rad then
     if not has(b,'FK_ASSIGNED') or (not assignedAt[a..b] and not owned(b,'FK_ASSIGNED',a)) then
      apply(b,'FK_ASSIGNED',-1,a)
      assignedAt[a..b]=true
     end
    else
     remove(b,'FK_ASSIGNED',a)
     if s.lights then remove(b,s.lights[b],a) end
    end
   end
  end
 end
end
local function effectState(a)
 local s=state(a)
 if not s then return end
 refresh(a,s)
 around(a,s)
end
local function survey()
 local all=party()
 for _,a in ipairs(all) do
  local s=sync(a,true)
  if s then around(a,s) end
 end
end
local function ready()
 active={} requests={} pending={} assignedAt={} combatants={}
 later(950,survey)
end
listen('LevelGameplayStarted',2,ready)
listen('CharacterCreationFinished',0,function()later(2000,survey)end)
listen('CharacterJoinedParty',1,function(a)later(700,function()
 sync(a,true)
 for owner in pairs(active) do
  local s=state(owner)
  if s and not s.customRoster then s.assigned=party() store(owner,s) end
 end
end)end)
listen('LeveledUp',1,function(a)later(500,function()sync(a,true)end)end)
listen('RespecCompleted',1,function(a)later(600,function()sync(a,true,true)end)end)
listen('Resurrected',1,function(a)later(500,function()sync(a,true)end)end)
local function prior(a)
 local s=state(a)
 if s and s.p then return s end
end
local function rest(a,full)
 local s=prior(a) if not s then return end
 s.burn=0 s.rev=s.rev+1 s.paid=nil
 for k,v in pairs(s.spent or {}) do
  if v=='short' or full then
   remove(a,'FKU_'..k) s.spent[k]=nil
   if s.loanLocks and s.loanLocks[k] then remove(s.loan,'FKU_'..k,a) s.loanLocks[k]=nil end
  end
 end
 if full then
  s.sealed=false s.swap=false s.retry=false s.locks={} s.timing={}
  s.legacy=false s.pair=false release(a,s)
 end
 refresh(a,s)
end
listen('ShortRested',1,function(a)rest(guid(a),false)end)
listen('UserCharacterLongRested',2,function(a,full)rest(guid(a),full==1)end)
local function changed(a)
 later(150,function() effectState(guid(a)) end)
end
local function resource(a,k) return (O.GetActionResourceValuePersonal(a,k,0) or 0)>=1 end
local function context(a,s,swap)
 local e=entity(a)
 local tb=e and e.TurnBased
 return {fight=O.IsInCombat(a)==1,timed=O.IsInForceTurnBasedMode(a)==1,own=tb and tb.IsActiveCombatTurn and not tb.RequestedEndTurn,
   bonus=resource(a,'BonusActionPoint'),action=resource(a,'ActionPoint'),spent=s.paid or has(a,'FK_PAID'),rally=has(a,'FK_INSPIRE'),lent=s.lent,swap=swap}
end
local function open(a,swap)
 a=guid(a)
 local s=sync(a,true)
 if not s or down(a) then return end
 local user=O.GetReservedUserID(a)
 if not user then return end
 local x=context(a,s,swap)
 local all=party()
 local names,roster={},{}
 for i,b in ipairs(all) do
  local handle=O.GetDisplayName(b)
  local n=handle and Ext.Loca.GetTranslatedString(handle) or ''
  names[i]=(#n>0 and n or 'Companion '..i)
 end
 for _,b in ipairs(s.assigned) do local i=R.has(all,b) if i then roster[#roster+1]=i end end
 serial=serial+1
 requests[user]={a=a,ticket=serial,all=all,swap=swap,rev=s.rev}
 local payload={ticket=serial,party=names,roster=roster,mod=mod(a,s),fight=x.fight,rally=x.rally,swap=swap,lent=s.lent,
  influence=s.p=='Enthraller' and O.GetActionResourceValuePersonal(a,'FKInfluence',0) or nil,
  state={rows=s.rows,f=s.f,p=s.p,known=s.known,rev=s.rev,burn=s.burn,sealed=s.sealed,mode=s.mode,save=s.save,office=s.office,second=s.second,social=s.social,sanction=s.sanction,verdant=s.verdant}}
 trace('Hold Court '..s.p..' user '..user)
 channel:SendToClient(payload,user)
end
channel:SetHandler(protect('commit',function(q,user)
 local req=requests[user]
 if type(q)~='table' or not req or q.ticket~=req.ticket then return end
 local a=req.a
 local function reply(ok,reason)
  channel:SendToClient({ticket=req.ticket,ok=ok,reason=reason},user)
  if ok then requests[user]=nil end
 end
 if not entity(a) or O.GetReservedUserID(a)~=user or down(a) or O.IsPartyMember(a,1)~=1 then return reply(false,'No longer in control of that character.') end
 local s=sync(a,false)
 if not s or s.rev~=req.rev then return reply(false,'Reopen the court.') end
 local x=context(a,s,req.swap)
 local roster={}
 if not x.fight and not x.timed and not x.swap and R.find(s,'staff') and type(q.roster)=='table' then
  for i,n in ipairs(q.roster) do
   if i>#req.all or type(n)~='number' or not req.all[n] or R.has(roster,req.all[n]) then return reply(false,'Invalid assignment.') end
   roster[i]=req.all[n]
  end
 else roster=s.assigned end
 local rosterChange=table.concat(roster)~=table.concat(s.assigned)
 local nextState,cost=R.commit(s,q,x)
 if not nextState and rosterChange and cost=='No changes to apply.' then nextState=R.copy(s) nextState.rev=s.rev+1 cost='free' end
 if not nextState then return reply(false,cost) end
 if cost=='bonus' then apply(a,'FK_PAID',6) nextState.paid=true
 elseif cost=='rally' then remove(a,'FK_INSPIRE') nextState.paid=true
 elseif cost=='action' then apply(a,'FK_SWAPPED',6) end
 for _,b in ipairs(s.assigned) do if not R.has(roster,b) then remove(b,'FK_ASSIGNED',a) if s.lights then remove(b,s.lights[b],a) end end end
 nextState.assigned=roster
 if rosterChange then nextState.customRoster=true end
 refresh(a,nextState) around(a,nextState)
 trace('Committed '..nextState.p..' '..nextState.f..' '..cost..' free '..R.free(nextState))
 reply(true)
end))


local function spellid(sp) return (E.events[sp] or {})[1] end
local function remember(a,msg,target,where,id)
 if msg and msg~='' then pending[guid(a)]={tag=msg,b=guid(target),point=where,id=id} end
end
listen('UsingSpellOnTarget',6,function(a,b,sp,_,_,id)remember(a,spellid(sp),b,nil,id)end)
listen('UsingSpellAtPosition',8,function(a,x,y,z,sp,_,_,id)remember(a,spellid(sp),nil,{x,y,z},id)end)
local function validPartyTarget(a,b)
 return b and entity(b) and O.IsInPartyWith(a,b)==1 and O.GetReservedUserID(a)==O.GetReservedUserID(b)
end
local function place(a,s,key,point)
 if not point then return end
 local marker=key=='roads' and 'FK_ROAD_OWNER' or 'FK_'..key:upper()
 -- Ground-only casts can finish without running a target's ApplyStatus.
 if not has(a,marker) then apply(a,marker,key=='roads' and 12 or 18,a) end
 s[key]={center=point,start=pos(a),visited={},expires=marker}
end
local roads,tracking={},{}
local function callToCourt(a,b)
 if not validPartyTarget(a,b) then
  if entity(b) then remove(b,'FK_RETURN',a) end
  return
 end
 local origin=pos(b)
 if origin and transport(b,pos(a)) then
  entity(b).Vars.FKCourtReturn=origin
 else
  remove(b,'FK_RETURN',a)
 end
end
local function travel(a,msg)
 if msg=='return' then
  local e=entity(a)
  local origin=e and e.Vars.FKCourtReturn
  if origin and has(a,'FK_RETURN') and transport(a,origin) then
   e.Vars.FKCourtReturn=nil
   remove(a,'FK_RETURN')
  end
 elseif msg=='transit' and roads[a] and has(a,'FK_ROAD') then
  local origin=roads[a] local s=state(origin) local r=s and s.roads
  if r and not r.visited[a] and has(origin,r.expires) then
   local p=pos(a)
   local dest=dist(p,r.start)<=2 and r.center or dist(p,r.center)<=2 and r.start
   if dest and transport(a,dest) then r.visited[a]=true store(origin,s) remove(a,'FK_ROAD') end
  end
 end
end
local extending={}
local function cackle(a,s)
 for _,z in pairs(s.timing or {}) do
  local caster=z.caster or a
  if not z.used and distance(a,z.b)<=R.rad(s) and owned(z.b,z.id,caster) then
   local left=O.GetStatusCurrentLifetime(z.b,z.id)
   if left and left>0 then
    z.used=true extending[z.b..z.id]=true apply(z.b,z.id,left+6,caster)
    extending[z.b..z.id]=nil
   end
  end
 end
end
local function spend(a,s,k,period)
 s.spent=s.spent or {} s.spent[k]=period
 apply(a,'FKU_'..k)
end
local function cast(a,sp,_,_,id)
 a=guid(a)
 local v=E.events[sp]
 if not v then
  if next(active) and combatants[a] and entity(a) then
   local stat=Ext.Stats.Get(sp)
   if stat and (stat.Level or 0)>0 then apply(a,'FK_CAST',6) end
  end
  return
 end
 local msg,period,k=table.unpack(v)
 if msg=='transit' or msg=='return' then travel(a,msg) return end
 if msg=='open' or msg=='swap' then later(120,function()open(a,msg=='swap')end) return end
 local sovereign,s=lender(a,nil,sp)
 if not sovereign then sovereign=a s=prior(a) end
 if not s then return end
 local q=pending[a] or {} pending[a]=nil
 local b=q.tag==msg and q.b or ''
 if period=='short' or period=='long' then
  spend(sovereign,s,k,period)
  if k:match('^steward%d*$') then changed(a) end
  if sovereign~=a then loanLocks(sovereign,s) end
 end
 if msg=='procession' then parade(a,s) s.processionCount=mod(a,s)+R.e(s,'staff')
 elseif msg=='toggle' then changed(a)
 elseif msg=='burn' or msg=='retry' then
  if R.free(s)>0 then s.burn=s.burn+1 s.rev=s.rev+1 changed(sovereign) end
 elseif msg=='pass' and entity(b) then
  s.exempt=s.exempt or {}
  if not R.has(s.exempt,b) then
   if #s.exempt>=mod(a,s) then remove(table.remove(s.exempt,1),'FK_PASS',a) end
   table.insert(s.exempt,b) apply(b,'FK_PASS',-1,a)
  else remove(b,'FK_PASS',a) table.remove(s.exempt,R.has(s.exempt,b)) end
 elseif msg=='share' and validPartyTarget(a,b) then
  local r=R.find(s,s.verdant)
  if r and not s.loan and a~=b and R.wearable(r.id) then
   s.loan=b s.lent=r.id s.loanPower=power(R.loanKey(s,r),s)
   s.rev=s.rev+1 changed(a)
  end
 elseif msg=='reclaim' then
  release(a,s) s.rev=s.rev+1 changed(a)
 elseif msg=='court' then
  callToCourt(a,b)
 elseif msg=='exchange' and entity(b) then
  local e=entity(b)
  if e.IsSummon and e.IsSummon.Owner==entity(a) then
   local p=pos(a) local dest=pos(b)
   if transport(b,p) then transport(a,dest) end
  end
 elseif msg=='cackle' then cackle(a,s)
 elseif msg=='roads' or msg=='castle' or msg=='enmity' then place(a,s,msg,q.point)
 elseif msg=='legacy' then s.legacy=3
 elseif msg=='dominion' then s.armed=not s.armed
  if not s.armed then remove(a,'FK_DOMINION') end
 elseif msg:sub(1,4)=='hex:' and s.melee and b==s.melee then s.melee=nil changed(sovereign)
 end
 store(sovereign,s)
end
listen('CastedSpell',5,cast)
local lightIds={} local eyeIds={}
for _,v in pairs(E.lights or {}) do lightIds[v]=true end
for _,v in pairs(E.eyes or {}) do eyeIds[v]=true end
local function notice(b,k,a)
 a=guid(a) b=guid(b)
 -- Native reactions apply the very same lock as the manual alternative.
 local spent=k:match('^FKU_(.+)')
 if spent=='interdictB' or spent=='eye' or spent=='stay' then
  local owner,s=lender(b,spent=='interdictB' and 'interdict' or spent)
  if owner then
   if not has(owner,k) then apply(owner,k,-1,owner) end
   s.loanLocks=s.loanLocks or {} s.loanLocks[spent]=true
  else owner=b s=prior(b) end
  if s then s.spent=s.spent or {} s.spent[spent]='short' store(owner,s) end
  return
 end
 if k=='DOWNED' or k=='KNOCKED_OUT' then
  if active[b] then changed(b) end
  for owner in pairs(active) do local s=state(owner)
   if s and owner~=b and R.has(s.known,'legacy') and distance(b,owner)<=R.rad(s) and O.IsAlly(owner,b)==1 then apply(owner,'FK_FALL',6) end
  end
 end
 local source=k:match('^FK_WAR%d') and 'war' or k:match('^FK_PATENT%d') and 'patent'
  or (k=='FK_WARD' or k=='FK_WARD_M') and 'ward' or k=='FK_JINX' and 'misfortune'
  or eyeIds[k] and 'evil' or k=='FK_DREAM' and 'slumber'
 local owner,s
 if source then owner,s=lender(a,source) end
 if not owner and active[a] then owner=a s=prior(a) end
 if not s then return end
 if k:match('^FK_STEWARD_%d+$') and R.find(s,'staff') then
  s.serving=s.serving or {}
  if not s.serving[b] then
   local seat=s.nextSeat or 1
   s.serving[b]={seat=seat,id=k}
  end
 elseif k=='FK_FAMILIAR' or k=='FK_HOUND' then
  if k=='FK_FAMILIAR' then s.leaf=b end
  s.pet=b changed(a)
 elseif k=='FK_SANCTION' and R.has(s.known,'sanction') then s.melee=b changed(a)
 elseif k:match('^FK_WAR%d') then
  if s.war and s.war.b~=b then remove(s.war.b,s.war.id,s.war.caster or a) end
  s.war={caster=a,b=b,id=k,amount=tonumber(k:sub(-1)),used=s.war and s.war.used or {},n=s.war and s.war.n}
  apply(a,'FK_QUARRY',12)
 elseif k:match('^FK_PATENT%d') then
  if s.patent and s.patent.b~=b then remove(s.patent.b,s.patent.id,s.patent.caster or a) end
  s.patent={caster=a,b=b,id=k,amount=tonumber(k:sub(-1))}
 elseif k=='FK_WARD' or k=='FK_WARD_M' or k=='FK_JINX' or eyeIds[k] then
  s.timing=s.timing or {}
  local index=b..k
  if not extending[index] then s.timing[index]={b=b,id=k,caster=a} end
  if k:match('^FK_WARD') then
   if s.ward and s.ward.b~=b then remove(s.ward.b,s.ward.id,s.ward.caster or a) end
   s.ward={b=b,id=k,caster=a}
  end
 elseif k=='FK_DREAM' then
  if s.sleeping and s.sleeping~=b then remove(s.sleeping,'SLEEP',s.sleepCaster or a) end
  s.sleeping=b s.sleepCaster=a
 elseif lightIds[k] then
  s.lights=s.lights or {} s.lights[b]=k
 elseif k=='FK_MIEN' then
  s.audience=s.audience or {} s.audience[b]=true
 else return end
 store(owner,s)
end
listen('StatusApplied',4,notice)
listen('StatusRemoved',4,function(b,k,a)
 b=guid(b) a=guid(a)
 if k=='FK_RETURN' and entity(b) and not has(b,'FK_RETURN') then entity(b).Vars.FKCourtReturn=nil end
 if k=='FK_ASSIGNED' then assignedAt[a..b]=nil end
 if k=='FK_FAMILIAR' or k=='FK_HOUND' then
  local s=prior(a)
  if s and (s.pet==b or s.leaf==b) then
   if s.leaf==b then s.leaf=nil end
   if s.pet==b then s.pet=s.leaf end
   store(a,s) changed(a)
  end
 end
 if k=='DOWNED' or k=='KNOCKED_OUT' then if active[b] then changed(b) end end
 if k=='SLEEP' then
  for owner in pairs(active) do
   local s=prior(owner) local r=s and R.find(s,'slumber')
   if r and R.bind(s,r)=='middle' and s.sleeping==b and (s.sleepCaster or owner)==a then apply(b,'FK_RENOUNCE',6,a) end
  end
 end
end)
local function nearest(a,range,ignored,injured)
 local best,d
 for _,b in ipairs(party()) do
  local q=distance(a,b)
  if not ignored[b] and q<=range and not down(b) and (not injured or O.GetHitpoints(b)<O.GetMaxHitpoints(b)) and (not d or q<d or q==d and b<best) then best=b d=q end
 end
 return best
end
local function hurt(b,n,dt,a)
 later(60,function()if entity(b) and entity(a) and not down(b) then O.ApplyDamage(b,n,dt,a) end end)
end
listen('AttackedBy',7,function(b,owner,attacker,dt,dmg,cause,action)
 if dmg<=0 or not next(active) then return end
 b=guid(b) local c=guid(attacker)
 if not entity(b) or not entity(c) then return end
 for a in pairs(active) do
  local s=prior(a)
  if s then
   local w=s.war
   if w and b==w.b and (w.caster or a)~=c and O.IsPlayer(c)==1 and O.IsAlly(w.caster or a,c)==1 and has(b,w.id) and not w.used[c] and (w.amount>=4 and (w.n or 0)<2 or (w.n or 0)<1) and (dt=='Slashing' or dt=='Piercing' or dt=='Bludgeoning') then
    w.used[c]=true w.n=(w.n or 0)+1 hurt(b,math.random(4)+w.amount,'Force',w.caster or a)
   end
   if s.patent and s.patent.b==c and has(c,s.patent.id) then
    local e=s.patent.amount
    local ally=nearest(c,6+e,{[c]=true})
    if ally then apply(ally,'FKT_HP'..(2+e),-1,a) end
    if e>=3 then apply(c,'FKT_HP'..math.floor((2+e)/2),-1,a) end
    remove(c,s.patent.id,s.patent.caster or a) s.patent=nil
   end
   if s.audience and s.audience[b] and has(b,'FK_MIEN') then
    for target in pairs(s.audience) do remove(target,'FK_MIEN',a) end s.audience=nil
   end
   if b~=c and not s.spike and wearer(a,s,'spike')==b and distance(b,c)<=2 then
    s.spike=true hurt(c,1+R.e(s,'spike'),'Piercing',b)
   end
   store(a,s)
  end
 end
end)
local function threshold(a,s)
 local score=O.GetAbility(a,s.p=='May' and 'Wisdom' or 'Charisma') or 10
 return 10+math.floor((s.f-1)/4)+math.floor((score-10)/2)
end
local function fails(b,stat,dc)
 local roll=math.random(20)
 return roll==1 or (roll~=20 and roll+math.floor(((O.GetAbility(b,stat) or 10)-10)/2)<dc)
end
local function zone(a,s)
 for _,id in ipairs({'castle','roads','enmity'}) do
  local z=s[id]
  if z then
   if not has(a,z.expires) then
    if id=='castle' then for b in pairs(z.visited) do remove(b,'FK_AEGIS',a) end end
    if id=='roads' then
     for b,origin in pairs(roads) do
      if origin==a then remove(b,'FK_ROAD',a) roads[b]=nil end
     end
    end
    s[id]=nil store(a,s)
   elseif id~='enmity' then
    for _,b in ipairs(party()) do
     local point=pos(b)
     if id=='castle' then
      if dist(point,z.center)<=4.5 then
       if not has(b,'FK_AEGIS') then apply(b,'FK_AEGIS',18,a) end
       if not z.visited[b] then apply(b,'FKT_HP12',-1,a) z.visited[b]=true store(a,s) end
      else remove(b,'FK_AEGIS',a) end
     elseif not z.visited[b] then
      if math.min(dist(point,z.start),dist(point,z.center))<=2 then
       roads[b]=a if not has(b,'FK_ROAD') then apply(b,'FK_ROAD',12,a) end
      elseif roads[b]==a then remove(b,'FK_ROAD',a) end
     end
    end
   end
  end
 end
end
local function payload(a,s,b,k)
 if owned(b,D.marks[k],a) then return false end
 apply(b,D.marks[k],-1,a)
 local fail=fails(b,'Wisdom',threshold(a,s)+math.min(2,math.floor(R.e(s,k)/2)))
 if k=='evil' then apply(b,fail and 'FK_GAZE2' or 'FK_GAZE1',fail and 12 or 6,a)
 elseif fail then apply(b,k=='slumber' and 'SLEEP' or 'FK_JINX',k=='slumber' and 6 or 12,a) end
 return true
end
local function watch(a,s)
 if s.f<9 or O.IsInCombat(a)~=1 or has(a,'FK_FLAG_off') or down(a) then return end
 local rad=R.rad(s)
 tracking[a]=tracking[a] or {}
 for b in pairs(combatants) do
  if a~=b and entity(b) and O.IsEnemy(a,b)==1 then
   local p=pos(b) local here=pos(a) local inside=dist(here,p)<=rad
   local old=tracking[a][b]
   local tb=entity(b).TurnBased
   if old and old.inside~=inside and tb and tb.IsActiveCombatTurn and dist(old.center,here)<.25 and dist(p,old.point)<5 and old.rad==rad then
    if s.p=='Warden' and not inside and not owned(b,'FK_PASS',a) and fails(b,'Dexterity',threshold(a,s)+math.floor(R.e(s,'land')/2)) then
     if transport(b,old.point) then apply(b,'FK_PRISON',6,a) end
    elseif s.armed and has(a,'FK_DOMINION') and R.free(s)>0 and not s.triggered and resource(a,'ReactionActionPoint') then
     for _,k in ipairs(R.offences(s)) do
      if k~=s.lent and payload(a,s,b,k) then
       if s.triggered then s.pair=true end
       s.burn=s.burn+1 s.rev=s.rev+1 s.triggered=true
       if s.pair or R.free(s)==0 then break end
      end
     end
     if s.triggered then apply(a,'FK_PAY_REACTION',6) refresh(a,s) end
    end
   end
   tracking[a][b]={inside=inside,point=p,center=here,rad=rad}
  end
 end
end
listen('EnteredCombat',2,function(a,c)
 a=guid(a) combatants[a]=c
 for owner in pairs(active) do
  local s=prior(owner)
  if s and (owner==a or s.loan==a) then
   s.sealed=true s.spent=s.spent or {}
   if wearer(owner,s,'girdle')==a and not s.spent.girdle then apply(a,'FKT_HP'..(3+2*R.e(s,'girdle'))) s.spent.girdle='short' end
   if wearer(owner,s,'vest')==a and not s.spent.vest then local b=nearest(a,6,{[a]=true}) if b then apply(b,'FKT_HP'..(2+R.e(s,'vest')),-1,a) s.spent.vest='short' end end
   if wearer(owner,s,'robe')==a then apply(a,'FK_HIDDEN',6) end
   store(owner,s)
  end
 end
end)
listen('LeftCombat',2,function(a)
 a=guid(a) combatants[a]=nil tracking[a]=nil
 local s=prior(a)
 if s then s.paid=nil s.melee=nil s.triggered=nil s.spike=nil refresh(a,s) end
end)
listen('CombatRoundStarted',2,function(c)
 for a in pairs(active) do local s=state(a)
  if s and (combatants[a]==c or (s.loan and combatants[s.loan]==c)) then
   if s.war then s.war.used={} s.war.n=0 end
   s.spike=nil s.triggered=nil store(a,s)
  end
 end
end)
listen('TurnStarted',1,function(b)
 b=guid(b)
 if not next(active) or not entity(b) then return end
 local own=prior(b)
 if own then own.paid=nil own.melee=nil refresh(b,own) end
 local hit=false
 for a in pairs(active) do
  local s=state(a)
  if s and s.enmity and not hit and O.IsEnemy(a,b)==1 and dist(pos(b),s.enmity.center)<=6 and has(a,'FK_ENMITY') then
   local n=0 for i=1,4 do n=n+math.random(8) end
   if fails(b,'Constitution',threshold(a,s)) then apply(b,'FK_TORMENT',6,a) else n=math.floor(n/2) end
   hurt(b,n,'Necrotic',a) hit=true
  end
 end
end)
listen('TurnEnded',1,function(a)
 a=guid(a) local s=prior(a)
 if s and s.legacy and s.legacy>0 then
  local seen={}
  for i=1,2 do local b=nearest(a,6,seen,true) if b then apply(b,'FKT_HP10',-1,a) seen[b]=true end end
  s.legacy=s.legacy-1 store(a,s)
 end
end)
local tick=0
local function maintain()
 later(350,maintain)
 tick=tick+1
 if tick%12==1 then
  for _,a in ipairs(party()) do if not active[a] then sync(a,false) end end
 end
 for a in pairs(active) do
  local s=state(a)
  if not s or not entity(a) or O.IsPartyMember(a,1)~=1 then active[a]=nil
  else around(a,s) zone(a,s) watch(a,s) end
 end
end
Ext.Events.SessionLoaded:Subscribe(function()
 trace('Session loaded') ready() later(1800,maintain)
end)
trace('Court server ready')

