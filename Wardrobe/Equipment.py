"""Parametric patterns for the five sets. Coordinates are in metres, Y up, -Z forward."""
from model import (Rig,Shape,Garment,unit,paths,refs,cache,np,curve,pi,sin,cos,exp,sqrt,
                   PchipInterpolator,blue,orange,brown,linen,wine,rose,ink,quilt,willow,suede,red,ivory,gold,belt,cord,petal)
from Distance import export
from functools import lru_cache
import sys,json,copy

trim={'Wayfarer':blue,'Enthraller':wine,'Ruler':red,'May':willow,'Warden':ink}
class Piece(Garment):
    def __init__(self,body,path,code,lod=0):
        super().__init__(body,path,code,lod)
        self.name='FK_'+paths[path]+self.kind+'_'+code
        self.level=lod
        self.rate=[1,.72,.48,.33,.23][lod]
        self.accent=trim[path]
        self.s=float(np.clip(self.s,.8,1.18))

    def patch(self,n,m,fn,mat,flip=False,uv=(0,0,1,1)):
        self.grid(max(3,round(n*self.rate)),max(1,round(m*self.rate)),fn,mat,flip,uv)

    def points(self,n,at,r,mat):
        self.tube([at(t) for t in np.linspace(0,1,n)],r,mat)

    def ring(self,at,v,r,mat):
        self.tube([at(u,v) for u in np.linspace(0,1,49)],r,mat,7)

    def studs(self,at,u,v,r=.0043):
        if self.level>1:return
        self.bead(at(u,v),r*1.35,belt)
        self.bead(at(u,v),r*1.56,gold)

    def skin(self,P):
        # A strap close to the other shin must not stretch between the legs.
        j,w=self.b.skin(P)
        names=np.array(self.b.r.names)[j]
        right=np.char.startswith(names,'Hip_R')|np.char.endswith(names,'_R')
        left=np.char.startswith(names,'Hip_L')|np.char.endswith(names,'_L')
        forbidden=((P[:,0:1]>.016)&right)|((P[:,0:1]<-.016)&left)
        w[forbidden]=0
        bad=w.sum(axis=1)<.01
        if bad.any():
            j[bad,0]=np.where(P[bad,0]>0,self.b.r.names.index('Hip_L'),self.b.r.names.index('Hip_R'))
            w[bad,0]=1
        return j,w/w.sum(axis=1,keepdims=True)

    @lru_cache(maxsize=1)
    def leg(self):
        # Sample the width of the leg along the dominant load-bearing joints.
        r=self.b.r
        hip,knee,ankle=(r.bones[k+'_L'] for k in ('Hip','Knee','Ankle'))
        h,k,a=float(hip[1]),float(knee[1]),float(ankle[1])
        x,y,z=r.pos.T
        rows=[]
        for t in (0,.12,.23,.35,.47,.59,.72,.84,1.,1.15,1.32,1.50,1.67,1.82,2.0):
            yc=a+(k-a)*min(t,1)+(h-k)*max(0,t-1)
            q=r.pos[(x>0)&(x<hip[0]*2.24)&(abs(y-yc)<(k-a)*.105)]
            if not len(q):q=r.pos[(x>0)&(x<hip[0]*2.24)&(abs(y-yc)<(k-a)*.2)]
            outer,front,back=np.quantile(q[:,0],.975),np.quantile(q[:,2],.02),np.quantile(q[:,2],.98)
            cx=hip[0]*(.93+.07*max(0,min(1,(1.75-t)*1.5)))
            rx=max(.034*self.s,min(outer-cx,hip[0]*.91))
            rz=max(.041*self.s,(back-front)*.49)
            cz=(front+back)*.5
            if t<.24:
                cz=ankle[2]-.008*self.s
                rz=min(.06*self.s,rz)
            rows.append((t,cx,rx,cz,rz))
        rows=np.array(rows)
        rows[1:-1,1:]=.25*rows[:-2,1:]+.5*rows[1:-1,1:]+.25*rows[2:,1:]
        return a,k,h,PchipInterpolator(rows[:,0],rows[:,1:])

