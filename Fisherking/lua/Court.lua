-- Pure rules. The host owns authentication, clock, resource debits and effects.
return function(cat)
local C,items,hex={}, {}, {}
for _,v in ipairs(cat.veils) do items[v.id]=v end
for _,v in ipairs(cat.hexes) do hex[v.id]=v end
local function int(n) return type(n)=='number' and n>=0 and n%1==0 end
local function copy(t)
    if type(t)~='table' then return t end
    local out={}
    for k,v in pairs(t) do out[k]=copy(v) end
    return out
end
local function has(list,k)
    for _,v in ipairs(list) do if v==k then return true end end
    return false
end
local function allowed(h) return h and (h.tag=='friend' or h.tag=='foe') end
local function slotType(x) return x=='Voice2' and 'Voice' or x end
local other={land='Land',staff='Attendants',regal='Presence'}
local offices={'Lamplighter','Valet','Cupbearer'}
local function find(s,id)
    for _,r in ipairs(s.positions) do if r.id==id then return r end end
end
local function array(t,limit)
    if type(t)~='table' or #t>limit then return false end
    local count=0
    for i in pairs(t) do
        if not int(i) or i<1 or i>#t then return false end
        count=count+1
    end
    return count==#t
end
function C.cap(f) return cat.levels[f].capacity end
function C.tier(f) return 1+(f>=5 and 1 or 0)+(f>=10 and 1 or 0)+(f>=17 and 1 or 0) end
function C.land(f,e)
    return {radius=(f>=17 and 9 or f>=9 and 6 or 4.5)+1.5*math.ceil(e/2),
        save=e>=4 and 2 or 1, move=(f>=5 and 3 or 1.5)+(e>=2 and 1.5 or 0),
        opening=f>=13,terrain=e>=6}
end
function C.bind(f,r)
    if other[r.id] then return 'feature' end
    if f<(cat.bind[r.slot] or 99) then return 'unbound' end
    if not hex[r.id] then return 'bound' end
    if f<7 then return 'unbound' end
    return cat.bind[r.slot]<=6 and 'low' or cat.bind[r.slot]>=16 and 'high' or 'middle'
end
function C.validate(s)
    if type(s)~='table' or not int(s.level) or s.level<1 or s.level>20 then return nil,'level' end
    local f=s.level
    if not int(s.burn) or s.burn>f then return nil,'burn' end
    if not array(s.known,6) or not array(s.positions,11) then return nil,'list' end
    if not has({'Flourish','Suffer'},s.mode) or not has({'Wisdom','Dexterity','Constitution'},s.save)
       or not has({'Persuasion','Deception','Intimidation'},s.social)
       or not has({'lightning','thunder'},s.ward) or not has({'fire','cold','acid'},s.affinity)
       or not has(offices,s.office) then return nil,'options' end
    local n,known=0,{}
    for i=1,f do
        if cat.levels[i].hex==1 then
            n=n+1
            local key=s.known[n]
            if not hex[key] or hex[key].min>i or known[key] then return nil,'learning order' end
            if key=='sanction' or key=='dominion' then
                local eligible=false
                for prev in pairs(known) do
                    if hex[prev].tag=='foe' and hex[prev].min<=4 then eligible=true end
                end
                if not eligible then return nil,'hostile prerequisite' end
            end
            known[key]=true
        end
    end
    if n~=#s.known then return nil,'hex count' end
    if known.servant and (not has(offices,s.second) or s.office==s.second)
        or not known.servant and s.second~='' then return nil,'second office' end
    if known.sanction then
        local h=hex[s.sanction]
        if not known[s.sanction] or h.tag~='foe' or h.min>4 then return nil,'sanction' end
    elseif s.sanction~='' then return nil,'sanction' end
    local used,slots,points,peer,shaped={},{},0,false,0
    for _,r in ipairs(s.positions) do
        if type(r)~='table' or type(r.id)~='string' or type(r.slot)~='string' then return nil,'invalid row' end
        if used[r.id] or slots[r.slot] then return nil,'duplicate' end
        used[r.id],slots[r.slot]=true,true
        if not int(r.e) or r.e>C.cap(f) then return nil,'capacity' end
        points=points+r.e
        if other[r.id] then
            if other[r.id]~=r.slot or r.id=='regal' and f<7 then return nil,'feature' end
        else
            shaped=shaped+1
            if r.slot=='Voice2' and f<15 then return nil,'twin' end
            if items[r.id] then
                if not has(items[r.id].slot,slotType(r.slot)) then return nil,'slot' end
            elseif known[r.id] and allowed(hex[r.id]) and f>=3 and not peer and cat.bind[r.slot] and slotType(r.slot)~='Voice' then
                peer=r.id
            else return nil,'peerless' end
        end
    end
    if not used.land or not used.staff or f>=7 and not used.regal then return nil,'missing feature' end
    if not slots.Voice or shaped~=cat.levels[f].veils then return nil,'shaping' end
    if points+s.burn>f then return nil,'budget' end
    return {free=f-points-s.burn,used=points,peer=peer}
