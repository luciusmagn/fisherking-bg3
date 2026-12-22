"""Cross-check the unpacked private build against local game records and source kit."""
import re, sys, hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
import csv
import Iconography
def digest(p):
    return hashlib.sha256(p.read_bytes()).digest()
if len(sys.argv)>1:
    root=Path(sys.argv[1])
else:
    expected=digest(Path('Fisherking.pak'))
    root=max((p for p in Path("build").glob("*/check")
              if (p.parent/'Fisherking.pak').is_file() and digest(p.parent/'Fisherking.pak')==expected),
             key=lambda p:p.stat().st_mtime)
original=root.parent/'PAK'
def manifest(folder):
    return {p.relative_to(folder):digest(p) for p in folder.rglob('*') if p.is_file()}
assert manifest(root)==manifest(original), "Package round trip changed the file set"
assert digest(next(root.glob('Mods/*/mod_publish_logo.png')))==digest(Path('art/mod_publish_logo.png'))
assert not any("XPData" in p.name for p in root.rglob('*')), "QA file in release"
from Dialogue.Check import verify as check_voice
check_voice(root)
game=Path('tools/Shared/Public')
src=next((root/'Public').glob('Fisherking_*'))
def load(file):
    return file.read_text(encoding="utf-8-sig",errors="replace")
def rows(file,key):
    return [{a.get("id"):a.get("value",a.get("handle")) for a in n.findall('attribute')} for n in ET.parse(file).iter('node') if n.get('id')==key]
vanilla='\n'.join(load(p) for p in game.glob('Shared*/Stats/Generated/Data/*.txt'))
keys=set(re.findall(r'^new entry "([^"]+)"',vanilla,re.M))
icons=set(re.findall(r'data "Icon" "([^"]+)"',vanilla))
raw=load(src/'Stats/Generated/Data/Fisherking.txt')
entries={k:dict(re.findall(r'data "(\w+)" "([^"]*)"',v)) for k,v in re.findall(r'new entry "(\w+)"\n(.*?)(?=\nnew entry |\Z)',raw,re.S)}
assert not keys.intersection(entries)
assert len(entries)==len(re.findall('^new entry ',raw,re.M))
for functor in ['ApplyStatus','StatusImmunity','RemoveStatus','HasPassive','IsImmuneToStatus','HasStatus']:
    refs=set(re.findall(functor+r"\((?:(?:SELF|OBSERVER_(?:OBSERVER|TARGET|SOURCE)),)?'?(\w+)",raw))
    missing=refs-set(entries)-keys-{'SG_Unconscious'}
    assert not missing,(functor,missing)
for f in ('RemoveEvents','SpellFlags','StatusPropertyFlags','StatusGroups','TickType'):
    def values(text):return set(z for y in re.findall('data "' + f + '" "([^"]*)"',text) for z in y.split(';'))
    assert not values(raw)-values(vanilla),(f,values(raw)-values(vanilla))
import json
unknown=set(re.findall('using "([^"]+)"',raw))-keys
assert not unknown,unknown
gear=set(re.findall('add equipment entry "([^"]+)"',load(src/'Stats/Generated/Equipment.txt')))
from Wardrobe.items import outfits,accessories,slots,benefits,skills
from Wardrobe import Masks
from Wardrobe.Looks import OWN
clothes=load(src/'Stats/Generated/Data/FK_StarterArmour.txt')
armours=set(re.findall(r'new entry "(ARM_FK_\w+)"',clothes))
from Wardrobe.Heirlooms import records,sites,treasure
starters={'ARM_FK_'+t+p for t,_ in outfits.values() for p in ('','Head','Boots')}
assert gear-keys==starters and armours==starters|{'ARM_FK_'+k for k in records}
assert set(benefits)=={k[7:] for k in armours} and set(skills)==set(accessories)-set(records)
loot=load(src/'Stats/Generated/TreasureTable.txt')
assert loot==treasure() and len(set(t for t,_,_ in sites.values()))==len(sites)==16
assert loot.count('CanMerge 1')==16 and loot.count('new subtable "1,1"')==48
assert sorted(re.findall('object category "I_ARM_FK_(\\w+)"',loot))==sorted(records)
tables=[p for p in Path("tools/loot/Public").glob("Gustav*/Stats/Generated/TreasureTable.txt")]
if tables:
    vanilla_loot='\n'.join(map(load,tables))
    for table,_,_ in sites.values():assert f'new treasuretable "{table}"' in vanilla_loot,table
