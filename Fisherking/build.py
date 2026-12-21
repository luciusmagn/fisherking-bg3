"""Compile the pipe-delimited authoring tables. Standard library only."""
import csv, json, uuid, xml.etree.ElementTree as ET
from pathlib import Path

ROOT=Path(__file__).resolve().parent
def read(name):
    with (ROOT/'data'/f'{name}.psv').open(encoding='utf-8', newline='') as f:
        rows=list(csv.DictReader(f,delimiter='|'))
    for row in rows:
        assert None not in row and None not in row.values(),row
        for key in ('level','veils','capacity','feat','hex','min'):
            if key in row: row[key]=int(row[key])
    return rows

levels,veils,hexes,presets=map(read, ('levels','veils','hexes','presets'))
assert [r['level'] for r in levels]==list(range(1,21))
bindings={row['bind']:row['level'] for row in levels if row['bind']}
bindings['Voice2']=15
for row in veils: row['slot']=row['slot'].split(',')
ids=[r['id'] for r in veils+hexes]
assert len(ids)==len(set(ids))
for item in presets:
    item['known']=item['known'].split(',') if item['known'] else []
    positions=[]
    for rec in item['positions'].split(','):
        key,slot,e=rec.split(':')
        positions.append({'id':key,'slot':slot,'e':int(e)})
    item['positions']=positions
    item.update(affinity='fire',ward='lightning',sanction=('evil' if 'sanction' in item['known'] else ''),second='')
catalogue=dict(schema=1,levels=levels,veils=veils,hexes=hexes,presets=presets,bind=bindings)
def write(rel,s):
    p=ROOT/rel
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s+'\n',encoding='utf-8')
def baseline(f):
    r=levels[f-1]
    core=[('annex','Voice'),('spear','Hands'),('boots','Feet'),('eye','Headband'),('helm','Head'),('wards','Wrist'),('gorget','Shoulders'),('heart','Chest')]
    ks=['evil','sanction','fortune','court','agony','dominion']
    sheet=dict(level=f,mode='Flourish',save='Wisdom',social='Persuasion',office='Lamplighter',second='',ward='lightning',affinity='fire',sanction=('evil' if f>=4 else ''),known=ks[:sum(i['hex'] for i in levels[:f])])
    sheet['positions']=[dict(id=k,slot=v,e=0) for k,v in core[:r['veils']]+[('land','Land'),('staff','Attendants')]+([('regal','Presence')] if f>=7 else [])]
    for i in range(f):
        sheet['positions'][i%len(sheet['positions'])]['e']+=1
    assert max(x['e'] for x in sheet['positions'])<=r['capacity']
    return sheet
catalogue['examples']=[baseline(f) for f in range(1,21)]
def encode(o):
    if isinstance(o,list):return '{\n'+',\n'.join(map(encode,o))+'\n}'
    if isinstance(o,dict):return '{'+','.join('['+encode(k)+']='+encode(v) for k,v in o.items())+'}'
    return json.dumps(o,ensure_ascii=False)
def uid(s):
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'urn:fk:bg3:v01:'+s))
def handle(s):
    return 'h'+uid('text:'+s).replace('-','g')
def region(name):
    doc=ET.Element('save')
    ET.SubElement(doc,'version',major='4',minor='3',revision='0',build='333')
    zone=ET.SubElement(doc,'region',id=name)
    root=ET.SubElement(zone,'node',id='root')
    return doc,ET.SubElement(root,'children')
def attr(node,key,kind,val):
    if kind=='TranslatedString':
        ET.SubElement(node,'attribute',id=key,type=kind,handle=val,version='1')
    else:
        ET.SubElement(node,'attribute',id=key,type=kind,value=str(val))
def tree(rel,doc):
    ET.indent(doc,space='  ')
    write('engine/'+rel,ET.tostring(doc,encoding='utf-8',xml_declaration=True).decode())
def export_shell():
    progression=uid('progressions')
    doc,kids=region('Progressions')
    markers=[]
    for r in [levels[0]]+levels:
        f=r['level']
        is_multi=len(kids)==0
        node=ET.SubElement(kids,'node',id='Progression')
        for k,t,v in [('Level','uint8',f),('Name','LSString','FK_Fisherking'),
                      ('ProgressionType','uint8',0),('TableUUID','guid',progression),
                      ('UUID','guid',uid('level:'+str(f)+(':multi' if is_multi else ''))),
                      ('IsMulticlass','bool',str(is_multi).lower()),
                      ('AllowImprovement','bool',str(bool(r['feat'])).lower()),
                      ('PassivesAdded','LSString',f'FK_Rank_{f:02}')]:
            attr(node,k,t,v)
        if f==1:
            boosts=['Proficiency(LightArmor)','Proficiency(SimpleWeapons)']
            if not is_multi:
                boosts+=['ProficiencyBonus(SavingThrow,Wisdom)','ProficiencyBonus(SavingThrow,Charisma)']
            attr(node,'Boosts','LSString',';'.join(boosts))
        if not is_multi:
            markers.append(f'new entry "FK_Rank_{f:02}"\ntype "PassiveData"\ndata "Properties" "IsHidden"')
    tree('Progressions/Progressions.lsx',doc)
    write('engine/Stats/Generated/Data/Passive.txt','\n\n'.join(markers))
    doc,kids=region('ClassDescriptions')
    node=ET.SubElement(kids,'node',id='ClassDescription')
    for k,t,v in [('BaseHp','int32',6),('HpPerLevel','int32',4),('Name','FixedString','FK_Fisherking'),
                  ('Description','TranslatedString',handle('desc')),('DisplayName','TranslatedString',handle('name')),
                  ('PrimaryAbility','uint8',6),('SpellCastingAbility','uint8',6),
                  ('ProgressionTableUUID','guid',progression),('UUID','guid',uid('class'))]:
        attr(node,k,t,v)
    tree('ClassDescriptions/ClassDescriptions.lsx',doc)
    loc=ET.Element('contentList')
    for key,body in [('name','Fisherking'),('desc','Shape veils at dawn. With a word, move their power between your companions, your weapons and the land beneath your feet.')]:
        ET.SubElement(loc,'content',contentuid=handle(key),version='1').text=body
    tree('Localization/English/Fisherking.xml',loc)
    saved=ET.parse(ROOT/'engine/Progressions/Progressions.lsx')
    records=[{a.get('id'):a.get('value') for a in n} for n in saved.findall('.//node[@id="Progression"]')]
    assert len({r['UUID'] for r in records})==len(records)==21
    assert {r['TableUUID'] for r in records}=={progression}
    assert [int(r['Level']) for r in records if r['IsMulticlass']=='false']==list(range(1,21))
    assert [int(r['Level']) for r in records if r['AllowImprovement']=='true']==[4,8,12,16,19]
    assert all(('FK_Rank_%02d'%int(r['Level']))==r['PassivesAdded'] for r in records)

def main():
    write('data/catalogue.json',json.dumps(catalogue,indent=2,ensure_ascii=False))
    write('lua/Catalogue.lua','return '+encode(catalogue))
    export_shell()
    template=ROOT/'workbench.template.html'
    if template.exists():
        js=json.dumps(catalogue,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
        write('Fisherking.html',template.read_text(encoding='utf-8').replace('/*CATALOGUE*/',js))
    print('Built',len(levels),'levels,',len(veils),'veils,',len(hexes),'hexes and',len(presets),'example builds.')
if __name__=='__main__':main()
