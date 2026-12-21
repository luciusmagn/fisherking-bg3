"""Pattern book for the fifteen court rewards. Garments include attached cloaks."""
from Finery import *
class Robe(Order,Garment):
    kind=''
    # Lamellar suits have hundreds of rivets and individual edge stitches.
    # Retain the silhouette, economise on the sides of each 1 mm thread.
    def bead(self,c,r,mat):
        detailed=self.full
        if np.max(r)<.016:self.full=False
        super().bead(c,r,mat)
        self.full=detailed
    def tube(self,pts,radius,mat,n=6):
        detailed=self.full
        if radius<=.004 or hasattr(self,'fixed'):self.full=False
        if hasattr(self,'fixed') and len(pts)>=9:
            pts=np.asarray(pts)[np.rint(np.linspace(0,len(pts)-1,round(len(pts)*.72))).astype(int)]
        super().tube(pts,radius,mat,n)
        self.full=detailed
    def panel(self,n,m,fn,mat,flip=False,back=False):
        a,b=max(3,round(n*self.rate)),max(1,round(m*self.rate))
        self.grid(a,b,fn,mat,flip)
        if back:
            self.grid(a,b,lambda u,v:fn(u,v)+np.array([0,0,-.002*self.s]),mat,not flip)
    def skin(self,P):
        # Restrict the train to the pelvis and spine rather than grabbing
        # nearby wrists. The simulation drives the bottom of the mantle.
        J,W=self.b.skin(P)
        if hasattr(self,'panels'):
            ids=np.flatnonzero(self.panels==2)
            if len(ids):
                roots=['Root_M','Spine1_M','Spine2_M','Chest_M']
                t=(P[ids,1]-self.b.y)/self.b.h
                d=np.interp(t,[.02,.25,.49,.79],[0,1,2,2.999])
                i=d.astype(int)
                j=np.array([self.b.r.names.index(n) for n in roots])
                J[ids]=0;W[ids]=0
                J[ids,0]=j[i];J[ids,1]=j[i+1]
                W[ids,0]=1-(d-i);W[ids,1]=d-i
        return J,W
    def skirt(self,u,v):
        b=self.b;i=self.i
        a=(u-.5)*pi*2
        # Floor clearance and train are relative to the hip height, not torso length.
        edge=([.798,.773,.741,.674,.614],[.336,.594,.646,.603,.38],[.166,.104,.38,.161,.132])[self.tier][i]
        hem=b.y*(edge+.035*sin(6*a)+.014*cos(11*a))
        if self.road:
            edge=(.802,.762,.674,.729,.593)[i]
            hem=b.y*(edge+.023*cos((9,4,8,7,10)[i]*a)+(.056,-.043,.017,-.115,.043)[i]*sin(a))
        if self.court:
            edge=(.18,.098,.397,.118,.123)[i]
            hem=b.y*(edge+(.253,.011,.078,.131,.021)[i]*max(0,cos(a))**6
                     +(.014,.007,.006,.029,.006)[i]*cos(9*a)+.004*cos(23*a))
        if self.war:
            front=max(0,cos(a))
            if i==0:hem=b.y*(.285+.476*front**17+.012*cos(14*a))
            if i==1:hem=b.y*(.655+.132*front**5+.032*cos(8*a))
            if i==2:hem=b.y*(.633+.014*cos(16*a))
            if i==3:hem=b.y*(.602-.078*cos(a-.57)+.043*sin(7*a))
            if i==4:hem=b.y*(.204+.167*front**6+.014*cos(16*a))
        h=hem+(b.y+.205*b.h-hem)*v
        t=(h-b.y)/b.h
        p=b.point(a,max(t,-.25),.005)
        light=(1-v)**.89
        flute=(.011*cos((32 if self.court else 18)*a+.64*sin(6*a)+.74*v)+.005*sin(12*a+2*v))*light
        radius=(.032 if self.road else .107 if self.court else .063)*max(0,1-h/b.y)
        if self.court:
            radius=(.132,.172,.051,.184,.107)[i]*max(0,1-h/b.y)**(1.34 if i==1 else 1)
            phase=(36,18,14,30,44)[i]*a+.39*sin(4*a)+v
            flute=((.009,.014,.006,.014,.011)[i]*cos(phase)+.006*sin(7*a-2*v))*max(0,1-v)**.65
        p+=self.s*np.array([(radius+flute)*sin(a),0,-(radius*.72+flute)*cos(a)])
        if self.court:
            # Compress the gathers under the sash. Every overskirt and the
            # corresponding simulation mesh use this same waist curve.
            p[[0,2]]*=1-.087*min(1,max(0,(t-.047)/.138))**2
        p[1]=h
        return p
    def mantle(self,u,v):
        # A half-circle cut opens from the nape into a pleated train.
        b=self.b;i=self.i
        x=2*u-1
        floor=([.475,.508,.725,.464,.579],[.169,.469,.446,.306,.229],[.142,.092,.218,.14,.121])[self.tier][i]
        floor+=.083*abs(x)**2
        if self.road:floor+=.164*x+.041*abs(x-.27)
        if self.war and i==2:
            floor+=.136*max(0,1-abs(abs(x)-.54)*3.1)
        elif self.title=="ThornGuard":floor+=.019*cos(3*pi*x+.31)+.009*cos(7*pi*x)
        else:floor+=.034*cos(x*pi*(6+i))*(.4 if self.court else 1)
        low=b.y*floor
        h=low+(b.y+b.h*(.981-.099*abs(x)**1.7)-low)*v
        t=(h-b.y)/b.h
        spread=1.03+.63*(1-v)
        if self.road:spread-=.18
        width=b.width*spread*x
        wt,ct,dt=b.profile(min(.85,max(-.19,round(t,3))))
        back=b.point(pi,max(-.24,min(t,.87)),.043)[2]
        # Smooth past the waist. Leave space behind the hanging skirt.
        k=float(np.clip((.65-t)*2.1,0,1))
        z=max(back, (.159+.064*k+.15*max(0,1-h/b.y))*self.s)
        z+=self.s*(.016*sin(7*pi*x+2*v)+.008*cos(11*pi*x-4*v)-.087*x*x)
        if self.road:width+=b.width*((-.225 if i in (0,1,4) else .16)*(1-v))
        if i==2 and self.court:width=b.width*(.755+.757*x)
        blend=max(0,(v-.80)*5)**1.4
        p=np.array([width,h,z])
        q=p*(1-blend)+b.point(pi-1.42*x,.955-.095*abs(x)**1.65,.037)*blend
        # A lining should bear on the back of the *assembled* cuirass. At
        # the upper edge turn the last centimetre into the shoulder seam.
        ix=105+q[0]/(.004*self.s)
        iy=q[1]/(.009*self.s)
        k,l=int(ix),int(iy)
        if 0<=k<210 and 0<=l<210:
            a,b0=self.drape[k,l:l+2];c,d=self.drape[k+1,l:l+2]
            depth=(a+(ix-k)*(c-a))*(1-iy+l)+(b0+(ix-k)*(d-b0))*(iy-l)
            delta=depth-q[2]
            # Smooth maximum preserves some relief on the projecting folds.
            q[2]+=.5*(delta+sqrt(delta*delta+(.014*self.s)**2))*min(1,(1-v)*84)
        return q
    def support(self):
        from Yoke import height,maximum_filter,gaussian_filter
        # Rear depth at 4 x 9 mm per sample in human-scale pattern space.
        # Extend tall seams before filtering to cover the gaps between pleats.
        p=np.array(self.p)[:,[0,2,1]]/self.s
        p[:,0]/=.004
        p[:,2]=p[:,2]/.009-105
        p[:,1]*=1000
        z=height(p,np.asarray(self.f),1,-105)
        z=np.maximum(z,0)
        shell=maximum_filter(z,(11+2*self.level,7+2*self.level))
        self.drape=(np.maximum(gaussian_filter(shell,(2.3,1.4)),z)+12+1.6*self.level)*.001*self.s
    def cloth_proxy(self,level):
        obj=type(self)(self.b,self.title,self.code,level)
        masks=[];panels=[]
        parts=[(self.skirt,1),(self.mantle,2)]
        if self.title=='WarCry':
            parts=parts[:1]+[(lambda u,v,k=k:self.mantle(.455*u+k,v),2) for k in (0,.545)]
        if self.title=='LastWord':
            from Battle import wing
            parts=parts[:1]+[(lambda u,v,k=k:wing(self,k,u,v),2) for k in (-1,1)]
        for fn,channel in parts:
            n,m=[(24,8),(20,7),(14,6)][level]
            if channel==2:n=max(4,n//(4 if self.title in ('WarCry','LastWord') else 2))
            # Weld the skirt. The outer vertical edges of the cape are free.
            cols=n if channel==1 else n+1
            base=len(obj.p)
            for j in range(m+1):
                for i in range(cols):
                    obj.p.append(fn(i/n,j/m))
                    obj.uv.append((.1+.36*i/n,.42-.32*j/m))
                    masks.append(round((118 if channel==1 else 170)*max(0,(m-1-j)/(m-1))**1.4))
                    panels.append(channel)
                    if j<m and i<n:
                        a=base+j*cols+i;c=base+j*cols+(i+1)%cols
                        obj.f.extend([(a,a+cols,c),(c,a+cols,c+cols)])
        obj.panels=np.array(panels)
        return obj,masks
    def tail(self):
        if self.court:
            from CourtDress import formal
            formal(self)
            return
        i=self.i;A=self.accent;M=self.metal
        cloth=([linen,brown,linen,willow,ink],[wine,wine,belt,willow,ink],[ivory,wine,red,ivory,linen])[self.tier][i]
        P=self.skirt
        self.panel(120,23,P,cloth)
        def hem(u,v):
            q=P(u,.14*v);q[[0,2]]*=1-.43*v
            return q
        self.panel(108,4,hem,cloth,True)
        self.points(131,lambda t:P(t,0),.0046,M)
        n=[(8,6,12,7,8)[i],(6,12,16,13,8)[i],8][self.tier]
        for j in range(n):
            # Alternating panels and curved points on lamellar tabs.
            def tab(u,v):
                x=(u-.5)*2
                arc=(j+.5+x*(.493-.046*v))/n
                start=.086+(.18 if self.war else .105)*abs(x)**1.62+.04*(j%2)
                if self.war:
                    if i==0:start=.055+.21*abs(x)**1.65+.082*(j%2)
                    if i==1:start=.041+.32*abs(x)+.17*(j%2)
                    if i==2:start=.066+.041*x*x+.06*(j%2)
                    if i==3:
                        arc+=(1-v)*(.045+.012*sin(3*j))
                        start=.045+.202*abs(x-.17)+.11*(.5+.5*cos(j*2.7))
                    if i==4:start=.054+.023*x*x
                if self.road:
                    if i==0:
                        start=.102+.236*(1-u)**1.48
                        arc+=(1-v)*.078
                    elif i==1:start=.104+.321*abs(x+.114)
                    elif i==2:start=.05+.086*abs(x)**2.1
                    elif i==3:start=.06+.245*abs(x-.17)+.051*cos(8*u)
                    else:start=.085+.02*cos(4*u)
                q=P(arc,start+v*(.98-start))
                q[[0,2]]*=1.078+.018*sin(u*pi)
                return q
            tint=self.base
            if self.war:
                if i==0:tint=wine if j in (2,3) else belt
                if i==2:tint=[self.base,A][j%2]
                if i==3:tint=[willow,suede,willow,brown][j%4]
                if i==4:tint=ink if j in (3,4) else quilt
            if self.road and i==2:tint=linen if j not in (2,9) else red
            if self.road and i==1:tint=wine
            if self.war:
                from Battle import tasset
                tasset(self,tab,tint,j)
            else:
                width=[.42,.51,.21,.38,.32][i]
                self.grid(max(4,round(16*self.rate)),max(4,round(22*self.rate)),tab,tint,False,(.15,0,width,1))
                if i==3 and self.level<2:
                    def spiral(t):
                        return tab(.5+.32*(1-.82*t)*cos(10*t),.475+.32*(1-.82*t)*sin(10*t))*np.array([1.019,1,1.019])
                    self.points(36,spiral,.00225,ivory)
            trim=[belt,cord,gold,suede,cord][i] if self.war else M if not self.road else belt
            for x in (0,1):self.points(24,lambda v:tab(x,v),.0023 if self.war else .0033,trim)
            self.points(17,lambda x:tab(x,0),.0025 if self.war else .0032,trim)
            if self.level==0:self.stitch(tab,.052,13,cord)

        # The wearer's right-hand vent is negative X.
        def thorn(v,x=0):
            q=P(.438+.009*sin(13*v)+x,.074+.841*v)
            q[[0,2]]*=1.119
            return q
        self.points(46,thorn,.00282,red)
        if self.level==0:
            for j in range(19):
                self.points(7,lambda u:thorn(.046+j*.045+.016*u,(u-.5)*.021),.00127,red)
        if self.title in ('LivingCourt','WoundedCrown'):
            for j in range(5):
                self.points(13,lambda u:thorn(.71-.117*j-.131*u,(-1)**j*(.069*u+.006*sin(10*u))),.00248,red if self.court else gold)
        for j in range(7):
            self.points(7,lambda t:thorn(.11*j+.084*t*t,.022*t*(-1)**j),.0025,red)
    def train(self):
        i=self.i;A=self.accent;M=self.metal;P=self.mantle
        # A long edge from the attachment straight to the back can cut
        # through a convex shoulder when reducing the mesh. Keep three
        # rings on that bend, including on the furthest distance model.
        def surface(n,m,piece,mat,rect=(0,0,1,1)):
            vs=sorted([j/m for j in range(m+1)]+[v for v in (.907,.957,.981)
                       if abs(round(v*m)/m-v)>.012])
            rows=len(vs)-1
            for inside in (False,True):
                def sample(u,v):
                    q=piece(u,vs[round(v*rows)])
                    if inside:q[2]-=.002*self.s
                    return q
                start=len(self.p)
                tile,x,y,w,h=(fabric,0,0,1,1) if inside else (mat,*rect)
                self.grid(n,rows,sample,tile,not inside,(x,y,w,h))
                for j,v in enumerate(vs):
                    for ix in range(n+1):
                        idx=start+j*(n+1)+ix
                        self.uv[idx]=(self.uv[idx][0],(tile//4+.965-.93*(y+h*v))/4)
        fabric=([blue,rose,red,willow,belt],[belt,wine,red,willow,ink],[blue,wine,red,willow,ink])[self.tier][i]
        from Woven import panel,uv
        if self.title=='LastWord':
            from Battle import wings
            wings(self)
            return
        if self.title in uv:
            # Print the heraldry directly on the moving cloth. The lining has
            # its own UVs so the figure doesn't appear twice through folds.
            split=self.title=='WarCry'
            for start,sweep in ([(0,.455),(.545,.455)] if split else [(0,1)]):
                def piece(u,v):return P(start+sweep*u,v)
                nx=max(5,round(56*sweep*self.rate));ny=max(5,round(32*self.rate))
                surface(nx,ny,piece,15,uv[self.title])
                for k in (0,1):
                    self.points(41,lambda t:piece(k,t),.0031,M)
                    self.points(51,lambda t:piece(t,k),.0031,M)
            return
        surface(max(4,round(52*self.rate)),max(4,round(29*self.rate)),P,fabric)
        for edge in (0,1):
            self.points(53,lambda t:P(edge,t),.005,M)
            self.points(69,lambda t:P(t,edge),.005,M)
            self.points(53,lambda t:P(.025+.95*edge,t),.0026,M)
        def Q(x,y):return P(x,y)+np.array([0,0,.005*self.s])
        def stroke(coords,r=.004,mat=M):
            pts=[]
            for a,b in zip(coords,coords[1:]):
                pts.extend(Q(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in np.linspace(0,1,1+max(2,round(56*max(abs(a[0]-b[0]),abs(a[1]-b[1])))))[:-1])
            self.tube(pts+[Q(*coords[-1])],r,mat)
        if self.title=='ThornGuard':
            from Oak import canopy
            canopy(self)
            return
        if i==3:
            if self.court and self.level<3:
                # Four narrow ribbons secured at the nape, mapped to the
                # same cloth as the train. Their ends stop at different heights.
                for j,mat in enumerate((red,ivory,blue,willow)):
                    def ribbon(u,v):
                        x=.5+(j-1.5)*(.072+.063*(1-v))+.044*sin(11*v+j*1.14)+.038*(2*u-1)
                        y=.19+.064*j+.014*abs(2*u-1)
                        return Q(x,y+(.946-y)*v)+self.s*np.array([0,0,.012+.003*j])
                    self.grid(3,max(9,round(46*self.rate)),ribbon,mat,True,(.34,0,.062,1))
                    for k in (0,1):self.points(35,lambda v:ribbon(k,v),.00158,gold)
            for j in range(8):
                x=.077+j*.117
                stroke([(.5,.936),(x,.58),(x-.052,.355),(x,.082)],.004,gold)
                for k in range(4):
                    y=.126+.15*k
                    def leaf(u,v):
                        q=Q(x+.023*sin(5*v+j)+.064*(2*u-1)*sin(pi*v)*(.89+.11*cos(21*v)),y+.16*v)
                        q[2]+=self.s*(.005+.012*sin(pi*u)+.007*(1-v))
                        return q
                    self.panel(5,9,leaf,willow,True)
                    self.points(12,lambda t:leaf(.5,t),.0029,suede)
        if self.title=='LivingPrison':
            # Keep the bars parallel until the arch springs above the waist.
            def arch(u):
                return .676+.133*sqrt(max(0,1-((u-.5)/.356)**2))
            for j in range(11):
                u=.16+.068*j
                stroke([(u,.016),(u,arch(u))],.012 if j in (0,10) else .0074,quilt)
                if j%2==0:stroke([(u,.016),(u,arch(u))],.0032,cord)
            for k in (0,1):
                self.points(71,lambda t:Q(.5+.354*cos(pi*t),.677+.134*sin(pi*t)-.015*k),.0062,cord)
            self.points(74,lambda t:Q(.142+.716*t,.539),.014,quilt)
            self.points(74,lambda t:Q(.142+.716*t,.547),.0031,cord)
            self.points(74,lambda t:Q(.142+.716*t,.53),.0031,cord)
            def lock(u,v):return Q(.447+.106*u,.513+v*.056)+[0,0,.017*self.s]
            self.panel(10,6,lock,cord,True)
            self.bead(lock(.5,.664),.009,belt)
            self.points(6,lambda t:lock(.5,.633-.404*t),.0042,belt)
        elif i==4:
            for x in (.25,.75):
                stroke([(x,.256),(x,.589),(.5,.768)],.006)
            for x in np.linspace(.31,.69,5):
                stroke([(x,.256),(x,.589+.179*(1-abs(x-.5)*4))])
            stroke([(.25,.256),(.75,.256)],.006)
            self.bead(Q(.5,.417),(.034,.041,.013),M)
            self.bead(Q(.5,.424)+[0,0,.012],.011,belt)
        if not self.road and self.title!='LivingPrison':
            self.points(104,lambda t:Q(t,.042+.009*sin(20*pi*t)),.003,M)
    def arms(self):
        i=self.i;M=self.metal
        for side in (-1,1):
            if self.road:
                mat=[linen,linen,ivory,willow,ink][i]
                end=[.661,.738,.178,.6,.81][i]
                if i==2 and side==1:end=.958;mat=belt
                self.sleeve(side,-.19,end,mat,.006,cord,.012)
                if i==2 and side==1:
                    for k in range(3):
                        cap=self.sleeve(1,-.126+.083*k,.11+.078*k,brown,.038-.008*k,gold)
                        from Road import scales
                        scales(self,cap,k)
                if i==4 or i==0:self.sleeve(side,.691,.947,belt,.013,cord)
            elif self.war:
                mat=[wine,wine,linen,willow,ink][i]
                self.sleeve(side,-.18,.174 if i in (2,3) else .688,mat,.003,self.base,.022)
                for j in range((2 if i!=2 else 3) if i!=2 or side<0 else 0):
                    cap=self.sleeve(side,-.179+.098*j,.139+.083*j,self.base,.043-.011*j,M,.003)
                    for x in range(6):self.bead(cap(x/6,.86),.006,M)
                cuff=self.sleeve(side,.635,.963,self.base,.013,M,.004)
                for k in range(3):
                    self.points(39,lambda t:cuff(t,.12+.231*k+.096*cos(2*pi*t)),.0034,M)
            else:
                from CourtDress import sleeve
                sleeve(self,side)

    def tuck(self,start):
        # Finish the shirt and doublet under the sash. A lower, exposed
        # hem here crossed through the cream and green pleated overskirts.
        p=np.asarray(self.p[start:],dtype=float)
        t=(p[:,1]-self.b.y)/self.b.h
        eased=np.maximum(0,(.25-t)/.22)
        p[:,1]+=self.b.h*.157*eased**1.21
        # A hip ring is considerably wider than the waist at its new height.
        # Taper the folded fabric as it turns under the belt, including trim.
        p[:,[0,2]]*=1-.442*eased[:,None]**1.32
        self.tucked=getattr(self,'tucked',[])+[(start,len(self.p))]
        self.p[start:]=list(p)
    def torso(self):
        i=self.i;A=self.accent;M=self.metal;B=self.base
        pt=self.b.point
        lining=len(self.p)
        self.wrap(.035,1.008,[linen,wine,ivory,willow,ink][i],.01,trim=M,m=26,n=72)
        def drape(a,v):return .005*cos(23*a+2*v)+.003*sin(5*a+11*v)
        if self.war:
            from Battle import cuirass
            cuirass(self)
        elif self.road and i in (0,1):
            # Graduated overlap, with points cut into the lower edge.
            for j in range(4):
                t=.068+j*.172
                def point(a):return .084*abs(sin(a))-.028*cos(4*a+i)
                plate=self.wrap(t,t+.247,B,.021+.005*j,hem=point,hi=point,trim=belt,n=66,m=7,top=False)
                for side in (-1,1):
                    for a in [.145,.83]:
                        self.bead(plate(.5+side*a/(2*pi),.113),.0051,M)
                if self.level==0:self.stitch(plate,.079,64,M,r=.0012)
        else:
            tunic=self.wrap(.069,.996,B,.02,trim=M,wave=drape,n=74,m=27)
            for x in (-1,1):
                for a in (.28,.72,1.17):
                    self.line(M,[(x*(a+.159*sin(t*4)),t,.029) for t in np.linspace(.212,.859,24)],.003)
            self.tuck(lining)
        if self.court:
            from CourtDress import ornaments
            ornaments(self)
        if (self.court and i in (0,1)) or (self.war and i in (0,1,4)):
            # A separate fan behind the throat. Keep its silhouette on the
            # shoulders and close the cut edges around the facing.
            def ruff(u,v):
                a=(u-.5)*5.11+pi
                d=sin(pi*u)**.52
                flare=([.044,.157,.021,.036,.035] if self.war else [.056,.096,.024,.062,.047])[i]
                q=pt(a,.88+.119*v,.027)
                q+=self.s*np.array([sin(a),0,-cos(a)])*(flare+.005*sin(19*a))*v**1.72*d
                q[1]+=self.s*(d*v*((.135 if self.war and i==1 else .096 if i==1 else .059)+.005*cos(16*a))-.015*(1-v))
                return q
            def inside(u,v):
                a=(u-.5)*5.11+pi
                return ruff(u,v)-self.s*.004*np.array([sin(a),0,-cos(a)])
            self.panel(76,9,ruff,A if i!=1 else rose)
            self.panel(76,9,inside,B,True)
            self.grid(max(3,round(76*self.rate)),1,lambda u,w:ruff(u,1)*(1-w)+inside(u,1)*w,M)
            for u in (0,1):
                self.grid(1,max(1,round(9*self.rate)),lambda w,v:ruff(u,v)*(1-w)+inside(u,v)*w,M,u==0)
            self.points(97,lambda t:ruff(t,1),.0025,M)
            for k in range(14):
                self.points(12,lambda t:ruff(k/13,t),.0025,M)
                if i==1:self.bead(ruff(k/13,1),.007,red if self.war else petal)
        if self.road and i in (0,1,3,4):
            from Road import scarf
            scarf(self,A)
        self.neckband(A if i!=4 else ink, B if A!=B else belt, M,
            'shawl' if self.road and i!=2 else 'stand' if i==4 else 'coat')
        if i==0:
            if self.court:
                for j in (-1,1):
                    for k in range(3):
                        self.line(gold,[(j*(.032+1.24*v+.134*k),.299+.58*v**.72,.044+.003*k) for v in np.linspace(0,1,29)],.0046)
            elif self.war:
                for k in (-1,1):
                    self.line(M,[(.018*k,t,.052) for t in np.linspace(.206,.89,26)],.0034)
                for j in range(6):self.bead(pt(0,.29+.103*j,.057),.006,gold)
            else:
                self.wrap(.39,.55,blue,.048,hem=lambda a:-.198*sin(a),hi=lambda a:-.235*sin(a),trim=orange)
        if i==1 and not self.war:
            for j in range(3 if self.road else 5):
                def necklace(t):
                    a=t*2.7-1.35
                    return pt(a,.459+.075*j+.195*(a/1.35)**2,.077 if self.road else .056)
                self.points(38,necklace,.0019,M)
                if self.level<2:
                    for k in range(7):
                        q=necklace(.095+.135*k)
                        self.bead(q,(.004,.008 if k==3 else .005,.004),petal)
        if i==2:
            if self.road:
                self.wrap(.405,.677,belt,.042,hem=lambda a:.22*sin(a),hi=lambda a:.207*sin(a),trim=gold,n=67,m=11)
            for k in range(3):
                self.wrap(.472+.091*k,.523+.091*k,gold,.071 if self.road else .058,span=(-.584,.584),hem=lambda a:.189*abs(a),hi=lambda a:.189*abs(a),trim=orange,n=23,m=3)
            if self.road:
                # A recurved signal horn on the left hip.
                def horn(u,v):
                    p=pt(.615+.615*v,.215-.306*v+.162*v*v,.066+.024*v)
                    r=self.s*(.009+.044*v**3)
                    return p+np.array([.56*r*sin(2*pi*u),r*cos(2*pi*u),-.85*r*sin(2*pi*u)])
                self.panel(32,18,horn,gold,True)
                def bore(u,v):
                    w=.47+.53*v
                    center=pt(.615+.615*w,.215-.306*w+.162*w*w,.066+.024*w)
                    return center+(horn(u,w)-center)*(.86+.086*v)
                self.panel(32,9,bore,brown)
                self.panel(32,2,lambda u,v:horn(u,1)*(1-v)+bore(u,1)*v,gold,True)
                for v in (.04,.38,.82,1):self.points(26,lambda t:horn(t,v),.004,orange)
                for j in range(4):
                    a=.863+.016*j
                    self.oval(lambda x,y:pt(x,y,.082),a,.174-.024*j,.034,.02,.0026,gold)
            if self.war:
                for j in (-1,1):
                    def sun(u,v):
                        angle=2*pi*u
                        r=(.038+.003*cos(18*angle))*v
                        return pt(j*.82+r*5.2*sin(angle),.796+r*1.72*cos(angle),
                                  .069+.026*(1-v*v)+.006*cos(18*angle)*v)
                    self.panel(48,9,sun,gold,True)
                    self.points(49,lambda u:sun(u,.81),.0025,orange)
        if i==3 and not self.war:
            for j in range(7 if self.court else 6):
                a=(j-3)*.51
                self.line(willow if self.court else gold,[(a+.116*sin(8*v+j),.269+.576*v,.056+.005*cos(7*v)) for v in np.linspace(0,1,23)],.004)
                for s in (-1,1):
                    def leaf(u,v):
                        return pt(a+.246*s*v,.674+.126*v+.066*(u-.5)*sin(v*pi),.064+.016*sin(v*pi)*sin(u*pi))
                    self.panel(6,9,leaf,willow,s<0,True)
                if self.level<2:self.flower(pt(a,.779+.078*sin(5*a),.075),1.2)
            if self.court and self.level<2:
                # Sprays on the outer shoulders, not buried under the train.
                for side in (-1,1):
                    for j in range(2):
                        a=side*(.781+.483*j)
                        self.flower(pt(a,.817+.039*cos(6*a),.074),1.18)
            if self.road:
                from Road import shoots
                shoots(self)
        if i==4 and not self.war:
            for side in ((-1,1) if self.court else (0,)):
                x=.586*side
                if self.court:
                    edge=len(self.p)
                    self.wrap(.064,.882,ink,.049,span=(x-.271,x+.271),n=18,m=18,trim=M)
                    self.tuck(edge)
                def gate(a,t):return pt(x+a,t,.062)
                from CourtDress import gate_lock
                gate_lock(self,x)
            if self.court:
                for j in range(4):
                    a=(j-1.5)*.54
                    self.wrap(.739,.852,quilt,.085,span=(a-.139,a+.139),n=7,m=4,trim=cord)
                    self.points(25,lambda v:pt(a+.09*cos(pi*v),.80+.031*sin(pi*v),.093),.0024,cord)
                    for k in range(-2,3):
                        self.points(7,lambda v:pt(a+.045*k,.755+(.045+.031*sqrt(1-.25*k*k))*v,.093),.0024,cord)
                    self.bead(pt(a,.768,.098),.006,gold)
            if self.road:
                from Road import keyring
                keyring(self)
        if self.war:
            from Battle import binding
            binding(self)
            self.badge(.53 if i==3 else -.49,.656 if i==3 else .766,.068)
            return
        belt_start=len(self.p)
        if self.court:
            def fold(a,v):
                return .006*cos(15*v+2*sin(3*a))+.003*cos(9*a)*sin(pi*v)
            sash=self.wrap(.136,.273,A if i!=4 else ink,.061 if i==4 else .054,wave=fold,hem=lambda a:.017*sin(2*a),hi=lambda a:.04*sin(a),trim=M,n=86,m=15)
        else:
            sash=self.wrap(.12,.273,A if i in (1,2) else belt,.058,wave=lambda a,v:.005*sin(v*11+a),hem=lambda a:.028*sin(2*a),hi=lambda a:.04*sin(a),trim=M,n=68,m=8)
        self.band_range=belt_start,len(self.p)
        self.stitch(sash,.091,84,M)
        for k in (-1,1):
            self.bead(pt(k*.168,.195,.068),.008,M)
        if self.title!='HighJustice':self.badge(0 if self.court else -.797 if i==2 else -.49,.195 if self.court else .638 if i==3 else .766,.062 if self.court else .068)
    def flower(self,pt,size=1):
        from Insignia import blossom
        blossom(self,pt,[pt[0],.016,pt[2]],size,petal,gold)
    def decorate(self):
        # Outfits cut to their own concept sheet replace the shared pattern.
        from Cuts import cuts
        if self.title in cuts:
            self.own_cut=True
            cuts[self.title](self)
            self.panels=np.zeros(len(self.p),dtype='u1')
            for start,end,group in self.groups:self.panels[start:end]=group
            if len(self.p)>=65535:raise ValueError((self.name,len(self.p),'excess vertices'))
            return
        detailed=self.full
        if self.war:self.full=False
        self.arms()
        self.full=detailed
        self.after_sleeves=len(self.p)
        self.torso()
        self.fixed=len(self.p)
        # Keep the embroidery, closures and hemline. Spend fewer vertices
        # on the flat panels and the near-invisible backs of the stitches.
        self.rate=[.68,.54,.41,.30,.21][self.level]
        self.tail()
        self.cape=len(self.p)
        if self.title!='LastWord':self.support()
        self.train()
        self.panels=np.zeros(len(self.p),dtype='u1')
        self.panels[self.fixed:self.cape]=1
        self.panels[self.cape:]=2
        if len(self.p)>=65535:raise ValueError((self.name,len(self.p),'excess vertices'))
