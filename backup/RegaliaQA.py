"""Disposable diagnostic build for the Dragonborn on the tutorial ship."""
from Wardrobe.Heirlooms import sites
from pathlib import Path
import xml.etree.ElementTree as ET
import sys,shutil
stage=Path(sys.argv[1])
root=stage/sys.argv[2]
shutil.copytree(stage/'PAK',root)
if '--fit' in sys.argv:
 import json,subprocess
 bank=ET.parse(stage/'wardrobe.lsx')
 count=0
 for resource in bank.findall('.//node[@id="Resource"]'):
  attr={a.get('id'):a for a in resource.findall('attribute')}
  name=attr['Name'].get('value')
  if name not in {'FK_'+t+'_DGB_F' for t in sites}:continue
  src=Path('tools/armour/out')
  shutil.copyfile(src/(name+'.GR2'),root/attr['SourceFile'].get('value'))
  meta=json.loads((src/'patterns'/(name+'.json')).read_text())
  for field,dim in [('BoundsMax','high'),('BoundsMin','low')]:
   attr[field].set('value',' '.join(str(v) for v in meta[dim]))
  links=json.loads((src/'game'/(name+'.json')).read_text())['mappings']
  for a in resource.findall('.//attribute[@id="ClosestVertices"]')+resource.findall('.//attribute[@id="NbClosestVertices"]'):
   group=resource.findall('.//attribute[@id="'+a.get('id')+'"]')
   assert len(group)==3
   a.set('value',str(links[group.index(a)]['data' if a.get('id')=='ClosestVertices' else 'count']))
  count+=1
 assert count==15
 xml=stage/'diagnostic.lsx'
 bank.write(xml,encoding='utf-8',xml_declaration=True)
 dest=next(p for p in root.rglob('_merged.lsf') if p.parent.name=='[PAK]_Court')
 subprocess.run(['tools/Packed/Tools/divine.exe','-g','bg3','-a','convert-resource','-s',str(xml),'-d',str(dest)],check=True)
with next(root.glob('Public/*/Stats/Generated/TreasureTable.txt')).open('a',encoding='utf-8') as f:
 f.write('\nnew treasuretable "FK_TestEverySite"\n')
 for table,_,_ in sites.values():
  f.write(f'new subtable "1,1"\nobject category "T_{table}",1,0,0,0,0,0,0,0\n')
script=next(root.glob('Mods/*/ScriptExtender/Lua/BootstrapServer.lua'))
templates={}
for obj in ET.parse(stage/'outfitsCheck.lsx').findall('.//node[@id="GameObjects"]'):
 row={a.get('id'):a.get('value') for a in obj.findall("attribute")}
 templates[row['Stats'][7:]]=row['MapKey']
assert len(templates)==60
rows=[]
for title,(table,_,_) in sites.items():
 ids=','.join('{"'+title+part+'","'+templates[title+part]+'"}' for part in ('','Head','Boots'))
 rows.append('{"'+title+'","'+table+'",{'+ids+'}}')
with script.open('a',encoding='utf-8') as f:
 f.write('\nlocal trialRows={'+','.join(rows)+'}\n')
 f.write(Path('backup/RegaliaQA.lua').read_text(encoding="utf-8"))
