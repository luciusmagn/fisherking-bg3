local R=Rules(Data)
assert(#Data.veils==50 and #Data.hexes==22)
local function check(s,x)
 assert(R.validate(s))
 for _,k in ipairs(R.effects(s,x or {})) do assert(Effects.powers[k],k) end
end
-- Every coat must have a reachable trigger at level one. No path may
-- activate another path's bonus, even with the same investment.
for path in pairs(Data.names) do
 local s=R.new(1,path,{})
 local function ready(x,expected)
  check(s,x)
  local found=false
  for _,k in ipairs(R.effects(s,x)) do
   if k:match('^kit:') then assert(not found and k=='kit:'..path) found=true end
  end
  assert(found==expected,path)
 end
 for _,r in ipairs(s.rows) do r.e=0 end
 ready({},false)
 if path=='May' then
  ready({pet=true},false) ready({leaf=true},true) ready({leaf=true,down=true},false)
 else
  local id=path=='Ruler' and 'annex' or path=='Wayfarer' and 'staff' or 'land'
  R.find(s,id).e=1
  ready({},true) ready({down=true},false)
  ready({off=true,dismiss=true},path=='Ruler')
  R.find(s,id).e=0
  ready({},false)
 end
end
local first=R.new(3,'Wayfarer',{'fortune'})
first.office='Lamplighter'
local second=R.new(4,'Wayfarer',{'fortune','servant'},first)
check(second)
assert(second.office=='Lamplighter' and second.second=='Cupbearer')
second.second=second.office
assert(not R.validate(second))
for p in pairs(Data.names) do
 local old
 for f=1,20 do
  local h={}
  for _,v in ipairs(Data.hexes) do if v[5]<=f then h[#h+1]=v[1] end end
  local s=R.new(f,p,h,old)
  check(s) check(s,{pet=true,melee='enemy'})
  check(R.new(f,p,h),{dismiss=true,off=true,down=true})
  old=s
 end
end
for _,v in ipairs(Data.veils) do
 for _,slot in ipairs(v.slots) do
  for _,n in ipairs({1,5,10,17,20}) do
   local s=R.new(n,'Wayfarer',{})
   for e=0,R.cap(s) do assert(Effects.powers[R.effect(s,{id=v[1],slot=slot,e=e})],v[1]) end
  end
 end
end
for _,v in ipairs(Data.hexes) do
 if v[3]=='foe' or v[3]=='friend' then
  for _,f in ipairs({3,7,9,16,20}) do
   for _,slot in ipairs({'Hands','Wrist','Body'}) do
    local s=R.new(f,'Wayfarer',{v[1]})
    for e=0,R.cap(s) do
     s.rows[#R.features(s.f,s.p)+2]={id=v[1],slot=slot,e=e}
     for _,k in ipairs(R.effects(s,{})) do assert(Effects.powers[k],k) end
    end
   end
  end
 end
end
local s=R.new(3,'Wayfarer',{'evil'})
local q=R.request(s)
q.rows[1][3]=2 assert(not R.commit(s,q,{}))
q.rows[1][3]=1
local x={fight=true,bonus=true,own=true}
local b,c=R.commit(s,q,x)
assert(b and c=='bonus')
assert(not R.commit(b,q,x))
q=R.request(b) q.rows[1][3]=0 x.spent=true
assert(not R.commit(b,q,x))
x.spent=false x.own=false assert(not R.commit(b,q,x))
x.own=true x.rally=true local _,z=R.commit(b,q,x) assert(z=='rally')
q.rows[4]={'slumber','Hands',0} assert(not R.commit(s,q,{}))
s=R.new(3,'Wayfarer',{'evil'})
q=R.request(s) q.rows[4]={'evil','Hands',1} assert(R.commit(s,q,{}))
q.rows[4]={'slumber','Hands',1} assert(not R.commit(s,q,{}))
q.rows[4]={'spear','Hands',-1} assert(not R.commit(s,q,{}))
q.rows[4]={'spear','Hands',1,true}
local loose=assert(R.commit(s,q,{}))
assert(R.bind(loose,loose.rows[4])=='unbound')
local switch=R.request(loose) switch.rows[4][4]=false
assert(not R.commit(loose,switch,x))
assert(R.new(4,'Wayfarer',{'evil'},loose).rows[4].unbound)
local may=R.new(9,'May',{'evil','prerog'})
local q=R.request(may)
q.rows[4]={'evil','Hands',1} q.verdant='evil'
may=assert(R.commit(may,q,{}))
assert(Effects.powers[R.loanKey(may,R.find(may,'evil'))])
for _,k in ipairs(R.effects(may,{lent='evil'})) do assert(not k:find('hex:evil:')) end
local edit=R.request(may) edit.rows[4][3]=0
assert(not R.commit(may,edit,{lent='evil'}))
local swap=R.new(4,'May',{'prerog'}) swap.verdant='spear' swap.sealed=true
local replace=R.request(swap) replace.rows[3][1]='darts'
assert(R.commit(swap,replace,{swap=true}).verdant=='darts')
assert(not R.commit(swap,replace,{swap=true,lent='spear'}))
print("Court tests passed for five paths at ranks 1 to 20.")
