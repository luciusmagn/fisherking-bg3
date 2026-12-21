"""Recheck the 14 fits after reshaping either of the two new mantles."""
from CheckShoulders import Shape,Rig,cache,refs,measure
from FitAudit import check_seams
from PoseAudit import probe
import json,sys
style=sys.argv[1] if len(sys.argv)>1 else 'ThornGuard'
assert style in ('ThornGuard','TatteredNoble')
prefix='FK_'+style+'_'
from pathlib import Path
changes={'poses-all':[],'fitting':[],'shoulders':[]}
for f in sorted(refs.glob("*.glb")):
    b=Shape(Rig(f))
    name=prefix+f.stem
    path=cache/'game'/(name+'.glb')
    changes['poses-all'].extend(probe(f.stem,[style]))
    for level,slot in enumerate((0,2,4,6,7)):
        changes['fitting'].append(check_seams(path,level))
        mesh=Rig(path,slot)
        for side in (-1,1):
            changes['shoulders'].append(dict(name=name,level=level,side=side,**measure(b,mesh,side)))
assert all(r['minMm']>0 and not r['inside'] and not r['uncovered'] for r in changes['poses-all'])
assert all(r['minMm']>0 for r in changes['shoulders'])
for key,rows in changes.items():
    p=Path('evidence/'+key+'.json')
    data=json.loads(p.read_text())
    target=data['collar_tests'] if key=='fitting' else data
    res=[r for r in target if not r['name'].startswith(prefix)]+rows
    assert len(res)==len(target)
    target[:]=res
    print(key,len(rows),min(r.get('minMm',999) for r in rows))
    p.write_text(json.dumps(data,indent=2)+'\n')
