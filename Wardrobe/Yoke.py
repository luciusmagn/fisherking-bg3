"""Fit the top of the sleeve across the clavicle. Coordinates in scaled mm."""
import numpy as np
from scipy.ndimage import maximum_filter, gaussian_filter, map_coordinates

def weave(points,uv,start,m,n):
    """Measure warp along the finished cloth including the return below the collar."""
    from scipy.ndimage import gaussian_filter1d
    panel=slice(start,start+(m+1)*(n+1))
    q=points[panel].reshape(m+1,n+1,3)
    v=uv[panel].reshape(m+1,n+1,2)[:,:,1]
    # Smooth along the weft across the centre back seam. The last column
    # duplicates the first. Keep both ends inside the existing swatch.
    lengths=np.linalg.norm(np.diff(q[:,:-1],axis=0),axis=-1)
    lengths=gaussian_filter1d(lengths,n*.05,axis=1,mode='wrap')
    lengths=.76*lengths+.24*lengths.mean(axis=1,keepdims=True)
    dist=lengths.cumsum(axis=0)
    v[1:,:-1]=v[:1,:-1]+(v[-1:,:-1]-v[:1,:-1])*dist/dist[-1:]
    v[:,-1]=v[:,0]
    assert (np.diff(v,axis=0)<0).all()

def frame(b,pts,side):
    p=(pts-b.r.bones['Shoulder_'+('L' if side>0 else 'R')])*(1000/b.sc)
    p[:,0]*=side
    return p

def height(p,faces,step=5,origin=-105):
    # Project actual triangles from above including narrow curved seams.
    n=1+210//step
    tr=p[faces]
    keep=((tr[:,:,1].max(1)>-40)&(tr[:,:,0].min(1)<105)&(tr[:,:,0].max(1)>-105)
          &(tr[:,:,2].min(1)<105)&(tr[:,:,2].max(1)>-105))
    tr=tr[keep]
    coord=(tr[:,:,[0,2]]-origin)/step
    lo=np.maximum(0,np.ceil(coord.min(1)).astype(int))
    hi=np.minimum(n-1,np.floor(coord.max(1)).astype(int))
    nx,nz=np.maximum(0,hi+1-lo).T
    counts=nx*nz
    ids=np.repeat(np.arange(len(counts)),counts)
    j=np.arange(len(ids))-np.repeat(np.cumsum(counts)-counts,counts)
    xi=lo[ids,0]+j%nx[ids]
    zi=lo[ids,1]+j//nx[ids]
    a,b,c=tr[ids].transpose(1,0,2)
    dx=origin+xi*step-a[:,0];dz=origin+zi*step-a[:,2]
    bx,by,bz=(b-a).T;cx,cy,cz=(c-a).T
    det=bx*cz-bz*cx
    det=np.where(abs(det)<1.e-6,np.nan,det)
    v=(dx*cz-dz*cx)/det;w=(bx*dz-bz*dx)/det
    inside=(v>=-1.e-5)&(w>=-1.e-5)&(v+w<=1.00001)
    grid=np.full((n,n),-200.)
    np.maximum.at(grid,(xi[inside],zi[inside]),(a[:,1]+v*by+w*cy)[inside])
    return grid

