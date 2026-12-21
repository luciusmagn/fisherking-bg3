"""Private, read-only context index from the player's own English installation."""
from pathlib import Path
import json,re,xml.etree.ElementTree as ET
root=Path("tools/dialog")
loc={x.get("contentuid"):x.text or '' for x in ET.parse(root/'English.xml').getroot()}
tags={}
for p in Path("tools/Shared/Public").glob("*/ClassDescriptions/ClassDescriptions.lsx"):
 for c in ET.parse(p).findall('.//node[@id="ClassDescription"]'):
  if c.find("attribute[@id='ParentGuid']") is None:
   for n in c.findall(".//children/node/attribute"):tags[n.get('value')]=c.find('attribute[@id="Name"]').get('value')
def words(n):
 return [loc.get(q['TagText']['handle'],'') for a in n.get('TaggedTexts',[]) for b in a.get("TaggedText",[]) for j in b.get("TagTexts",[]) for q in j.get('TagText',[]) if 'handle' in q.get('TagText',{})]
def uid(n):return n['UUID']['value']
def children(n):return [uid(c) for x in n.get("children",[]) for c in x.get("child",[])]
def kind(n):return n.get("constructor",{}).get("value")
result=[]
for path in sorted(root.glob('Mods/*/Story/Dialogs/**/*.lsj')):
 raw=path.read_text(encoding="utf-8-sig")
 if not any(t in raw for t in tags) and not re.match('TUT_|CRA_|TUT2_',path.stem):continue
 d=json.loads(raw,strict=False)['save']['regions']['dialog']
 group=d['nodes'][0]
 nodes={uid(n):n for n in group.get('node',[])}
 parents={k:[] for k in nodes}
 for k,n in nodes.items():
  for c in children(n):
   if c in nodes:parents[c].append(k)
 def adjacent(ids,forward=True,d=0):
  if d>4:return []
  phrases=[]
  for i in ids[:7]:
   if i not in nodes:continue
   n=nodes[i]
   if words(n):
    phrases.extend(words(n)[:1])
   else:
    seq=children(n) if forward else parents[i]
    if forward and 'jumptarget' in n:seq=[n['jumptarget']['value']]
    phrases.extend(adjacent(seq,forward,d+1)[:2])
  return phrases[:4]
 for k,n in nodes.items():
  if kind(n) not in ('TagQuestion','ActiveRoll','Roll') or not words(n):continue
  flags=[f for a in n.get("checkflags",[]) for b in a.get("flaggroup",[]) if b['type']['value']=='Tag' for f in b.get("flag",[]) if f['value']['value']]
  cls=[tags[uid(f)] for f in flags if uid(f) in tags]
  if not cls and not re.match('TUT_|CRA_',path.stem):continue
  if len(words(n))!=1 or not parents[k]:continue
  result.append([path.relative_to(root).as_posix(),k,','.join(cls),kind(n),words(n)[0],adjacent(parents[k],False),adjacent(children(n)),len(flags),len(parents[k])])
print(len(result))
(root/'index.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf-8')
