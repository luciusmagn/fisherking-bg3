"""Compare the tucked lining with the front of the sash in pattern space."""
import json
from pathlib import Path
from model import cache,refs,np
from Yoke import height

def inspect(g):
    p=np.asarray(g.p,dtype=float)[:,[0,2,1]]
    p[:,0]*=410/g.s
    p[:,1]*=-1000/g.s
    p[:,2]=((p[:,2]-g.b.y)/g.b.h-.195)*800
    f=np.asarray(g.f)
    def sample(indexes):
        test=np.zeros(len(p),bool)
        for i,j in indexes:test[i:j]=True
        return height(p,f[test[f[:,0]]],1,-105)
    lining=sample(g.tucked)
    belt=sample([g.band_range])
    x,y=np.mgrid[-105:106,-105:106]
    zone=(abs(x)<.79*g.b.width*410/g.s)&(abs(y)<=17)&(lining>0)&(belt>0)
    assert zone.any(),g.name
    gap=(belt-lining)*g.s
    return dict(name=g.name,points=int(zone.sum()),inside=int((zone&(gap<0)).sum()),
                minMm=round(float(gap[zone].min()),2))

if __name__=='__main__':
    from Collections import lines
    names=lines['Court']+lines['Road'][2:]
    records=[]
    for path in sorted(refs.glob('*.glb')):
        for title in names:
            name='FK_'+title+'_'+path.stem
            info=json.loads((cache/'patterns'/(name+'.json')).read_text())
            if 'waist' not in info:
                # An outfit cut to its own sheet may have no sash over a tucked shirt.
                from Cuts import cuts
                assert title in cuts,name
                records.append(dict(name=name,points=0,inside=0,none=True))
                continue
            row=info['waist']
            assert row['name']==name
            records.append(row)
    worst=min((r for r in records if 'minMm' in r),key=lambda r:r['minMm'])
    print(len(records),sum(r['points'] for r in records),worst)
    assert len(records)==112 and all(not r['inside'] for r in records)
    Path('evidence/waists.json').write_text(json.dumps(records,indent=2)+'\n')
