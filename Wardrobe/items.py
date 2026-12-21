"""Build five armour sets with interchangeable footwear and headwear."""
import json,re,shutil,hashlib,struct
import xml.etree.ElementTree as ET
from pathlib import Path
from .Heirlooms import records,sites,treasure
from . import Layout
from . import Masks
art=Path('tools/armour/out')
# Prefixes of body-type keys in the installed ARM_Leather_Body template.
bodies=dict(zip('e39505 b4a34c c491d0 8f00cf 5640e7 7d73f5 9a8bbe 71180b 47c031 abf674 6d38f2 06aaae f07faa a933e2'.split(),
                 'HUM_MS DWR_F GNO_F HFL_F GNO_M HUM_M DGB_M HUM_F HUM_FS DWR_M DGB_F GTY_F GTY_M HFL_M'.split()))
outfits={
 'Wayfarer':('Ferryman','The blue cloth has been patched with sail thread. A strip of russet leather marks the shoulder where the ferryman once rested an oar.'),
 'Enthraller':('Murmur','Rose gauze catches the breath before it becomes a word. Lean close enough to hear the whisper and you may already have agreed.'),
 'Ruler':('Ranks','Three pale chevrons stand out against madder red. Even the last rank can see them through a cloud of dust.'),
 'May':('Coppicer','A little face peers from the pocket. Each spring the coppicer braids the first new shoots into the band across the chest.'),
 'Warden':('Watch','Five clasps fasten the quilted coat. A sixth would have held the key, but a warden keeps that within reach.')}
accessories={
 'FerrymanBoots':('Ford Boots','The turned cuffs still bear a faint white line where the river rose above the gunwales.'),
 'FerrymanHead':('Reedwater Fillet','Two reeds of beaten brass cradle a blue stone worn smooth by the current.'),
 'MurmurBoots':('Softstep Boots','A length of rose cord keeps the leather snug. Whoever laced these boots knew the value of a quiet entrance.'),
 'MurmurHead':('Veil of Whispers','Two pale drops hang from the folds of this rose veil. The gauze stirs a moment before its wearer speaks.'),
 'RanksBoots':('Marching Wraps','Every strip of madder cloth is wound in the same order. The last knot comes undone with one tug.'),
 'RanksHead':('First Rank Headband','Three brass chevrons catch the light above the press of shoulders. The soldiers behind them know where to stand.'),
 'CoppicerBoots':('Hedgerow Boots','Linen bindings keep burrs out of the soft leather. A few have taken root in the seams.'),
 'CoppicerHead':('First Bloom Wreath','The twigs are still green beneath the bark. Each morning a new white blossom opens among the leaves.'),
 'WatchBoots':('Gatekeeper’s Boots','Two buckles secure each blue tongue. The leather is worn thin from pacing the same stretch of stone.'),
 'WatchHead':('The Little Gate','A tiny arch of brass rests above the brow. The smith left a keyhole too small for any key in the gaol.')}
# Give each body item a court-dependent passive. The headwear and footwear
# can be lent to an ally and keep their small skill bonuses on any wearer.
benefits={
 'Ferryman':('All Hands','As a Wayfarer, gain +1 to Saving Throws while your Royal Attendants are on duty and have at least 1 essence invested.','RollBonus(SavingThrow,1)'),
 'Murmur':('A Captive Audience','As an Enthraller, gain +1 to Spell Save DC while your Blessed Land is active and has at least 1 essence invested.','SpellSaveDC(1)'),
 'Ranks':('Lead the Charge','As a Voice of the Ruler, gain +1 to melee weapon Attack Rolls while at least 1 essence is invested in a Voice veil.','RollBonus(MeleeWeaponAttack,1)'),
 'Coppicer':('Living Wicker','As a May King, gain +1 to Armour Class while your leaf spirit is summoned and conscious.','AC(1)'),
 'Watch':('Hold the Gate','As a Warden, take 1 less Slashing damage and 1 less Piercing damage while your Containment Field is active and has at least 1 essence invested.','DamageReduction(Slashing,Flat,1);DamageReduction(Piercing,Flat,1)')}
