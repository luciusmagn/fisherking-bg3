"""Bake and convert fittings. Run with --accessories or --body, optionally --all, --force."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from Finery import *
from Collections import mannequin
os.environ['DOTNET_ROOT']=str(Path('tools/dotnet').resolve())
def build(job):
    title,code=job
    b=Shape(Rig(refs/(code+'.glb')))
    if '--body' in sys.argv:
        from Vestments import Robe
        pieces=[Robe]
    else:pieces=[Sabatons] if '--boots' in sys.argv else [Hose,Sabatons,Crown]
    if title=='TatteredNoble':
        from Noble import Traveller, Hood, Buskins, Slops
        pieces=[Traveller] if '--body' in sys.argv else [Buskins] if '--boots' in sys.argv else [Slops,Buskins,Hood]
    sizes=[]
    for cls in pieces:
        g=cls(b,title,code)
        cloth=not g.kind
        meta=cache/'patterns'/(g.name+'.json')
        dest=cache if cloth else cache/'equipment'
        file=dest/(g.name+'.GR2')
        if meta.exists() and file.exists() and '--force' not in sys.argv:
            sizes.append(json.loads(meta.read_text())['faces'])
            continue
        g.decorate()
        result=g.save()
        if hasattr(g,'tucked'):
            from CheckSash import inspect
            result['waist']=inspect(g)
        sizes.append(result['faces'])
        export(g,cloth=cloth)
        source=cache/('game' if cloth else 'equipment')/(g.name+'.glb')
        levels=[len(Rig(source,j).faces) for j in ((0,2,4,6,7) if cloth else range(5))]
        assert all(a>b for a,b in zip(levels,levels[1:])),(g.name,levels)
        subprocess.run(['tools/Packed/Tools/divine.exe','-g','bg3','-a','convert-model','-s',str(source.resolve()),'-d',str(file.resolve())],check=True,stdout=subprocess.DEVNULL)
        if cloth:link_cloth(file)
        meta.write_text(json.dumps(result))
    return f'{title} {code} {sizes}'
if __name__=='__main__':
    assert ('--body' in sys.argv)!=('--accessories' in sys.argv)
    (cache/'patterns').mkdir(exist_ok=True)
    titles=[t for t in collection if t in sys.argv] or list(collection)
    jobs=[(t,mannequin.get(t,mannequin[collection[t][0]])) for t in titles]
    if '--all' in sys.argv:
        jobs.extend((t,k.stem) for k in sorted(refs.glob('*.glb')) for t in titles if (t,k.stem) not in jobs)
    if '--fit' in sys.argv:
        jobs=[(title,sys.argv[sys.argv.index('--fit')+1]) for title in titles]
    bad=[]
    with ProcessPoolExecutor(max_workers=7) as pool:
        running={pool.submit(build,j):j for j in jobs}
        for f in as_completed(running):
            try:print(f.result(),flush=True)
            except Exception as e:
                if not bad:
                    import traceback
                    traceback.print_exception(e)
                bad.append((running[f],str(e)))
                print('FAILED',running[f],str(e),flush=True)
    if bad:raise RuntimeError(bad[:5])
    print('Finished',len(jobs),flush=True)
