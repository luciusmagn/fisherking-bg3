local D=Ext.Require("Data.lua")
local R=Ext.Require("Rules.lua")(D)
local previews=Ext.Require("Preview.lua")
local channel=Ext.Net.CreateChannel("a4d76e62-b18c-46c1-8bf2-54571171d449","RoyalCourt")
local win,token
local function trace(s) Ext.Utils.Print('[Fisherking] '..s) end
local gold={1,.8,.42,1}
local teal={.45,.92,.88,1}
local red={1,.52,.45,1}
local function colour(w,k,c) w:SetColor(k,c) return w end
local function same(w) w.SameLine=true return w end
local function emblematize(w,id,leading)
 local ok,im=pcall(function() return w:AddImage('FKI_'..id,{28,28}) end)
 if ok and im then
  if not leading then same(im) end
  return true
 end
end
local function text(w,s,c)
 local a=w:AddText(s)
 if c then colour(a,'Text',c) end
 return a
end
local function illustrated(w,id,s,c)
 local image=emblematize(w,id,true)
 local label=text(w,s,c)
 if image then same(label) end
 return label
end
local function button(w,s,cb,inline)
 local b=w:AddButton(s)
 if inline then same(b) end
 b.OnClick=cb
 return b
end
local function combo(w,id,items,current,width,cb,inline,names)
 local c=w:AddCombo('##'..id)
 c.Options=names or items
 c.SelectedIndex=(R.has(items,current) or 1)-1
 c.ItemWidth=width
 if inline then same(c) end
 c.OnChange=function(p) local k=items[p.SelectedIndex+1] if k then cb(k) end end
 return c