skills={
 'FerrymanBoots':('River Balance','Acrobatics'),'FerrymanHead':('Fair Passage','Persuasion'),
 'MurmurBoots':('Hushed Tread','Stealth'),'MurmurHead':('A Hidden Smile','Deception'),
 'RanksBoots':('Drilled Footwork','Athletics'),'RanksHead':('Voice of Command','Intimidation'),
 'CoppicerBoots':('Woodland Trails','Survival'),'CoppicerHead':('Hedgerow Lore','Nature'),
 'WatchBoots':('Prison Patrol','Athletics'),'WatchHead':('Vigil','Perception')}
for piece,(title,skill) in skills.items():
    benefits[piece]=(title,f'Gain +1 to {skill} checks.',f'Skill({skill},1)')

for piece,row in records.items():
    benefits[piece]=(row['perk'],row['tip'],row['boost'])
    if row['part']:accessories[piece]=(row['name'],row['description'])
all_designs={**outfits,**{title:(title,records[title]['description']) for title in sites}}

def passives(entry,status,powers,I):
    for path,(title,_) in outfits.items():
        for kind in ('','Head','Boots'):
            piece=title+kind
            name,tip,boost=benefits[piece]
            conditions={}
            if not kind:
                # The court controls only the condition. The equipped item owns
                # the boost, so taking it off also removes the bonus immediately.
                marker=status('FK_Ready_'+title,name,tip,'Kit_'+piece,
                    StatusPropertyFlags='IgnoreResting;DisableOverhead;DisablePortraitIndicator;DisableCombatlog')
                powers['kit:'+path]=marker
                conditions=dict(BoostContext='OnStatusApplied;OnStatusRemoved',BoostConditions=f"HasStatus('{marker}',context.Source)")
            entry('FK_Wear_'+piece,'Passive',name,tip,I('Kit_'+piece),Properties='Highlighted',Boosts=boost,**conditions)

    for piece,row in records.items():
        name,tip,boost=benefits[piece]
        conditions={}
        if not row['part']:
            marker=powers['kit:'+row['path']]
            conditions=dict(BoostContext='OnStatusApplied;OnStatusRemoved',BoostConditions=f"HasStatus('{marker}',context.Source)")
        entry('FK_Wear_'+piece,'Passive',name,tip,I('Kit_'+piece),Properties='Highlighted',Boosts=boost,**conditions)

slots={'Legs':('Body',('Thighs','shins','knees','Underwear_Panties','Private_Parts','ModestyLeaf')),
       'Boots':('Footwear',('feet','shins','Pants')), 'Head':('Headwear',())}
