"""Project the back of each coat and its hanging panel on the same grid."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from model import cache,refs,Shape,Rig,np,json,sys,Path
from Collections import collection
from Yoke import height

def own(title):
    """Whether this outfit is cut to its own sheet, and so wears only what its sheet shows."""
    from Cuts import cuts
    return title in cuts

def inspect(body,mesh,title,level):
    channel=mesh.colors[:,2]
    cloth=channel==2
    if not cloth.any():
        # An outfit cut to its own sheet wears what the sheet shows, and that
        # may be nothing from the shoulders at all.
        assert own(title),title
        return dict(points=0,inside=0,none=True)
    assert np.all(np.ptp(channel[mesh.faces],axis=1)==0)
    if title=='LastWord' and not own(title):
        # Two hip panels and two cut edges. Detect any faces crossing the
        # midline or spanning both tails, including a simulation proxy.
        fs=mesh.faces[cloth[mesh.faces[:,0]]]
        x=mesh.pos[fs,0]
        assert ((x>0).all(1)|(x<0).all(1)).all()
        assert min((x>0).sum(),(x<0).sum())>0
        return dict(tails=2)
    # Horizontal spacing 3 mm in pattern space. Sample only the back below
    # the collar and above the waist, leaving the sleeve folds outside.
    p=mesh.pos[:,[0,2,1]].astype(float)
    p[:,0]/=.003*body.sc
    p[:,1]*=1000/body.sc
    p[:,2]=(p[:,2]-body.y)/body.h*250-110
    f=mesh.faces
    # Channel 3 marks what an outfit wears over its mantle. The mantle is
    # compared with the coat beneath it.
    over=channel==3
    coat=height(p,f[~(cloth|over)[f[:,0]]],1,-105)
    panel=height(p,f[cloth[f[:,0]]],1,-105)
    x,y=np.mgrid[-105:106,-105:106]
    xy=(abs(x)*.003*body.sc<body.width*.79)&(y>=-49)&(y<=79)
    overlap=xy&(coat>0)&(panel>0)
    if not overlap.any():
        # Its own cut may hang the cloth over one shoulder or down one side,
        # clear of the middle of the back where this looks.
        assert own(title),title
        return dict(points=0,inside=0,none=True)
    gap=(panel-coat)*body.sc
    i=np.unravel_index(np.argmin(np.where(overlap,gap,999)),gap.shape)
    return dict(points=int(overlap.sum()),inside=int((overlap&(gap<0)).sum()),
                minMm=round(float(gap[i]),2),at=[int(x[i]),int(y[i])])

if __name__=='__main__':
    rows=[]
    all_fits=sorted(refs.glob('*.glb'))
    codes=set(sys.argv[1:])
    for ref in all_fits:
        if codes and ref.stem not in codes:continue
        b=Shape(Rig(ref))
        for title in collection:
            path=cache/'game'/('FK_'+title+'_'+ref.stem+'.glb')
            for level,slot in enumerate((0,2,4,6,7)):
                data=inspect(b,Rig(path,slot),title,level)
                if 'tails' in data and level<3:
                    inspect(b,Rig(path,slot+1),title,level)
                rows.append(dict(name=path.stem,level=level,**data))
        checks=[t for t in rows if t['name'].endswith('_'+ref.stem) and 'inside' in t]
        print(ref.stem,'tested',len(checks),'intersections',sum(t['inside'] for t in checks),flush=True)
    for title in collection:
        tests=[r for r in rows if r['name'].startswith('FK_'+title+'_') and 'minMm' in r]
        if tests:print(title,sum(r['inside'] for r in tests),min(tests,key=lambda r:r['minMm']))
    if not codes:
        assert len(rows)==1120
        Path('evidence/mantles.json').write_text(json.dumps(rows,indent=2)+'\n')
        print(len(rows),'checks,',sum(r.get('points',0) for r in rows),'overlaps,',
              sum(r.get('inside',0) for r in rows),'intersections')
        assert not any(r.get('inside') for r in rows)

