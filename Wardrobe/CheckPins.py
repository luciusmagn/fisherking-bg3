from model import cache,refs,Rig,unit,np,paths
from Collections import collection
from Yoke import height
def inspect_crown(r):
    # The Noble has a single three-point crown, no cup or wheat.
    tile=(r.uv*4).astype(int)@[1,4]
    scale=(r.bones['Neck_M'][1]-r.bones['Root_M'][1])/.59
    pins=(tile==12)&(abs(r.pos[:,0])<.19*scale)&(r.pos[:,1]>r.bones['Root_M'][1]+.37*scale)
    ids=np.flatnonzero(pins)
    assert len(ids)>600 and r.pos[ids,0].max()<0
    assert np.all(r.j[ids]==r.j[ids[0]]) and np.allclose(r.w[ids],r.w[ids[0]])
    p=(r.pos-r.pos[ids].mean(0))[:,[0,2,1]]*np.array([1000,-1000,1000])/scale
    pin=r.faces[pins[r.faces[:,0]]]
    cloth=r.faces[(~pins[r.faces[:,0]])&(tile[r.faces[:,0]]!=7)]
    a=height(p,pin,1);b=height(p,cloth,1)
    ok=a>-50
    assert np.count_nonzero(ok)>160
    return round(float((a[ok]<b[ok]).mean()*100),1)

def inspect_pin(r):
    indices,=np.where((abs(r.uv*4-[.035+.93*.22,3+.965-.93*.25])<1.e-5).all(1))
    if len(indices)!=4:return None
    start=indices[0]
    end=indices[-1]+17*25
    cup=r.pos[start:start+41*43].reshape(43,41,3)
    front=unit(cup[26,0]-cup[26,20])
    right=unit(cup[26,10]-cup[26,30])
    up=np.cross(right,front)
    origin=cup[26].mean(0)
    p=(r.pos-origin)@np.column_stack([right,front,up])*1000
    pin=r.faces[(r.faces[:,0]>=start)&(r.faces[:,0]<end)]
    shirt=r.faces[(r.faces[:,0]<start)|(r.faces[:,0]>=end+26)]
    # Only scan the neighbourhood of the clasp.
    ok=(abs(p[:,0])<=40)&(abs(p[:,2])<=55)
    shirt=shirt[np.any(ok[shirt],1)]
    a=height(p,pin,1,-35);b=height(p,shirt,1,-35)
    mask=a>-50
    assert np.all(r.j[start:end]==r.j[start]) and np.allclose(r.w[start:end],r.w[start])
    return round(float((a[mask]-b[mask]<0).mean()*100),1)
if __name__=='__main__':
    from Woven import uv
    for title in [*paths.values(),*collection]:
        fits={}
        for f in sorted(refs.glob("*.glb")):
            mesh=Rig(cache/"game"/('FK_'+title+'_'+f.stem+'.glb'))
            result=inspect_crown(mesh) if title=='TatteredNoble' else inspect_pin(mesh)
            if title in paths.values():
                assert result is None
                u,v,w,h=uv['ocher']
                q=(mesh.uv*4-[3.035,3.965])/[.93,-.93]
                ids=np.flatnonzero(np.all((q>=[u-1e-4,v-1e-4])&(q<=[u+w+.0001,v+h+.0001]),1))
                assert len(ids)>100 and mesh.pos[ids,0].min()>0,(title,f)
                fits[f.stem]=0
                continue
            if title=='HighJustice':
                assert result is None
                fits[f.stem]=0
                continue
            if result!=None:fits[f.stem]=result
        print(title,len(fits),max(fits.values(),default=0),{k:v for k,v in fits.items() if v>3.5},flush=True)
        assert len(fits)==14 and not any(fits.values()),(title,fits)