end
local function show(data)
 local s=data.state
 token=data.ticket
 if win then win:Destroy() end
 win=Ext.IMGUI.NewWindow('Fisherking  |  Hold Court')
 win.Closeable=true win.NoCollapse=true
 win:SetSize({665,565})
 win:SetPos({70,62},'FirstUseEver')
 colour(win,'WindowBg',{.035,.059,.087,.99})
 colour(win,'Button',{.105,.30,.32,1})
 colour(win,'ButtonHovered',{.16,.45,.45,1})
 colour(win,'FrameBg',{.075,.135,.18,1})
 colour(win,'TitleBgActive',{.13,.19,.23,1})
 local w=win
 local function draw()
  if not w.Open then return end
  for _,c in ipairs(w.Children) do c:Destroy() end
  local pick=not s.sealed and not data.fight and not data.swap
  local shape=pick or data.swap
  local count=R.count(s)
  local resource=data.influence and ('Influence '..math.floor(data.influence)..' of '..(s.f+data.mod)) or (count..(count==1 and ' veil' or ' veils'))
  text(w,D.names[s.p]..'    /    Rank '..s.f..'    /    '..resource..'    /    Capacity '..R.cap(s),gold)
  text(w,'Essence    '..(R.pool(s)-R.free(s)-s.burn)..' invested    '..R.free(s)..' free    '..s.burn..' burned',teal)
  local caption=data.swap and 'Exchange one veil. Retain its slot and investment.' or
   (pick and 'Prepare once until a long rest or level up. Hover a veil to read its powers.' or
    (data.fight and (data.rally and 'Your shout pays for this transfer.' or 'One transfer per turn. All changes cost one bonus action together.') or 'Move essence freely. Rest to change your veils and offices.'))
  text(w,caption)
  local valid,err=R.validate(s)
  local outcome=text(w,err or ' ',red)
  local submit=button(w,data.swap and ' Exchange veil ' or (pick and ' Prepare court ' or ' Invest essence '),function()
   local req=R.request(s)
   req.ticket=data.ticket req.roster=data.roster
   channel:SendToServer(req)
   outcome.Label='Awaiting the court...'
  end)
  submit.Disabled=not valid
  button(w,' Reset ',function() s=R.copy(data.initial) data.roster=R.copy(data.original) Ext.Timer.WaitFor(10,draw) end,true)
  button(w,' Close ',function() w.Open=false end,true)
  if R.find(s,'land') then same(text(w,'   Radius  '..R.rad(s)..' m',teal)) end
  w:AddSeparator()
  local function changed() Ext.Timer.WaitFor(10,function() if win==w then draw() end end) end
  local function names(ids)
   local a={} for i,id in ipairs(ids) do a[i]=R.label(s,id) end return a
  end
  for i,r in ipairs(s.rows) do
   local bound=R.bind(s,r)
   local function step(n) r.e=r.e+n changed() end
   local b=button(w,' - ##dec'..i,function() step(-1) end)
   local lent=r.id==data.lent
   b.Disabled=r.e==0 or data.swap or lent
   same(text(w,tostring(r.e),teal))
   b=button(w,' + ##inc'..i,function() step(1) end,true)
   b.Disabled=r.e>=R.cap(s) or R.free(s)<1 or data.swap or lent
   local item=R.veils[r.id] or R.hexes[r.id]
   emblematize(w,r.id=='land' and s.p=='Warden' and 'jail' or r.id)
   if item then
    local ids=R.eligible(s,r,i)
    if data.swap then
     ids={}
     if R.veils[r.id] then
      for _,k in ipairs(R.order) do if R.has(R.veils[k].slots,r.slot=='Voice2' and 'Voice' or r.slot) then ids[#ids+1]=k end end
     else ids={r.id} end
    end
    local c=combo(w,'veil'..i,ids,r.id,258,function(k)
     local prior=r.id
     r.id=k
     local slots=R.slots(s,r)
     if not R.has(slots,r.slot) then r.slot=slots[1] end
     if not data.swap and s.p=='May' and s.verdant==prior and R.wearable(k) then s.verdant=k end
     changed()
    end,true,names(ids))
    c.Disabled=not shape or data.swap and not R.veils[r.id] or lent
    local tip=c:Tooltip()
    text(tip,item[2],gold)
    text(tip,'Investment   '..r.e..'    /    '..r.slot..'    /    '..bound,teal)
    local unlock=math.max(R.binds[r.slot],R.hexes[r.id] and 7 or 0)
    if s.f<unlock then text(tip,'Bind at rank '..unlock) end
    local detail=R.veils[r.id] and previews[R.effect(s,r)] or item[4]
    text(tip,detail).TextWrapPos=435
    local slots=R.slots(s,r)
    local slot=combo(w,'slot'..i,slots,r.slot,119,function(k) r.slot=k changed() end,true)
    slot.Disabled=not pick or #slots<2 or lent
    if lent then same(text(w,'Lent',teal))
    elseif pick and s.f>=unlock then
     local toggle=button(w,bound..'##bind'..i,function()r.unbound=not r.unbound changed()end,true)
     text(toggle:Tooltip(),r.unbound and 'Click to bind this veil.' or 'Click to shape this veil without its bind.')
    else same(text(w,bound,bound=='unbound' and gold or teal)) end
   else
    same(text(w,R.label(s,r.id),gold))
    if r.id=='land' and s.p~='Warden' then
     combo(w,'mode',R.modes,s.mode,114,function(k)s.mode=k changed()end,true).Disabled=not pick
     combo(w,'save',R.saves,s.save,146,function(k)s.save=k changed()end,true).Disabled=not pick
    elseif r.id=='staff' then
     combo(w,'office',R.offices,s.office,137,function(k)s.office=k changed()end,true).Disabled=not pick
     if R.has(s.known,'servant') then combo(w,'second',R.offices,s.second,137,function(k)s.second=k changed()end,true).Disabled=not pick end
    elseif r.id=='regal' then combo(w,'social',R.skills,s.social,158,function(k)s.social=k changed()end,true).Disabled=not pick end
   end
  end
  if s.p=='May' and s.f>=2 then
   local v={} for _,r in ipairs(s.rows) do if R.wearable(r.id) then v[#v+1]=r.id end end
   text(w,'Verdant veil',gold)
   combo(w,'green',v,s.verdant,268,function(k)s.verdant=k changed()end,true,names(v)).Disabled=not pick or data.lent~=nil
   if data.lent then same(text(w,'Recall to edit',gold)) end
  end
  if R.has(s.known,'sanction') then
   local v=R.offences(s)
   text(w,#v>0 and 'Malefic Sanction' or 'Learn Evil Eye, Slumber or Misfortune to use Sanction.',gold)
   if #v>0 then combo(w,'sanction',v,s.sanction,205,function(k)s.sanction=k changed()end,true,names(v)).Disabled=not pick end
  end
  if #s.known>0 then
   local list=text(w,'Hexes    '..table.concat(names(s.known),'   /   '),teal)
   list.TextWrapPos=620
   local tip=list:Tooltip()
   for _,k in ipairs(s.known) do
    illustrated(tip,k,R.hexes[k][2],gold)
    text(tip,R.hexes[k][4]).TextWrapPos=415
   end
  end
  if R.find(s,'staff') then
   w:AddSeparator()
   illustrated(w,D.officeIcons[s.office],s.office..'    '..D.offices[s.office],teal).TextWrapPos=625
   if R.has(s.known,'servant') then illustrated(w,D.officeIcons[s.second],s.second..'    '..D.offices[s.second],teal).TextWrapPos=625 end
   text(w,'Royal household    /    '..R.household(s,data.mod)..' attendants    /    select charges by priority',gold)
   local chosen=data.roster
   for i,n in ipairs(data.party) do
    local at=R.has(chosen,i)
    local b=button(w,((at and (at..'  ') or '+  ')..n)..'##roster'..i,function()
     if at then table.remove(chosen,at) else chosen[#chosen+1]=i end
     changed()
    end,i%4~=1)
    b.Disabled=data.fight or data.swap or false
    if at then colour(b,'Button',{.35,.245,.1,1}) end
   end
   text(w,'Out-of-range and excess charges pause automatically.')
  end
 end
 data.initial=R.copy(s) data.original=R.copy(data.roster)
 w.Open=true
 draw()
 trace('Opened '..s.p..' '..s.f)
end
channel:SetHandler(function(data)
 if data.state then
  local ok,err=pcall(show,data)
  if not ok then trace(tostring(err)) end
 elseif win and data.ticket==token then
  if data.ok then win.Open=false
  else text(win,data.reason or 'Order refused.',red) end
 end
end)
trace('Court client ready')
