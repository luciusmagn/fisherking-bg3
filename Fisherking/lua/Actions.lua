-- Build resolution records from authoritative state. The host resolves hits, saves and durations.
return function(cat,C)
local A={}
local function row(s,id)
    for _,r in ipairs(s.positions) do if r.id==id then return r end end
end
local function knows(s,id)
    for _,k in ipairs(s.known) do if k==id then return true end end
    return false
end
local function checkDC(x,b)
    local penalty=math.max(0,math.min(2,x.penalty or 0))
    local dc=8+x.prof+x.cha+(x.gearDC or 0)+math.min(b,2-penalty)
    return {dc=dc,rollPenalty=penalty,effectiveDC=dc+penalty}
end
function A.land(s)
    local aura=C.land(s.level,row(s,'land').e)
    aura.mode=s.mode
    aura.stat=s.save
    aura.staffRange=aura.radius
    aura.social=s.level>=7 and 1+math.floor(row(s,'regal').e/2) or 0
    return aura
end
function A.save(s,id,x)
    local r=row(s,id)
    if not r and not knows(s,id) then return nil,'unknown' end
    local e=r and r.e or 0
    local inc=knows(s,id) and ((e>=2 and 1 or 0)+(e>=6 and 1 or 0)) or (e>=3 and 1 or 0)
    return checkDC(x,inc)
end
function A.spear(s,x,thrown)
    local r=row(s,'spear')
    if not r or thrown and C.bind(s.level,r)~='bound' then return nil,'unavailable' end
    return {attack=x.prof+x.cha+(x.gearAttack or 0),dice=C.tier(s.level),
        sides=10,flat=r.e+(thrown and 0 or x.cha),element='Radiant',range=thrown and 12 or 2,
        followup=not thrown and s.sanction~='' and s.sanction or nil}
end
function A.annex(s,x)
    local r=row(s,'annex')
    if not r then return nil,'unavailable' end
    return {radius=2+0.5*r.e, distance=r.e>=3 and 3 or 1.5,
        stripReactions=r.e>=6, canBorder=C.bind(s.level,r)=='bound',save=A.save(s,'annex',x)}
end
function A.war(s)
    local r=row(s,'war')
    if not r then return nil,'unavailable' end
    return {dice=1,sides=4,flat=r.e,uniqueAttackers=r.e>=4 and 2 or 1,
        hound=C.bind(s.level,r)=='bound'}
end
local function hostile(id) return id=='evil' or id=='slumber' or id=='misfortune' end
-- This validates a crossing that the host has already attributed to a creature's move.
-- All arguments except chosen payloads derive from server facts. Never accept a raw client event.
function A.cross(s,ev,ids)
    if not knows(s,'dominion') or not ev.active or not ev.hostile or not ev.voluntary
       or not ev.moversTurn or not ev.visible or not ev.reaction or not ev.ownLand
       or not ev.round or not ev.target or ev.target=='' then return nil,'ineligible' end
    if type(ids)~='table' or #ids<1 or #ids>2 or ids[1]==ids[2] then return nil,'payload' end
    if s.lastCross==ev.round then return nil,'round' end
    local d=A.land(s).radius
    if (ev.before<=d)==(ev.after<=d) then return nil,'no crossing' end
    if #ids==2 and s.spent.pair then return nil,'pair spent' end
    local budget=C.validate(s)
    if budget.free<#ids then return nil,'reserve' end
    for _,id in ipairs(ids) do
        if not hostile(id) or not knows(s,id) then return nil,'payload' end
        if s.locks[id..'/'..ev.target] and #ids>1 then return nil,'locked pair' end
    end
    -- Pre-flight the whole move before any world effect. A low retry can cost a second point.
    local first,err=C.target(s,ids[1],ev.target)
    if not first then return nil,err end
    first,err=C.burn(first,1)
    if not first then return nil,err end
    first.lastCross=ev.round
    first.rev=s.rev+1
    if #ids==1 then return {one=first} end
    local both,msg=C.target(first,ids[2],ev.target)
    if not both then return nil,msg end
    both,msg=C.burn(both,1)
    if not both then return nil,msg end
    both.spent.pair=true
    both.rev=s.rev+1
    return {one=first,both=both}
end
return A
end
