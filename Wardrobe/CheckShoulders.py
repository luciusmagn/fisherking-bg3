"""Sample points on the crown of the shoulder against the finished near mesh."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from model import cache,refs,paths,Shape,Rig,np,json,Path
from Collections import collection
from Yoke import frame,height

def measure(b,mesh,side):
    # Offset 3 mm grid differs from the 5 mm grid used to fit the garments.
    a=height(frame(b,b.r.pos,side),b.r.faces,3,-104)
    z=height(frame(b,mesh.pos,side),mesh.faces,3,-104)
    x,y=np.mgrid[-104:107:3,-104:107:3]
    test=(x>=-38)&(x<=55)&(abs(y)<=49)&(a>0)&(a<122)
    d=np.where(test,z-a,999.)
    i=np.unravel_index(d.argmin(),d.shape)
    return dict(sampleCount=int(test.sum()),minMm=round(float(d[i]*b.sc),2),
                where=[int(x[i]),int(y[i])])

if __name__=='__main__':
    samples=[]
    for f in sorted(refs.glob('*.glb')):
        b=Shape(Rig(f))
        for title in [*paths.values(),*collection]:
            name='FK_'+title+'_'+f.stem
            for level,slot in enumerate((0,2,4,6,7)):
                mesh=Rig(cache/'game'/(name+'.glb'),slot)
                for side in (-1,1):
                    m=measure(b,mesh,side)
                    if m['minMm']<1: print(name,level,side,m,flush=True)
                    samples.append(dict(name=name,level=level,side=side,**m))
    worst=min(samples,key=lambda item:item['minMm'])
    print('Sampled',len(samples),'shoulders, minimum',worst,flush=True)
    assert len(samples)==2940 and all(k['minMm']>0 and k['sampleCount']>300 for k in samples)
    Path('evidence/shoulders.json').write_text(json.dumps(samples,indent=2)+'\n')
