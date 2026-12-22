"""Compare shoulder warp spacing in the exported Ferryman meshes with equal-height UVs."""
from model import Garment, Shape, Rig, cache, refs, np, Path, json

def measure(path):
    body=Shape(Rig(path))
    cut=Garment(body,'Wayfarer',path.stem)
    cut.decorate()
    if getattr(cut,'own_cut',False):
        # Cut to its own sheet, the Ferryman has no warped shoulder panels to compare.
        return
    garment=Rig(cache/'game'/(cut.name+'.glb'))
    assert len(garment.pos)==len(cut.p)
    assert len(cut.shoulder_panels)==2
    for label,(idx,m,n) in zip(('tunic','yoke'),cut.shoulder_panels):
        rows=slice(idx,idx+(m+1)*(n+1))
        p=garment.pos[rows].reshape(m+1,n+1,3)
        v=garment.uv[rows,1].reshape(m+1,n+1)
        assert np.allclose(v[:,0],v[:,-1]) and (np.diff(v,axis=0)<0).all()
        lengths=np.linalg.norm(np.diff(p,axis=0),axis=-1)
        physical=lengths/lengths.sum(axis=0)
        mapped=np.diff(v,axis=0)/(v[-1]-v[0])
        side=np.abs(np.sin(np.linspace(-np.pi,np.pi,n+1)))>.80
        def p95(stretch):
            return round(float(np.percentile(stretch[-max(2,round(m*.17)):,side],95)),3)
        old,new=p95(physical*m),p95(physical/mapped)
        assert new<old,(path.stem,old,new)
        yield dict(body=path.stem,panel=label,oldP95=old,newP95=new)

if __name__=='__main__':
    data=[row for path in sorted(refs.glob('*.glb')) for row in measure(path)]
    assert len(data) in (0,28)
    Path('evidence/weave.json').write_text(json.dumps(data,indent=2)+'\n')
    for key in ('oldP95','newP95'):
        print(key,'min, median, max',np.percentile([row[key] for row in data],[0,50,100]))
