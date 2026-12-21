-- Host derives turn, character permissions, available allies and distances.
return function(C,A)
local H={}
local function copy(t)
    if type(t)~='table' then return t end
    local dst={}
    for k,v in pairs(t) do dst[k]=copy(v) end
    return dst
end
local function rank(s)
    for _,r in ipairs(s.positions) do if r.id=='staff' then return r.e end end
end
local function get(s)
    return s.household or {present=true,order={},roster={},lights={},disguise={}}
end
local function office(s,k)
    return type(k)=='string' and k~='' and (s.office==k or s.second==k)
end
local function occupied(roster,id)
    for i,k in ipairs(roster) do if k==id then return i end end
end
function H.inspect(s,x)
    local h=get(s)
    local e=rank(s)
    local count=math.max(1,x.cha)+e
    local radius=A.land(s).staffRange
    local out={count=count,present=h.present,radius=radius,ready={},active={},paused={},assigned=0}
    for _,k in ipairs({s.office,s.second}) do
        if office(s,k) then
            out.ready[k]=h.present and x.able and not x.blocked and not x.suppressed and (not x.combat or
              (x.own and type(x.turn)=='string' and x.turn~='' and h.order[k]~=x.turn))
        end
    end
    for i,id in ipairs(h.roster) do
        local d=x.distances[id]
        if h.present and x.able and not x.suppressed and i<=count and type(d)=='number' and d>=0 and d<=radius then
            out.active[id]={
                light=office(s,'Lamplighter') and h.lights[id] and (e>=2 and 6 or 3) or 0,
                clean=office(s,'Cupbearer'),
                disguise=office(s,'Valet') and h.disguise[id] or false,
                deception=office(s,'Valet') and (e>=4 and 2 or e>=2 and 1 or 0) or 0
            }
        else out.paused[id]=true end
    end
    out.assigned=h.present and math.min(count,#h.roster) or 0
    return out
end
function H.issue(s,rev,x,req)
    if s.rev~=rev then return nil,'stale' end
    if not x.authorized or not x.able or x.blocked or x.suppressed then return nil,'denied' end
    if x.combat and (not x.own or type(x.turn)~='string' or x.turn=='') then return nil,'turn' end
    local op,id,k=req.op,req.id,req.office
    local view=H.inspect(s,x)
    local t=copy(s)
    t.household=get(t)
    local h=t.household
    local effect={op=op,id=id,cost='free'}
    if op=='call' or op=='dismiss' then
        if h.present==(op=='call') then return nil,'unchanged' end
        h.present=op=='call'
    else
        if not h.present or not office(s,k) then return nil,'office' end
        if not view.ready[k] then return nil,'used' end
        if type(id)~='string' or id=='' then return nil,'target' end
        local idx=occupied(h.roster,id)
        if op=='assign' then
            local d=x.distances[id]
            if type(d)~='number' or not (d>=0 and d<=view.radius) then return nil,'range' end
            if idx then return nil,'duplicate' end
            local pos=req.replace and occupied(h.roster,req.replace) or #h.roster+1
            if req.replace and not occupied(h.roster,req.replace) then return nil,'replace' end
            if pos>view.count then return nil,'capacity' end
            if req.replace then h.lights[req.replace]=nil;h.disguise[req.replace]=nil end
            h.roster[pos]=id
        elseif op=='release' then
            if not idx then return nil,'unassigned' end
            table.remove(h.roster,idx)
            h.lights[id]=nil
            h.disguise[id]=nil
        elseif not view.active[id] then return nil,'unavailable'
        elseif op=='douse' and k=='Cupbearer' then
            effect.removeBurning=true
            effect.removeAcid=rank(s)>=2
            effect.fireWard=rank(s)>=4
        elseif op=='light' and k=='Lamplighter' then h.lights[id]=not h.lights[id]
        elseif op=='flash' and k=='Lamplighter' then
            if rank(s)<4 or not h.lights[id] or h.flash then return nil,'flash' end
            h.flash=true
            t.prepared=true
            effect.radius=6
        elseif op=='disguise' and k=='Valet' and not x.combat and x.consent then
            h.disguise[id]=not h.disguise[id]
        else return nil,'order' end
        if x.combat then h.order[k]=x.turn end
    end
    if x.combat then t.prepared=true end
    t.rev=t.rev+1
    return t,effect
end
return H
end