end
function C.new(build,fresh)
    local s=copy(build)
    s.rev,s.burn,s.locks,s.spent,s.lastTurn,s.prepared=0,0,{},{},'',not fresh
    local result,err=C.validate(s)
    if not result then return nil,err end
    return s
end
local function finish(t,cost)
    local info,err=C.validate(t)
    if not info then return nil,err end
    t.rev=t.rev+1
    return t,cost
end
local function check(s,revision,ctx)
    if revision~=s.rev then return 'stale' end
    if not ctx.authorized or not ctx.able or ctx.blocked then return 'denied' end
    if ctx.combat and (not ctx.own or type(ctx.turn)~='string' or ctx.turn=='') then return 'turn' end
end
function C.prepare(s,rev,build,ctx)
    local why=check(s,rev,ctx)
    if why then return nil,why end
    if s.prepared or ctx.combat or ctx.timed then return nil,'closed' end
    local t=copy(s)
    for _,k in ipairs({'positions','mode','save','social','office','second','affinity','ward','sanction'}) do t[k]=copy(build[k]) end
    t.prepared=true
    return finish(t,'free')
end
function C.move(s,rev,amounts,ctx)
    local why=check(s,rev,ctx)
    if why then return nil,why end
    if type(amounts)~='table' then return nil,'payload' end
    if ctx.combat and (s.lastTurn==ctx.turn or not ctx.bonus) then return nil,'bonus' end
    if ctx.timed and not ctx.combat then return nil,'timed' end
    local t,changed=copy(s),false
    for id in pairs(amounts) do if not find(t,id) then return nil,'unknown' end end
    for _,r in ipairs(t.positions) do
        local amount=amounts[r.id]
        if amount==nil then return nil,'incomplete' end
        if amount~=r.e then changed=true end
        r.e=amount
    end
    if not changed then return nil,'unchanged' end
    if ctx.combat then t.lastTurn=ctx.turn end
    t.prepared=true
    return finish(t,ctx.combat and 'bonus' or 'free')
end
function C.swap(s,rev,slot,id,ctx)
    local why=check(s,rev,ctx)
    if why then return nil,why end
    if not has(s.known,'prerog') or s.spent.swap or not items[id] then return nil,'swap' end
    if ctx.combat and not ctx.action or not ctx.combat and ctx.timed then return nil,'action' end
    local t=copy(s)
    for _,r in ipairs(t.positions) do
        if r.slot==slot and items[r.id] and r.id~=id then
            r.id=id
            t.spent.swap=true
            t.prepared=true
            return finish(t,ctx.combat and 'action' or 'free')
        end
    end
    return nil,'slot'
end
-- Internal server operations only. Never accept these directly over a network.
function C.burn(s,n)
    if not int(n) or n<1 or n>2 then return nil,'amount' end
    local t=copy(s)
    t.prepared=true
    t.burn=t.burn+n
    return finish(t,'burn')
end
function C.rest(s,kind)
    if kind~='short' and kind~='full' then return nil,'rest' end
    local t=copy(s)
    t.burn=0
    if t.household then t.household.flash=nil end
    if kind=='full' then t.prepared=false;t.locks={};t.spent={} end
    return finish(t,'rest')
end
function C.target(s,id,guid)
    local h=hex[id]
    if not has(s.known,id) or not allowed(h) or h.min>4 or type(guid)~='string' or guid=='' then return nil,'target' end
    local t=copy(s)
    local key=id..'/'..guid
    local n=t.locks[key] or 0
    if n>0 then
        local r=find(s,id)
        if not r or C.bind(s.level,r)~='low' or n>1 or t.spent.retry then return nil,'locked' end
        t.burn=t.burn+1
        t.spent.retry=true
    end
    t.prepared=true
    t.locks[key]=n+1
    return finish(t,n>0 and 'retry' or 'mark')
end
function C.effects(s)
    local z={}
    for _,r in ipairs(s.positions) do
        local key='FK_'..r.id..'_'..r.slot..'_'..C.bind(s.level,r)..'_E'..r.e
        if r.id=='land' then key=key..'_'..s.mode..'_'..s.save end
        if r.id=='staff' then key=key..'_'..s.office..'_'..s.second end
        if r.id=='regal' then key=key..'_'..s.social end
        if r.id=='gorget' then key=key..'_'..s.affinity end
        if r.id=='brooch' then key=key..'_'..s.ward end
        z[r.id]=key..'_F'..s.level
    end
    return z
end
function C.diff(a,b)
    local old,new=C.effects(a),C.effects(b)
    local remove,add={},{}
    for id,k in pairs(old) do if new[id]~=k then table.insert(remove,k) end end
    for id,k in pairs(new) do if old[id]~=k then table.insert(add,k) end end
    table.sort(remove); table.sort(add)
    return remove,add
end
return C
end