def make(root,pub,cl,gear,doc,region,nodeadd,attr,uid,tr,xml,write,I):
 def fs(val):return (val,'FixedString')
 def yes(value):return (str(value),'bool')
 def children(n):return ET.SubElement(n,'children')
 def vector(values):return (' '.join('%.7f'%v for v in values),'fvec3')
 def makebank():
    res=doc();res.find('version').set('lslib_meta','v1,bswap_guids,lsf_adjacency');return res
 bank=makebank();templates=makebank()
 rb=region(templates,'Templates','Templates')
 tb=region(bank,'TextureBank','TextureBank')
 mb=region(bank,'MaterialBank','MaterialBank')
 vb=region(bank,'VisualBank','VisualBank')
 directory=Path('Generated/Public')/pub.name/'Assets'/'Court'
 (root/directory).mkdir(parents=True,exist_ok=True)
 # Every outfit has its own sheet: the four items of a set share one material
 # and four maps. Wardrobe/Layout.py lays the panels out, Wardrobe/Reweave.py
 # moves the fitted models onto the sheet and Wardrobe/Sheet.py paints it.
 for title,_ in all_designs.values():
  probe=next(Layout.Model(Layout.source(title,'',Layout.titles()[title])).meshes())
  assert not Layout.fresh(probe),f'{title} still points at the shared swatches. Run Wardrobe/Reweave.py first.'
  matid=uid(title+'Material')
  mat=nodeadd(mb,'Resource',ID=fs(matid),Name='FK_'+title+'_Textiles',MaterialType=(48,'uint8'),DiffusionProfileUUID=fs(''),
              SourceFile='Public/Shared/Assets/Materials/Characters/CHAR_BASE_VertCut.lsf')
  params=children(mat)
  for key,field in dict(BM='basecolor',NM='normalmap',PM='physicalmap',MSK='MSKColor').items():
     name='FK_'+title+'_'+key
     texid=uid(name)
     file=directory/(name+'.dds')
     source=art/'sheets'/file.name
     shutil.copyfile(source,root/file)
     with source.open('rb') as header:height,width=struct.unpack_from('<II',header.read(20),12)
     nodeadd(tb,'Resource',ID=fs(texid),Name=name,SourceFile=file.as_posix(),Template=fs(name),Streaming=yes(True),Type=(1,'uint8'),SRGB=yes(key=='BM'),Width=(width,'int32'),Height=(height,'int32'),Depth=(1,'int32'))
     nodeadd(params,'Texture2DParameters',Enabled=yes(True),ExportAsPreset=yes(True),GroupName=fs('01 Texture Map'),ID=fs(texid),ParameterName=fs(field),UniformName=fs('Texture2DParameter_'+field+'_DefaultWrapSampler'))
  # CHAR_BASE multiplies the colour map by the dye tint of each mask channel
  # in linear light. Wardrobe/Press.py stores the colour map as sRGB, so a
  # white tint shows every sheet exactly as painted and as the previews
  # render it. A dye still replaces these values per channel.
  # The shared swatches used to be compressed as if their PNGs held linear
  # light. That lifted the darks and halved the contrast of the painted
  # shading, and the tints were dark greys to pull the brightness back down.
  # To darken or warm one class of material in game, lower its tint here.
  tints={channel:(1.,1.,1.) for channel in ('Cloth_Primary','Cloth_Secondary','Cloth_Tertiary','Accent_Color',
             'Leather_Primary','Leather_Secondary','Leather_Tertiary','Custom_1',
             'Metal_Primary','Metal_Secondary','Metal_Tertiary','Custom_2')}
  for field,tint in tints.items():
     nodeadd(params,'Vector3Parameters',Enabled=yes(True),ExportAsPreset=yes(True),GroupName=fs('02 Colour'),IsColor=yes(True),ParameterName=fs(field),BaseValue=vector(tint),Value=vector(tint))
 # Use the same body keys as native light armour for the three equipment slots.
 raw=Path('tools/roots.lsx').read_text(encoding='utf-8-sig')
 eq=raw.split('value="ARM_Leather_Body"')[1].split('<node id="Equipment">')[1].split('<node id="InventoryList">')[0]
 rows={}
 for row in eq.split('<node id="Visuals">')[1].split('id="MapKey" type="guid" value="')[1:]:
    race=row.split('"')[0]
    code=bodies[race[:6]]
    rows[code]=race
 assert len(rows)==14
 measurements={k:json.loads((art/(k+'.json')).read_text()) for k in rows}
 extras={k:json.loads((art/'equipment'/(k+'.json')).read_text()) for k in rows}
 def extra(title,kind,code):
    slot,masks=slots[kind]
    name='FK_'+title+kind+'_'+code
    fit=json.loads((art/'patterns'/(name+'.json')).read_text()) if title in sites else extras[code][name]
    ref=directory/(name+'.GR2')
    shutil.copyfile(art/'equipment'/ref.name,root/ref)
    visual=nodeadd(vb,'Resource',ID=fs(uid(name)),Name=name,SourceFile=ref.as_posix(),Template=fs((directory/name).as_posix()+'.Dummy_Root.0'),Slot=fs(slot),
           MaterialType=(4 if kind=='Head' and title!='TatteredNoble' else 0,'uint8'),BoundsMin=vector(fit['low']),BoundsMax=vector(fit['high']),
           NeedsSkeletonRemap=yes(False),SupportsVertexColorMask=yes(kind=='Legs'),SkeletonResource=fs(''),SkeletonSlot=fs(''),AttachBone=fs(''))
    vc=children(visual)
    nodeadd(vc,'AnimationWaterfall',Object=fs(''))
    base=nodeadd(vc,'Base')
    if kind=='Head':nodeadd(children(base),'Tags',Object=fs('Hide Ears' if title=='TatteredNoble' else 'Never Hide Hair'))
    nodeadd(vc,'ClothProxyMapping')
    for lod in range(5):
        suffix='_LOD'+str(lod) if lod else ''
        nodeadd(vc,'Objects',LOD=(lod,'uint8'),MaterialID=fs(matid),ObjectID=fs(f'{name}.{name}_Mesh{suffix}.{lod}'))
    for mask in (Masks.boots(title) if kind=='Boots' else masks):nodeadd(vc,'VertexColorMaskSlots',Object=fs(mask))
    return uid(name)
 def equipment(obj,slot):
    equip=children(nodeadd(children(obj),'Equipment',EquipmentSlots=(2 if slot=='Body' else 0,'uint32')))
    parent=children(nodeadd(equip,'ParentRace'))
    for key in re.findall('id="MapKey" type="guid" value="(.*?)"',eq.split('<node id="Visuals">')[0]):
        nodeadd(parent,'Object',MapKey=(key,'guid'),MapValue=('00000000-0000-0000-0000-000000000000','guid'))
    nodeadd(equip,'Slot',Object=fs(slot))
    vs=children(nodeadd(equip,'VisualSet',BodySetVisual=fs(''),ShowEquipmentVisuals=yes(False)))
    nodeadd(vs,'MaterialOverrides',MaterialResource=fs(''));nodeadd(vs,'RealMaterialOverrides')
    return children(nodeadd(equip,'Visuals'))
 items=[];sets=[]
 def item_stats(piece,using):
    stat='ARM_FK_'+piece
    fields=dict(RootTemplate=uid(stat),MinAmount=0,MaxAmount=0,Priority=0,PassivesOnEquip='FK_Wear_'+piece)
    if piece in records:
        row=records[piece]
        fields.update(Rarity=row['rarity'],ValueOverride=row['value'],Unique=1,ItemGroup='',
                      Weight='0.5' if piece.endswith('Boots') else '0.2' if piece.endswith('Head') else ['4.2','5.8','3.7'][row['act']-1])
        if row['ac']:fields.update(ArmorClass=row['ac'])
    elif piece in skills:fields.update(Weight='0.5' if piece.endswith('Boots') else '0.1')
    else:fields.update(Rarity='Uncommon')
    items.append(f'new entry "{stat}"\ntype "Armor"\nusing "{using}"\n'+''.join(f'data "{k}" "{v}"\n' for k,v in fields.items()))
 for path,(title,desc) in all_designs.items():
    matid=uid(title+'Material')
    stat='ARM_FK_'+title;item=uid(stat);icon=I('Kit_'+title)
    item_stats(title,'ARM_Leather_Body')
    kit='EQP_CC_FK_'+title
    loadout=gear.replace('ARM_Leather_Body',stat).replace('ARM_Shoes',stat+'Boots '+stat+'Head')
    if title not in sites:sets.append('new equipment "'+kit+'"\nadd initialweaponset "Melee"\n'+''.join(f'add equipmentgroup\nadd equipment entry "{v}"\n' for v in loadout.split()))
    for kind,using,baseid in [('Boots','ARM_Shoes','97f37571-35e8-4cc8-8b0d-ff92d20ae0bb'),('Head','ARM_Circlet','348b0f52-8960-43e0-ae38-c1d3b1974c3f')]:
        statid=stat+kind
        label,tip=accessories[title+kind]
        item_stats(title+kind,using)
        child=nodeadd(rb,'GameObjects',MapKey=fs(uid(statid)),Name=statid,ParentTemplateId=fs(baseid),Type=fs('item'),Stats=fs(statid),
                      Icon=fs(I('Kit_'+title+kind)),DisplayName=(tr(statid,label),'loc'),Description=(tr(statid+'.desc',tip),'loc'),LevelName=fs(''))
        extra_rows=equipment(child,slots[kind][0])
        for code,race in rows.items():
            mesh=extra(title,kind,code)
            nodeadd(children(nodeadd(extra_rows,'Object',MapKey=(race,'guid'))),'MapValue',Object=fs(mesh))
    if title not in sites:
        subclass=next(n for n in cl.iter('node') if n.get('id')=='ClassDescription' and n.find("attribute[@id='Name']").get('value')=='FK_'+path)
        attr(subclass,'ClassEquipment',kit,'FixedString')
    obj=nodeadd(rb,'GameObjects',MapKey=fs(item),Name=stat,ParentTemplateId=fs('02ae5d88-8044-43df-8363-02a2900776db'),
                Type=fs('item'),Stats=fs(stat),Icon=fs(icon),DisplayName=(tr(stat,records[title]['name'] if title in sites else 'The '+title),'loc'),Description=(tr(stat+'.desc',desc),'loc'),LevelName=fs(''))
    visuals=equipment(obj,'Body')
    for code,race in rows.items():
        pants=extra(title,'Legs',code)
        fit=json.loads((art/'patterns'/('FK_'+title+'_'+code+'.json')).read_text()) if title in sites else measurements[code][path]
        name=fit['name'];model=uid(name)
        ref=directory/(name+'.GR2');shutil.copyfile(art/ref.name,root/ref)
        mapping=children(nodeadd(visuals,'Object',MapKey=(race,'guid')))
        for id in (model,pants):nodeadd(mapping,'MapValue',Object=fs(id))
        visual=nodeadd(vb,'Resource',ID=fs(model),Name=name,SourceFile=ref.as_posix(),Template=fs((directory/name).as_posix()+'.Dummy_Root.0'),Slot=fs('Body'),MaterialType=(0,'uint8'),
           BoundsMin=vector(fit['low']),BoundsMax=vector(fit['high']),NeedsSkeletonRemap=yes(False),SupportsVertexColorMask=yes(False),SkeletonResource=fs(''),SkeletonSlot=fs(''),AttachBone=fs(''))
        vc=children(visual)
        nodeadd(vc,'AnimationWaterfall',Object=fs(''));nodeadd(vc,'Base')
        linkset=children(nodeadd(vc,'ClothProxyMapping'))
        cloth=json.loads((art/'game'/(name+'.json')).read_text(encoding='utf-8'))
        assert cloth['sha256']==hashlib.sha256((root/ref).read_bytes()).hexdigest(),name
        for lod in range(5):
            idx=(0,2,4,6,7)[lod]
            suffix='_LOD'+str(lod) if lod else ''
            target=name+'.'+name+'_Mesh'+suffix+'.'+str(idx)
            nodeadd(vc,'Objects',LOD=(lod,'uint8'),MaterialID=fs(matid),ObjectID=fs(target))
            if lod>=3:continue
            collider=name+'.'+name+'_Cloth_Mesh'+suffix+'.'+str(idx+1)
            # The game's shared simulation-only material on ARM_Padded_A_0_Body.
            nodeadd(vc,'Objects',LOD=(lod,'uint8'),MaterialID=fs('9e2966c7-b61c-4bc1-bef1-a79cb5fde067'),ObjectID=fs(collider))
            values=children(nodeadd(children(nodeadd(linkset,'Object',MapKey=fs(collider))),'MapValue'))
            links=cloth['mappings'][lod]
            nodeadd(values,'Object',ClosestVertices=(links['data'],'ScratchBuffer'),Name=fs(target),
                    NbClosestVertices=(links['count'],'int32'))
        # An open neckline leaves part of the chest to be drawn. See Masks.py.
        for mask in Masks.body(title):
            nodeadd(vc,'VertexColorMaskSlots',Object=fs(mask))
 xml(root.parent/'outfits.lsx',templates);xml(root.parent/'wardrobe.lsx',bank)
 write(pub/'Stats/Generated/Data/FK_StarterArmour.txt','\n'.join(items))
 write(pub/'Stats/Generated/TreasureTable.txt',treasure())
 write(pub/'Stats/Generated/Equipment.txt','\n'.join(sets))
 cl.find(".//node[@id='ClassDescription']/attribute[@id='ClassEquipment']").set('value','EQP_CC_FK_Ferryman')
 xml(pub/'ClassDescriptions/ClassDescriptions.lsx',cl)

