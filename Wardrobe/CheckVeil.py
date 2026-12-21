"""Project the panel over the nose and mouth on the available reference heads.
Run after fitting the veil. Head tracking must also be checked in game.
"""
from model import Rig,refs,cache,np
from Equipment import heads

samples=[]
bands=[]
fits=set()
def clearance(points,triangles):
    """Project reference vertices onto the actual triangular surface along Z."""
    gaps=[]
    for tri in triangles:
        lo,hi=np.min(tri[:,:2],axis=0),np.max(tri[:,:2],axis=0)
        pts=points[np.all((points[:,:2]>=lo)&(points[:,:2]<=hi),axis=1)]
        if not len(pts):continue
        uv=(pts-tri[0])[:,:2]@np.linalg.inv((tri[1:]-tri[:1])[:,:2])
        ix=(np.min(uv,axis=1)>=0)&(uv.sum(axis=1)<=1)
        gaps.extend((pts[:,2]-tri[0,2]-uv@(tri[1:,2]-tri[0,2]))[ix])
    return gaps

for file in sorted((refs.parent/'measure').glob('*_NKD_Head_*.glb')):
    head=Rig(file)
    h=head.bones['Head_M'][1]
    code=file.name.split('_NKD')[0].replace('ELF','HUM')
    fits.add(code)
    mask=Rig(cache/'equipment'/('FK_MurmurHead_'+code+'.glb'))
    # The first surface is the 44 x 23 outer sheet. Project only its actual
    # triangles, keeping the open area above the curved top edge out of the test.
    sheet=mask.pos[:45*24].reshape(24,45,3)
    # Verify a continuous folded underside from the exact lip of the panel
    # back to the neck, even on the deeper Dragonborn profile.
    underside=mask.pos[45*(24+12):45*(24+12+9)].reshape(9,45,3)
    assert np.allclose(underside[0],sheet[0],atol=1e-6),file
    assert np.all(np.abs(underside[-1,:,0])<.042),file
    assert underside[-1,22,2]-sheet[0,22,2]>.038,file
    eye=head.bones['eye_l'][1]-sheet[:,:,1].max()
    x,y,z=head.pos.T
    points=head.pos[(abs(x)<.044)&(y<h+.025)&(y>h-.08)]
    faces=mask.faces[:44*23*2]
    faces=faces[np.all(((faces%45)>=6)&((faces%45)<=38),axis=1)]
    gaps=clearance(points,mask.pos[faces])
    assert len(gaps)>300 and min(gaps)>.006 and eye>.018,(file, min(gaps,default=0),eye)
    samples.append((eye,min(gaps)))
    if code.startswith('DGB'):
        # Test the central section beneath the crest. The sides tuck into horns.
        brow=head.pos[(abs(x)<.055)&(z<-.06)&(y>h+.060)]
        for piece in ('Ferryman','Ranks','Watch','Coppicer'):
            band=Rig(cache/'equipment'/('FK_'+piece+'Head_'+code+'.glb'))
            plate=band.pos[band.faces[:56*5*2]]
            plate=plate[(np.abs(plate[:,:,0]).max(axis=1)<.055)&(plate[:,:,2].max(axis=1)<-.09)]
            gaps=clearance(brow,plate)
            assert len(gaps)>=8 and min(gaps)>.004,(file,piece,len(gaps),min(gaps,default=0))
            bands.append(min(gaps))
assert len(bands)>=44
print(f'{len(bands)} Dragonborn band fits. Minimum front clearance {min(bands)*1000:.1f} mm.')
assert len(samples)>=101 and fits==set(heads)
eye,gap=np.min(samples,axis=0)*1000
print(f'{len(samples)} neutral heads. Minimum eye offset {eye:.1f} mm, central panel clearance {gap:.1f} mm.')
