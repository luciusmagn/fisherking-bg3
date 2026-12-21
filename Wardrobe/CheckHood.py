"""Compare the lining of the hood to neutral skull, ear and brow profiles."""
from model import *
from Yoke import height
from Noble import Hood,limits
from scipy.ndimage import map_coordinates

def check(code):
    b=Shape(Rig(refs/(code+'.glb')))
    files=[f for f in (refs.parent/'measure').glob('*_NKD_Head_*.glb') if f.name.split('_NKD')[0].replace('ELF','HUM')==code]
    points=[]
    for f in files:
        r=Rig(f)
        points.append(r.pos-[0,r.bones['Head_M'][1],0])
    points=np.vstack(points)*1000
    points=points[points[:,1]>-32]
    results=[]
    for level in range(5):
        g=Hood(b,'TatteredNoble',code,level)
        if '--pattern' in sys.argv:
            g.decorate()
            p,f=np.array(g.p),np.array(g.f)
        else:
            r=Rig(cache/'equipment'/('FK_TatteredNobleHead_'+code+'.glb'),level)
            p,f=r.pos,r.faces
        n=max(12,2*round(42*g.rate));m=max(7,round(46*g.rate))
        p=(p-[0,b.r.bones['Head_M'][1],0])*1000
        # The second grid is the inner lining. Look up the inside of the
        # arch along Y, then check the side falls along X and nape along Z.
        tri=f[2*m*n:4*m*n]
        gaps=[]
        for axis,sign in ((1,1),(0,1),(0,-1),(2,1)):
            def xyz(v):
                q=v[:,[(axis+1)%3,axis,(axis+2)%3]].copy()
                q[:,1]*=sign
                q[:,[0,2]]=(q[:,[0,2]]-[(-45 if axis==1 else 40 if axis==0 else 0),(-45 if axis==0 else 40 if axis==2 else 0)])/2
                return q
            shell=height(xyz(p),tri,1)
            q=xyz(points)
            surface=map_coordinates(shell,q[:,[0,2]].T+105,order=1,cval=-200)
            # Ignore open air in front of the brim and outside the footprint.
            ok=(surface>0)&(q[:,1]>0)
            if axis==0:ok&=(points[:,2]>-limits[code][-1]+15)
            # Skip sample footprints straddling a projected edge.
            valid=map_coordinates((shell>-199).astype(float),q[:,[0,2]].T+105,order=1,cval=0)
            ok&=(valid>.9999)
            gap=surface[ok]-q[ok,1]
            if '--detail' in sys.argv and gap.min()<0:
                print(level,axis,sign,points[ok][gap.argmin()].astype(int),round(gap.min(),1))
            gaps.append(round(float(gap.min()),1))
        results.append(gaps)
    return len(files),np.min(results,axis=0)
if __name__=='__main__':
    total=0;bad=0
    for code in limits:
        count,gaps=check(code)
        print(code,count,gaps,flush=True)
        total+=count
        if min(gaps)<0:bad+=1
    print(total,'heads on',len(limits),'fittings,',bad,'require inspection')
    assert not bad