for piece,(title,tip,boost) in benefits.items():
    record=clothes.split('new entry "ARM_FK_'+piece+'"')[1].split('new entry')[0]
    key='FK_Wear_'+piece
    assert f'data "PassivesOnEquip" "{key}"' in record and 'PassivesOnEquip' in vanilla
    perk=entries[key]
    assert perk['Boosts']==boost and perk['Icon']=='FKI_'+Iconography.key(title)
    assert not perk['Icon'].startswith('FKI_Kit_')
    if piece in records:
        row=records[piece]
        assert 'data "Unique" "1"' in record and f'data "ValueOverride" "{row["value"]}"' in record
        assert f'data "Rarity" "{row["rarity"]}"' in record
        if row['part']:assert 'BoostConditions' not in perk
        else:
            assert f'data "ArmorClass" "{row["ac"]}"' in record
            assert perk['BoostConditions']==f"HasStatus('FK_Ready_{outfits[row['path']][0]}',context.Source)"
            assert perk['BoostContext']=='OnStatusApplied;OnStatusRemoved'
    elif piece in skills:
        assert 'BoostConditions' not in perk and boost=='Skill('+skills[piece][1]+',1)'
    else:
        assert 'data "Rarity" "Uncommon"' in record
        assert perk['BoostConditions']==f"HasStatus('FK_Ready_{piece}',context.Source)"
        assert perk['BoostContext']=='OnStatusApplied;OnStatusRemoved'
        assert entries['FK_Ready_'+piece]['Boosts']==''
c=rows(src/'ClassDescriptions/ClassDescriptions.lsx','ClassDescription')
assert len(c)==6
from PIL import Image
layout=src/'GUI/FisherkingAtlas.lsx'
atlas=rows(layout,'IconUV')
meta,=rows(layout,'TextureAtlasPath')
resource,=rows(root.parent/'bankCheck.lsx','Resource')
assert resource['ID']==meta['UUID'] and (src/'Content'/('[PAK]_Fisherking')/(meta['UUID']+'.lsf')).is_file()
assert root/resource['SourceFile']==src/meta['Path']
sheet=Image.open(src/meta['Path'])
assert sheet.size==(int(resource['Width']),int(resource['Height']))
tiles=set()
digests={144:set(),380:set()}
for r in atlas:
    box=tuple(round(float(r[q])*sheet.width) for q in ('U1','V1','U2','V2'))
    tile=sheet.crop(box)
    assert tile.size==(64,64) and tile.getextrema()[3][1]>160,r
    tiles.add(tile.tobytes())
    for sub,size in [('Tooltips/Icons',380),('ControllerUIIcons/skills_png',144)]:
        asset=Image.open(root/'Public/Game/GUI/Assets'/sub/(r['MapKey']+'.DDS'))
        assert asset.size==(size,size) and asset.getextrema()[3][1]>160,r
        signature=hashlib.sha256(asset.convert('RGBA').tobytes()).digest()
        assert signature not in digests[size], (size,r['MapKey'])
        digests[size].add(signature)
assert len(tiles)==len(atlas)
locale={r.get('contentuid'):r.text for r in ET.parse(root.parent/'strings.xml').iter('content')}
for k,v in entries.items():
    title,description=[locale[v[key].split(';')[0]] for key in ('DisplayName','Description')]
    assert title.strip() and description.strip() and title!=description and v['Icon'],k
