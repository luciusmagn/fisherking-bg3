local D=dofile('lua/Catalogue.lua')
local C=dofile('lua/Court.lua')(D)
local n=0
local function check(x,msg) assert(x,msg or ('check '..(n+1))); n=n+1 end
local function fails(msg,s,err) check(s==nil and msg==err,'expected '..msg..', got '..tostring(err)) end
local function values(s)
    local x={}
    for _,r in ipairs(s.positions) do x[r.id]=r.e end
    return x
end
local camp={authorized=true,able=true}
local fight={authorized=true,able=true,combat=true,own=true,turn='combat1/1/p1',bonus=true,action=true}
local function preset(i) return assert(C.new(D.presets[i])) end
local function build(f) return assert(C.new(D.examples[f])) end
for i=1,6 do check(C.validate(preset(i))) end
local legal=0
for f=1,20 do
    local s=build(f)
    local cap=1
    for _,i in ipairs{3,6,11,12,18,19} do if f>=i then cap=cap+1 end end
    check(C.cap(f)==cap)
    check(C.validate(s).free==0)
    check(C.tier(f)==(f<5 and 1 or f<10 and 2 or f<17 and 3 or 4))
    for _,a in ipairs(s.positions) do
        for _,b in ipairs(s.positions) do
            if a~=b and a.e>0 and b.e<cap then
                local pay=values(s)
                pay[a.id],pay[b.id]=a.e-1,b.e+1
                local t,cost=C.move(s,s.rev,pay,fight)
                check(t and cost=='bonus' and C.validate(t).free==0 and t.rev==1)
                local rem,add=C.diff(s,t)
                check(#rem==2 and #add==2)
                check(s.rev==0 and s.lastTurn=='' and a.e==pay[a.id]+1)
                fails('stale',C.move(t,0,values(s),fight))
                fails('bonus',C.move(t,1,values(s),fight))
                legal=legal+1
            end
        end
    end
    local bad=values(s); bad.land=cap+1; fails('capacity',C.move(s,0,bad,camp))
    bad.land=-1; fails('capacity',C.move(s,0,bad,camp))
    bad.land=0.1; fails('capacity',C.move(s,0,bad,camp))
    bad.land=nil; fails('incomplete',C.move(s,0,bad,camp))
    bad.land='3'; fails('capacity',C.move(s,0,bad,camp))
    bad.impossible=0; fails('unknown',C.move(s,0,bad,camp))
    fails('denied',C.move(s,0,{},{}))
    fails('unchanged',C.move(s,0,values(s),camp))
    fails('budget',C.burn(s,1))
end
for _,v in ipairs(D.veils) do
    for _,slot in ipairs(v.slot) do
        local s=build(2)
        s.positions[slot=='Voice' and 1 or 2]={id=v.id,slot=slot,e=1}
        check(C.validate(s),v.id)
        check(C.bind(20,{id=v.id,slot=slot})=='bound')
    end
end
local s=preset(3)
local t,cost=C.move(s,0,{war=3,spear=1,evil=2,land=1,staff=0,regal=0},fight)
check(t and cost=='bonus' and s.positions[1].e==1)
fails('closed',C.prepare(s,0,s,camp))
fails('turn',C.move(s,0,{}, {combat=true,able=true,authorized=true}))
fails('timed',C.move(s,0,{}, {timed=true,able=true,authorized=true}))
local b=assert(C.target(s,'evil','goblin'))
fails('budget',C.target(b,'evil','goblin'))
local v=values(b);v.land=0
local free=assert(C.move(b,b.rev,v,camp))
local charged=assert(C.target(free,'evil','goblin'))
check(charged.burn==1 and charged.locks['evil/goblin']==2)
local sr=assert(C.rest(charged,'short'))
check(sr.burn==0 and sr.spent.retry and sr.prepared)
fails('locked',C.target(sr,'evil','goblin'))
local day=assert(C.rest(sr,'full'))
check(not day.prepared and not next(day.locks) and not next(day.spent))
check(C.prepare(day,day.rev,s,camp))
s=preset(4)
local w=assert(C.swap(s,0,'Feet','snow',fight))
check(w.positions[4].id=='snow' and w.positions[4].e==1)
fails('swap',C.swap(w,1,'Feet','boots',fight))
fails('slot',C.swap(s,0,'Feet','spear',fight))
fails('slot',C.swap(s,0,'Shoulders','brooch',fight))
s=preset(5);s.level=14;fails('twin',C.validate(s))
s=preset(2);check(C.bind(3,s.positions[2])=='unbound')
s=preset(4);check(C.bind(12,s.positions[2])=='middle')
s=preset(6);check(C.bind(20,s.positions[4])=='high')
check(C.validate(s).free==2 and C.land(20,5).radius==13.5)
s.positions[7].slot='Belt';fails('duplicate',C.validate(s))
s=preset(6);s.known[1]='agony';fails('learning order',C.validate(s))
s=preset(6);s.positions[2].id='war';fails('duplicate',C.validate(s))
s=preset(6);s.positions[2].id='slumber';fails('peerless',C.validate(s))
s=preset(6);s.positions[5].id='slumber';fails('peerless',C.validate(s))
s=preset(6);s.positions[1].id='helm';fails('slot',C.validate(s))
s=preset(6);s.positions[1].e=7;fails('budget',C.validate(s))
print(string.format('%s / %d checks passed / %d legal directed swaps across 20 builds',_VERSION,n,legal))
