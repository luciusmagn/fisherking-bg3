"""Count explicit base-class options in compiled BG3 dialogues and in Fisherking.
Run from the project directory after extracting DialogsBinary and converting
the contents of tools/dialog/Mods from LSF to LSJ in tools/dialog/compiled/Mods.
"""
import json
from pathlib import Path
from collections import Counter, defaultdict
from statistics import median
import xml.etree.ElementTree as ET
from Voice import base, classes, groups
from Routes import reachable

def value(n,k):
    return n.get(k,{}).get("value")
def uid(n):
    return value(n,'UUID')
def children(n):
    return [uid(c) for x in n.get("children",[]) for c in x.get("child",[])]
def chapter(p):
    return p.split('/')[4]
def census():
    classes_by_name=classes()
    byid={u:c for c,u in classes_by_name.items()}
    assert len(byid)==12
    root=base/'compiled'
    original=set(p.relative_to(base).as_posix() for p in base.glob('Mods/*/Story/DialogsBinary/**/*.lsf'))
    files=sorted(root.glob('Mods/*/Story/DialogsBinary/**/*.lsj'))
    assert original=={p.relative_to(root).with_suffix('.lsf').as_posix() for p in files},(len(original),len(files))
    loc={x.get("contentuid"):x.text or '' for x in ET.parse(base/'English.xml').getroot()}
    def words(n):
        return [loc.get(q['TagText']['handle'],'').strip() for a in n.get('TaggedTexts',[]) for b in a.get("TaggedText",[]) for j in b.get("TagTexts",[]) for q in j.get('TagText',[]) if 'handle' in q.get('TagText',{})]
    rows=[]
    skipped=Counter()
    for path in files:
        raw=path.read_text(encoding="utf-8-sig")
        if not any(t in raw for t in byid):continue
        rel=path.relative_to(root).with_suffix('.lsf').as_posix()
        d=json.loads(raw,strict=False)['save']['regions']['dialog']
        nodes={uid(n):n for n in d['nodes'][0].get('node',[])}
        parents=defaultdict(list)
        for k,n in nodes.items():
            for c in children(n):
                parents[c].append(k)
        def adjacent(ids,forward=True,depth=0):
            if depth>5:return []
            phrases=[]
            for i in ids[:8]:
                if i not in nodes:continue
                a=nodes[i]
                if any(words(a)):
                    phrases.extend(words(a)[:1])
                else:
                    seq=children(a) if forward else parents[i]
                    if forward and 'jumptarget' in a:seq=[value(a,'jumptarget')]
                    phrases.extend(adjacent(seq,forward,depth+1)[:2])
            return list(dict.fromkeys(phrases))[:4]
        roots=[k for k,n in nodes.items() if value(n,'Root')]
        edges={k:children(n) for k,n in nodes.items()}
        jumps={k:(value(n,'jumptarget'),value(n,'jumptargetpoint')) for k,n in nodes.items() if value(n,'jumptarget')}
        required={k:{uid(f) for a in n.get('checkflags',[]) for b in a.get('flaggroup',[]) if value(b,'type')=='Tag'
                     for f in b.get('flag',[]) if uid(f) in byid and value(f,'value')} for k,n in nodes.items()}
        visited={}
        for k,n in nodes.items():
            if value(n,'constructor') not in ('TagQuestion','ActiveRoll'):continue
            flags=[f for a in n.get("checkflags",[]) for b in a.get("flaggroup",[]) if value(b,'type')=='Tag' for f in b.get("flag",[])]
            sources={byid[uid(f)] for f in flags if uid(f) in byid and value(f,'value') and value(f,'paramval')==value(n,'speaker')}
            if not sources:continue
            if not parents[k] or value(n,'Root') or not any(words(n)):
                skipped['root or no parent or no text']+=1
                continue
            for source in sorted(sources):
                if source not in visited:
                    visited[source]=reachable(roots,edges,jumps,required,{classes_by_name[source]})
                if k not in visited[source]:
                    skipped["no single-class path"]+=1
                    continue
                rows.append(dict(scene=rel,option=k,source=source,choice=value(n,'constructor'),text=words(n)[0],skill=value(n,'Skill'),
                    before=adjacent(parents[k],False),after=adjacent(children(n)),eligible=len(flags)==1 and len(words(n))==1 and not value(n,'GroupID') and value(n,'speaker')>=0,
                    parents=parents[k],exits=children(n)))
    (base/'candidates.json').write_text(json.dumps(rows,ensure_ascii=False),encoding='utf-8')
    counts={c:summary([r for r in rows if r['source']==c]) for c in sorted(byid.values())}
    print(len(files),'compiled files',skipped)
    return dict(files=len(files),classes=counts,skipped=dict(skipped))

def summary(rows):
    return dict(choices=len(rows),scenes=len({r['scene'] for r in rows}),lines=len({r['text'] for r in rows}),rolls=sum(r['choice']=='ActiveRoll' for r in rows),chapters=dict(sorted(Counter(chapter(r['scene']) for r in rows).items())))
def show(counts):
    for k,v in sorted(counts.items(),key=lambda x:-x[1]['choices']):print(k,*list(v.values())[:4])
if __name__=='__main__':
    data=census()
    baseline=Path('evidence/vanilla-choices.json')
    saved=json.loads(baseline.read_text('utf-8'))
    data.update({k:saved[k] for k in ('previous','previousSingleClass','build','language')})
    data['method']='Count TagQuestion and ActiveRoll nodes with a parent, English text and a positive base-class check on the speaker. Follow menu links and jumps from conversation roots, excluding routes requiring another base class. Include all quest and roll outcomes. Lines count distinct first English wordings. The earlier build shows its originally reported totals.'
    data['median']={field:median(v[field] for v in data['classes'].values()) for field in ('choices','scenes','lines','rolls')}
    show(dict(data['classes'],Median=data['median'],Previous=data['previousSingleClass'],Fisherking=summary([r for rows in groups().values() for r in rows])))
    baseline.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

