"""Rebake just the revised head pieces, preserving all other item meshes."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from Finery import *
from model import cache
os.environ['DOTNET_ROOT']=str(Path('tools/dotnet').resolve())

def fit(code):
    b=Shape(Rig(refs/(code+'.glb')))
    dest=cache/'equipment'
    meta=dest/(code+'.json')
    pieces=json.loads(meta.read_text())
    for name in (['Enthraller'] if '--veil' in sys.argv else ['Enthraller','Wayfarer','May','Hedgewalker','MayRevel']):
        starter=name in paths
        g=(Head if starter else Crown)(b,name,code)
        g.decorate()
        result=g.save()
        export(g,cloth=False)
        src=dest/(g.name+'.glb')
        levels=[len(Rig(src,j).faces) for j in range(5)]
        assert all(a>b for a,b in zip(levels,levels[1:])),(name,levels)
        if '--draft' in sys.argv:continue
        file=src.with_suffix('.GR2')
        subprocess.run(['tools/Packed/Tools/divine.exe','-g','bg3','-a','convert-model','-s',str(src.resolve()),'-d',str(file.resolve())],check=True,stdout=subprocess.DEVNULL)
        if starter:pieces[g.name]=result
        else:(cache/'patterns'/(g.name+'.json')).write_text(json.dumps(result))
    if '--draft' not in sys.argv:meta.write_text(json.dumps(pieces,indent=2))
    print(code,flush=True)

if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(fit,sorted(p.stem for p in refs.glob('*.glb'))))
