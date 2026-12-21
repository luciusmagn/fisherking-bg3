"""Cross sections of the installed body rigs for the tunic, sleeves and collar.
Coordinates are in metres. Only fitted measurements are used to draft the patterns.
"""
import numpy as np
from math import sin,cos,pi
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import ConvexHull
from functools import cached_property
from pathlib import Path

def blend(x,lo,hi):
    t=min(1.,max(0.,(x-lo)/(hi-lo)))
    return t*t*(3-2*t)

def cut(tris, value):
    # Horizontal plane through edges, with no double counting of coplanar faces.
    left=tris[tris[:,:,1].min(1)<=value]
    left=left[left[:,:,1].max(1)>value]
    right=left[:,[1,2,0]]
    cross=(left[:,:,1]<=value)!=(right[:,:,1]<=value)
    p=left[cross];q=right[cross]
    return (p+(q-p)*((value-p[:,1])/(q[:,1]-p[:,1]))[:,None])[:,[0,2]]

def contour(p,angles,extra=0.):
    # Intersect elliptical rays with supporting lines of the cloth. Spanning
    # concavities here keeps fabric in tension across the bust and shoulder blades.
    p=np.asarray(p,dtype=float)
    lo,hi=p.min(0),p.max(0)
    center=(hi+lo)/2
    axes=(hi-lo)/2
    rays=angles*axes
    support=ConvexHull(p).equations
    dot=rays@support[:,:2].T
    length=np.min((extra-support[:,:2]@center-support[:,2])/np.maximum(dot,1e-10),axis=1)
    return center+rays*length[:,None]

def smooth(p,around=1.45,along=.83):
    p=gaussian_filter1d(p,around,axis=1,mode='wrap')
    return gaussian_filter1d(p,along,axis=0,mode='nearest')

def sample(rows,a,t):
    # Linear interpolation on the dense two-dimensional profile. All levels of
    # detail and accessories read the same physical seam positions.
    x=a*(rows.shape[1]/(2*pi))%rows.shape[1]
    j=min(int(x),rows.shape[1]-1);k=(j+1)%rows.shape[1];f=x-j
    i=min(int(t),len(rows)-2);g=t-i
    return (rows[i,j]*(1-f)+rows[i,k]*f)*(1-g)+(rows[i+1,j]*(1-f)+rows[i+1,k]*f)*g

class Pattern:
    def __init__(self,body):
        self.body=body
        self.code=body.r.code
        self.scale=body.sc
        self.h=body.h
        self.suit='starter'
        self.sleeves={}
    @cached_property
    def neckline(self):
        # Elliptical seam at the root of the neck. Use head joins too because
        # the reference torso ends halfway around the neck on several races.
        r=self.body.r
        y=self.body.y+self.h
        heads=list((Path('tools/armour/measure')).glob(self.code+'_NKD_Head*.glb'))
        pts=[r.pos]
        for file in sorted(heads):
            pts.append(type(r)(file).pos)
        p=np.concatenate(pts)
        ring=p[(p[:,1]>y-.013*self.h)&(p[:,1]<y+.016*self.h)]
        # Exclude chin, projecting snout and beard geometry.
        width,front,back={
           'HUM_F':(59,-32,69),'HUM_FS':(75,-62,82),
           'HUM_M':(73,-68,74),'HUM_MS':(93,-78,102),
           'GTY_F':(59,-37,65),'GTY_M':(63,-66,72),
           'DGB_F':(90,-95,112),'DGB_M':(126,-119,132),
           'DWR_F':(69,-32,105),'DWR_M':(100,-76,105),
           'GNO_F':(61,-47,74),'GNO_M':(63,-57,78),
           'HFL_F':(66,-58,65),'HFL_M':(80,-66,75)
        }[self.code]
        w=min(width*.001+.002,max(abs(ring[:,0])))
        return (w,(front+back)*.0005,(back-front)*.0005)
    @cached_property
    def sections(self):
        b=self.body
        r=b.r
        major=r.major
        body=np.isin(major,['Root_M','Spine1_M','Spine2_M','Chest_M','Neck_M','Scapula_L','Scapula_R','Hip_L_Twist_01','Hip_R_Twist_01'])
        tris=r.pos[r.faces[np.any(body[r.faces],axis=1)]]
        a=np.arange(128)*2*pi/128
        rays=np.column_stack([np.sin(a),-np.cos(a)])
        rings=[]
        w,c,d=self.neckline
        self.neck=np.array([0,c])+rays*np.array([w,d])
        for j in range(101):
            t=j*.01
            pts=cut(tris,b.y+t*b.h)
            # Ignore underarm islands at the armhole. The sleeves provide the
            # material over the outside of the deltoid.
            cap=b.width*np.interp(t,[0,.36,.56,.68,.81,.9,.95,1],[1.22,1.,.91,.928,1.016,1.04,.92,.72])
            if t>.5 and len(pts):
                pts[:,0]=np.clip(pts[:,0],-cap,cap)
            if t>.90:
                edge=self.neck.copy()
                edge[:,1]-=.010*self.scale*(1-t)*10
                pts=np.vstack([pts,edge])
            pts=np.vstack([pts,pts*[-1,1]])
            q=contour(pts,rays,extra=.0023*self.scale)
            q=q+(self.neck-q)*blend(t,.956,1)
            rings.append(q)
        tab=smooth(np.stack(rings),2.1,1.37)
        tab[-1]=self.neck
        return tab
    def body_point(self,a,t,offset):
        b=self.body;s=self.scale
        v=sample(self.sections,a,min(100,max(0,t*100)))
        # Lightweight linen base. Reduce the accumulated thickness of overlays
        # individually and keep the waist deep enough to cover the trousers.
        weight=blend(t,.065,.222)
        if self.suit=='starter':factor=.582
        elif self.suit=='war':factor=.615
        else:factor=.436
        offset*=1-(1-factor)*weight
        folds=(.0031*cos(50*(t-.272)+1.2*sin(3*a))*np.exp(-((t-.27)/.09)**2)
              +.0027*sin(32*t+3.1*sin(2*a)+1.5*cos(4*a))*np.exp(-((t-.53)/.22)**2)*(.51+.49*sin(a)**2))
        clearance=.0057+.0026*blend(t,.47,.77)+.002*blend(t,.86,.96)
        ease=clearance+folds+offset
        outer=v+s*ease*np.array([sin(a),-cos(a)])
        if t<.24:
            hip=b.legacy(a,t,offset)
            outer=hip[[0,2]]*(1-weight)+outer*weight
        return np.array([outer[0],b.y+b.h*t,outer[1]])
    def sleeve(self,side):
        if side not in self.sleeves:self.sleeves[side]=Sleeve(self.body,side)
        return self.sleeves[side]