artkeys={r['MapKey'] for r in atlas}
assert len(atlas)==len(artkeys)==16*len(Iconography.sheets())+len(c)+len(armours)
Iconography.audit(entries,locale,artkeys,json.loads(load(root.parent/'effects.json'))['data'])
wardrobe=ET.parse(root.parent/'wardrobeCheck.lsx')
fits=rows(root.parent/'outfitsCheck.lsx','GameObjects')
assert len(fits)==63 and {r['Stats'] for r in fits}==armours
kit=load(src/'Stats/Generated/Equipment.txt')
for r in fits:
    title=r['Stats'][7:]
    assert r['MapKey'] in clothes
    expected=records[title]['name'] if title in records else accessories.get(title,('The '+title,))[0]
    assert locale[r['DisplayName']]==expected
    assert locale[r['Description']] and r['Icon'] in {v['MapKey'] for v in atlas}
    if title in records:
        assert locale[r['Description']]==records[title]['description']
        assert r['Stats'] not in gear
        continue
    if title in accessories:
        assert locale[r['Description']]==accessories[title][1]
        continue
    line='new equipment "EQP_CC_FK_'+title+'"'
    assert kit.count(line)==1
    items=re.findall(r'add equipment entry "([^"]+)"',kit.split(line)[1].split('new equipment')[0])
    assert set(items)&armours=={r['Stats']+part for part in ('','Head','Boots')}
    assert not {'ARM_Shoes','ARM_Leather_Body'} & set(items)
    assert {'WPN_Quarterstaff','WPN_LightCrossbow'}<=set(items)
for row in c:
    path=row['Name'][3:]
    assert row['ClassEquipment']=='EQP_CC_FK_'+outfits.get(path,outfits['Wayfarer'])[0]
resources=rows(root.parent/'wardrobeCheck.lsx','Resource')
# 1,176 fitted models, and for each of the 21 outfits one material with four maps.
assert len(resources)==1281 and len({r['ID'] for r in resources})==1281
textures=rows(root.parent/'wardrobeCheck.lsx','Texture2DParameters')
assert {t['ParameterName'] for t in textures}=={'basecolor','normalmap','physicalmap','MSKColor'}
assert {t['ID'] for t in textures}=={r['ID'] for r in resources if r['SourceFile'].lower().endswith('.dds')}
for r in resources:
    if r['SourceFile'].lower().endswith('.dds'):
        texture=Image.open(root/r['SourceFile'])
        assert texture.size==((2048,2048) if r['Name'].endswith('_PM') else (4096,4096)),(r['Name'],texture.size)
        assert (int(r['Width']),int(r['Height']))==texture.size,r['Name']
        if r['Name'].endswith('_BM'):
            # A NaN in the embroidery crest used to become black vertical
            # bars in the compressed material. Test the decoded game texture.
            black=texture.convert('L').histogram()[0]
            assert black<.001*4096*4096,(r['Name'],black)
        if r['Name'].endswith('_MSK'):
            # The corner of each sheet keeps a small copy of all sixteen shared swatches.
            # An outfit cut to its own sheet keeps the plain materials of its four items there
            # instead, and those are fewer: cloth, hide and metal.
            assert len({texture.getpixel((x,y)) for x in range(128,1024,256) for y in range(128,1024,256)})>=(2 if r['Name'][3:-4] in OWN else 8)
vectors=rows(root.parent/'wardrobeCheck.lsx','Vector3Parameters')
assert len(vectors)==12*21 and all(t['Enabled']=='True' for t in vectors)
mapping=rows(root.parent/'outfitsCheck.lsx','MapValue')
assert len(mapping)==len({r['Object'] for r in mapping})==1176
visualnames={r['ID']:r['Name'] for r in resources}
from Wardrobe.items import bodies
for item in ET.parse(root.parent/'outfitsCheck.lsx').findall('.//node[@id="GameObjects"]'):
    title=item.find('attribute[@id="Stats"]').get('value')[7:]
    groups=item.findall('.//node[@id="Visuals"]/children/node')
    assert len(groups)==len(bodies)
    assert {g.find('attribute[@id="MapKey"]').get('value')[:6] for g in groups}==set(bodies)
    for g in groups:
        code=bodies[g.find('attribute[@id="MapKey"]').get('value')[:6]]
        mapped=[visualnames[n.get('value')] for n in g.findall('children/node/attribute[@id="Object"]')]
        pieces=[''] if title in accessories else ['','Legs']
        assert mapped==[f'FK_{title}{part}_{code}' for part in pieces],mapped
        expected='Headwear' if title.endswith('Head') else 'Footwear' if title.endswith('Boots') else 'Body'
        assert item.find('.//node[@id="Slot"]/attribute').get('value')==expected