def adjust(b,points,faces,level):
    # The radial cut of a sleeve misses the crown of the shoulder when the
    # shoulder rotates. Ease the yoke and all trim together in the Y direction.
    # No change in sleeve diameter, neckline or the simulation weights.
    x,z=np.mgrid[-105:106:5,-105:106:5]
    sel=(x>=-65)&(x<=72)&(abs(z)<=74)
    for side in (-1,1):
        body=height(frame(b,b.r.pos,side),b.r.faces)
        p=frame(b,points,side)
        cloth=height(p,faces)
        need=np.where(sel&(body>-12)&(body<122)&(cloth>-35),np.clip(body+11.8+level*1.1-cloth,0,42),0)
        # A smooth lift across both sides of the seam. The smaller radius
        # protects the neck and the outer fall ends above the biceps.
        surface=gaussian_filter(maximum_filter(need,(7,8)),(2.75,3.55))
        idx=np.flatnonzero((abs(p[:,0])<105)&(p[:,1]>-48)&(abs(p[:,2])<105))
        q=p[idx]
        rise=map_coordinates(surface,(q[:,[0,2]].T+105)*.2,order=1)
        def ramp(t):
            t=np.clip(t,0,1)
            return t*t*(3-2*t)
        rise*=ramp((q[:,1]+48)/74)*ramp((105-abs(q[:,0]))/32)*ramp((105-abs(q[:,2]))/32)
        rise*=ramp((abs(points[idx,0])/b.width-.5)/.29)
        points[idx,1]+=rise*.001*b.sc

def shoulder_seam(b,points,facing,code,title):
    # Ease the folds that compress when the joint turns. The layered battle
    # sleeve turns at its crown, the floral mantle towards the rear seam.
    floral=title in ('MayRevel','HighJustice','GoldenHerald') and code in ('DWR_M','HFL_M','GNO_M')
    if title=='TatteredNoble' and code=='DWR_M':floral=True
    moth=title=='LastWord' and code=='HUM_FS'
    if not floral and not moth and code not in ('DGB_F','GNO_F','HFL_F'):return
    for side in (-1,1):
        x,y,z=frame(b,points,side).T
        if floral:
            lift=5.8*np.exp(-((x-3)/46)**2-((z-42)/44)**2)
        elif moth:
            lift=4.8*np.exp(-(x/46)**2-(z/44)**2)
        elif code=='GNO_F':
            lift=9.6*np.exp(-((x-6)/43)**2-((z-1)/42)**2)
        else:
            lift=(12 if code=='HFL_F' else 6.5)*np.exp(-((x+33)/58)**2-((z-34)/52)**2)
            if code=='HFL_F':
                lift+=5.8*np.exp(-((x-12)/44)**2-((z-4)/46)**2)
        lift[facing]=0
        a=np.clip((y+46)/62,0,1)
        gain=np.clip((abs(points[:,0])/b.width-.27)/.29,0,1)
        points[:,1]+=.001*b.sc*lift*a*a*(3-2*a)*gain

def ease(b,points,faces,facing,level):
    """Compensate where long edges of a reduction cut through a curved shoulder."""
    x,z=np.mgrid[-105:106:5,-105:106:5]
    sel=(x>=-40)&(x<=55)&(abs(z)<=50)
    for side in (-1,1):
        body=height(frame(b,b.r.pos,side),b.r.faces)
        p=frame(b,points,side)
        zone=sel&(body>-2)&(body<122)
        keep=(abs(p[:,0])<118)&(p[:,1]>-68)&(abs(p[:,2])<118)
        keep[facing]=False
        idx=np.flatnonzero(keep)
        q=p[idx]
        def ramp(t):
            t=np.clip(t,0,1)
            return t*t*(3-2*t)
        envelope=ramp((q[:,1]+68)/64)*ramp((118-abs(q[:,0]))/46)*ramp((118-abs(q[:,2]))/50)
        envelope*=ramp((abs(points[idx,0])/b.width-.36)/.27)
        before=p[idx,1].copy()
        for repeat in range(7):
            cloth=height(p,faces)
            deficit=np.where(zone&(cloth>-55),4.4+level*.42+body-cloth,0)
            if deficit.max()<1.25:break
            width=9+level*3+repeat*4
            surface=gaussian_filter(maximum_filter(np.clip(deficit,0,18),width|1),2.65)
            add=map_coordinates(surface,(q[:,[0,2]].T+105)*.2,order=1,mode='nearest')
            p[idx,1]=np.minimum(before+31,p[idx,1]+add*envelope)
        points[idx,1]+=(p[idx,1]-before)*.001*b.sc
