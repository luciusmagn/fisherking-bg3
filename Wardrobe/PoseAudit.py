"""Move the sleeve and skin by the same joint rotations and inspect the deltoid.

An offline deformation test. No attempt to model scripted animations, the
cloth solver, gravity, or how the engine masks covered body surfaces.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from model import cache,refs,paths,Shape,Rig,np,json,Path,sys
from Yoke import frame,height
from Collections import collection

def posed(b,r,side,angle):
    p=frame(b,r.pos,side)
    suffix='_L' if side>0 else '_R'
    arm=np.asarray([name.startswith(('Shoulder','Elbow','Wrist')) and suffix in name
                    for name in r.names],dtype=float)
    weight=(arm[r.j]*r.w).sum(1)
    c,s=np.cos(np.deg2rad(angle)),np.sin(np.deg2rad(angle))
    p[:,:2]+=weight[:,None]*(p[:,:2]@np.array([[c-1,s],[-s,c-1]]))
    return height(p,r.faces,4,-104)

def probe(code,titles):
    b=Shape(Rig(refs/(code+'.glb')))
    scenarios={(side,angle):posed(b,b.r,side,angle) for side in (-1,1) for angle in (-44,-22,28)}
    x,z=np.mgrid[-104:105:4,-104:105:4]
    samples=[]
    for title in titles:
        name='FK_'+title+'_'+code
        mesh=Rig(cache/'game'/(name+'.glb'))
        for (side,angle),skin in scenarios.items():
            y=posed(b,mesh,side,angle)
            mask=(x>=-38)&(x<=55)&(abs(z)<=49)&(skin>0)&(skin<122)
            # The Ranks leaves the right arm bare. A projection beyond its
            # cut edge has no fabric hit. Count it separately from penetration.
            uncovered=int((mask&(y==-200.)).sum())
            mask&=y!=-200.
            d=(y-skin)*b.sc
            ix=np.unravel_index(np.argmin(np.where(mask,d,999)),d.shape)
            samples.append(dict(name=name,side=side,degrees=angle,points=int(mask.sum()),
                minMm=round(float(d[ix]),2),inside=int((mask&(d<0)).sum()),uncovered=uncovered,
                where=[int(x[ix]),int(z[ix])]))
    return samples

if __name__=='__main__':
    rows=[]
    titles=[*paths.values(),*collection] if '--all' in sys.argv else list(paths.values())
    for f in sorted(refs.glob('*.glb')):
        rows.extend(probe(f.stem,titles))
    for t in titles:
        values=[e for e in rows if e['name'].startswith('FK_'+t+'_')]
        print(t,len(values),sum(v['inside']>0 for v in values),min(values,key=lambda v:v['minMm']))
    out='poses-all' if '--all' in sys.argv else 'poses'
    Path('evidence/'+out+'.json').write_text(json.dumps(rows,indent=2)+'\n')
    unexpected=[r for r in rows if r['inside'] or (r['uncovered'] and
                not (r['name'].startswith('FK_Ranks_') and r['side']==-1 and r['degrees']==28))]
    assert not unexpected,unexpected[:8]
