local D=dofile('lua/Catalogue.lua')
local C=dofile('lua/Court.lua')(D)
local A=dofile('lua/Actions.lua')(D,C)
local function p(i) return assert(C.new(D.presets[i])) end
local f=A.annex(p(1),{prof=2,cha=3})
assert(f.radius==2.5 and f.distance==1.5 and f.save.dc==13 and not f.canBorder)
local s=p(3)
local a=A.spear(s,{prof=3,cha=4},false)
assert(a.dice==2 and a.sides==10 and a.flat==7 and a.followup=='evil')
local b=A.spear(s,{prof=3,cha=4},true)
assert(b.flat==3 and not b.followup and b.range==12)
local c=A.save(s,'evil',{prof=3,cha=4,penalty=1})
assert(c.dc==16 and c.effectiveDC==17 and c.rollPenalty==1)
assert(A.land(s).radius==6 and A.land(s).staffRange==6 and not A.war(s).hound)
local high=p(6)
high.positions[4].e=6
high.positions[1].e=0
assert(C.validate(high))
for penalty=0,2 do
    local save=A.save(high,'evil',{prof=6,cha=5,penalty=penalty})
    assert(save.effectiveDC==21 and save.dc==21-penalty)
end
assert(A.war(high).hound)
local ev={active=true,hostile=true,voluntary=true,moversTurn=true,visible=true,reaction=true,
    ownLand=true,round='fight-1:5',target='foe-x',before=14,after=13}
s=p(6)
local both={'evil','slumber'}
local plan=assert(A.cross(s,ev,both))
assert(plan.one.burn==1 and not plan.one.spent.pair and not plan.one.locks['slumber/foe-x'])
assert(plan.both.burn==2 and plan.both.spent.pair and plan.both.locks['slumber/foe-x']==1)
assert(s.burn==0 and not s.lastCross and not next(s.locks) and plan.both.rev==s.rev+1)
local function fail(why,res,err) assert(res==nil and err==why,tostring(err)) end
for _,field in ipairs({'voluntary','active','visible','hostile','ownLand','reaction','moversTurn'}) do
    ev[field]=false;fail('ineligible',A.cross(s,ev,both));ev[field]=true
end
fail('payload',A.cross(s,ev,{'evil','evil'}))
fail('payload',A.cross(s,ev,{'court'}))
fail('round',A.cross(plan.one,ev,{'slumber'}))
fail('reserve',A.cross(assert(C.burn(s,1)),ev,both))
ev.before=13.5;fail('no crossing',A.cross(s,ev,both))
ev.before=14;ev.round='fight-1:6'
fail('pair spent',A.cross(assert(C.rest(plan.both,'short')),ev,both))
fail('locked pair',A.cross(assert(C.rest(plan.one,'short')),ev,both))
local reset=assert(C.rest(plan.both,'full'))
assert(A.cross(reset,ev,both).both.burn==2)
local early=p(3);early.known={'fortune','sanction'}
assert(not C.validate(early))
local dawn=assert(C.new(D.presets[2],true))
assert(not dawn.prepared)
local fresh=assert(C.prepare(dawn,0,dawn,{authorized=true,able=true}))
assert(fresh.prepared)
print('Power snapshots, capped DCs, day preparation, Dominion gates and paired outcomes passed.')
