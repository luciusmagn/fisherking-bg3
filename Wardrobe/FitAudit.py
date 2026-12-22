"""Inspect the collar seams. Measure section changes against a previous extracted build."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from model import *
from Collections import collection
from Tailor import cut
from concurrent.futures import ThreadPoolExecutor
import subprocess,hashlib
os.environ['DOTNET_ROOT']=str(Path('tools/dotnet').resolve())
def check_seams(file,level=0):
    title,code=file.stem[3:].split('_',1)
    if title in collection:info=json.loads((cache/'patterns'/(file.stem+'.json')).read_text())
    else:info=json.loads((cache/(code+'.json')).read_text())[next(k for k in paths if paths[k]==title)]
    if 'open' in info:
        # No band stands round an open neck. Look for hidden skin in the opening instead.
        from CheckNeck import inspect
        report=inspect(file,level,info['open'])
        # The two farthest copies are a few pixels tall: a stray vertex there is under one pixel.
        assert report['exposed']<=(0,0,0,2,2)[level],report
        return report
    b=Rig(file,(0,2,4,6,7)[level])
    if not level:
        start,n,m=info['band']
    else:
        n,m=[(44,6),(32,5),(21,4),(14,3)][level-1]
        # Locate both continuous seams in the reduction by their coincidence
        # with the lower edges of the shell and lining.
        p=b.pos
        skip=(2*(m+1)+2)*(n+1)
        same=np.all(abs(p[skip:]-p[:-skip])<1e-6,1)
        runs=np.flatnonzero(same & ~np.r_[False,same[:-1]])
        options=[int(i) for i in runs if same[i:i+n+1].all() and
                 np.allclose(p[i+(m+1)*(n+1):i+(m+2)*(n+1)],p[i+skip+n+1:i+skip+2*(n+1)],atol=1.e-6)]
        assert len(options)==1,(file,level,options)
        start=options[0]
    size=(n+1)*(m+1)
    outer,inner=[b.pos[start+i*size:start+(i+1)*size].reshape(m+1,n+1,3) for i in [0,1]]
    segments=2 if level else 4
    strips=2 if level else 3
    under=start+2*size+segments*(n+1)
    rim=b.pos[start+2*size:under].reshape(segments,n+1,3)
    lower=b.pos[under:under+(2+2*strips)*(n+1)].reshape(2+2*strips,n+1,3)
    assert np.allclose(lower[0],outer[0]) and np.allclose(lower[1],inner[0]),file
    assert np.allclose(lower[2],inner[0]) and np.allclose(lower[2+strips],inner[0]),file
    assert np.all(lower[1+strips,:,1]<inner[0,:,1]) and np.all(lower[-1,:,1]<inner[0,:,1]),file
    assert np.allclose(rim[0],outer[-1],atol=1.e-6) and np.allclose(rim[-1],inner[-1],atol=1.e-6),file
    assert np.allclose(outer[:,0],outer[:,-1],atol=1.e-6) and np.allclose(inner[:,0],inner[:,-1],atol=1.e-6)
    thickness=np.linalg.norm(outer[-1]-inner[-1],axis=1)
    assert thickness.min()>.0026 and thickness.max()<.0051,file
    # At every radial segment, check the exported triangles really face inward
    # on the lining and outward on the shell. Identical vertex order fails.
    uv=b.faces
    for i,arr in enumerate((outer,inner)):
        lo=start+i*size
        sel=uv[(uv[:,0]>=lo)&(uv[:,0]<lo+size)]
        assert len(sel)==2*n*m
        a,p,q=b.pos[sel].transpose(1,0,2)
        normal=np.cross(p-a,q-a)
        radial=(outer-inner).reshape(-1,3)[sel[:,0]-lo]
        assert np.all((normal*radial).sum(1)*(1-2*i)>0),file
    return dict(name=file.stem,level=level,opening_mm=round(float(np.ptp(inner[-1,:,0]))*1000,1),
                rim_mm=round(float(np.mean(thickness))*1000,2))
def old_glb(path):
    folder=cache/'before-fit'
    folder.mkdir(exist_ok=True)
    file=folder/(path.stem+'.glb')
    if not file.exists() or path.stat().st_mtime>file.stat().st_mtime:
        subprocess.run(['tools/Packed/Tools/divine.exe','-g','bg3','-a','convert-model','-s',str(path.resolve()),'-d',str(file.resolve())],check=True,stdout=subprocess.DEVNULL)
    return file
def section(file):
    r=Rig(file)
    root=r.bones['Root_M'][1]
    h=r.bones['Neck_M'][1]-root
    sh=r.bones['Shoulder_L']
    pts=r.pos
    # Under the arms, perpendicular to the spine. Restrict X to the central
    # 80% of shoulder span to exclude elbows, buckles and side seams.
    mid=cut(pts[r.faces],root+.545*h)
    depth=np.ptp(mid[abs(mid[:,0])<.8*sh[0],1])
    neck=cut(pts[r.faces],root+1.005*h)
    width=np.ptp(neck[:,0]) if len(neck) else 0
    d=unit(r.bones['Wrist_L']-sh)
    out=-unit(np.cross(d,[0,0,1]))
    local=(pts-sh)@np.column_stack([out,d,np.cross(out,d)])
    # This tilted plane also cuts the skirt. Retain the section on the arm
    # side of the armpit gap, including the overlapped shoulder guards.
    arm=cut(local[r.faces],.324*np.linalg.norm(r.bones['Wrist_L']-sh))
    x=np.sort(arm[:,0])
    split=np.where((np.diff(x)>.032)&(x[:-1]<-.1))[0]
    if len(split):arm=arm[arm[:,0]>=x[split[-1]+1]]
    sleeve=0 if not len(arm) else np.sqrt(np.prod(np.ptp(arm,axis=0)))
    return np.round(np.array([width,depth,sleeve])*1000,1)
if __name__=='__main__':
    base=Path(sys.argv[1]) if len(sys.argv)>1 else None
    if base:
        original=next(base.rglob('FK_Ferryman_HUM_F.GR2')).parent
        previous=[original/('FK_'+name+'_'+f.stem+'.GR2') for f in sorted(refs.glob('*.glb')) for name in paths.values()]
        with ThreadPoolExecutor(3) as pool:list(pool.map(old_glb,previous))
        if '--prepare' in sys.argv:sys.exit(0)
    files=[f for f in (cache/'game').glob('FK_*.glb') if f.stem[3:].split('_',1)[0] in (*paths.values(),*collection)]
    assert len(files)==294
    results=[check_seams(f,k) for f in sorted(files) for k in range(5)]
    print('Lined neck openings checked',len(results))
    delta={}
    if base:
        for name in paths.values():
            before=[];after=[]
            for old in previous:
                if not old.stem.startswith('FK_'+name+'_'):continue
                before.append(section(old_glb(old)))
                after.append(section(cache/'game'/(old.stem+'.glb')))
            a=np.array(before);b=np.array(after)
            assert len(a)==14 and (a>0).all() and (b>0).all(),(name,a,b)
            change=np.round(np.median((b/a-1)*100,axis=0),1)
            print(name,'median % difference',change)
            delta[name]=dict(median_difference_percent=change.tolist(),before_mm=a.tolist(),after_mm=b.tolist())
    report=dict(collar_tests=results,comparison=delta,columns=['neck width at 1.005','torso depth at 0.545','geometric mean of sleeve diameters at 0.324'],bodies=sorted(f.stem for f in refs.glob('*.glb')))
    Path('evidence/fitting.json').write_text(json.dumps(report,indent=2)+'\n')