class Trousers(Piece):
    kind='Legs'
    def cut(self,P):
        # Green channel 20 is the Pants vertex cut on the game’s high boots.
        return self.paint
    def boot_line(self,k):
        # BG3 moves every hidden vertex to the origin. No face may connect
        # the two regions, even along the raised seams. Duplicate the rim
        # with identical positions, UVs and weights for the unbooted look.
        points=np.asarray(self.p)
        faces=np.asarray(self.f)
        hidden=points[faces,1].max(axis=1)<=k*.746
        rim=np.intersect1d(faces[hidden],faces[~hidden])
        indices=np.arange(len(points))
        indices[rim]=len(points)+np.arange(len(rim))
        faces[hidden]=indices[faces[hidden]]
        self.p.extend(points[rim])
        self.uv.extend(np.asarray(self.uv)[rim])
        self.f=faces.tolist()
        self.paint=np.zeros(len(self.p),np.uint8)
        self.paint[faces[hidden]]=20
    def decorate(self):
        a,k,h,measure=self.leg()
        from Cuts import trousers
        title=getattr(self,'title',None) or paths[self.path]
        if title in trousers:
            # Cut to this outfit's own sheet: the pattern draws every panel,
            # and only the line a tall boot hides is common to all sets.
            from Drape import Leg
            self.own_cut=True
            trousers[title](self,Leg(self))
            self.boot_line(k)
            return
        crotch=k+.695*(h-k)
        fit={'Wayfarer':.010,'Enthraller':.004,'Ruler':.009,'May':.013,'Warden':.007}[self.path]
        cloth=[belt,brown,belt,brown,belt][list(paths).index(self.path)]
        if hasattr(self,'cloth'):cloth=self.cloth
        for side in (-1,1):
            def at(u,y,offset=0):
                t=min(1.,(y-a)/(k-a))+max(0.,(y-k)/(h-k))
                angle=2*pi*u-pi/2
                cx,rx,cz,rz=measure(max(0,min(t,1.695)))
                extra=.004+fit*(.39+.61*min(1,max(0,(t-.51)*2)))
                ripple=sin(42*t+1.6*cos(3*angle+5*t)+side*.8)+.5*sin(69*t+angle*4)
                peak=exp(-((t-.97)/.24)**2)
                extra+=.0032*ripple*(peak+.49)+.0022*sin(angle*11+4*t)
                rx=min(cx-.002,rx+self.s*extra)
                rz+=self.s*extra
                X=cx+rx*sin(angle)
                Z=cz-rz*cos(angle)
                if y>=crotch-1e-6:
                    # Each half joins the other along the centre front and back seams.
                    v=max(0,y-crotch)/(self.b.y+self.b.h*.117-crotch)
                    blend=min(1,v*1.7)
                    alpha=(u-.5)*pi
                    wp,cp,dp=self.b.profile(round((y-self.b.y)/self.b.h,4))
                    px=(wp+.002*self.s)*cos(alpha)*(1+.11*sin(alpha)**2)
                    pz=cp+(dp+.004*self.s)*sin(alpha)*(1+.17*cos(alpha)**2)
                    X=(1-blend)*(X-(cx-rx)*max(0,-sin(angle))**4)+blend*px
                    Z=(1-blend)*Z+blend*pz
                return np.array([side*(X+offset*self.s*sin(angle)),y,Z-offset*self.s*cos(angle)])
            bottom=a*.76;top=self.b.y+self.b.h*.117
            def bar(u,v):return at(u,bottom+(crotch-bottom)*v)
            self.patch(38,57,bar,cloth,side<0,(0,.02,1,.75))
            self.patch(38,16,lambda u,v:at(u,crotch+(top-crotch)*v),cloth,side<0,(0,.77,1,.22))
            # Turned ankle, raised outseam and a curved double seam at the knee.
            if self.level<3:
                for u in (.48,.513):
                    self.tube([at(u,y,.0006) for y in np.linspace(bottom,top,62)],.0024,brown if cloth==belt else belt)
                def knee(u,v):return at(.069+.365*u,k+(h-k)*(.08-.066*sin(u*pi)+.027*v),.0014)
                self.patch(23,2,knee,brown,side<0,(.12,.51,.5,.04))
                self.stitch(knee,.52,18,cord,r=.001)
            self.ring(bar,0,.0036,cloth)
            if hasattr(self,'breeches'):self.breeches(at,side,k,h)
            if side==-1:
                def twig(t,dx=0,dz=0):
                    u=.286+.038*t+.016*sin(t*9)+.005*cos(t*22)+dx
                    return at(u,k+(h-k)*(.19+.455*t+dz),.004)
                self.tube([twig(t) for t in np.linspace(0,1,29)],.0037,red,7)
                for i in range(7):
                    v=.085+.129*i
                    sign=(-1)**i
                    self.tube([twig(v,sign*t*.049,.072*t*t) for t in np.linspace(0,1,8)],.00225,red)
                    if self.full:
                        self.tube([twig(v,t*.014,.031-t*.011) for t in (-1,0,1)],.00138,cord)
            elif self.level<3:
                # A discreet welt pocket set on the opposite thigh.
                slot=lambda u,v:at(.37+u*.129,k+(h-k)*(.383+.11*u+.05*v),.003)
                self.patch(14,3,slot,self.accent,side<0,(.2,.35,.2,.08))
                self.stitch(slot,.76,12,r=.0012)
        self.boot_line(k)