for r in resources:
    if r['SourceFile'].startswith('Generated/'):
        assert (root/r['SourceFile']).stat().st_size>10000
    if r['SourceFile'].endswith('.GR2'):
        assert r['ID'] in {v['Object'] for v in mapping}
        model=root/r['SourceFile']
        assert r['Template']==r['SourceFile'][:-4]+'.Dummy_Root.0'
        assert model.stem==r['Name']
        gr2=model.read_bytes()
        assert (model.stem+'_Mesh\0').encode() in gr2
        # A file-named model fails to resolve against the Dummy_Root template.
        assert b'Dummy_Root\0' in gr2 and (model.stem+'\0').encode() not in gr2
        assert b'"ModelName":"Dummy_Root"' in (Path('tools/armour/out')/(model.stem+'.glb')).read_bytes()
assert len(list(root.rglob('*.GR2')))==1176
import zlib,base64,json
bank=ET.parse(root.parent/'wardrobeCheck.lsx')
proxy_count=0
for node in bank.findall('.//node[@id="Resource"]'):
    srcattr=node.find("attribute[@id='SourceFile']")
    if srcattr is None or not srcattr.get('value').endswith('.GR2'):continue
    stem=Path(srcattr.get('value')).stem
    objects={obj.find("attribute[@id='ObjectID']").get('value'):int(obj.find("attribute[@id='LOD']").get('value')) for obj in node.findall("./children/node[@id='Objects']")}
    kind=next((k for k in slots if stem.split('_')[1].endswith(k)),None)
    if kind:
        assert node.find("attribute[@id='Slot']").get('value')==slots[kind][0]
        # Shoes that end at the ankle hide only the feet. Wardrobe/Masks.py lists them.
        hidden=Masks.boots(stem.split('_')[1][:-len(kind)]) if kind=='Boots' else slots[kind][1]
        assert {o.get('value') for o in node.findall(".//node[@id='VertexColorMaskSlots']/attribute")}==set(hidden)
        assert (node.find("attribute[@id='SupportsVertexColorMask']").get('value')=='True')==(kind=='Legs')
        if stem.startswith('FK_TatteredNobleHead_'):
            assert node.find(".//node[@id='Tags']/attribute").get('value')=='Hide Ears'
        elif kind=='Head':assert node.find(".//node[@id='Tags']/attribute").get('value')=='Never Hide Hair'
        assert objects=={f'{stem}.{stem}_Mesh'+(f'_LOD{i}' if i else '')+f'.{i}':i for i in range(5)}
        continue
    expected_cloth=json.loads((Path('tools/armour/out/game')/(stem+'.json')).read_text(encoding='utf-8'))
    assert len(objects)==8
    for lod,index in enumerate((0,2,4,6,7)):
        obj_id=f'{stem}.{stem}_Mesh'+(f'_LOD{lod}' if lod else '')+f'.{index}'
        assert objects[obj_id]==lod
    groups=node.findall("./children/node[@id='ClothProxyMapping']/children/node")
    assert len(groups)==3
    for group in groups:
        key=group.find("attribute[@id='MapKey']").get('value')
        level=objects[key]
        assert level<3 and '_Cloth_Mesh' in key
        data={e.get('id'):e.get('value') for e in group.findall("./children/node/children/node/attribute")}
        assert objects[data['Name']]==level and '_Cloth_Mesh' not in data['Name']
        packed=expected_cloth['mappings'][level]
        assert int(data['NbClosestVertices'])==packed['count'] and data['ClosestVertices']==packed['data'], (stem,level,'cloth mapping changed since packaging')
        assert len(zlib.decompress(base64.b64decode(data['ClosestVertices'])))==2*packed['count']
        proxy_count+=1
