local done=false
listen('LevelGameplayStarted',2,function(level)
 if level~='TUT_Avernus_C' or done then return end
 later(4200,function()
  local a=guid(O.GetHostCharacter())
  local rank,path=class(a)
  local x,y,z=O.GetPosition(a)
  if path~='Ruler' or rank~=1 or math.abs(x-53.058)>.4 or math.abs(z+426.526)>.4 then trace('FITTING wrong actor') return end
  done=true
  trace('FITTING started')
  O.GenerateTreasure(a,'FK_TestEverySite',8,a)
  local function wear(i)
   local row=trialRows[i]
   if not row then trace('FITTING complete') return end
   local rolled=0
   for _,pair in ipairs(row[3]) do
     local item=O.GetItemByTemplateInInventory(pair[2],a)
     if item and entity(item) and O.GetStatString(item)=='ARM_FK_'..pair[1] then rolled=rolled+1
     else trace('FITTING fallback '..pair[1]) O.TemplateAddTo(pair[2],a,1,0) end
   end
   later(400,function()
    local items={}
    for _,pair in ipairs(row[3]) do
     local item=O.GetItemByTemplateInInventory(pair[2],a)
     local found=item and entity(item) and O.GetStatString(item)=='ARM_FK_'..pair[1]
     if found then
      table.insert(items,{id=item,idstat=pair[1]})
      O.Equip(a,item,1,0,1)
     else trace('FITTING missing '..pair[1]) end
    end
    later(1250,function()
     local equipped,perks=0,0
     for _,v in ipairs(items) do
      if O.IsEquipped(v.id)==1 then equipped=equipped+1 end
      if O.HasPassive(a,'FK_Wear_'..v.idstat)==1 then perks=perks+1 end
     end
     trace('FITTING '..row[1]..' rolled='..rolled..' equipped='..equipped..' passives='..perks)
     later(3050,function()wear(i+1)end)
    end)
   end)
  end
  later(1600,function()wear(1)end)
 end)
end)