class Boots(Piece):
    kind='Boots'
    def skin(self,P):
        # A wide cuff can cross the centre plane in the bind pose. Bind each
        # half only to its own leg, even where the two boots overlap.
        j,w=self.b.skin(P)
        names=self.b.r.names
        for slc,this,other in [(slice(None,self.split),'_R','_L'),(slice(self.split,None),'_L','_R')]:
            weights=np.zeros((len(P[slc]),len(names)))
            mirror=np.array([names.index(n.replace(other,this)) if other in n and n.replace(other,this) in names else i for i,n in enumerate(names)])
            np.add.at(weights,(np.arange(len(weights))[:,None],mirror[j[slc]]),w[slc])
            j[slc]=np.argsort(-weights,axis=1)[:,:4]
            w[slc]=np.take_along_axis(weights,j[slc],axis=1)
        return j,w
    def decorate(self):
        a,k,h,measure=self.leg()
        from Cuts import shoes
        title=getattr(self,'title',None) or paths[self.path]
        if title in shoes:
            # Cut to this outfit's own sheet, round the measured foot.
            from Drape import Foot
            self.own_cut=True
            shoes[title](self,Foot(self))
            return
        r=self.b.r
        p=r.pos[(r.pos[:,0]>0)&(r.pos[:,1]<a*1.14)]
        toe=p[:,2].min()-.022*self.s
        heel=p[:,2].max()+.013*self.s
        length=heel-toe
        fx=r.bones['Ankle_L'][0]
        width=max(.05*self.s,(p[:,0].max()-p[:,0].min())*.53+.006*self.s)
        heelwidth=min(width*.91,fx-.009)
        width=min(width,fx-.01)
        top=k*(.87 if self.path!='May' else .846)
        leather={'Wayfarer':brown,'Enthraller':belt,'Warden':belt,'May':suede,'Ruler':brown}[self.path]
        if hasattr(self,'leather'):leather=self.leather
        for side in (-1,1):
            if side==1:self.split=len(self.p)
            # A broad toebox tapers at the arch. The upper recedes to the
            # instep, then continues up the shin with a series of soft folds.
            def shoe(u,v,add=0):
                theta=2*pi*u-pi
                si,co=sin(theta),cos(theta)
                sgn=lambda x:x*(1+.168*(1-x*x))
                f=.5+.5*sgn(co)
                xt=fx+.009*self.s*f+.004*sin(pi*f)*self.s
                z=heel-length*f
                w=width*(.84+.215*f-.127*exp(-((f-.374)/.169)**2))
                x=xt+sgn(si)*(w+add)
                z-=co*add
                # Curved toe and a small heel with a step under the arch.
                low=-.002+.016*max(0,(f-.79)/.21)**2+.013*exp(-((f-.393)/.14)**4)
                y=low+.026*self.s*v
                if v<=1:return np.array([x*side,y,z])
                t=v-1
                blend=t**2*(1+.28*t-.28*t*t)
                tight=.98+.03*sin(pi*t)-.058*t
                x=xt+(x-xt)*tight
                z=heel*.035+(z-.001)*.965
                ankle=a+.071*self.s
                cx,rx,cz,rz=measure(min(.47,(ankle-a)/(k-a)))
                x=(1-blend)*x+blend*(cx+min(fx-.005,rx+.017*self.s)*si)
                z=(1-blend)*z+blend*(cz-(rz+.019*self.s)*co)
                y=(1-t)*y+t*ankle-(.016+.052*f)*self.s*sin(pi*t)*.37
                # Keep the vamp rounded above the sole.
                y+=.009*self.s*sin(2*pi*t)*f
                return np.array([x*side,y,z])
            def shaft(u,v,add=0):
                theta=2*pi*u-pi
                ankle=a+.071*self.s
                yc=ankle+(top-ankle)*v+.01*self.s*sin(theta-.68)*v**3
                t=(yc-a)/(k-a)
                cx,rx,cz,rz=measure(max(0,min(1,t)))
                wrinkle=sin(28*v+2*cos(theta*3-v*4))+.45*sin(50*v+theta*2)
                bump=(.0047*wrinkle*(1-v)+.0023*cos(9*theta+3*v))*min(1,v*6)
                flare=.011*max(0,v-.68)*3.125
                dx=min(fx-.005,rx+(.017+bump+flare)*self.s)+add
                dz=rz+(.019+bump+flare)*self.s+add
                return np.array([side*(cx+dx*sin(theta)),yc,cz-dz*cos(theta)])
            sole=lambda u,v:shoe(u,v,.003*self.s)
            self.patch(44,4,sole,belt,side<0,(0,.32,1,.12))
            self.patch(44,12,lambda u,v:shoe(u,v+1),leather,side<0)
            self.patch(44,25,shaft,leather,side<0)
            # Close the bottom of the sole and the narrow welt ledge.
            def base(u,v):
                p=sole(u,0)
                p[0]=p[0]*(1-v)+v*fx*side
                return p
            self.patch(44,5,base,belt,side>0)
            self.patch(44,1,lambda u,v:sole(u,1)*(1-v)+v*shoe(u,1.016),belt,side<0)
            self.ring(sole,.88,.0036,brown)
            self.ring(sole,.2,.0027,belt)
            self.stitch(sole,.69,62,cord,r=.0013)
            # Rolled cuff with a return inside the boot opening.
            depth={'Wayfarer':.262,'Ruler':.117,'May':.112,'Enthraller':.185,'Warden':.197}[self.path]
            cuff=lambda u,v:shaft(u,1-depth*(1-v),(.008+.003*sin(pi*v))*self.s)
            cuff_mat=leather if self.path!='Ruler' else red
            if getattr(self,'road',False) and self.i!=4:cuff_mat=self.accent
            self.patch(44,7,cuff,cuff_mat,side<0)
            self.patch(44,2,lambda u,v:shaft(u,1-.092*v,(.008-.020*v)*self.s),leather,side<0)
            self.ring(cuff,.026,.0037,belt)
            self.ring(cuff,.93,.0026,self.accent)
            self.stitch(cuff,.123,46,r=.0013)
            if hasattr(self,'greave'):
                self.greave(shaft,shoe,cuff,side)
                continue
            if self.level>=3:continue
            def strap(lo,hi,mat,offset,tilt=0):
                fn=lambda u,v:shaft(u,lo+(hi-lo)*v+tilt*sin(2*pi*u),offset*self.s)
                self.patch(43,4,fn,mat,side<0,(0,.13,1,.34))
                self.ring(fn,.9,.0021,cord if self.path=='May' else belt)
                return fn
            if self.path in ('Ruler','May'):
                ribbon=red if self.path=='Ruler' else linen
                for j in range(5 if self.path=='Ruler' else 4):
                    low=.018+j*(.152 if self.path=='Ruler' else .207)
                    strap(low,low+(.186 if self.path=='Ruler' else .146),ribbon,.004+.001*j,(-1)**j*.084)
                self.tube([shaft(.657+.04*sin(t*4),.84-.38*t,.012+.011*t) for t in np.linspace(0,1,19)],.008,ribbon)
                self.bead(shaft(.657,.833,.014),(.015,.013,.012),ribbon)
            else:
                # The Warden's pair has a reinforced tongue. The Murmur uses crossed cords.
                if self.path=='Warden':
                    self.patch(14,15,lambda u,v:shaft(.431+.138*u,v*.795,.006),ink,side<0)
                if self.path=='Enthraller':
                    for j in range(6):
                        v=.082+.115*j
                        for q in (-1,1):
                            self.bead(shaft(.5+q*.079,v,.005),.006,gold)
                            self.tube([shaft(.5+q*.079*(1-2*u),v+.115*u,.011) for u in np.linspace(0,1,9)],.0032,rose)
                else:
                    for low in ([.088,.595] if self.path=='Warden' else [.102]):
                        band=strap(low,low+.111,belt,.009,.039)
                        def pin(u,v):return shaft(.628+.077*u,low+.021+.101*v,.015)
                        self.tube([pin(u,v) for u,v in [(0,0),(1,0),(1,1),(0,1),(0,0)]],.0035,gold)
                        self.tube([pin(.36,.45),pin(.99,.48)],.0025,gold)
                for u in (.73,.77):
                    self.tube([shaft(u,v,.002) for v in np.linspace(0,1-depth,31)],.0025,belt)
            if self.level==0:
                for j in range(9):
                    vf=.17+j*.071
                    self.bead(shaft(.756,vf,.004),.0027,cord)
                # Raised toe-cap seam and contrasting saddle stitches.
                vamp=lambda u,v:shoe(.293+.414*u,1.35+.091*sin(pi*u)+.054*v,.002)
                self.patch(26,3,vamp,belt,side<0,(.1,.38,.55,.084))
                self.stitch(vamp,.51,33,r=.0012)

