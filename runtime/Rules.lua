-- Pure court rules. The same code drives the preview and the authoritative server.
return function(D)
local R={data=D,veils={},hexes={},order={},offices={'Cupbearer','Lamplighter','Valet','Groom','Mouthpiece'},
 modes={'Flourish','Suffer'},saves={'Dexterity','Wisdom','Constitution'},skills={'Persuasion','Deception','Intimidation'},
 binds={Voice=9,Voice2=9,Hands=2,Feet=4,Head=6,Wrist=8,Shoulders=10,Headband=12,Neck=14,Belt=16,Chest=18,Body=20}}
local physical={'Hands','Feet','Head','Wrist','Shoulders','Headband','Neck','Belt','Chest','Body'}
local function has(a,v) for i,x in ipairs(a) do if v==x then return i end end end
local function int(n,cap) return type(n)=='number' and n>=0 and n<=cap and n%1==0 end
local function copy(t)
 if type(t)~='table' then return t end
 local r={} for k,v in pairs(t) do r[k]=copy(v) end return r
end
R.copy=copy R.has=has
for _,v in ipairs(D.veils) do
 local slots={} for q in v[3]:gmatch('[^,]+') do slots[#slots+1]=q end
 v.slots=slots R.veils[v[1]]=v R.order[#R.order+1]=v[1]
end
for _,v in ipairs(D.hexes) do R.hexes[v[1]]=v end
function R.features(f,p)
 local a={}
 if p~='Ruler' then a[#a+1]='land' end
 if p~='Warden' and p~='May' then a[#a+1]='staff' end
 if f>=7 then a[#a+1]='regal' end
 return a
end
function R.pool(s) return s.p=='Enthraller' and (1+math.floor(s.f/3)) or s.f end
function R.count(s) return s.p=='Enthraller' and 0 or D.levels[s.f][1] end
function R.cap(s)
 if s.p=='Enthraller' then return s.f>=15 and 4 or s.f>=9 and 3 or s.f>=3 and 2 or 1 end
 return D.levels[s.f][2]
end
function R.tier(f) return f>=17 and 4 or f>=10 and 3 or f>=5 and 2 or 1 end
function R.household(s,modifier)
 return math.min(17,math.max(1,modifier)+R.e(s,'staff'))
end
function R.seat(s,modifier)
 local cap=R.household(s,modifier)
 for i=1,cap do
  if not (s.spent and s.spent[i==1 and 'steward' or 'steward'..i]) then return i,cap end
 end
 return cap,cap
end
function R.find(s,id) for i,r in ipairs(s.rows) do if r.id==id then return r,i end end end
function R.e(s,id) return (R.find(s,id) or {}).e or 0 end
function R.free(s)
 local n=R.pool(s)-s.burn
 for _,r in ipairs(s.rows) do n=n-r.e end
 return n
end
function R.rad(s)
 local f=s.f
 return (f>=17 and 9 or f>=9 and 6 or 4.5)+1.5*math.ceil(R.e(s,'land')/2)
end
function R.bind(s,r)
 if not R.binds[r.slot] then return 'feature' end
 if r.unbound or s.f<R.binds[r.slot] or (R.hexes[r.id] and s.f<7) then return 'unbound' end
 if not R.hexes[r.id] then return 'bound' end
 return R.binds[r.slot]<=6 and 'low' or R.binds[r.slot]>=16 and 'high' or 'middle'
end
function R.label(s,id)
 local names={land=s.p=='Warden' and 'Containment Field' or 'Blessed Land',staff='Royal Attendants',regal='Regal Presence'}
 return names[id] or (R.veils[id] or R.hexes[id] or {})[2] or id
end
function R.eligible(s,r,i)
 local a={} local main=r.slot=='Voice'
 for _,k in ipairs(R.order) do
  local q=R.veils[k]
  if (q[3]=='Voice')==main or (s.f>=15 and not main) then a[#a+1]=k end
 end
 if not main and s.f>=3 and s.p~='Ruler' then
  for _,k in ipairs(s.known) do local h=R.hexes[k]
   if h and (h[3]=='foe' or h[3]=='friend') then a[#a+1]=k end
  end
 end
 return a
end
function R.slots(s,r)
 local v=R.veils[r.id]
 if not v then return physical end
 if v[3]=='Voice' then return {r.slot=='Voice' and 'Voice' or 'Voice2'} end
 return v.slots
end
function R.offences(s)
 local a={}
 for _,k in ipairs(s.known) do if k=='evil' or k=='misfortune' or k=='slumber' then a[#a+1]=k end end
 return a
end
function R.wearable(id)
 local h=R.hexes[id]
 return R.veils[id] or (h and (h[3]=='foe' or h[3]=='friend'))
end
function R.new(f,p,known,old)
 local s={f=f,p=p,known=known,rows={},rev=1,burn=0,mode='Flourish',save='Dexterity',office='Cupbearer',second='Lamplighter',social='Persuasion',sanction='',verdant='annex',sealed=false,assigned={},swap=false}
 local feats=R.features(f,p)
 if old and old.p==p and f>=old.f then
  for _,k in ipairs({'burn','mode','save','office','second','social','sanction','verdant','assigned','swap'}) do s[k]=copy(old[k]) end
  s.rev=old.rev+1
 end
 -- The old secondary choice was hidden until Most Trusted Servant was learned.
 if has(known,'servant') and s.office==s.second then
  for _,office in ipairs(R.offices) do if office~=s.office then s.second=office break end end
 end
 local function put(k,slot,n) s.rows[#s.rows+1]={id=k,slot=slot,e=n or 0} end
 for _,k in ipairs(feats) do put(k,k,old and old.p==p and f>=old.f and R.e(old,k) or (p=='Enthraller' and k=='land' and 1 or 0)) end
 if R.count(s)>0 then
  if old and old.p==p and f>=old.f then
   for _,r in ipairs(old.rows) do if R.binds[r.slot] then put(r.id,r.slot,r.e) s.rows[#s.rows].unbound=r.unbound end end
  else put('annex','Voice',1) end
  local used={}
  for _,r in ipairs(s.rows) do used[r.slot]=true end
  for _,k in ipairs({'spear','boots','helm','earth','brooch','eye','collar','girdle','heart','robe','darts','snow','gaze','wards','brass','confidence','shroud'}) do
   if #s.rows>=#feats+R.count(s) then break end
   local slot=R.veils[k].slots[1]
   if not used[slot] and not R.find(s,k) then put(k,slot,math.min(1,math.max(0,R.free(s)))) used[slot]=true end
  end
 end
 if not has(R.offences(s),s.sanction) then s.sanction=R.offences(s)[1] or '' end
 if not R.find(s,s.verdant) then for _,r in ipairs(s.rows) do if R.veils[r.id] then s.verdant=r.id break end end end
 return s
end
function R.validate(s)
 if not int(s.f,20) or s.f==0 or not D.names[s.p] then return nil,'Invalid rank or path.' end
 if not has(R.modes,s.mode) or not has(R.saves,s.save) or not has(R.offices,s.office) or not has(R.skills,s.social) or not has(R.offices,s.second) then return nil,'Choose valid court options.' end
 if has(s.known,'servant') and s.office==s.second then return nil,'Choose two different offices.' end
 local feats=R.features(s.f,s.p)
 local seen,slots,peer={},{},false
 if #s.rows~=#feats+R.count(s) then return nil,'Shape every available veil.' end
 for i,r in ipairs(s.rows) do
  if seen[r.id] then return nil,'Each veil can be shaped only once.' end
  if slots[r.slot] then return nil,'Two veils occupy '..r.slot..'. Choose another chakra.' end
  if not int(r.e,R.cap(s)) then return nil,'Investment exceeds capacity.' end
  if i<=#feats then
   if r.id~=feats[i] or r.slot~=r.id or r.unbound then return nil,'A permanent feature cannot be replaced.' end
  else
   local v,h=R.veils[r.id],R.hexes[r.id]
   if i==#feats+1 and r.slot~='Voice' then return nil,'Choose a Voice first.' end
   if r.slot=='Voice2' and s.f<15 then return nil,'Twin Voice requires rank 15.' end
   if v then
    if not has(v.slots,r.slot=='Voice2' and 'Voice' or r.slot) then return nil,'Invalid veil slot.' end
   elseif h and has(s.known,r.id) and (h[3]=='foe' or h[3]=='friend') and s.f>=3 and s.p~='Ruler' and has(physical,r.slot) and not peer then peer=true
   else return nil,'You may wear one eligible learned hex as a veil.' end
  end
  slots[r.slot]=true seen[r.id]=true
 end
 if s.p=='May' and not (seen[s.verdant] and R.wearable(s.verdant)) then return nil,'Select a shaped veil or Peerless Hex.' end
 if s.sanction~='' and not has(R.offences(s),s.sanction) then return nil,'Invalid hostile hex.' end
 if not int(s.burn,R.pool(s)) or R.free(s)<0 then return nil,'Remove '..tostring(-R.free(s))..' excess essence.' end
 return true
end
local keys={'mode','save','office','second','social','sanction','verdant'}
function R.request(s)
 local t={rev=s.rev,rows={}}
 for _,r in ipairs(s.rows) do t.rows[#t.rows+1]={r.id,r.slot,r.e,r.unbound==true} end
 for _,k in ipairs(keys) do t[k]=s[k] end
 return t
end
-- All character facts including learned hexes and daily expenditure stay on the host.
function R.commit(old,q,x)
 if type(q)~='table' or q.rev~=old.rev then return nil,'Court changed. Open it again.' end
 if type(q.rows)~='table' or #q.rows~=#old.rows then return nil,'Bad allocation.' end
 local s=copy(old)
 local changed,shape,swaps=false,false,0
 for _,k in ipairs(keys) do
  if type(q[k])~='string' or #q[k]>48 then return nil,'Invalid option.' end
  if k=='verdant' and x.lent and q[k]~=s[k] then return nil,'Recall the lent veil first.' end
  if q[k]~=s[k] then shape=true end
  s[k]=q[k]
 end
 for i,a in ipairs(old.rows) do
  local item=q.rows[i]
  if type(item)~='table' or type(item[1])~='string' or type(item[2])~='string' or not int(item[3],7) then return nil,'Invalid slot.' end
  local r={id=item[1],slot=item[2],e=item[3],unbound=item[4]==true}
  local bindingChange=(a.unbound==true)~=r.unbound
  if a.id==x.lent and (a.id~=r.id or a.e~=r.e or r.slot~=a.slot or bindingChange) then return nil,'Recall the lent veil first.' end
  if r.e~=a.e then changed=true end
  if r.slot~=a.slot or bindingChange then shape=true end
  if r.id~=a.id then
   swaps=swaps+1
   if x.swap and old.p=='May' and old.verdant==a.id then s.verdant=r.id end
   if not (R.veils[r.id] and R.veils[a.id]) then shape=true end
  end
  s.rows[i]=r
 end
 local valid,err=R.validate(s)
 if not valid then return nil,err end
 local cost='free'
 if x.swap then
  if old.swap or not has(s.known,'prerog') or changed or shape or swaps~=1 then return nil,'Exchange one veil in the same slot with the same investment.' end
  if x.fight and not x.action then return nil,'Requires an action.' end
  s.swap=true cost=x.fight and 'action' or 'free'
 elseif shape or swaps>0 then
  if old.sealed or x.fight or x.timed then return nil,'Prepare after a full rest or level up.' end
 elseif not changed and old.sealed then return nil,'No changes to apply.'
 elseif x.fight then
  if x.spent or not (x.bonus or x.rally) then return nil,'A transfer needs a bonus action and is limited to once per turn.' end
  cost=x.rally and 'rally' or 'bonus'
 elseif x.timed then return nil,'Leave turn-based mode before preparing.' end
 if x.fight and not x.own then return nil,'Wait for your turn.' end
 s.sealed=true s.rev=s.rev+1
 return s,cost
end
function R.effect(s,r)
 local slot=r.slot=='Voice2' and 'Voice' or r.slot
 return table.concat({r.id,slot,R.tier(s.f),r.e,R.bind(s,r)=='bound' and 1 or 0},':')
end
function R.hexKey(s,k,mode)
 local r=R.find(s,k)
 local range=s.f==9 and D.marks[k] and k~='heal' and ':reach' or ''
 return table.concat({'hex',k,R.tier(s.f),r and r.e or 0,r and R.bind(s,r) or 'none',mode or 'normal'},':')..range
end
function R.loanKey(s,r)
 if R.hexes[r.id] then return R.hexKey(s,r.id) end
 return R.effect(s,r)
end
function R.outfitReady(s,x)
 if x.down then return false end
 if s.p=='Wayfarer' then return not x.dismiss and R.e(s,'staff')>0 end
 if s.p=='May' then return x.leaf==true end
 if s.p=='Ruler' then
  for _,row in ipairs(s.rows) do
   if row.e>0 and R.veils[row.id] and R.veils[row.id][3]=='Voice' then return true end
  end
  return false
 end
 return (s.p=='Warden' or s.p=='Enthraller') and not x.off and R.e(s,'land')>0
end
function R.effects(s,x)
 local out={}
 local function want(k) out[#out+1]=k end
 local t=R.tier(s.f)
 want('lash:'..t)
 if R.outfitReady(s,x) then want('kit:'..s.p) end
 for _,r in ipairs(s.rows) do
  if R.veils[r.id] and r.id~=x.lent then want(R.effect(s,r)) end
 end
 if R.find(s,'land') then
  want(x.off and 'toggle:off1' or 'toggle:off0')
  if not x.off and not x.down then
   local f=s.f>=17 and 17 or s.f>=13 and 13 or s.f>=9 and 9 or s.f>=5 and 5 or 1
   want(table.concat({'area',f,R.e(s,'land'),s.p=='Warden' and 'Containment' or s.mode,s.p=='Warden' and 'Dexterity' or s.save},':'))
  end
 end
 if R.find(s,'staff') then
  want(x.dismiss and 'toggle:dismiss1' or 'toggle:dismiss0')
  if not x.dismiss then
   local n=R.e(s,'staff')
   local seat=R.seat(s,x.mod or 1)
   want('staff:'..n..(seat>1 and ':'..seat or ''))
   want('procession')
   want('office:'..s.office..':'..n)
   if has(s.known,'servant') then want('office:'..s.second..':'..n) end
   if s.f>=11 then want('feast') end
  end
 end
 if s.f>=7 then want('regal:'..s.social..':'..R.e(s,'regal')) end
 if s.p=='May' then
  want('may') want('nature') if s.f>=2 then want(x.lent and 'reclaim' or 'share') end
 elseif s.p=='Enthraller' then
  want('enthral') if s.f>=3 then want('mass') end
 elseif s.p=='Warden' then
  want('warden') if s.f>=8 then want('signet') end if s.f>=11 then want('guards') end if s.f==20 then want('cell') end
 elseif s.p=='Ruler' then
  local f=1 for _,n in ipairs({3,5,9,13,17}) do if s.f>=n then f=n end end want('ruler:'..f)
 end
 for _,k in ipairs(s.known) do
  if k~=x.lent and k~='servant' and k~='will' and k~='sanction' then
   want(R.hexKey(s,k,k=='heal' and x.pet and (s.p=='May' or has(s.known,'will')) and 'remote' or 'normal'))
   if has(s.known,'sanction') and s.sanction==k and x.melee then want(R.hexKey(s,k,'sanction')) end
  end
 end
 return out
end
return R
end
