"""Fisherking tailor. Take measurements and skinning coordinates from a locally installed rig.
All wearable vertices, surfaces, UVs and indices are constructed here from scratch."""
from pathlib import Path
import numpy as np
import struct,json,sys,copy,math
from math import sin,cos,pi,sqrt,exp
tools=Path('tools/armour')
sys.path.insert(0,str(tools/'python'))
refs=tools/'refs'
cache=tools/'out'
cache.mkdir(exist_ok=True)
class Rig:
 def __init__(self,path,level=0):
    x=path.read_bytes()
    size=struct.unpack_from('<I',x,12)[0]
    doc=json.loads(x[20:20+size])
    self.doc=doc
    def read(i):
        a=doc['accessors'][i]; v=doc['bufferViews'][a['bufferView']]
        n={'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16,'SCALAR':1}[a['type']]
        t=np.dtype({5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']])
        return np.ndarray((a['count'],n),t,x,28+size+v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',t.itemsize*n),t.itemsize)).copy()
    m=doc['meshes'][level]['primitives'][0]
    if 'COLOR_0' in m['attributes']:self.colors=read(m['attributes']['COLOR_0'])
    if 'TEXCOORD_0' in m['attributes']:
        self.uv=read(m['attributes']['TEXCOORD_0'])
        self.faces=read(m['indices']).reshape(-1,3)
    self.pos,self.j,self.w=[read(m['attributes'][k]) for k in ('POSITION','JOINTS_0','WEIGHTS_0')]
    # Divine can compact the bone palette differently for each LOD.
    # Resolve the current mesh's node before interpreting JOINTS_0.
    skin=doc['skins'][next(n['skin'] for n in doc['nodes'] if n.get('mesh')==level and 'skin' in n)]
    self.bind=read(skin['inverseBindMatrices'])
    self.names=[doc['nodes'][i]['name'] for i in skin['joints']]
    self.bones=dict(zip(self.names,np.linalg.inv(self.bind.reshape(-1,4,4))[:,3,:3]))
    self.major=np.array(self.names)[self.j[np.arange(len(self.w)),self.w.argmax(1)]]
 def info(self):
    for k in ('Root_M','Spine1_M','Spine2_M','Chest_M','Neck_M','Shoulder_L','Elbow_L','Wrist_L','Hip_L','Knee_L','Toes_L'):print(k,self.bones.get(k))
    print(self.doc['scenes'][0]['nodes'],len(self.doc['nodes']), self.doc['nodes'][-1])
    print(self.pos.min(0),self.pos.max(0))
    for k in sorted(set(self.major)):
        if 'Finger' in k or '_R' in k:continue
        p=self.pos[self.major==k];print(k,len(p),p.min(0).round(3),p.max(0).round(3))

from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from functools import lru_cache
from Tailor import Pattern,blend
paths={'Wayfarer':'Ferryman','Enthraller':'Murmur','Ruler':'Ranks','May':'Coppicer','Warden':'Watch'}
blue,orange,brown,linen,wine,rose,ink,quilt,willow,suede,red,ivory,gold,belt,cord,petal=range(16)
palette=['3b5361','bd6439','764733','c3aa87','753e48','b77b80','293445','beaa86','788146','b68751','984336','ddcba2','dfa94e','4d3327','ad8862','f6e5bb']
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)
def curve(vals):return PchipInterpolator(*zip(*vals))
class Shape:
 def __init__(self,r):
    self.r=r
    r.code=r.doc['meshes'][0]['name'].split('_NKD_')[0]
    self.y=float(r.bones['Root_M'][1])
    self.h=h=float(r.bones['Neck_M'][1]-self.y)
    self.sc=h/.59
    x,y,z=r.pos.T
    t=(y-self.y)/h
    torso=np.isin(r.major,['Root_M','Spine1_M','Spine2_M','Chest_M','Neck_M','Scapula_L','Scapula_R','Hip_L_Twist_01','Hip_R_Twist_01'])
    self.width=abs(float(r.bones['Shoulder_L'][0]))
    rows=[]
    for u in [-.27,-.12,0,.1,.22,.33,.46,.58,.67,.76,.84,.9,.95,1]:
        subset=torso&(abs(t-u)<.066)
        if subset.sum()<4:subset=torso&(abs(t-u)<.1)
        p=x[subset];q=z[subset]
        w=np.abs(p).max();c=(q.min()+q.max())*.5;dep=(q.max()-q.min())*.5
        w=max(w,self.width*(.90 if .56<u<.88 else .58))
        if u<.1:w=max(w,self.width*.82)
        if u<0:dep=max(dep,.115*self.sc)
        if u>.87:w=min(w,self.width*np.interp(u,[.87,.95,1],[1.17,.82,.39]))
        if u>=1:
            w=max(self.width*.39,.068*self.sc);c=float(r.bones['Neck_M'][2]);dep=max(.071*self.sc,dep)
        rows.append((u,w,c,dep))
    rows=np.array(rows)
    rows[0,1]=max(rows[0,1],rows[1,1]+.01*self.sc)
    rows[:,1:]=gaussian_filter1d(rows[:,1:],.58,axis=0,mode='nearest')
    self.curve=PchipInterpolator(rows[:,0],rows[:,1:],axis=0)
    self.weights=np.zeros((len(r.pos),len(r.names)),np.float32)
    np.add.at(self.weights,(np.arange(len(r.w))[:,None],r.j),r.w)
    self.tree=cKDTree(r.pos)
    self.pattern=Pattern(self)
 @lru_cache(maxsize=16384)
 def profile(self,t):
    w,c,d=self.curve(max(-.27,min(t,1)))
    return (w,c,d)
 def point(self,a,t,offset=0):
    if t<=.065:return self.legacy(a,t,offset)
    return self.pattern.body_point(a,t,offset)
 def legacy(self,a,t,offset=0):
    w,c,d=self.profile(round(t,4))
    scale=self.sc;flare=max(0,.15-t)
    k=(.012+offset+.031*flare+.009*max(0,.85-abs(t-.61)*5))*scale
    # Compression under the belt, tension from the armholes and gravity at the hem.
    # All panels and fastenings use the same deformation so seams follow the cloth.
    tuck=.0078*cos(67*(t-.272)+1.4*sin(3*a))*exp(-((t-.27)/.102)**2)
    pull=.0064*sin(42*t+4*sin(2*a)+1.3*cos(5*a))*exp(-((t-.54)/.225)**2)*(.54+.46*sin(a)**2)
    flutes=(.0075*cos(17*a+2.6*t+.56*sin(6*a))+.005*sin(9*a-2*t))*min(1,flare*3.5)
    k+=scale*(tuck+pull+flutes)*max(0,min(1,(.921-t)*8))
    w+=k+flare*.028*scale
    d+=k+flare*.018*scale
    # Leave room for the leather trouser waist in the character creator.
    d+=.018*scale*np.clip((.19-t)/.18,0,1)
    w+=.008*scale*np.clip((.19-t)/.18,0,1)
    ss=sin(a);cc=cos(a)
    return np.array([w*ss*(1+.11*cc*cc),self.y+self.h*t,c-d*cc*(1+.17*ss*ss)])
 def skin(self,P):
    # Interpolate over a neighbourhood to keep adjacent trim and fabric together.
    d,i=self.tree.query(P,k=13)
    val=1/(d*d+(.014*self.sc)**2)**1.5
    w=np.zeros((len(P),len(self.r.names)))
    for k in range(i.shape[1]):w+=self.weights[i[:,k]]*val[:,k,None]
    j=np.argsort(-w,axis=1)[:,:4];q=np.take_along_axis(w,j,1)
    q=q/q.sum(1,keepdims=True);q[q<.004]=0
    return j.astype('u1'),(q/q.sum(1,keepdims=True)).astype('<f4')
class Garment:
 def __init__(self,body,path,code,lod=0):
    self.full=lod==0
    self.lod=max(0,lod-1)
    self.b=body;self.name='FK_'+paths[path]+'_'+code
    self.path=path;self.code=code;self.p=[];self.f=[];self.uv=[];self.s=body.sc
    body.pattern.suit=('war' if getattr(self,'war',False) else 'court' if hasattr(self,'title') else 'starter')
    self.neck_rows=[]
 def grid(self,n,m,fn,mat,invert=False,uv=(0,0,1,1)):
    base=len(self.p)
    for j in range(m+1):
        for i in range(n+1):
            u,v=i/n,j/m
            self.p.append(fn(u,v))
            self.uv.append(((mat%4+.035+.93*(uv[0]+uv[2]*u))/4,(mat//4+.965-.93*(uv[1]+uv[3]*v))/4))
            if i>=n or j>=m:continue
            k=base+j*(n+1)+i;z=k+n+1
            if invert:self.f.extend([(k,k+1,z),(k+1,z+1,z)])
            else:self.f.extend([(k,z,k+1),(k+1,z,z+1)])
 def tube(self,pts,radius,mat,n=6):
    pts=np.asarray(pts)
    if self.lod and radius<(0,.0029,.0059,.010)[self.lod]:return
    if not self.full:n=4 if radius>.004 or mat==gold else 3
    if self.lod:n=3
    if not self.full and len(pts)>6:
        stride=(1.61 if radius>.004 or mat==gold else 1.94,2.4,3.8,5)[self.lod]
        pts=pts[np.rint(np.linspace(0,len(pts)-1,1+max(4,round((len(pts)-1)/stride)))).astype(int)]
    direction=unit(np.gradient(pts,axis=0))
    axis=np.zeros(3);axis[np.abs(direction).max(0).argmin()]=1
    v=unit(np.cross(direction,axis));w=np.cross(direction,v)
    rr=self.s*radius
    def point(a,t):
        i=round(t*(len(pts)-1));return pts[i]+rr*(v[i]*cos(2*pi*a)+w[i]*sin(2*pi*a))
    base=len(self.p)
    self.grid(n,len(pts)-1,point,mat,True,(.34,.31,.05,min(.53,.012*len(pts))))
    if radius>=.002 and not self.lod and np.linalg.norm(pts[0]-pts[-1])>rr:
        # Seal the ends of the key, toggles, cords and piping. Duplicate
        # the ring so a flat end doesn't change the normals of the sides.
        for end in (0,1):
            idx=base+end*(len(pts)-1)*(n+1)
            cap=len(self.p)
            self.p.extend(self.p[idx:idx+n])
            self.uv.extend([((mat%4+.42+.019*cos(2*pi*j/n))/4,(mat//4+.42+.019*sin(2*pi*j/n))/4) for j in range(n)])
            for j in range(1,n-1):
                self.f.append((cap,cap+j,cap+j+1) if end else (cap,cap+j+1,cap+j))
 def bead(self,c,r,mat):
    radius=np.array(r)*self.s
    size=np.max(r)
    if size<(0,.0056,.010,.022)[self.lod]:return
    def point(u,v):
        a=u*2*pi;f=(v-.5)*3.11
        return c+radius*np.array([sin(a)*cos(f),sin(f),-cos(a)*cos(f)])
    n,m=(9,6) if size>.022 else (6,4) if size>.008 else (5,3)
    if self.lod:n,m=4,3
    if self.full:n,m=9,6
    self.grid(n,m,point,mat,uv=(.34,.42,.09,.07))
 def stitch(self,at,v,count,thread=cord,lo=0,hi=1,r=.00142):
    # The embossed rows on the fabric map cover the main panels. Only
    # exposed short edges use separate thread, drawn as two triangles.
    if self.lod or (not self.full and count>50):return
    for j in range(count):
        x=lo+(hi-lo)*(j+.5)/count
        step=(hi-lo)*(.31+.055*sin(j*91))/count
        if self.full:
            self.tube([at(x-step,v),at(x,v+.0013),at(x+step,v)],min(r,.00127),thread,3)
            continue
        p,q=at(x-step,v),at(x+step,v)
        dv=unit(at(x,v+.009)-at(x,v-.009))
        normal=unit(np.cross(dv,q-p))
        if np.dot(normal,(p+q)*.5-[0,p[1],0])<0:normal=-normal
        lift=normal*r*self.s
        self.grid(1,1,lambda a,b:(q if a else p)+lift+(2*b-1)*r*self.s*dv,thread,
                  np.dot(np.cross(dv,q-p),normal)<0,(.37,.35,.006,.003))
 def rivet(self,a,t,off,r=.0053):
    if self.lod:return
    if self.full or r>.005:self.bead(self.b.point(a,t,off),(r*1.35,r*1.35,r*.94),belt)
    self.bead(self.b.point(a,t,off+.003),r,gold)
 def neckband(self,fabric,lining,thread,style):
    # Draft the collar as two faces joined around a rolled upper lip. The
    # inside continues down into the shirt, including on the far LODs.
    b=self.b;w,c,d=b.pattern.neckline
    n,m=(68,9) if self.full else [(44,6),(32,5),(21,4),(14,3)][self.lod]
    height,notch,margin,skew={
        'ferry':(.054,.117,.013,.26),'stand':(.068,.043,.012,0),
        'woven':(.019,.087,.009,0),'knot':(.040,.068,.015,0),
        'cowl':(.052,.060,.019,-.26),'coat':(.035,.058,.013,0),
        'shawl':(.053,.068,.021,.23)}[style]
    def outer(u,v):
        a=(u-.5)*2*pi
        x,z=sin(a),-cos(a)
        front=max(0,cos(a-skew))
        scallop=.006*sin(9*a+.61) if style=='woven' else 0
        heightAt=1+height-notch*front**(8 if style=='stand' else 4)+scallop
        low=.932-.089*max(0,cos(a))**4
        base=b.point(a,low,.056 if style=='shawl' else .034 if style in ('coat','cowl') else .024)
        fullness=(.0028*sin(12*v+2*sin(3*a)) if style in ('cowl','knot','shawl') else .0012*cos(5*a+v*3))
        edge=margin+fullness
        lip=np.array([(w+edge*self.s)*x,b.y+heightAt*b.h,
            c+(d+edge*self.s)*z-.018*self.s*front**3])
        f=1-(1-v)**(2.4 if style in ('woven','ferry') else 3.12)
        q=base+(lip-base)*f
        q[1]=base[1]+(lip[1]-base[1])*v
        q[0]+=.002*self.s*sin(pi*v)*x
        q[2]+=.002*self.s*sin(pi*v)*z
        return q
    def inner(u,v):
        a=(u-.5)*2*pi
        q=outer(u,v)
        return q-self.s*(.0042+.008*(1-v))*np.array([sin(a),0,-cos(a)])
    start=len(self.p)
    # Keep the direction and pitch of the yarn through the turn. Five to
    # eight times as much fabric runs around the neck as up it.
    collar_uv=(0,.39,1,.22)
    self.grid(n,m,outer,fabric,False,collar_uv)
    self.grid(n,m,inner,lining,True,collar_uv)
    def rim(u,v):
        return outer(u,1)*(1-v)+inner(u,1)*v+[0,self.s*.00135*sin(pi*v),0]
    self.grid(n,3 if self.full else 1,rim,fabric,False,(.04,.45,.92,.026))
    # Close the lower edge and inset a bias strip beneath it. The join runs
    # into the shirt on the underside of the raised shoulders even in profile.
    def seam(u,v):
        return outer(u,0)*(1-v)+inner(u,0)*v
    self.grid(n,1,seam,fabric,True,(.05,.44,.90,.021))
    def inset(u,v):
        a=(u-.5)*2*pi
        edge=inner(u,0)
        t=(edge[1]-b.y)/b.h
        sunk=b.point(a,t-.038,-.014)
        return edge+(sunk-edge)*v
    self.grid(n,2 if self.full else 1,inset,fabric,True,(.05,.41,.90,.043))
    def return_strip(u,v):
        a=(u-.5)*2*pi
        return inset(u,v)-v*self.s*.002*np.array([sin(a),0,-cos(a)])
    self.grid(n,2 if self.full else 1,return_strip,lining,False,(.05,.41,.90,.043))
    self.neck_rows.append((start,n,m))
    self.tube([rim(i/n,.52) for i in range(n+1)],.00172,thread,5)
    if self.full:
        self.stitch(outer,.86,69,thread,r=.00092)
        self.stitch(inner,.78,64,fabric,r=.00082)
    self.facing=slice(start,len(self.p))
    return outer
 def wrap(self,t0,t1,mat,off=0,*,hem=None,hi=None,wave=None,n=44,m=7,trim=None,low=True,top=True,span=(-pi,pi),printkey=None):
    def at(u,v):
        a=span[0]+u*(span[1]-span[0])
        b=t0+(hem(a) if hem else 0);e=t1+(hi(a) if hi else 0)
        if t1>=.95:
            # Cut an actual neckline below the collar. The final row runs
            # underneath the facing instead of rising through the neckband.
            neck=.962-.085*max(0,cos(a))**4
            e=min(e,neck)
        t=b+(e-b)*v
        q=self.b.point(a,t,off+(wave(a,v) if wave else 0))
        if t1>=.95:
            # Fold the last centimetre beneath the standing collar. This
            # prevents the corner of the undershirt showing through the band.
            gathered=blend(t,neck-.045,neck)
            if gathered>0:
                w,c,d=self.b.pattern.neckline
                q[0]+=(w*sin(a)-q[0])*gathered*.70
                q[2]+=(c-d*cos(a)-q[2])*gathered*.70
        return q
    if m>=7 and t1-t0>.31:
        n=max(n,64)
        m=max(m,round(38*(t1-t0)))
    rate=(.686,.49,.34,.235)[self.lod]
    if not self.full:
        n=max(3,round(n*rate))
        m=max(1,round(m*rate))
    if printkey:
        from Woven import panel
        panel(self,n,m,at,printkey)
    else:
        # A long shallow strip needs only a sliver of the square swatch.
        # Leave printed and embroidered panels on their own atlas islands.
        uv=(0,0,1,1)
        if not hasattr(self,'title'):
            width=(span[1]-span[0])*.145
            tall=(t1-t0)*.59
            if hem:
                tall-=sum(hem(a) for a in np.linspace(*span,13))*.59/13
            if width>tall*1.36:
                used=np.clip(1.17*tall/width,.056,1.)
                uv=(0,.5-used*.5,1,used)
            elif tall>width*1.45:
                used=np.clip(1.17*width/tall,.056,1.)
                uv=(.5-used*.5,0,used,1.)
        if self.path=='Wayfarer' and not hasattr(self,'title') and mat==blue and t1>=.95:
            self.shoulder_panels=getattr(self,'shoulder_panels',[])+[(len(self.p),m,n)]
        self.grid(n,m,at,mat,False,uv)
    if t0<-.19 and t1>.8 and off<.005:
        # Return the hem inside the garment. BG3 culls the back of each
        # triangle, so an open skirt otherwise shows the scenery behind it.
        def lining(u,v):
            point=at(u,v*.25)
            point[[0,2]]*=1-.56*v
            return point
        self.grid(n,6 if self.full else 2 if not self.lod else 1,lining,mat,True)
        self.stitch(at,.014,103,cord,r=.00165)
    if trim is not None:
        for y in ([0] if low else [])+([1] if top and t1<.95 else []):
            self.tube([at(i/n,y) for i in range(n+1)],.0028,trim)
    return at
 def line(self,mat,path,r=.002):
    self.tube([self.b.point(*p) for p in path],r,mat)
 def sleeve(self,side,begin,end,mat,puff,trim,fold=0,seam=None):
    cut=self.b.pattern.sleeve(side)
    long=end-begin>.45
    def at(u,v):
        a=u*2*pi;t=begin+(end-begin)*v
        center=cut.center(t)
        radius=cut.radius(t,a)
        # Light shirts follow the two principal axes separately. The allowance
        # grows locally at rolled cuffs and gathered seams, not along the arm.
        radial=np.array([cos(a),sin(a)])
        elbow=exp(-((t-.532)/.126)**2)
        pinch=sin(28*v+2.17*cos(2*a+.54)+1.2*sin(3*a+v*6))
        bias=.00145*sin(6*a+v*3)+.00085*sin(11*a-v*4)
        rolled=.0034*exp(-((v-.946)/.046)**2) if end<.88 else 0
        if long:
            fullness=.36 if self.path=='Enthraller' else .23
            gather=sin(pi*v)**.87
            if self.path=='Enthraller':gather*=1+.33*sin(2*pi*(v-.5))
            loose=(.0064+min(.0074,puff*.54)+fold*gather*fullness+rolled+
                bias*(.78+.22*elbow)+pinch*(.00135+.0024*elbow)*gather)
            if puff>.023:loose+=.009*gather
            if end>.88:loose-=.002*blend(v,.84,1)
        else:
            loose=.0064+.599*puff+.001*sin(4*a+v*4)+.47*fold*sin(v*pi)
            if begin>.4:loose+=.0015
        if self.path=='Enthraller' and long:
            loose+=.0072*exp(-((v-.826)/.09)**2)+.0023*cos(11*a+.9*v)*blend(v,.64,.85)
        if long and begin<0:
            # Elbow compression and gathering into the narrower finished cuff.
            pinch=exp(-((t-.532)/.107)**2)
            crease=cos(74*t+2.9*cos(2*a+t*3)+.73*sin(5*a))
            loose+=.0028*pinch*crease+.00183*exp(-((v-.878)/.079)**2)*sin(14*a+4*v)
        xy=radius+self.s*loose*radial
        if begin<0:
            # Follow the slope of the shoulder. Bury the small end in the yoke.
            f=blend(t,begin,.065)
            xy*=.43+.57*f
            xy[0]-=.031*self.s*(1-f)
        return center+cut.radial@xy
    ring=(20,15,11,8)[self.lod]
    cuts=(28,18,12,8)[self.lod] if end-begin>.45 else (7,5,4,3)[self.lod]
    if self.code.startswith('GTY_') and self.lod==3 and begin<0:
        # Preserve the shallow arc at the front of the Gith armhole.
        ring=10
        if long:cuts=10
    if self.full:ring,cuts=32,42 if end-begin>.45 else 15
    sleeve_uv=(0,0,1,1)
    if not long:
        tall=min(.88,(end-begin)*1.46)
        sleeve_uv=(0,.50-.5*tall,1,tall)
    self.grid(ring,cuts,at,mat,side<0,sleeve_uv)
    # Turn the cloth back from the last ring to the arm so the cuffs
    # retain depth from below, even when the elbow bends.
    def facing(u,v):
        f=1-.4*v
        t=begin+(end-begin)*f
        pivot=cut.center(t)
        return pivot+(at(u,f)-pivot)*(1-.59*v**.78)
    self.grid(ring,6 if self.full else 2 if not self.lod else 1,facing,mat,side<0)
    if begin>.5:
        def upper(u,v):
            t=begin+(end-begin)*v*.28
            pivot=cut.center(t)
            return pivot+(at(u,v*.28)-pivot)*(1-.62*v)
        self.grid(ring,4 if self.full else 1,upper,mat,side>0)
    if trim is not None:
        for v in ((.928,1) if self.full else (1,)):self.tube([at(i/32,v) for i in range(33)],.00265,trim)
        self.stitch(at,.963,36,linen if mat!=linen else brown,r=.00113)
    if (long and not hasattr(self,'title') and self.path in ('Wayfarer','May') and not getattr(self,'own_cut',False)):
        # A shirt turned up twice. The return disappears into the inside of
        # the sleeve at each end. The second turn rides higher at the outer
        # elbow, with a pair of shallow diagonal pulls across the fold.
        def rolled(u,v):
            a=2*pi*u
            start=.838+.017*cos(a+side*.37)+.016*sin(3*a+side)
            high=1+.002*sin(a+.74*side)
            f=start+v*(high-start)
            pivot=cut.center(begin+f*(end-begin))
            p=at(u,min(1,f))
            valley=.51+.116*sin(a*2+side)+.041*sin(3*a)
            line=exp(-((v-valley)/.063)**2)
            ridges=sin(5*a+side+v*4)+.47*sin(11*a-v*2.7)
            relief=(.0065+.006*sin(pi*v)**.68+.00162*ridges
                -.005*line+.0017*sin(3*a-3*v)*cos(8*v))
            turned=blend(v,0,.132)*(1-blend(v,.87,1))
            return p+unit(p-pivot)*self.s*(turned*relief-.0034*(1-turned))
        turns=18 if self.full else (11,8,6,4)[self.lod]
        self.grid(ring,turns,rolled,linen,side<0,(.08,.32,.82,.16))
        if self.full:self.stitch(rolled,.195,59,cord,r=.00081)
    if end-begin>.48 and not self.lod:
        for u in (.16,.64):
            self.tube([at(u,j/42) for j in range(5,40)],.00215,seam if seam is not None else brown if mat==ink else cord)
    if end>.88 and begin<0:
        band=wine if self.path=='Enthraller' else belt
        for v in (.931,.99):
            self.tube([at(j/32,v) for j in range(33)],.003,band)
        self.bead(at(.25,.958),.0042,gold)
    return at


 def badge(self,a,t,offset):
    if self.lod>1:return
    if not hasattr(self,'title'):
        from Woven import seal
        seal(self,a,t,offset)
        return
    from Insignia import brooch
    start=len(self.p)
    brooch(self,a,t,offset,gold)
    self.pin=(start,len(self.p))
 def decorate(self):
    from Cuts import cuts
    if paths[self.path] in cuts and not hasattr(self,'title'):
        # A starter cut to its own concept sheet replaces the shared pattern.
        self.own_cut=True
        self.level=0 if self.full else self.lod+1
        self.rate=[1,.72,.48,.33,.23][self.level]
        self.points=lambda n,at,r,mat:self.tube([at(t) for t in np.linspace(0,1,n)],r,mat)
        cuts[paths[self.path]](self)
        self.panels=np.zeros(len(self.p),dtype='u1')
        for start,end,kind in self.groups:self.panels[start:end]=kind
        return
    p=self.path;b=self.b;pt=b.point;s=self.s
    def folds(a,v):return (.0045*sin(16*a+v*1.6)+.0027*sin(28*a-v))*max(.08,1-v)**.8
    for side in (-1,1):
        if p!='Ruler':
            end={'Enthraller':.97,'Wayfarer':.66,'Warden':.99,'May':.54}[p]
            sleeve=self.sleeve(side,-.20,end,ink if p=='Warden' else linen,.002,{'Enthraller':cord,'Warden':brown}.get(p),.013 if p=='Enthraller' else .008)
            if p=='Enthraller' and not self.lod:
                # Short cuff ties on the outside of each wrist.
                base=sleeve(.21,.934)
                for sign in (-1,1):
                    self.tube([base+s*np.array([side*.013*sin(t),-.009*(1-cos(t)),sign*.015*sin(t/2)]) for t in np.linspace(0,2*pi,18)],.00175,brown)
                    self.tube([base+s*np.array([side*(.011*v+.003*sin(5*v)),-.061*v,sign*.014*v]) for v in np.linspace(0,1,12)],.00162,brown)
                self.bead(base,.0045,brown)
            if p=='Wayfarer':
                cap=self.sleeve(side,-.17,.145,blue,.018,brown,.002)
                self.stitch(cap,.825,43,cord,r=.002)
        elif side>0:
            for j in range(3):
                armour=self.sleeve(side,-.15+.106*j,.17+.107*j,red,.037-.008*j,orange,.004)
                self.stitch(armour,.86,39,linen,r=.0018)
                for u in [.13,.37,.63,.87]:self.bead(armour(u,.815),.0063,gold)
            for h in (0,1):
                self.sleeve(side,.377+h*.033,.41+h*.033,brown,.008,cord,.001)
        if p=='Ruler':self.sleeve(side,.69,.97,linen,.004,cord,.002)
    self.after_sleeves=len(self.p)
    if p=='Wayfarer':
        self.wrap(-.235,.98,blue,hem=lambda a:.017*cos(5*a)+.053*max(cos(6*a),0)**3,wave=folds,trim=cord,m=22)
        leather=self.wrap(.18,.735,brown,.009,hi=lambda a:-.042*sin(a),trim=belt,m=12)
        # Cut the doublet on the bias. Fold the copper-coloured underside
        # of its left panel back towards the throat in a single tapered line.
        def slope(a):
            u=max(0,min(1,(a+1.39)/1.61))
            return .401+.301*u**1.54
        def lower(a):
            left=blend(a,-2.36,-1.34)
            right=blend(a,.22,1.46)
            return (.502*(1-left)+left*slope(a))*(1-right)+.502*right
        flap=self.wrap(.53,1.015,blue,.017,hem=lambda a:lower(a)-.53,hi=lambda a:-.065*max(0,cos(a)),trim=brown,m=16,n=82)
        self.stitch(flap,.036,95)
        def facing(u,v):
            a=-1.39+1.61*u-(.094*v+.056*sin(pi*v))*u**3
            t=slope(a)+.002+(.011+.159*u**2)*v+.008*u**4
            roll=.011*sin(pi*v)*u+.004*u**2
            return pt(a,t,.026+roll)
        nx,ny=(42,8) if self.full else [(32,6),(23,4),(14,3),(10,2)][self.lod]
        self.grid(nx,ny,facing,orange,False,(0,.27,1,.4))
        for v in (0,1):
            self.tube([facing(i/nx,v) for i in range(nx+1)],.0024,brown,5)
        self.tube([facing(1,v) for v in np.linspace(0,1,13)],.0026,brown)
        self.stitch(facing,.15,36,linen,lo=.11)
        self.stitch(facing,.89,32,linen,lo=.28)
        # Two-piece back yoke with the same bound edge as the shoulder seam.
        yoke=self.wrap(.747,.97,blue,.014,span=(1.8,4.48),hem=lambda a:.015*cos(a),trim=brown,m=11,printkey='yoke')
        self.stitch(yoke,.068,47)
        collar=self.neckband(blue,orange,cord,'ferry')
        # Carry the lapel seam up into the notch of the sailor's collar.
        # Match the tangent of the bound edge at the turnover.
        start=facing(1,1)
        end=collar(.54,.94)
        def seam(v):
            return (1-v)*start+v*end+s*np.array([.012,-.004,-.012])*sin(pi*v)
        self.tube([seam(v) for v in np.linspace(0,1,16)],.0026,brown,5)
        for side in (-1,1):
            self.line(belt,[(side*1.08,t,.013) for t in np.linspace(.212,.52,15)],.003)
            self.line(brown,[(side*.9,t,.017) for t in np.linspace(-.19,.124,12)],.0034)
        # Sink the placket under both the waist strap and diagonal overlap.
        self.line(belt,[(.42,t,.012-.013*blend(t,.623,.698)) for t in np.linspace(.19,.698,38)],.00255)
        for t in (.333,.468):
            tab=self.wrap(t-.025,t+.024,belt,.018,span=(.195,.67),n=13,m=4,trim=brown)
            for edge in (.18,.82):self.stitch(tab,edge,11,cord,r=.00081)
            self.rivet(.24,t,.022)
            for d in (-1,1):
                self.line(cord,[(.25+.32*v,t+d*.018*sin(pi*v)**.78,.022+.015*v+.007*sin(pi*v)) for v in np.linspace(0,1,16)],.0027)
            # Carved bone with convex ends and a turned waist held by two
            # loops of waxed thread. Axis runs diagonally across the placket.
            lo,hi=pt(.46,t-.024,.036),pt(.672,t+.031,.036)
            axis=unit(hi-lo)
            v1=unit(np.cross(axis,[0,0,-1]));v2=np.cross(axis,v1)
            profile=curve([(0,.05),(.043,5),(.145,7),(.32,8.2),(.48,6.45),(.56,6.5),(.78,8.8),(.949,7.3),(1,.05)])
            def peg(u,v):
                return lo+v*(hi-lo)+s*(float(profile(v))*.001*(cos(2*pi*u)*v1+sin(2*pi*u)*v2)+v1*.0028*sin(pi*v))
            self.grid(14 if self.full else 6,20 if self.full else 8,peg,suede,True,(.25,.25,.24,.31))
            for v in (.43,.51,.59):self.tube([peg(u,v) for u in np.linspace(0,1,16)],.00163,belt)
        self.badge(.49,.748,.014)
    if p=='Enthraller':
        self.wrap(-.213,.985,linen,.002,hem=lambda a:.03*cos(7*a),wave=folds,trim=cord,m=18)
        self.wrap(-.115,.993,wine,.012,hem=lambda a:-.085*cos(a*3),wave=folds,trim=rose,m=20)
        for side in (-1,1):
            for bias in (0,.049):
                self.line(belt if bias==0 else brown,[(side*(.748+bias+.12*cos(t*5)),t,.017-.016*blend(t,.623,.715)) for t in np.linspace(-.034,.72,31)],.0021)
            for i in range(8):
                t=.07+i*.07
                for d in (-1,1):
                    self.rivet(side*(1.085+.099*d),t,.016,.0047)
                    if i<7:
                        self.line(rose,[(side*(1.085+.099*d),t,.018),(side*1.085,t+.032,.023),(side*(1.085-.099*d),t+.069,.018)],.00265)
        # Loose, asymmetric wrapped cowl, open above the chin.
        # Gather the gauze before it meets the arm, so the sleeve cannot
        # pass through its loose hem. The broad hanging tip stays on the jack.
        def scarfHem(a):
            point=.65+.264*abs(sin(a+.37))**.66
            shoulder=blend(abs(sin(a)),.52,.94)
            return (point*(1-shoulder)+.949*shoulder)-.65
        scarf=self.wrap(.65,1.063,rose,.026,hem=scarfHem,wave=lambda a,v:.0051*cos(v*17+sin(a*3)),m=22,trim=rose)
        self.stitch(scarf,.054,106,rose)
        # One end of the scarf hangs down over the bodice.
        edge_first=len(self.p)
        end=self.wrap(.487,.975,rose,.041,span=(-.66,-.24),hem=lambda a:.04*sin(8*a),wave=lambda a,v:.006*sin(27*a+3*v)+.002*cos(53*a),m=21,n=12,trim=rose,top=False,printkey='scarf')
        for i in range(14):
            q=end((i+.5)/14,0)
            self.tube([q,q+s*np.array([0,-.013-.005*sin(i*234),-.003])],.00176,rose,4)
        self.scarf_range=(edge_first,len(self.p))
        cowl=self.neckband(rose,wine,rose,'cowl')
        for v in (.25,.49,.68):
            self.tube([cowl(u,v+.103*sin(4*pi*u+v)) for u in np.linspace(0,1,73)],.0031,rose)
        self.badge(.482,.688,.022)
        # Red centre-back cross-stitch on the folded wings of the jack.
        for j in range(7):
            y=.303+.057*j
            for sign in (-1,1):
                self.line(red,[(pi+.063*sign*(1-2*v),y+.041*v,.021) for v in np.linspace(0,1,6)],.00138)
        for k in (-1,1):
            self.wrap(-.143,.144,wine,.021,span=(pi-.51 if k<0 else pi-.077,pi+.078 if k<0 else pi+.51),
                      hem=lambda a:.21*abs(a-pi-.19*k),m=8,n=18,trim=brown)
    if p=='Ruler':
        self.wrap(-.27,.99,ivory,.002,hem=lambda a:.035*cos(7*a)+.012*sin(11*a),wave=folds,trim=cord,m=20)
        self.sleeve(-1,-.19,.095,ivory,.008,cord,.002)
        chest=self.wrap(.41,.718,red,.012,trim=brown,m=16,n=90,printkey='ranks')
        for t in (.055,.95):self.stitch(chest,t,95,linen)
        girdle=self.wrap(.065,.392,belt,.019,trim=brown,m=14,wave=lambda a,v:.006*sin(a*2+v*4))
        for t in [.055,.946]:self.stitch(girdle,t,103)
        for i in range(5):
            t=.11+.054*i
            for side in (-1,1):
                self.rivet(-.71+side*.121,t,.027)
                self.line(cord,[(-.71+side*.121,t,.034),(-.71,t+.025,.035),(-.71-side*.121,t+.048,.033)],.0034)
        for side in (-1,1):
            for t in (.13,.335):self.rivet(side*.45,t,.027,.0058)
            self.line(brown,[(side*(.78+.07*cos(t*6)),t,.015) for t in np.linspace(-.245,.071,15)],.0034)
        self.neckband(red,wine,brown,'knot')
        # The Ranks knots the kerchief behind the neck. Leave all three
        # chest chevrons unobstructed, with the two loose tails at the nape.
        def knot(u,v):
            theta=u*2*pi
            radius=sin(.01+.994*pi*v)**.44
            twist=theta+2*v
            w=radius*(.021+.002*cos(4*twist)+.0016*sin(8*twist))
            return pt(pi,.924,.039)+s*np.array([w*sin(theta),.034*(v-.5)+.004*radius*sin(theta),-w*cos(theta)])
        self.grid(32 if self.full else 10,19 if self.full else 7,knot,red,False,(.41,.4,.14,.12))
        for sign in (-1,1):
            def nape(u,v):
                a=pi+sign*(.029+.16*(1-v))+.189*(u-.5)
                t=.92-(1-v)*(.167+sign*.026+.025*abs(u-.5))
                return pt(a,t,.034+.007*cos(6*u+v))
            for reverse in (False,True):
                self.grid(7 if self.full else 3,12 if self.full else 5,nape,red,reverse,(.22,0,.32,1))
            for u in (0,1):self.tube([nape(u,j/14) for j in range(15)],.00148,red)
            self.stitch(nape,.064,6,cord)
        self.badge(.49,.778,.015)
    if p=='May':
        self.wrap(-.295,.96,willow,.001,hem=lambda a:.039*cos(6*a),wave=folds,trim=cord,m=22)
        self.wrap(-.122,.99,suede,.012,hem=lambda a:-.048*sin(3*a),hi=lambda a:-.09*max(0,cos(a))**6,wave=folds,trim=brown,m=19)
        rush=self.wrap(.43,.69,willow,.022,trim=cord,m=9)
        from Woven import uv as cloth_uv
        # A diagonal plait. Each ribbon alternates above and below the
        # opposing strand at every crossing instead of forming a wire grid.
        for i in range(0,32,(1,2,32,32)[self.lod]):
            a=i*pi/16
            for sign in (-1,1):
                def reed(u,v):
                    phase=(u-.5)*.179
                    angle=a+sign*(v-.5)*pi/4+phase
                    relief=sign*.00445*cos(8*pi*v)+.0028*sin(pi*u)**.65
                    return pt(angle,.434+v*.25,.032+relief)
                if self.lod<2:
                    x,y,w,h=cloth_uv['rush']
                    strand=(i*17+i//3+int(sign>0))%4
                    self.grid(3 if self.full else 1,25 if self.full else 12,reed,petal,
                              False,(x+w*(strand+.065)*.25,y,.218*w,h))
        for t in (.426,.674):
            binding=self.wrap(t,t+.021,cord,.041,trim=suede,n=100,m=3)
            self.stitch(binding,.5,108,linen,r=.001)
        self.neckband(linen,ivory,cord,'woven')
        for i in range(0,5,(1,2,2,3)[self.lod]):self.line(cord,[(a,.135+.052*sin(a*2+.65)+i*.018,.026+.003*cos(a*28+i*2)) for a in np.linspace(-pi,pi,112 if self.full else 65)],.0066)
        for sign in (-1,1):
            self.line(cord,[(-.86+sign*(.056+.088*t)+.07*sin(8*t),.148-t*(.266+sign*.063),.037+.007*cos(5*t)) for t in np.linspace(0,1,19)],.0097)
            self.line(cord,[(-.86+sign*.151*sin(ang),.15+.035*cos(ang),.039+.012*sin(ang)) for ang in np.linspace(0,pi*2,22)],.0091)
        for side in [-1,1]:
            for i in range(3):
                t=.243+i*.059
                self.line(belt,[(side*(1.015+.31*u),t+.052*u,.019+.009*sin(u*pi)) for u in np.linspace(0,1,13)],.0031)
                for angle,d in [(1.015,0),(1.325,.052)]:
                    self.bead(pt(side*angle,t+d,.017),.0053,brown)
        # Tucked flower and a tiny leaf-crowned companion peeking out of the pocket.
        pocket=self.wrap(-.114,.062,brown,.051,span=(.22,.846),trim=cord,m=9,n=15,hem=lambda a:-.023*cos(6*(a-.53)))
        for y in (.093,.896):self.stitch(pocket,y,14,linen)
        for angle in (.22,.846):
            self.line(belt,[(angle,t,.052) for t in np.linspace(-.11,.07,10)],.0035)
            self.rivet(angle,.06,.053)
        face=pt(.532,.103,.059)
        def pix(x,y,z):
            return face+s*np.array([.90*x+.426*z,y,.426*x-.90*z])
        self.bead(face,(.034,.033,.034),suede)
        for sign in [-1,1]:
            self.bead(pix(sign*.012,.004,.031),.0042,belt)
            self.bead(pix(sign*.023,-.026,.018),(.009,.007,.011),suede)
            if self.full:
                self.bead(pix(sign*.012-.00082,.0052,.034),.00122,petal)
                for j in range(3):
                    self.tube([pix(sign*(.017+.005*j+.0013*v),-.026-.010*v,.023+.005*sin(pi*v)) for v in np.linspace(0,1,8)],.00231,suede,5)
        self.bead(pix(0,-.002,.034),.0038,cord)
        self.tube([pix(i*.003,-.012+.0004*i*i,.031) for i in range(-4,5)],.00145,brown)
        for i in range(-2,3):
            self.bead(pix(.012*i,.041-.008*abs(i),.009),(.011,.019,.012),willow)
        self.tube([pix(0,.039,.017),pix(.007,.068,.011),pix(.005,.079,.008)],.0028,willow)
        for i in range(2):
            self.bead(pix(.023*(-1)**i,.075,.009),(.02,.008,.01),willow)
        from Insignia import hawthorn
        if self.lod<2:hawthorn(self,willow,cord,petal,gold)
        self.badge(.598,.765,.024)
    if p=='Warden':
        self.wrap(-.39,1.048,ink,.001,wave=folds,trim=cord,m=24)
        coat=self.wrap(-.378,.95,quilt,.021,span=(.24,2*pi-.24),wave=lambda a,v:.004*cos(a*28)+folds(a,v),trim=brown,m=24,n=100)
        self.stitch(coat,.018,97,ivory)
        for side in [-1,1]:
            self.line(brown,[(side*.24,y,.021-.023*blend(y,.811,.86)) for y in np.linspace(-.38,.86,46)],.0032)
            self.line(suede,[(side*.30,y,.021-.025*blend(y,.811,.86)) for y in np.linspace(-.38,.86,46)],.0022)
        for t in [.29,.42,.55,.68,.802]:
            strap=self.wrap(t,t+.044,belt,.033,span=(-.425,.425),n=24,m=4,trim=brown)
            for edge in (.138,.862):
                self.stitch(strap,edge,23,cord,r=.00078)
            for side in [-1,1]:
                self.rivet(side*.374,t+.022,.035,.0043)
                for a in (.28,.308):
                    self.line(gold,[(side*a,t+y,.038+.002*sin(y*71)) for y in np.linspace(-.001,.045,7)],.00157)
                self.line(brown,[(side*.294,t+y,.038) for y in np.linspace(-.001,.045,7)],.0031)
        self.neckband(ink,belt,suede,'stand')
        tab=self.wrap(.56,.86,ink,.027,span=(pi-.49,pi+.49),n=24,m=18,trim=cord,printkey='arch')
        for v in (.04,.96):self.stitch(tab,v,17,cord)
        for a in (pi-.49,pi+.49):
            self.line(cord,[(a,t,.028) for t in np.linspace(.56,.86,18)],.0024)
        self.badge(.623,.706,.031)
        self.line(ink,[(-.86+.056*cos(t),.136+.058*sin(t),.047) for t in np.linspace(0,pi*2,19)],.0063)
        self.line(gold,[(-.86+.091*cos(t),.081+.036*sin(t),.053) for t in np.linspace(0,pi*2,23)],.0052)
        self.line(gold,[(-.86,t,.053) for t in np.linspace(.05,-.108,12)],.006)
        for t in (.018,-.015,-.106):self.bead(pt(-.86,t,.053),(.009,.006,.009),gold)
        for t in (-.065,-.093):self.line(gold,[(-.86,t,.053),(-.747,t,.053)],.0064)
    if p in ['Wayfarer','Warden','Enthraller']:
        strap=self.wrap(.134,.216,belt,.028,trim=brown,m=5,n=72)
        for v in (.125,.875):self.stitch(strap,v,104,cord,r=.00132)
        a=-.64 if p!='Warden' else 0
        self.line(gold,[(a+x,y,.037) for x,y in [(-.115,.139),(-.115,.211),(.115,.211),(.115,.139),(-.115,.139)]],.0042)
        self.line(gold,[(a-.121,.175,.038),(a+.07,.175,.041),(a+.101,.175,.032)],.0029)
        for j in range(5):self.rivet(a+.32+.102*j,.176,.031,.00345)
        for t in (() if self.lod else (a+.213,a-.273,1.183,-1.383,2.52,3.8)):
            def loop(u,v):
                return pt(t+(u-.5)*.104,.115+.12*v,.004+.031*sin(v*pi)**.32)
            self.grid(5 if self.full else 2,12 if self.full else 5,loop,brown)
            for u in (0,1):
                def facing(z,v):
                    return loop(u,v)*(1-z)+pt(t+(u-.5)*.104,.115+.12*v,.005)*z
                self.grid(1,12 if self.full else 5,facing,brown,u==0)
            self.bead(pt(t,.197,.036),.0044,gold)
    # The armholes end at the actual sleeve. A second strip drawn on the
    # chest can protrude through the higher sleeve when the clavicle turns.
    # The single red mend belongs to the right trouser leg on the five starters.

 def save(self,return_parts=False):
    P=np.asarray(self.p,dtype=np.float32);F=np.asarray(self.f,dtype=np.int32);U=np.array(self.uv,np.float32)
    if hasattr(self,'after_sleeves'):
        import Yoke
        # A lift at fixed x,z on the flared base of the collar can pull
        # it past the lip. Keep the whole neck piece and its stitches
        # together. The bias strip already extends beneath the yoke.
        original=P[self.facing].copy()
        Yoke.adjust(self.b,P,F,0 if self.full else self.lod+1)
        P[self.facing]=original
        Yoke.shoulder_seam(self.b,P,self.facing,self.code,getattr(self,'title',self.path))
        if not self.full:
            Yoke.ease(self.b,P,F,self.facing,self.lod+1)
    for start,m,n in getattr(self,'shoulder_panels',()):
        Yoke.weave(P,U,start,m,n)
    if hasattr(self,'pin'):
        from Insignia import seat
        seat(P,F,self.pin,self.full)
    a,b,c=P[F].transpose(1,0,2);da,db=b-a,c-a
    cross=np.cross(da,db);valid=np.linalg.norm(cross,axis=1)>1.e-10
    F=F[valid];da=da[valid];db=db[valid];cross=cross[valid]
    normal=np.zeros_like(P)
    for k in range(3):np.add.at(normal,F[:,k],cross)
    N=unit(normal)
    ta,tb,tc=U[F].transpose(1,0,2)
    s1,t1=(tb-ta).T;s2,t2=(tc-ta).T
    tan=(da*t2[:,None]-db*t1[:,None])*np.sign(s1*t2-s2*t1)[:,None]
    T=np.zeros_like(P)
    for k in range(3):np.add.at(T,F[:,k],tan)
    T=unit(T-N*(T*N).sum(1,keepdims=True))
    for arr in (T,N):
        bad=np.linalg.norm(arr,axis=1)<.9;arr[bad]=[0,0,-1] if arr is N else [1,0,0]
    T=np.column_stack([T,-np.ones(len(T))])
    if getattr(self,'own_cut',False):
        # LSLib cannot read back a model with two vertices alike in every stream.
        from Drape import apart
        U=apart(P,N,U).astype(np.float32)
    J,W=self.skin(P) if hasattr(self,'skin') else self.b.skin(P)
    if hasattr(self,'pin'):
        lo,hi=self.pin
        anchor=hi-1
        J[lo:hi]=J[anchor].copy()
        W[lo:hi]=W[anchor].copy()
    assert np.isfinite(P).all() and np.isfinite(W).all() and len(P)<65535
    r=self.b.r
    d=copy.deepcopy(r.doc)
    # BG3 resolves the model by <file>.Dummy_Root.0 and each object by
    # <file>.<mesh>.<index>. The internal model name must match the former.
    d['scenes'][0]['extensions']['EXT_lslib_profile']['ModelName']='Dummy_Root'
    d['nodes']=d['nodes'][:d['scenes'][0]['nodes'][1]]
    d['scenes'][0]['nodes']=[0,len(d['nodes'])]
    d['nodes'].append({'mesh':0,'skin':0,'name':self.name+'_Mesh'})
    d['skins']=d['skins'][:1]
    d['accessors']=[];d['bufferViews']=[]
    data=bytearray()
    def store(name,array,dt=5126):
        idx=len(d['accessors']);C=array.reshape(len(array),-1)
        n=C.shape[1];types={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}
        C=C.astype({5126:'<f4',5123:'<u2',5121:'u1'}[dt])
        view=dict(buffer=0,byteLength=C.nbytes,byteOffset=len(data))
        if n<16:view['target']=34963 if n==1 else 34962
        d['bufferViews'].append(view)
        e=dict(name=name,bufferView=idx,componentType=dt,count=len(C),type=types[n])
        if name=='POSITION':e.update(min=C.min(0).tolist(),max=C.max(0).tolist())
        if name=='COLOR_0':e['normalized']=True
        d['accessors'].append(e);data.extend(C.tobytes());data.extend(bytes(-len(data)%4))
        return idx
    m=d['meshes'][0];m['name']=self.name+'_Mesh'
    m['extensions']['EXT_lslib_profile'].update(LOD=0,LODDistance=100)
    colors=np.zeros((len(P),4),np.uint8);colors[:,3]=255
    if hasattr(self,'panels'):colors[:,2]=self.panels
    if hasattr(self,'cut'):colors[:,1]=self.cut(P)
    m['primitives']=[dict(attributes={'POSITION':store('POSITION',P),'NORMAL':store('NORMAL',N),'TANGENT':store('TANGENT',T),'COLOR_0':store('COLOR_0',colors,5121),'TEXCOORD_0':store('TEXCOORD_0',U),'JOINTS_0':store('JOINTS_0',J,5121),'WEIGHTS_0':store('WEIGHTS_0',W)},indices=store('Indices',F.ravel(),5123),material=0)]
    d['meshes']=[m]
    d['skins'][0]['inverseBindMatrices']=store('Bind Matrices',r.bind)
    d['buffers']=[dict(byteLength=len(data))]
    if return_parts:return d,data
    js=json.dumps(d,separators=(',',':')).encode('utf-8')
    js+=b' '*(-len(js)%4)
    out=cache/(self.name+'.glb')
    out.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data)
    return dict(name=self.name,low=P.min(0).tolist(),high=P.max(0).tolist(),faces=len(F))
def build(code):
    b=Shape(Rig(refs/(code+'.glb')))
    meta={}
    for path in paths:
        from Distance import export
        g=Garment(b,path,code);g.decorate();meta[path]=g.save()
        export(g)
    (cache/(code+'.json')).write_text(json.dumps(meta,indent=2))
    print(code,flush=True)
if __name__=='__main__':
    for code in (sys.argv[1:] or [f.stem for f in refs.glob('*.glb')]):build(code)