class Sleeve:
    def __init__(self,b,side):
        r=b.r;s=b.sc
        suffix='_L' if side>0 else '_R'
        sh,el,wr=(r.bones[k+suffix].astype(float) for k in ['Shoulder','Elbow','Wrist'])
        def unit(v):return v/np.linalg.norm(v)
        axis=unit(wr-sh)
        self.out=-unit(np.cross(axis,[0,0,side]))
        self.front=unit(np.cross(self.out,axis))*side
        self.sh=sh
        self.el=el;self.wr=wr
        self.hinge=(el-sh)@axis/np.linalg.norm(wr-sh)
        axes=np.stack([self.out,axis,self.front],axis=1)
        self.radial=axes[:,[0,2]]
        local=(r.pos-sh)@axes
        arm=np.char.startswith(r.major,'Shoulder'+suffix)|np.char.startswith(r.major,'Elbow'+suffix)|np.char.startswith(r.major,'Elbow_Twist'+suffix)|np.char.startswith(r.major,'Wrist'+suffix)
        tris=local[r.faces[np.any(arm[r.faces],axis=1)]]
        a=np.arange(64)*2*pi/64
        rays=np.column_stack([np.cos(a),np.sin(a)])
        rings=[]
        span=np.linalg.norm(wr-sh)
        for t in np.arange(51)*.02:
            center=(self.center(t)-sh)@self.radial
            q=cut(tris,t*span)-center
            # Limit the slices at the armpit and the thumb, where a full section
            # of the reference mesh would include a piece of the chest or hand.
            if t>.88:q=q[np.linalg.norm(q,axis=1)<.069*s]
            if t<.19 or len(q)<5:
                if t>.81:
                    rings.append(rings[-1]*.99)
                    continue
                q=cut(tris,.20*span)-(self.center(.20)-sh)@self.radial
                p=contour(q,rays)
                h=blend(t,0,.205)
                p=p*(1+.155*(1-h))
                p[:,0]+=.019*s*(1-h)
                p[:,1]-=.004*s*(1-h)
            else:
                p=contour(q,rays)
            rings.append(p)
        # Add residual ease only where the actual arm crosses the draft.
        # In particular the shoulder is higher than a line from elbow to wrist.
        # Cover the projection of each skin vertex on both neighbouring slices.
        table=smooth(np.stack(rings),1.6,1.12)
        bare=local[arm&~np.char.startswith(r.major,'Wrist'+suffix)]
        for i,p in enumerate(table):
            t=i*.02
            near=bare[np.abs(bare[:,1]/span-t)<.022][:,[0,2]]
            if not len(near):continue
            q=near-(self.center(t)-sh)@self.radial
            cover=contour(np.vstack([p,q]),rays,extra=.0009*s)
            table[i]=cover
        self.table=smooth(table,1.18,.79)
    def center(self,t):
        u=self.hinge
        return self.sh+(self.el-self.sh)*min(t/u,1)+(self.wr-self.el)*max((t-u)/(1-u),0)
    def radius(self,t,a):
        return sample(self.table,a,max(0,min(50,t*50)))