# Half width, front and rear of brow, brow height relative to Head_M,
# and the front clearance over the nose. Values in millimetres.
heads={
 'HUM_M':(82,-143,85,96,-164),'HUM_F':(78,-106,96,88,-126),
 'HUM_MS':(94,-152,90,100,-174),'HUM_FS':(87,-148,89,101,-173),
 'GTY_M':(79,-111,89,84,-128),'GTY_F':(78,-102,100,86,-117),
 'GNO_M':(97,-129,111,105,-162),'GNO_F':(93,-144,85,109,-166),
 'HFL_M':(101,-152,83,106,-178),'HFL_F':(100,-148,92,102,-174),
 'DWR_M':(108,-166,110,104,-196),'DWR_F':(95,-114,130,101,-142),
 'DGB_M':(112,-169,117,112,-244),'DGB_F':(103,-155,94,105,-235)}
class Head(Piece):
    kind='Head'
    def __init__(self,body,path,code,lod=0):
        # BG3 rigid headwear uses one head binding followed by its ancestors.
        # Derive that hierarchy from this body's own rest matrices.
        body=copy.copy(body)
        body.r=r=copy.copy(body.r)
        super().__init__(body,path,code,lod)
        d=r.doc=copy.deepcopy(r.doc)
        nodes=d['nodes']
        parents={j:i for i,n in enumerate(nodes) for j in n.get('children',[])}
        chain=[d['skins'][0]['joints'][r.names.index('Head_M')]]
        while chain[-1] in parents:chain.append(parents[chain[-1]])
        chain.reverse()
        d['nodes']=[nodes[i] for i in chain]
        for i,node in enumerate(d['nodes']):
            if i+1<len(chain):node['children']=[i+1]
            else:node.pop('children',None)
        d['scenes'][0]['nodes']=[0,len(chain)]
        joints=[len(chain)-1,*range(len(chain)-1)]
        d['skins'][0]['joints']=joints
        names=[d['nodes'][i]['name'] for i in joints]
        r.bind=r.bind[[r.names.index(n) for n in names]]
        r.names=names
        d['meshes'][0]['extensions']['EXT_lslib_profile']['Rigid']=True
    def skin(self,P):
        j=np.zeros((len(P),4),'u1');w=np.zeros((len(P),4),'<f4')
        j[:,0]=self.b.r.names.index('Head_M')
        w[:,0]=1
        return j,w
    def decorate(self):
        w,f,z,y,nose=np.array(heads[self.code])*.001
        self.s=s=w/.085
        h=self.b.r.bones['Head_M'][1]
        z0=(z+f)*.5
        dragon=self.code.startswith('DGB')
        color=self.accent
        # An outfit cut to its own sheet brings its own headpiece, further down.
        from Cuts import heads as crowns
        if self.path=='Enthraller' and not hasattr(self,'diadem') and (getattr(self,'title',None) or paths[self.path]) not in crowns:
            # A narrow, bias-cut band over the lips with a separately measured
            # fall for each jaw. The top curves round the nose into the ties.
            base,tip={
                'HUM_F':(-65,-2),'HUM_M':(-77,-3),'HUM_FS':(-71,-4),'HUM_MS':(-84,-4),
                'GTY_F':(-67,-1),'GTY_M':(-79,-3),'HFL_F':(-76,-2),'HFL_M':(-79,-2),
                'DWR_F':(-80,-1),'DWR_M':(-87,-3),'GNO_F':(-70,-2),'GNO_M':(-77,-3),
                'DGB_F':(-87,-19),'DGB_M':(-98,-21)
            }[self.code]
            def veil(u,v,add=0):
                a=(u-.5)*3.76
                c=cos(a)
                fan=max(0,c)**.88
                fold=.00165*sin(v*16+1.9*sin(a*2)+a)+.00085*sin(7*a-4*v)
                lower=base*.001*fan-.026*s*(1-fan)
                upper=tip*.001*fan+.004*(1-fan)-.0047*sin(a*2)**2
                yy=lower+(upper-lower)*v
                # The long lower jaw on several Dragonborn heads extends beyond
                # the snout of head A. Keep the centre clear down to the chin.
                clearance=.029 if dragon else .008
                ease={'GTY_M':.004,'GTY_F':.009,'HUM_F':.022,'HUM_M':.018,'HUM_MS':.017,
                      'DGB_M':.029,'DGB_F':.035,'DWR_F':.021,'DWR_M':.026}.get(self.code,.024)
                front=nose-clearance+ease*max(0.,1-v)**(4 if dragon else 1.48)
                depth=z0-front
                radius=w*((1.025 if dragon else .975)-.043*(1-v)*fan)+add+fold*s
                if not dragon:
                    radius-=s*(.002+.003*(1-v)**2)*fan
                    # Take in the lower edge beneath the cheekbones. The nose
                    # and the mouth need different ease on the same head.
                    radius-=.0058*s*(1-v)**1.36*(.38+.62*fan)
                    relief={'HUM_F':(0,.0024),'HUM_M':(.004,.006),'HUM_FS':(.009,.011),
                            'HUM_MS':(.009,.012),'HFL_M':(.014,.003),'GNO_M':(.011,.013),
                            'GNO_F':(.012,.008),'DWR_F':(.01,.007),'DWR_M':(.01,.008),
                            'HFL_F':(.014,.012)}.get(self.code,(.002,.002))
                    depth-=relief[0]*(1-v)+relief[1]*v
                    yy+=.0055*abs(sin(a))**2-.0047*(1-v)**2*fan**6
                    yy+=.0018*sin(a*3+1.6*v)
                return np.array([radius*sin(a),h+yy*s+.002*cos(4*a),z0-(depth+add+fold*s)*c*(1+(.51 if dragon else .202)*sin(a)**2)])
            self.patch(44,23,veil,rose,False,(0,.38,1,.231))
            self.patch(44,11,lambda u,v:veil(u,v,-.00165),rose,True,(0,.38,1,.231))
            # Turn the hem back under the jaw. With just an open shell, the
            # character creator showed daylight through the scarf on a head tilt.
            def tuck(u,v):
                rim=veil(u,0)
                a=(u-.5)*3.76
                p=np.array([.36*w*sin(a),h-s*(.048+.009*cos(a)),z0-.033*s*cos(a)])
                fold=s*sin(pi*v)*(.004+.001*sin(9*a+12*v))
                q=rim+(p-rim)*v
                q[1]-=fold
                return q
            self.patch(44,8,tuck,rose,True)
            self.patch(44,5,lambda u,v:tuck(u,v)+np.array([0,.0018*s,0]),wine)
            for v in (0,1):
                self.ring(veil,v,.00132,rose)
                self.stitch(veil,.05+.90*v,76,rose,r=.00065)
            for u in (0,1):
                self.tube([veil(u,v) for v in np.linspace(0,1,18)],.00155,rose)
                at=veil(u,.75)
                self.bead(at,.0062,gold)
                for i in range(2):
                    end=at+np.array([(2*u-1)*.008,-.041-i*.017,.005+i*.006])*s
                    self.tube([at,end],.00095,gold);self.bead(end,(.0032,.0057,.0032),petal)
            for j in range(2):
                self.tube([np.array([(w+.001)*sin(a),h+(.002-j*.021)*s,z0-(z-z0)*cos(a)]) for a in np.linspace(1.59,2*pi-1.59,32)],.0026,rose)
            return
        def at(a,d=0,add=0):
            # Dragonborn brows slope forward into the snout. Tilt the band and
            # its ornaments together, fading to the normal pitch at the horns.
            front=max(0.,cos(a)) if dragon else 0.
            # The central scale ridge is an extra cosmetic above the neutral
            # head. Arch the two flat insignia over it like the flower mount.
            if dragon and self.path in ('Warden','Ruler'):
                add+=(.014 if self.code=='DGB_F' else .0045)*front**7
            tilt=.76*front
            if self.path=='May' and not hasattr(self,'diadem') and not dragon:
                # Set the woven inner braid against the forehead on a head
                # tilt. Keep space at the temples for the hair line.
                adjust={'HUM_M':.006,'HUM_F':.003,'HUM_MS':.007,'HUM_FS':.006}.get(self.code,.0026)
                add-=adjust*max(0.,cos(a))**3/s
            lift=.0015 if self.code=='DGB_F' else -.003
            clearance=.010 if self.code=='DGB_F' else .0005
            return np.array([(w+add*s)*sin(a),
                            h+y+s*(d*cos(tilt)+add*sin(tilt)+.009*(1-cos(a))-.006*cos(4*a))+lift*front**3,
                            z0-((z-f)*.5+add*s*cos(tilt))*cos(a)*(1+.115*sin(a)**2)
                            +s*d*sin(tilt)-clearance*front**3])
        from Cuts import heads as crowns
        own=getattr(self,'title',None) or paths[self.path]
        if own in crowns:
            self.own_cut=True
            crowns[own](self,at)
            return
        if hasattr(self,'diadem'):
            self.diadem(at)
            return
        width={'Ruler':.023,'Warden':.016,'Wayfarer':.010,'May':.008}[self.path]
        def band(u,v,add=0):return at(2*pi*u-pi,(v-.5)*width,add)
        self.patch(56,5,band,color)
        self.patch(56,3,lambda u,v:band(u,v,-.0024),belt,True)
        for v in (0,1):self.ring(band,v,.0026,cord if self.path=='May' else gold)
        if self.path=='Wayfarer':
            # Crossing reeds flank a little blue stone in a brass bezel.
            for j in (-1,1):
                for i in range(2):
                    self.tube([at(j*v*1.74,(.005+i*.001)*sin(11*v+i*pi),.003+.001*cos(11*v+i*pi)) for v in np.linspace(0,1,51)],.0024,orange if i else blue)
                for i in range(3):
                    def feather(u,v):
                        x=2*u-1
                        w=.010*sin(pi*v)**.83
                        return at(j*(.055+i*.156+v*.317),.002+(.026-i*.004)*v+w*x,
                                  .006+.005*sin(pi*v)*(1-abs(x))+.0015*sin(10*v+3*x))
                    self.patch(8,15,feather,gold,j>0)
                    self.patch(8,12,lambda u,v:feather(u,v)+np.array([-j*.0009,0,.001]),gold,j<0)
            self.bead(at(0,-.004,.006),(.012,.017,.007),gold)
            self.bead(at(0,-.004,.011),(.009,.013,.005),blue)
            self.bead(at(0,-.024,.005),(.003,.005,.003),gold)
        elif self.path=='May':
            for j in (0,1):
                self.tube([at(a,.005*cos(a*13+j*pi),.005+.002*sin(a*13+j*pi)) for a in np.linspace(-pi,pi,144)],.0037,willow if j else brown)
            count=(28,22,14,9,6)[self.level]
            for i in range(count):
                theta=2*pi*i/count+.032*sin(3.37*i)
                sign=(-1)**i
                def leaf(u,v):
                    x=2*u-1
                    w=.0108*sin(pi*v)**.65*(1-.14*cos(6*pi*v)+.059*sin(10*pi*v))
                    return at(theta+(.276+.057*cos(i*4.87))*v+.028*sin(v*pi),
                        .003+sign*(v*(.024+.006*sin(2.42*i))+w*x),
                        .006+.008*v+.006*(1-.66*abs(x))*sin(pi*v)+.0023*x*sin(v*9))
                for flip in (False,True):self.patch(6,13,leaf,willow,flip,(.24,.23,.26,.38))
                if self.level<2:self.tube([leaf(.5,v) for v in np.linspace(.05,.94,14)],.00063,cord,4)
            for i in (range(-4,5) if self.level<2 else [-2,0,2]):
                a=i*.38+.049*sin(1.7*i)
                if self.level<3:
                    from Insignia import blossom
                    blossom(self,at(a,.003*sin(4.5*i),.012),[sin(a),.08+.16*cos(3*i),-cos(a)],.91+.105*cos(4.7*i),petal,gold)
                else:self.bead(at(a,0,.016),.009,petal)
        elif self.path=='Ruler':
            self.stitch(band,.32,76,cord,r=.0011)
            for i in range(3):
                d=.0125-i*.009
                for j in (-1,1):
                    self.patch(15,4,lambda u,v:at(j*u*(.39-.068*i),d+.016*u+.007*v-.014,.006+.002*sin(pi*v)),gold,j<0)
                    self.bead(at(j*(.55+i*.19),0,.003),.0038,gold)
            for j in (-1,1):
                self.tube([at(j*(1.1+t*1.3),.005*sin(14*t),.004) for t in np.linspace(0,1,36)],.0027,brown)
        else:
            # Small barred arch echoing the embroidery on the coat.
            for j in (-1,1):
                self.tube([at(j*(.25+t*1.7),.003*sin(24*t),.004) for t in np.linspace(0,1,44)],.002,gold)
                self.bead(at(j*.355,0,.005),.005,gold)
            arch=lambda u,v:at((u-.5)*.381,-.015+v*(.026+.009*sin(u*pi)),.006)
            self.patch(22,6,arch,ink)
            for u in np.linspace(0,1,5):self.tube([arch(u,0),arch(u,1)],.0019,gold)
            for v in (0,1):self.ring(arch,v,.0025,gold)
            self.bead(at(0,-.006,.009),(.0065,.007,.003),gold)
            self.bead(at(0,-.006,.012),(.002,.003,.0015),belt)

def build(code):
    b=Shape(Rig(refs/(code+'.glb')))
    dest=cache/'equipment';dest.mkdir(exist_ok=True)
    records={}
    for path in paths:
        for cls in (Trousers,Boots,Head):
            piece=cls(b,path,code);piece.decorate()
            records[piece.name]=piece.save()
            export(piece,cloth=False)
    (dest/(code+'.json')).write_text(json.dumps(records,indent=2))
    print(code,flush=True)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(build,sys.argv[1:] or sorted(f.stem for f in refs.glob('*.glb'))))