assert proxy_count==882
print('Verified 5,880 visible meshes and all 882 cloth mappings.')
spirit,=rows(root.parent/'stewardCheck.lsx','GameObjects')
assert (src/'RootTemplates/FK_Royal_Attendant.lsf').is_file()
assert spirit['Stats'] in load(src/'Stats/Generated/Data/Attendant.txt')
assert spirit['ForceLifetimeDeath'].lower()=='false' and spirit['DeathEffect']=='bc26118a-6fab-4aee-a576-d90b96b25775'
assert ET.parse(root.parent/'stewardCheck.lsx').find(".//attribute[@id='DeathEffect']").get('type')=='guid'
assert locale[spirit['DisplayName']]=='Royal Attendant' and spirit['CanFight'].lower()=='true'
assert 'Summon('+spirit['MapKey']+',' in raw and 'eddf2b83-21d3-4d6f-b958-c30f00dbbb92' not in raw
spellset=load(src/'Stats/Generated/SpellSet.txt')
assert spirit['SpellSet'] in spellset and set(re.findall('add spell "([^"]+)"',spellset))<=keys
unknown={item['Icon'] for item in entries.values() if 'Icon' in item}-icons-{r['MapKey'] for r in atlas}
assert not unknown,unknown
assert len(list(root.rglob('metadata.lsf')))==1 and len(list(root.rglob('*.dds')))==2*len(atlas)+25+len(textures)
ranks=rows(src/'Progressions/Progressions.lsx','Progression')
levels=list(csv.DictReader(open('Fisherking/data/levels.psv',encoding='utf-8-sig'),delimiter='|'))
lists={v['UUID']:v['Passives'].split(',') for v in rows(src/'Lists/PassiveLists.lsx','PassiveList')}
for options in lists.values():
    assert set(options)<=entries.keys() and len(options)==len(set(options))
for idx,ch in enumerate(c):
    rr=[r for r in ranks if r['TableUUID']==ch['ProgressionTableUUID']]
    assert rr and all(r['ProgressionType']==str(int(idx>0)) for r in rr)
    if idx==0:
        assert len(rr)==21 and sum(r['IsMulticlass']=='true' for r in rr)==1
    else:
        assert ch['ParentGuid']==c[0]['UUID']
        assert len(rr)==len(set(r['Level'] for r in rr))
    for r in rr:
        n=int(r['Level'])
        if not idx:
            assert (r['AllowImprovement']=='true')==(levels[n-1]['feat']=='1')
            assert r['PassivesAdded'] in entries,r
        for guid,num in re.findall(r'SelectPassives\(([^,]+),(\d+)',r.get('Selectors','')):
            assert len(lists[guid])>=int(num)
modifiers=load(game/'Shared/Stats/Generated/Structure/Modifiers.txt')
integers=set(re.findall(r'modifier "(\w+)","ConstantInt"',modifiers))
for k,d in entries.items():
    for field in integers.intersection(d):
        assert not d[field] or d[field].lstrip('-').isdigit(),(k,field,d[field])
    for child in d.get('ContainerSpells','').split(';'):
        if child:assert entries[child]['SpellContainerID']==k,(child,k)
for name in re.findall(r'UnlockSpell\(([^,)]+)',raw):
    assert name in entries or name in keys,name
interrupts={name for name in entries if name.startswith('Interrupt_FK_')}
assert len(interrupts)==56
assert set(re.findall(r'UnlockInterrupt\(([^,)]+)',raw))==interrupts
for name in interrupts:
    record=entries[name]
    assert record['Cost']=='ReactionActionPoint:1' and record['InterruptDefaultValue']=='Ask;Enabled'
    lock=re.search(r'ApplyStatus\(OBSERVER_OBSERVER,(FK[LU]_\w+),100,',record['Properties'])[1]
    assert lock in entries and lock in record['Conditions']
checks=json.loads(load(root.parent/'effects.json'))
for path,(piece,_) in outfits.items():
    assert checks['powers']['kit:'+path]=='FK_Ready_'+piece
for k,v in checks['powers'].items():
    for m in 'CW':assert v.replace('?',m) in entries,k
for spell,(tag,rest,k) in checks['events'].items():
    assert spell in entries
    if rest in ('short','long'):assert 'FKU_'+k in entries
sys.path.insert(0,'tools/python')
from lupa.lua54 import LuaRuntime
vm=LuaRuntime()
for p in root.rglob('*.lua'):
    body=load(p)
    assert 'StartRespec' not in body and 'SaveFile' not in body
    fn=vm.compile(body,name=p.name)
    if p.stem in ('Rules','Effects','Data','Retainers','Preview'):vm.globals()[p.stem]=fn()
    if p.stem.startswith('Bootstrap'):vm.globals()[p.stem[9:]+'Bootstrap']=fn
vm.execute(load(Path('TestCourt.lua')))
vm.execute(load(Path('TestRuntime.lua')))
fixture=load(Path('TestRuntime.lua')).split('-- End of shared engine fixture')[0]
vm.execute(fixture+load(Path('TestLoans.lua')))
print(f"Verified {len(entries)} stats, {len(ranks)} progression records and {len(checks['powers'])} court configurations.")

