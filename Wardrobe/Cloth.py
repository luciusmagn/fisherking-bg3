"""Rebuild BG3 cloth links from the final exported mesh topology.

Format reference and packing rules
https://github.com/nicoco007/lslib/blob/add-cloth-proxy-mapping-utils/LSLib/Granny/ClothUtils.cs
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path('tools/armour/python').resolve()))
import numpy as np
from scipy.spatial import cKDTree
import base64,zlib

def active(mesh):
    p=mesh.pos
    cluster=np.arange(len(p))
    pairs=cKDTree(p).query_pairs(1e-7,output_type='ndarray')
    if len(pairs):np.minimum.at(cluster,pairs[:,1],pairs[:,0])
    enabled=mesh.colors[:,0]>0
    # Include two rings of adjacent pinned vertices across UV seams.
    faces=cluster[mesh.faces]
    for _ in range(2):
        enabled[faces[enabled[faces].any(axis=1)]]=True
    return enabled[cluster]

def indices(proxy):
    f=proxy.faces
    supported=f[active(proxy)[f].all(axis=1)].ravel()
    # Physics particles are numbered in triangle traversal order.
    order=np.unique(proxy.pos[supported],axis=0,return_index=True)[1]
    return supported[np.sort(order)]

def packed(mesh):
    ids=np.flatnonzero(active(mesh))
    slots=np.empty(len(ids),int)
    low=ids[ids<len(ids)]
    slots[low]=low
    slots[np.setdiff1d(np.arange(len(ids)),low)]=ids[len(low):]
    return slots

def connections(proxy,mesh):
    source=indices(proxy)
    dest=packed(mesh)
    assert 0<len(source)<32768 and len(dest)>0
    result=np.full((len(dest),3),-1,dtype='<i2')
    for mask in np.unique(mesh.colors[dest,2]):
        matched=mesh.colors[dest,2]==mask
        available=np.flatnonzero((proxy.colors[source,2]&mask)>0) if mask else np.arange(len(source))
        assert len(available)>=3
        d,nearest=cKDTree(proxy.pos[source[available]]).query(mesh.pos[dest[matched]],3)
        link=available[nearest]
        # A near-coincident particle needs no distant neighbours.
        link[d[:,1]>2.875*d[:,0],1:]=-1
        link[d[:,2]>np.minimum(2.8*d[:,0],d[:,0]+d[:,1]),2]=-1
        result[matched]=link
    assert np.all(result[:,0]>=0) and result.max()<len(source)
    return result

def serialize(links):
    return base64.b64encode(zlib.compress(links.astype('<i2').tobytes())).decode('ascii')

def describe(file):
    from model import Rig
    from Distance import distances
    meshes=[Rig(file,i) for i in range(8)]
    built=[]
    for level in range(3):
        body,proxy=meshes[2*level:2*level+2]
        links=connections(proxy,body)
        assert np.any(proxy.colors[:,0]==0) and np.any(proxy.colors[:,0]>0)
        assert np.all(np.isfinite(proxy.pos)) and np.allclose(proxy.w.sum(axis=1),1,atol=.01)
        assert np.all(proxy.j<len(proxy.names))
        built.append(dict(data=serialize(links),count=links.size,particles=len(indices(proxy))))
    visual=[]
    for i,mesh in enumerate(meshes):
        m=mesh.doc['meshes'][i]
        flags=m['extensions']['EXT_lslib_profile']
        level=(0,0,1,1,2,2,3,4)[i]
        assert flags['LOD']==level and flags['LODDistance']==distances[level] and flags['ExportOrder']==i
        assert flags['Cloth']==(level<3) and flags['ClothPhysics']==(i in (1,3,5))
        assert len(mesh.names)>1 and np.all(np.isfinite(mesh.pos))
        assert len(mesh.pos)<65535 and np.max(mesh.faces)<len(mesh.pos)
        if not flags['ClothPhysics']:visual.append(len(mesh.faces))
    assert all(x>y for x,y in zip(visual,visual[1:]))
    return dict(mappings=built,triangles=visual)

def export(gr2):
    from model import cache,json
    import tempfile,subprocess,hashlib
    with tempfile.TemporaryDirectory() as work:
        target=cache/'game'/(gr2.stem+'.json')
        probe=Path(work)/'export.glb'
        subprocess.run(['tools/Packed/Tools/divine.exe','-g','bg3','-a','convert-model','-s',str(gr2.resolve()),'-d',str(probe)],
                       check=True,stdout=subprocess.DEVNULL)
        data=describe(probe)
        data['sha256']=hashlib.sha256(gr2.read_bytes()).hexdigest()
        target.write_text(json.dumps(data),encoding='utf-8')
        return gr2.name

if __name__=='__main__':
    import os,concurrent.futures
    from model import cache
    os.environ['DOTNET_ROOT']=str(Path('tools/dotnet').resolve())
    with concurrent.futures.ThreadPoolExecutor(4) as executor:
        done=list(executor.map(export,sorted(cache.glob('FK_*.GR2'))))
    assert len(done)==70
    print('Computed 210 proxy mappings from 70 exported GR2 models.')
