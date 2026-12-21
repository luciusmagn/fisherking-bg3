"""Re-import every GR2 shipped in the PAK with Divine and check the fitted geometry."""
import concurrent.futures, os, subprocess, tempfile
from model import Rig, Path, np, cache, refs, paths, json
from Cloth import describe
from Collections import collection
import sys, hashlib

def check(file):
    name,code=file.stem[3:].split('_',1)
    title=next(v for v in [*paths.values(),*collection] if name.startswith(v))
    part=name[len(title):] or 'Body'
    assert part in ('Body','Legs','Boots','Head'),file
    order=(0,2,4,6,7) if part=='Body' else range(5)
    source_dir=cache/('game' if part=='Body' else 'equipment')
    with tempfile.TemporaryDirectory() as work:
        result=Path(work)/'check.glb'
        subprocess.run([str(divine),'-g','bg3','-a','convert-model','-s',str(file.resolve()),'-d',str(result)],
            check=True,stdout=subprocess.DEVNULL)
        visuals=[Rig(result,i) for i in order]
        mesh=visuals[0]
        if part=='Body':
            simulation=describe(result)
            written=json.loads((source_dir/(file.stem+'.json')).read_text(encoding="utf-8"))
            assert written.pop('sha256')==hashlib.sha256(file.read_bytes()).hexdigest() and written==simulation,file
        else:
            simulation={'triangles':[len(rig.faces) for rig in visuals],'mappings':[]}
            assert all(a>b for a,b in zip(simulation['triangles'],simulation['triangles'][1:])),file
    m=mesh.doc['meshes'][0]
    assert m['name']==file.stem+'_Mesh',file
    assert mesh.doc['scenes'][0]['extensions']['EXT_lslib_profile']['ModelName']=='Dummy_Root',file
    assert len(mesh.doc['meshes'])==(8 if part=='Body' else 5) and m['extensions']['EXT_lslib_profile']['LOD']==0,file
    assert np.isfinite(mesh.pos).all() and np.isfinite(mesh.bind).all(),file
    path=next((k for k,v in paths.items() if v==title),title)
    if title in collection:expected=json.loads((cache/'patterns'/(file.stem+'.json')).read_text())
    elif part=='Body':expected=json.loads((cache/(code+'.json')).read_text())[path]
    else:expected=json.loads((source_dir/(code+'.json')).read_text())[file.stem]
    assert mesh.doc['accessors'][m['primitives'][0]['indices']]['count']==expected['faces']*3,file
    assert np.allclose(mesh.pos.max(axis=0),expected['high'],atol=.001),file
    assert np.allclose(mesh.pos.min(axis=0),expected['low'],atol=.001),file
    # Check where the triangles sit on the outfit's sheet in the converted
    # asset. Counting them per sixteenth of the sheet tolerates vertex
    # reordering. Half-precision UV coordinates in GR2 can carry a triangle
    # that straddles a boundary into the neighbouring count.
    def regions(rig):
        assert np.isfinite(rig.uv).all() and rig.uv.min()>=0 and rig.uv.max()<=1,file
        centre=np.minimum((rig.uv[rig.faces].mean(axis=1)*4).astype(int),3)
        return np.bincount(centre@[1,4],minlength=16)
    def agree(a,b):
        return a.sum()==b.sum() and np.abs(a-b).sum()<=max(8,a.sum()//250)
    region_counts=regions(mesh)
    assert agree(region_counts,regions(Rig(cache/(file.stem+'.glb')))),file
    # Check the distance meshes too. Every level has different topology,
    # so compare each one with its own pre-conversion source.
    for level,(rig,index) in enumerate(zip(visuals,order)):
        from Distance import distances
        source=Rig(source_dir/(file.stem+'.glb'),index)
        obj=rig.doc['meshes'][index]
        profile=obj['extensions']['EXT_lslib_profile']
        assert profile['LOD']==level and profile['LODDistance']==distances[level] and profile['ExportOrder']==index,file
        assert obj['name']==file.stem+'_Mesh'+('_LOD'+str(level) if level else ''),file
        if part=='Head':
            assert profile['Rigid'] and rig.names[0]=='Head_M' and len(rig.names)==7,(file,level,rig.names)
            assert set(rig.major)=={'Head_M'} and np.allclose(rig.w.max(axis=1),1),file
        if part=='Boots':
            # A foot must never move a buckle on the other boot.
            side=np.array([1 if '_L' in n else -1 if '_R' in n else 0 for n in rig.names])
            weighted=side[rig.j]*(rig.w>0)
            assert not ((weighted.min(1)<0)&(weighted.max(1)>0)).any(),(file,level)
            dominant=side[rig.j[np.arange(len(rig.j)),rig.w.argmax(1)]]
            assert set(dominant)=={-1,1} and not np.ptp(dominant[rig.faces],axis=1).any(),(file,level)
        if part=='Legs':
            assert set(rig.colors[:,1])=={0,20},file
            assert not np.ptp(rig.colors[rig.faces,1],axis=1).any(),(file,level,'mixed boot cut')
            knee=rig.bones['Knee_L'][1]
            assert .55*knee < rig.pos[rig.colors[:,1]==20,1].max() < .76*knee,(file,level)
            assert .49*knee < rig.pos[rig.colors[:,1]==0,1].min() < .76*knee,(file,level)
        assert rig.j.max()<len(rig.names) and np.allclose(rig.w.sum(axis=1),1,atol=.01),(file,level)
        assert agree(regions(rig),regions(source)),(file,level)
        for bound in (np.min,np.max):
            assert np.allclose(bound(rig.pos,axis=0),bound(source.pos,axis=0),atol=.001),(file,level)
    body=Rig(refs/(code+'.glb'))
    for bone,location in mesh.bones.items():
        assert bone in body.bones and np.linalg.norm(body.bones[bone]-location)<.001,(file,bone)
    return {'mesh':file.name,'path':path,'part':part,'body':code,
            'triangles':expected['faces'],'vertices':len(mesh.pos),'bones':len(mesh.names),
            'trianglesPerSheetRegion':region_counts.tolist(),
            'trianglesByLOD':simulation['triangles'],
            'physicsParticles':[k['particles'] for k in simulation['mappings']],
            'mappedVertices':[k['count']//3 for k in simulation['mappings']],
            'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}

def checked(file):
    # Cache only identical GR2s, matched to the conversion inputs and validator.
    h=hashlib.sha256(file.read_bytes())
    stamp=cache/'imports'/(file.stem+'.json')
    for lib in ('CheckModels','Cloth','Distance','model','Tailor','Layout'):
        h.update(Path('Wardrobe',lib+'.py').read_bytes())
    name,code=file.stem[3:].split('_',1)
    equipment=name.endswith(('Legs','Head','Boots'))
    folder=cache/('equipment' if equipment else 'game')
    for source in [file.with_suffix('.glb').name]:
        h.update((cache/source).read_bytes())
        h.update((folder/source).read_bytes())
    if not equipment:h.update((folder/(file.stem+'.json')).read_bytes())
    meta=cache/'patterns'/(file.stem+'.json')
    if not meta.exists():meta=(folder if equipment else cache)/(code+'.json')
    h.update(meta.read_bytes())
    h.update((refs/(code+'.glb')).read_bytes())
    if stamp.exists():
        old=json.loads(stamp.read_text())
        if old['hash']==h.hexdigest():return old['report']
    report=check(file)
    stamp.write_text(json.dumps(dict(hash=h.hexdigest(),report=report)))
    return report

if __name__=='__main__':
    os.environ['DOTNET_ROOT']=str(Path('tools/dotnet').resolve())
    divine=Path('tools/Packed/Tools/divine.exe').resolve()
    (cache/'imports').mkdir(exist_ok=True)
    warm='--warm' in sys.argv
    if warm:
        files=sorted([*cache.glob('FK_*.GR2'),*(cache/'equipment').glob('FK_*.GR2')])
    else:
        fingerprint=hashlib.sha256(Path('Fisherking.pak').read_bytes()).digest()
        folder=next(d for d in sorted(Path('build').glob('*/check'),key=lambda p:-p.stat().st_mtime) if (d.parent/'Fisherking.pak').is_file()
            and hashlib.sha256((d.parent/'Fisherking.pak').read_bytes()).digest()==fingerprint)
        files=sorted(folder.resolve().rglob('*.GR2'))
    assert len(files)==1176,len(files)
    if warm and '--accessories' in sys.argv:
        files=[f for f in files if f.parent==cache/'equipment']
        assert len(files)==882
    with concurrent.futures.ThreadPoolExecutor(4 if warm and '--accessories' in sys.argv else 7) as pool:
        jobs=[pool.submit(checked,file) for file in files]
        models=[f.result() for f in jobs]
    if warm and '--accessories' in sys.argv:
        print('Reimported all 882 non-body models');sys.exit(0)
    counts=[sum(n['triangles'] for n in models if n['path']==m['path'] and n['body']==m['body']) for m in models if m['part']=='Body']
    assert len(counts)==294 and len({(m['path'],m['body'],m['part']) for m in models})==1176
    if warm:print('Verified all local GR2 files');sys.exit(0)
    for path in [*paths,*collection]:
        assert len({m['body'] for m in models if m['path']==path})==14
    report={'packageSha256':fingerprint.hex(),
            'checks':['GR2 import','model and mesh names','bone positions within 1 mm of the reference',
                      'index count','mesh bounds within 1 mm of the design','normalised skin weights',
                      'sheet coordinates, triangle counts per sheet region, bounds and skin weights at all five levels',
                      'three cloth mappings regenerated from each upper garment',
                      'rigid head binding, independent left and right boots, boot cut height and no mixed-mask triangles at any distance'],
            'models':models}
    Path('evidence').mkdir(exist_ok=True)
    Path('evidence/armour.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'{len(files)} model imports passed. {min(counts)} to {max(counts)} triangles per complete outfit.')
