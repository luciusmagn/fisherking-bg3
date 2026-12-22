"""Rebuild only upper garments. Accessories and trousers remain byte-identical."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from model import *
from Vestments import Robe
from Collections import collection,mannequin
from Distance import export
from Cloth import export as link
from concurrent.futures import ProcessPoolExecutor,as_completed
import subprocess
os.environ['DOTNET_ROOT']=str(Path('tools/dotnet').resolve())
def build(job):
    title,code=job
    if '--draft' in sys.argv and '--isolate' in sys.argv:
        # A fitting sketch must not overwrite the source of the active GR2.
        import model
        model.cache=cache/'sketch'
        model.cache.mkdir(exist_ok=True)
    b=Shape(Rig(refs/(code+'.glb')))
    if title in paths:
        g=Garment(b,title,code)
    elif title=='TatteredNoble':
        from Noble import Traveller
        g=Traveller(b,title,code)
    else:g=Robe(b,title,code)
    g.decorate()
    assert len(g.neck_rows)==(0 if hasattr(g,'open_neck') else 1)
    result=g.save()
    if hasattr(g,'tucked'):
        from CheckSash import inspect
        result['waist']=inspect(g)
        if '--draft' in sys.argv:print(result['waist'],flush=True)
    if hasattr(g,'open_neck'):result['open']=g.open_neck
    else:
        start,n,m=g.neck_rows[0]
        result['band']=[start,n,m]
    if '--draft' not in sys.argv:
        export(g)
        temp=cache/'game'/(g.name+'.glb')
        dest=cache/(g.name+'.GR2')
        subprocess.run(['tools/Packed/Tools/divine.exe','-g','bg3','-a','convert-model','-s',str(temp.resolve()),'-d',str(dest.resolve())],check=True,stdout=subprocess.DEVNULL)
        link(dest)
        if title in collection:(cache/'patterns'/(g.name+'.json')).write_text(json.dumps(result))
    return title,code,result

if __name__=='__main__':
    titles=[*paths,*collection]
    requested=[k for k in titles if k in sys.argv]
    if requested:titles=requested
    samples=[(k,mannequin.get(k) or mannequin[collection[k][0]]) for k in titles]
    jobs=samples if '--draft' in sys.argv else samples+[(k,f.stem) for f in sorted(refs.glob('*.glb')) for k in titles if (k,f.stem) not in samples]
    if '--fit' in sys.argv:jobs=[(k,c) for c in sys.argv[sys.argv.index('--fit')+1].split(',') for k in titles]
    metadata={}
    with ProcessPoolExecutor(max_workers=7) as workers:
        queue={workers.submit(build,job):job for job in jobs}
        for f in as_completed(queue):
            title,code,info=f.result()
            if title in paths:metadata.setdefault(code,{})[title]=info
            print(title,code,info['faces'],flush=True)
    if '--draft' not in sys.argv:
        for code,data in metadata.items():
            prior=cache/(code+'.json')
            old=json.loads(prior.read_text()) if prior.exists() else {}
            prior.write_text(json.dumps({**old,**data},indent=2))
    print("Completed",len(jobs),flush=True)
