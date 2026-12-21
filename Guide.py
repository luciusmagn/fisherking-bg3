"""Build the offline player reference directly from the tested package data."""
import base64, json, io, re, sys, hashlib
from pathlib import Path
from PIL import Image
import CourtText
import Iconography
import xml.etree.ElementTree as ET
sys.path.insert(0,'tools/python')
from lupa.lua54 import LuaRuntime

pak=Path('Fisherking.pak').read_bytes()
stage=next(p.parent for p in sorted(Path("build").glob("*/Fisherking.pak"),key=lambda f:-f.stat().st_mtime) if (p.parent/'check').exists() and p.read_bytes()==pak)
pak_hash=hashlib.sha256(pak).hexdigest()
del pak
lua=next((stage/'check').glob('Mods/*/ScriptExtender/Lua'))
vm=LuaRuntime()
preview=vm.execute((lua/'Preview.lua').read_text('utf-8-sig'))
data=json.loads((stage/'effects.json').read_text())['data']
src=next((stage/'check').glob('Public/Fisherking_*'))
atlas=ET.parse(src/'GUI/FisherkingAtlas.lsx')
sprites={}
for uv in atlas.findall(".//node[@id='IconUV']"):
    row={a.get('id'):a.get('value') for a in uv.findall('attribute')}
    sprites[row['MapKey'].removeprefix('FKI_')]=[int(float(row[key])*Iconography.SIDE/64) for key in ('V1','U1')]
def encoded(path,size):
    f=io.BytesIO()
    im=Image.open(path)
    im.thumbnail(size,Image.Resampling.LANCZOS)
    im.save(f,format='PNG')
    return 'data:image/png;base64,'+base64.b64encode(f.getvalue()).decode()
art={k:encoded(Path('art',k+'.png'),(166,166)) for k in data['names']}
def catalogue():
    # Read labels and keys from the round-tripped PAK, not the prompts.
    locale={n.get('contentuid'):n.text for n in ET.parse(stage/'strings.xml').iter('content')}
    raw=(src/'Stats/Generated/Data/Fisherking.txt').read_text(encoding='utf-8-sig')
    records={}
    priority=['Path','Veil','Hex','Office','Equipment perk','Training','Feature','Action','Reaction','Condition']
    def add(key,group,title):
        assert key in sprites
        if key not in records or priority.index(group)<priority.index(records[key][0]):
            records[key]=[group,title]
    for k,name,*_ in data['veils']:add(k,'Veil',name)
    for k,name,*_ in data['hexes']:add(k,'Hex',name)
    for name,k in data['officeIcons'].items():add(k,'Office',name)
    for record,kind,body in re.findall(r'new entry "(\w+)"\ntype "(\w+)Data"\n(.*?)(?=new entry |\Z)',raw,re.S):
        d=dict(re.findall(r'data "(\w+)" "([^"]*)"',body))
        flags=d.get('StatusPropertyFlags','')
        if 'IsHidden' in d.get('Properties','') or ('DisablePortraitIndicator' in flags and 'DisableCombatlog' in flags):continue
        if record.startswith(('FKL_','FKU_')):continue
        category={'Passive':'Feature','Spell':'Action','Status':'Condition','Interrupt':'Reaction'}[kind]
        if record.startswith('FK_Wear_'):category='Equipment perk'
        if record.startswith('FK_Path_'):category='Path'
        if record.startswith(('FK_Mind_','FK_Drill_')):category='Training'
        name=locale[d['DisplayName'].split(';')[0]]
        add(d['Icon'][4:],category,name.removeprefix('Blended Training · '))
    assert set(records)==set(Iconography.ABILITIES.values())-{Iconography.key('Force of Personality')}
    def order(row):
        return priority.index(row[1]),re.sub(r'\d+',lambda m:m[0].zfill(3),row[2].casefold())
    return sorted(([k,*v] for k,v in records.items()),key=order)
features=[[level,who,Iconography.key(title),title,tip] for level,who,_,title,tip in CourtText.features]
info=dict(hexes=data['hexes'],paths=CourtText.paths,features=features,offices=data['offices'],officeIcons=data['officeIcons'],levels=data['levels'],veils=[v[:3] for v in data['veils']],names=data['names'],art=art,
          tips=dict(preview.items()),sprites=sprites,catalogue=catalogue(),
          atlas=encoded(next((stage/'check').glob('Public/*/Assets/Textures/Icons/*.dds')),(2048,2048)),
          binds=dict(vm.execute((lua/'Rules.lua').read_text('utf-8-sig'))(vm.execute((lua/'Data.lua').read_text('utf-8-sig'))).binds.items()))
assert all(info['tips'].values())
assert all(v[0] in info['sprites'] for v in info['veils'])
# A compact contact sheet at the native hotbar resolution, in index order.
sheet=Image.open(src/'Assets/Textures/Icons/FisherkingAtlas.dds')
proof=Image.new('RGB',(26*72,((len(info['catalogue'])+25)//26)*72),'#10212c')
for index,(key,_,_) in enumerate(info['catalogue']):
    y,x=sprites[key]
    cell=sheet.crop((x*64,y*64,x*64+64,y*64+64))
    proof.paste(cell,((index%26)*72+4,(index//26)*72+4),cell)
proof.save('art/CourtIcons.png')
page=Path('guide.template.html').read_text('utf-8-sig').replace('%%DATA%%',json.dumps(info,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
Path('Veilbook.html').write_text(page,encoding='utf-8')
print('Veilbook for',pak_hash[:12],len(info['tips']),'previews')

