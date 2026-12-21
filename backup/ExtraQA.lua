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
