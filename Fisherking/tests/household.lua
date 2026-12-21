local D=dofile('lua/Catalogue.lua')
local C=dofile('lua/Court.lua')(D)
local A=dofile('lua/Actions.lua')(D,C)
local H=dofile('lua/Household.lua')(C,A)
local s=assert(C.new(D.presets[3]))
local x={cha=4,own=true,enabled=true,able=true,distances={a=2,b=4,c=5,d=6,e=4,f=12},authorized=true}
local function doIt(op,id,k,replace)
    local t,e=H.issue(s,s.rev,x,{op=op,id=id,office=k,replace=replace})
    assert(t,e)
    assert(e.cost=='free' and t.rev==s.rev+1)
    s=t
    return e
end
local function fail(op,id,k,err)
    local t,msg=H.issue(s,s.rev,x,{op=op,id=id,office=k})
    assert(not t and msg==err,tostring(msg))
end
for _,id in ipairs{'a','b','c','d'} do doIt('assign',id,'Lamplighter') end
fail('assign','e','Lamplighter','capacity')
fail('assign','f','Lamplighter','range')
doIt('light','d','Lamplighter')
assert(H.inspect(s,x).active.d.light==3)
s=assert(C.rest(s,'full'))
assert(H.inspect(s,x).active.d.light==3)
x.distances.d=7
assert(H.inspect(s,x).paused.d)
x.distances.d=6;x.cha=3
assert(H.inspect(s,x).paused.d)
x.cha=4;x.combat=true;x.turn='fight/turn/1';x.bonus=false
doIt('light','d','Lamplighter')
doIt('dismiss')
assert(not H.inspect(s,x).present)
doIt('call')
fail('light','d','Lamplighter','used')
x.turn='fight/turn/2'
doIt('light','d','Lamplighter')
x.bonus=true
s=assert(C.move(s,s.rev,{land=1,war=1,evil=2,spear=2,staff=1,regal=0},x))
assert(H.inspect(s,x).count==5)
fail('assign','e','Lamplighter','used')
x.turn='fight/turn/3'
doIt('assign','e','Lamplighter')
s=assert(C.move(s,s.rev,{land=1,war=1,evil=2,spear=3,staff=0,regal=0},x))
assert(H.inspect(s,x).paused.e)
s=assert(C.new(D.examples[12]))
s.known={'evil','servant','ward','court'}
s.office='Cupbearer';s.second='Lamplighter';s.sanction=''
x.combat=false
local amt={}
for _,r in ipairs(s.positions) do amt[r.id]=0 end
amt.staff=4
s=assert(C.move(s,s.rev,amt,x))
doIt('assign','a','Lamplighter')
doIt('light','a','Lamplighter')
x.combat=true
local d=doIt('douse','a','Cupbearer')
assert(d.removeBurning and d.removeAcid and d.fireWard)
doIt('flash','a','Lamplighter')
fail('douse','a','Cupbearer','used')
x.turn='fight/turn/4'
fail('flash','a','Lamplighter','flash')
s=assert(C.rest(s,'short'))
doIt('flash','a','Lamplighter')
assert(H.inspect(s,x).active.a.light==6)
print("Household checks passed across rests, recall, range, capacity, two offices and combat orders.")
