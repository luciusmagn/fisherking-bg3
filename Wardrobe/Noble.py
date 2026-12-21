"""The Tattered Noble. All pattern coordinates in metres, +Y up, -Z forward."""
from Vestments import Robe
from Finery import (Head,Order,Trousers,Boots,heads,unit,np,pi,sin,cos,sqrt,exp,blue,orange,brown,
                     linen,wine,rose,ink,quilt,willow,suede,red,ivory,gold,belt,cord,petal)

def sat(x):return min(1.,max(0.,x))
def mix(a,b,x):return a+(b-a)*x
def worn(t,phase=0):
    return (.53*sin(37*t+phase)+.29*sin(86*t-.8*phase)+.18*cos(181*t+phase)
            -.57*max(0,cos(109*t+phase))**9-.23*sin(369*t-2*phase))
def buckle(g,at):
    # Forged frame with flattened corners, roller and a single bent tongue.
    def oval(t):
        a=2*pi*t
        return at(.5+.5*np.sign(cos(a))*abs(cos(a))**.45,.5+.5*np.sign(sin(a))*abs(sin(a))**.45)
    g.points(33,oval,.0034,quilt)
    if g.level<3:
        g.points(9,lambda t:at(.105,t),.003,quilt)
        g.points(9,lambda t:at(.068+.979*t,.48+.065*sin(pi*t)),.00225,quilt)

class Slops(Order,Trousers):
    def decorate(self):
        self.cloth=willow
        super().decorate()
    def breeches(self,at,side,k,h):
        if side>0 or self.level>2:return
        # The lower fork wraps in towards the knee. The original thorn
        # continues the line on the outer thigh.
        def rip(t,d=0):
            return at(.188+.107*t+.015*sin(10*t)+d,k+(h-k)*(.12+.575*t),.0045)
        self.points(53,rip,.0033,red)
        self.points(27,lambda t:rip(.32*t+.083,.066*(1-t)**1.4),.0025,red)
        if self.level==0:
            for t in np.linspace(.075,.96,17):
                self.points(4,lambda v:rip(t+.008*v,(v-.5)*.032),.00158,red)

class Buskins(Order,Boots):
    def decorate(self):
        self.accent=self.leather=brown
        super().decorate()
    def greave(self,shaft,shoe,cuff,side):
        for j,(y,w,off) in enumerate(((.068,.064,.006),(.762,.081,.013))):
            def band(u,v,d=0):
                return shaft(u,y+w*v+.016*sin(2*pi*u+j),self.s*(off+d+.002*sin(pi*v)))
            self.patch(48,5,band,belt,side<0,(0,.29,1,.082))
            self.ring(band,.12,.00175,orange)
            buckle(self,lambda u,v:band(.552+.094*u,v,.006))
            if self.level<2:
                for t in (.677,.707,.737):self.bead(band(t,.51,.004),.0025,quilt)
                self.stitch(band,.85,43,cord,r=.00078)
        for u in (.765,.80):
            self.points(36,lambda t:shaft(u,.73*t,.0025*self.s),.0027,belt)
        if self.level>2:return
        # Short diagonal leather stays near the instep and a stitched vamp.
        for j in range(2):
            self.patch(28,4,lambda u,v:shaft(.307+u*.36,.124+.084*j+.052*v+.099*(u if j else 1-u),
                (.005+.003*j)*self.s),orange,side<0,(.06,.24,.77,.13))
        vamp=lambda u,v:shoe(.293+.414*u,1.35+.091*sin(pi*u)+.054*v,.002)
        self.patch(26,3,vamp,belt,side<0,(.1,.38,.55,.084))
        self.stitch(vamp,.51,33,cord,r=.0012)

# Extents of neutral faces relative to Head_M. Allow for the mobile
# head under the hood without making the shoulder cape part of the hat.
limits=dict(HUM_M=(96,185,90,163),HUM_F=(91,179,98,163),HUM_MS=(99,185,94,172),
 HUM_FS=(93,185,94,171),DGB_M=(132,178,124,224),DGB_F=(119,174,107,208),
 GTY_M=(84,162,94,136),GTY_F=(85,162,101,129),DWR_M=(110,195,108,190),
 DWR_F=(101,187,129,150),GNO_M=(102,188,111,161),GNO_F=(98,190,92,170),
 HFL_M=(105,188,90,185),HFL_F=(107,194,97,181))

class Hood(Order,Head):
    def decorate(self):
        w,h,back,face=np.array(limits[self.code])*.001
        self.s=s=w/.096
        y=self.b.r.bones['Head_M'][1]
        drop=min(.116*s,y-self.b.y-self.b.h+.024)
        # Model the overhang independently of the skull clearance. The opening
        # follows the temples, dips over one eyebrow and tucks in at the jaw.
        depth=back+face+.056*s
        # Cut from a folded rectangle. The fall runs from the opening
        # over the skull to a gently gathered seam down the nape.
        def at(u,v,d=0):
            t=2*u-1
            q=abs(t)
            roll=max(0,v-.60)/.4
            r=cos(roll*pi/2)
            a=t*1.613
            arc=cos(q*1.57)**(.55+1.12*exp(-(v/.154)**2))
            sway=sin(7*pi*v+3*t)+.64*sin(12*pi*v+7*t)+.34*sin(19*pi*v+13*t)
            crease=(.0019+.0037*q)*sway+.0021*sin(27*t+v*5)
            brim=.007*exp(-((v-.046)/.027)**2)-.005*exp(-((v-.105)/.032)**2)
            open_edge=exp(-(v/.218)**2)
            temple=.006 if self.code in ('HUM_M','HUM_F','DGB_F','DGB_M') else .0007
            contraction=(.022+.012*q*q)*open_edge+.019*q**5+.003*q*q+temple
            if self.code in ('DWR_M','GNO_M'):contraction-=.003*(1-open_edge)
            x=r**.70*sin(a)*(w+s*(.024+.018*q**5+.005*cos(6*v)+crease+brim+d-contraction))
            z=-face-.032*s+depth*(.6*min(v/.60,1)+.4*sin(roll*pi/2))
            z+=s*((.019*q**1.3+.017*sin(6*t)+.005*worn(u))*(1-v)**6+.036*q*q*(1-v)**2)
            ht=h+s*(.020+brim+crease+.004*exp(-60*t*t)+d
                    -(.056+.007*sin(8*t)+.004*sin(17*t))*exp(-(v/.139)**2))
            yy=y+mix(-drop,ht,arc*(.64+.36*r)+.18*(1-r)*(1-arc))
            yy+=s*(.011*sin(14*t+v*6)*q**3*r+.006*exp(-v*15)*worn(u,4))
            return np.array([x,yy,z])
        n=max(12,2*round(42*self.rate));m=max(7,round(46*self.rate))
        self.grid(n,m,at,blue)
        self.grid(n,m,lambda u,v:at(u,v,-.0034),petal,True)
        self.grid(n,2,lambda u,v:at(u,0,-.0034*v),ivory,True)
        for u in (0,1):
            self.grid(m,1,lambda v,f:at(u,v,-.0034*f),ink,u==1)
        self.points(n+1,lambda t:at(t,.051,.001),.0018,ink)
        self.points(m+1,lambda t:at(.5,t,.001),.0022,ink)
        if self.level<=1:
            # Short runs of surviving flax and a ragged hand repair at the temple.
            for lo,hi in ((.043,.193),(.215,.294),(.336,.523),(.577,.77),(.861,.943)):
                self.stitch(lambda u,v:at(mix(lo,hi,u),v+.004*sin(13*u),.001),.050,
                            round(91*(hi-lo)),cord,r=.00084)
            for i in range(11):
                u=.761+.0071*i
                self.points(6,lambda t:at(u+.003*t,.05*t,.001+.0015*sin(t*pi)),.001,ivory)
            for j in (0,1):
                self.points(32,lambda t:at(.282+.268*t,.011+.006*j+.004*sin(10*t),.001),.0012,rose)
            for i in range(37):
                u=(i+.45)/37
                a=at(u,0)
                fall=.003+.015*(.5+.5*sin(i*48))**4
                self.points(6,lambda t:a+s*np.array([.002*sin(6*t+i)*t,-t*fall,-.002*t]),.00075,ivory)


class Traveller(Robe):
    def arms(self):
        for side in (-1,1):
            sleeve=self.sleeve(side,-.19,.982,ink,.0025,brown,.006)
            arm=self.b.pattern.sleeve(side)
            def P(u,v,lift):
                p=sleeve(u,v)
                return p+unit(p-arm.center(-.19+1.172*v))*self.s*lift
            # One bound arm, one bracer, with the shirt caught under the last turn.
            if side<0:
                for j in range(6):
                    def turn(u,v):
                        t=.699+.042*j+.062*v+.022*cos(2*pi*u+j*1.98)
                        return P(u,t,.005+.004*(1-v)+.002*sin(6*pi*u+j)+.0015*sin(pi*v))
                    self.grid(max(8,round(31*self.rate)),max(2,round(5*self.rate)),turn,
                              linen if j%3!=1 else suede,True,(0,.113*j,1,.112))
                    self.points(34,lambda u:turn(u,.08),.0014,rose)
            else:
                def cuff(u,v):return P(u,.781+.204*v+.012*sin(6.283*u),.005)
                self.panel(32,9,cuff,brown)
                for v0 in (.798,.926):
                    def strap(u,v):return P(u,v0+.052*v,.0095+.002*sin(pi*v))
                    self.panel(32,4,strap,belt)
                    buckle(self,lambda u,v:P(.135+.106*u,v0+.054*v,.016))
    def button(self,p,r):
        if not self.full:
            self.bead(p,(r,r,.0033),quilt)
            return
        # A low cast pewter disc, rolled lip, two recessed stitch holes.
        def cast(u,v):
            angle=u*2*pi
            radius=r*mix(.037,1,sin(v*pi/2))
            depth=.0024+.0014*(1-v)+.0016*exp(-((v-.67)/.17)**2)
            return p+self.s*np.array([radius*cos(angle),radius*sin(angle),-depth+.0031*v**10])
        self.grid(14,7,cast,quilt,True,(.32,.42,.074,.057))
        for sign in (-1,1):
            self.bead(p+self.s*np.array([sign*r*.31,0,-.0035]),(.0014,.00145,.00075),belt)
        self.points(6,lambda t:p+self.s*np.array([r*.64*(t-.5),0,-.0036-.0008*sin(pi*t)]),.00062,willow)
    def torso(self):
        B=self.b;pt=B.point;s=self.s
        self.wrap(-.090,.993,wine,.008,hem=lambda a:-.082*abs(sin(2*a)),wave=lambda a,v:.0045*sin(46*v+2*cos(3*a)))
        self.wrap(.081,.871,brown,.017,span=(-.065,.058),n=6,m=30)
        # Three small hand-sewn buttonholes visible in the open waistcoat.
        if self.level<=1:
            for t in (.342,.512,.607):
                self.points(8,lambda u:pt(-.019+.026*sin(pi*u),t+.009*cos(pi*u),.023),.00096,cord)
        for t in (.342,.421,.512,.607,.708):
            self.button(pt(-.023,t,.017),.0062)
        # Open-front frock with two turned lapels and a weather-darkened edge.
        for side in (-1,1):
            def front(v):
                return .39+.097*cos(v*5.7)-.185*v**3+.044*sin(7*v+side)
            def coat(u,v):
                a=side*mix(front(v),pi,u)
                t=.117+v*(.846-.041*cos(a))
                # Small diagonal pulls from the buttons, and compressed wool above the belt.
                ridge=.011*sin(54*v-9*a+.9*cos(15*a))*exp(-((v-.356)/.174)**2)
                return pt(a,t,.024+ridge+.008*sin(21*a+v*5)*(.5+.5*cos(v*5)))
            self.panel(36,31,coat,ink,side<0)
            self.points(45,lambda t:coat(0,t),.003,belt)
            def lapel(u,v):
                # Fold the facing directly out of the frock's opening. The lining
                # and the button shanks stay solid when viewed from behind.
                cut=.197+.67*v
                width=.042+.182*sin(pi*v)**.76+.056*exp(-((v-.68)/.092)**2)
                fall=.059*u*v+.018*u*(1-v)**3
                p=coat(width*u/(pi-front(cut)),cut-fall)
                a=side*(front(cut)+width*u)
                turn=.002+.007*sin(pi*u)+.0035*u+.0017*sin(17*v)*u
                return p+s*turn*np.array([sin(a),0,-cos(a)])
            self.rag(8,32,lapel,blue,side<0,1,slits=False,lining=brown)
            if self.full:
                # Blind stitches catch the outer fold near the breast.
                for k in range(19):
                    v=(k+.5)/19
                    self.points(4,lambda t:lapel(.843,v+.021*t)-[0,0,.001*s],.00081,ivory)
            self.points(41,lambda v:lapel(1,v),.0025,brown)
            if side<0:
                for v in (.25,.375,.5,.625):
                    self.button(lapel(.5,v),.0072)
        for j in range(2):
            def strap(a,v,extra=0):
                return pt(a,.115+.099*j+.076*v+.015*sin(2*a+j),.039+extra+.003*sin(v*pi))
            band=lambda u,v:strap((u-.5)*2*pi,v)
            self.grid(max(14,round(72*self.rate)),max(2,round(6*self.rate)),band,orange,False,(0,.36+.14*j,1,.051))
            for v in (.02,.98):self.points(76,lambda u:band(u,v),.002,belt)
            if self.full:self.stitch(band,.845,63,cord,r=.00092)
            buckle(self,lambda u,v:strap(-.18+.34*u+.089*j,.023+.932*v,.012))
            for a in (-.43,.44):
                self.panel(5,5,lambda u,v:strap(a+.087*u,v,.008),brown)
            if self.level<2:
                for k in range(3):self.bead(strap(.265+.065*k,.51,.008),.0029,belt)
        self.satchel()
        self.neckband(blue,petal,ink,'shawl')
        w,c,d=B.pattern.neckline
        # Bias cut muffler with rumpled ridges that descend over the breast.
        for j in range(3):
            def muff(u,v):
                a=pi*(2*u-1)
                f=max(0,cos(a))
                fall=.040*f+.021*sin(a*2+j*1.1)+.005*cos(6*a)
                rad=s*(.032-.006*j+.011*sin(pi*v)+.0045*sin(10*a+4*v)+.0027*cos(16*a-6*v))
                rad+=s*f*(.024+.006*cos(3*a+1.6*j))
                rad+=s*f**4*(.006*sin(11*v+2*a+j)+.005*cos(6*v+6*a-j))
                rad-=s*.015*exp(-((abs(a)-1.49)/.42)**2)
                y=B.y+B.h+s*(-.049+.027*j+.057*v-fall)
                return np.array([(w+rad)*sin(a),y,c-(d+rad+.031*s*f)*cos(a)])
            self.grid(max(12,round(66*self.rate)),max(3,round(10*self.rate)),muff,
                      rose if j!=1 else willow,False,(0,.263*j,1,.197))
            self.points(58,lambda u:muff(u,.074),.0022,willow)
        # A gathered return at the sides of the neck catches the fall of the
        # hood. A roll of wool stays on the collar when the hat is removed.
        for side in (-1,1):
            def roll(u,v):
                a=side*(.45+2.35*u)
                phi=v*2*pi
                eased=sin(pi*u)**.74
                ridge=.007*sin(8*a+phi)+.003*cos(15*a-2*phi)
                radius=.031+eased*(.016+.023*cos(phi)+ridge)
                return np.array([(w+s*radius)*sin(a),
                    B.y+B.h+s*(-.066+.064*eased+.029*sin(phi)*eased+.012*cos(4*a)),
                    c-(d+s*(radius+.029))*cos(a)])
            self.grid(max(10,round(38*self.rate)),max(5,round(12*self.rate)),
                      roll,blue,side<0,(.12,.25,.73,.32))
        self.shawl()
    def satchel(self):
        # Rounded gussets and flap share their front surface with the stitching.
        s=self.s
        pivot=self.b.point(-.742,.074,.063)
        ex=np.array([.765,.025,-.645]);ey=np.array([-.019,1,.016]);ez=unit(np.cross(ey,ex))
        def xyz(x,y,z):
            return pivot+s*(x*ex+y*ey+z*ez)
        def curve(t):return np.sign(t)*abs(t)**.39
        def pouch(u,v):
            a=2*pi*u
            b=(v-.5)*pi
            w=curve(cos(b))
            return xyz(.067*w*curve(sin(a)),.067*curve(sin(b)),.033*w*curve(cos(a))+.003*sin(4*a+v*2))
        self.panel(35,17,pouch,brown)
        def flap(u,v):
            x=u*2-1
            return xyz(.067*x,.006+.07*v+.019*x*x*(1-v),.04-.008*x*x-.025*v**6+.003*cos(9*x+v))
        self.panel(26,11,flap,orange)
        self.points(30,lambda u:flap(u,0),.0025,belt)
        if self.level<=1:self.stitch(flap,.13,20,cord,r=.00115)
        self.panel(5,7,lambda u,v:xyz(.025*(u-.5),-.048+.067*v,.042+.002*sin(pi*v)),belt)
        self.bead(xyz(0,-.015,.046),.0059,quilt)
        for side in (-1,1):
            # Two folded leather hangers riveted to the pouch and looped over
            # the lower strap. Both ends are anchored on the same body fit.
            def hanger(u,v):
                x=.044*side+.019*(u-.5)
                a=-.742+.21*side+.094*(u-.5)
                start=xyz(x,.038,.006)
                tip=self.b.point(a,.19+.015*sin(2*a),.046)
                p=mix(start,tip,v)
                return p+ez*s*.021*sin(v*pi)
            self.panel(5,9,hanger,brown,False,True)
            self.points(16,lambda t:hanger(.5,.52+.48*t),.0025,belt)
            self.bead(hanger(.5,.75),.0042,quilt)
        if self.full:
            for k in range(10):
                self.points(4,lambda t:flap(.065+.087*k+.03*t,.043)-ez*s*.0007,.0011,ivory)


    def shawl(self):
        # Each shoulder is cut on the bias. Wrap over the sleeve cap,
        # then cut shorter on the free arm so the two sides fall unevenly.
        b=self.b;s=self.s
        self.shawl_start=len(self.p)
        for side in (-1,1):
            suffix='_L' if side>0 else '_R'
            sh=b.r.bones['Shoulder'+suffix]
            elbow=b.r.bones['Elbow'+suffix]
            for j in range(2):
                def piece(u,v):
                    a=v*pi
                    fall=cos(a)
                    rise=sin(a)
                    skew=.93 if side<0 else .59
                    reach=skew-.278*j+.049*rise+.055*worn(v,j)
                    reach+=.104*sat(-fall)*(1-j)
                    k=(abs(sh[0])+(abs(elbow[0])-abs(sh[0]))*reach)
                    start=s*(.055*rise-.015-.006*j+.007*side)
                    x=mix(start,k,u)
                    y=mix(b.y+b.h,sh[1]+.081*s,sat(x/b.width))
                    y+=(elbow[1]-sh[1])*max(0,(x-abs(sh[0]))/abs(elbow[0]-sh[0]))
                    y+=s*(.026*rise+.012*j+.008*sin(u*12+v*2))
                    # At the outside seam, the rest pose already descends from
                    # shoulder to elbow. Do not double that drop on the free hem.
                    # The two fronts cross at the throat, then sweep down the outside
                    # of the arms. The right edge continues into the long train.
                    sweep=.054*u+.054*u**2*(1-j)+.046*(side<0)*u
                    y-=s*(.105+sweep-.051*j+.015*sin(6*u+side+j))*abs(fall)**2.12
                    y-=s*(.029+.047*(side<0))*u**5*(1-j)*(.61-.39*fall)
                    y+=s*((.018*worn(u,j+v)+.009*sin(25*u+2*j))*abs(fall)**8+.004*cos(31*u+7*v))
                    depth=max(.098,.156-.058*sat(x/b.width-0.70))
                    depth+=.008*exp(-(u/.31)**2)+.009*side*exp(-(u/.245)**2)-.047*exp(-(x/(s*.067))**2)*max(0,fall)
                    depth+=.006*sin(23*u+4*v+side)*abs(fall)
                    z=sh[2]*(.45+.55*rise)-s*fall*(depth+.014*j+.009*cos(16*u+3*v)+.006*sin(27*u+v))
                    return np.array([side*x,y,z])
                self.rag(59,18,piece,blue if j else ink,side<0,1,slits=True,lining=ink)
                if side<0 and j:
                    self.pin_origin=piece(.266,.131)
                if self.level<=1:self.fringe(39,j+side,.039 if not j else .026,shoulder=True)
                # The last band of surviving blanket stitches is pulled crooked.
                # Stop each run where the wool has split at the hem.
                if self.full:
                    for low,high in ((.019,.067),(.11,.18),(.351,.457),(.688,.797)):
                        self.stitch(piece,.036,round(77*(high-low)),ivory,low,high,r=.001)
            # Torn shoulder facing below the rain collar. It crosses the right
            # breast, turns over the deltoid and hangs free behind the arm.
            if side<0:
                def return_fold(u,v):
                    edge=.13+.385*(1-u)**1.4+.036*worn(u,2)
                    q=edge+v*(.47+.24*u-edge)
                    p=piece(.04+.927*u,q)
                    p+=s*np.array([-.006*u,.012+.004*cos(29*u+v*2),-.010*cos(pi*q)])
                    return p
                self.rag(42,10,return_fold,blue,True,1,slits=False,lining=ink)
                self.fringe(27,11,.019,shoulder=True)
        self.crown()
    def crown(self):
        # Silhouette of the single bent strip of gold in the sheet. Two
        # deep scoops, three tapered finials, a convex rolled lower edge.
        b=self.b;s=self.s
        center=self.pin_origin.copy()
        from Yoke import height
        # Find the actual front of the finished wool. Fit a small tangent
        # plane through the centre and seat the curved rim against it.
        p=(np.array(self.p)-center)[:,[0,2,1]]*np.array([1000,-1000,1000])/s
        depth=height(p,np.asarray(self.f),1)
        ix,iy=np.mgrid[-105:106,-105:106]
        selected=(abs(ix)<23)&(abs(iy-3)<15)&(depth>-30)
        dx,dy,_=np.linalg.lstsq(np.c_[ix[selected],iy[selected],np.ones(selected.sum())],depth[selected],rcond=None)[0]
        dx,dy=np.clip([dx,dy],-.81,.81)
        bias=(depth-ix*dx-iy*dy)[selected].max()*.001
        # The higher necklines on these three fits reach the outside of
        # the two tips beyond the centre of the pin's tangent plane.
        if self.code in ('DGB_F','DGB_M','HFL_F'):
            tips=(abs(ix)<25)&(abs(iy-6)<19)&(depth>-30)
            bias=max(bias,(depth-ix*dx-iy*dy)[tips].max()*.001+.001)
        center[2]-=s*(bias+.004)
        start=len(self.p)
        def face(u,v,d=0):
            x=2*u-1
            q=abs(x)
            h=.006+.027*(1-q)**6+.016*q**5
            w=.018+.006*v*q**3
            y=.005*x*x+h*v-.009
            return center+s*np.array([x*w,y,d+.002*x*x-.0025*sin(v*pi)-x*w*dx-y*dy])
        self.panel(44,7,face,gold)
        self.panel(44,7,lambda u,v:face(u,v,.003),gold,True)
        for k in (0,1):
            self.panel(44,2,lambda u,v:face(u,k,.003*v),gold,k==0)
            self.points(49,lambda u:face(u,k),.00092,gold)
            self.panel(8,2,lambda u,v:face(k,u,.003*v),gold,k==1)
        self.pin_bounds=start,len(self.p)
        # Recessed shank, hidden behind the lower rim.
        self.points(6,lambda t:face(.5,.086,.002+.017*t),.0023,quilt)
        self.pin_end=len(self.p)
    def skin(self,P):
        j,w=super().skin(P)
        if hasattr(self,'pin_bounds'):
            # Both surfaces, the closed selvedge and its fringe share one
            # continuous shoulder influence. A hanging point can be closer
            # to the elbow or a bent wrist than to the fabric it belongs to.
            ids=np.arange(self.shawl_start,self.pin_bounds[0])
            x,y,z=P[ids].T
            shoulder=np.array([self.b.r.names.index('Shoulder_'+k) for k in ('R','L')])
            pivot=self.b.r.bones['Shoulder_L']
            f=np.clip((abs(x)-.57*self.b.width)/(.91*self.b.width),0,1)
            lower=np.clip((pivot[1]-y)/(.18*self.s),0,1)
            amount=f*f*(3-2*f)*(1-.42*lower)
            j[ids]=0;w[ids]=0
            j[ids,0]=self.b.r.names.index('Chest_M')
            j[ids,1]=shoulder[(x>0).astype(int)]
            w[ids,0]=1-amount;w[ids,1]=amount
            lo,hi=self.pin_bounds[0],self.pin_end
            j[lo:hi]=j[lo].copy();w[lo:hi]=w[lo].copy()
        return j,w
    def fringe(self,count,seed,length,shoulder=False):
        if self.level>1:return
        rng=np.random.default_rng(625+seed)
        for t in (np.arange(count)+rng.uniform(.14,.86,count))/count:
            # Anchor to the actual triangulated edge. Evaluating the continuous
            # pattern between cuts leaves loose threads suspended in mid-air.
            k=t*(len(self.edge)-1)
            i=int(k)
            a,b=self.edge[i:i+2]
            tangent=unit(b-a)
            p=mix(a,b,k-i)
            width=min(.42*np.linalg.norm(b-a)/self.s,
                      .00063+(.0027 if shoulder else .0062)*rng.random()**2)
            drop=self.s*length*(.25+.75*rng.random()**1.4)
            def strand(u,v):
                c=p+np.array([.093*drop*sin(v*5+t*12)*v,-drop*v,.055*drop*sin(v*6)*v])
                return c+self.s*tangent*width*(2*u-1)*(1-.96*v)
            # Two distinct faces. Exact duplicates weld together on the moving
            # cloth seams, even with reverse winding. Keep a thread's thickness.
            for rev in (True,False):
                self.grid(1,2 if self.full else 1,lambda u,v:strand(u,v)+np.array(
                    [0,0,(.00034 if rev else 0)*self.s]),blue if shoulder else cord if width<.0017 else ink,rev)
    def rag(self,n,m,fn,mat,flip,axis,slits=True,lining=petal):
        # Duplicate the weave for the lining with the exact same cutouts.
        # Cut small holes through both surfaces along the worn lower edge.
        # Maintain the densely serrated silhouette of each hem, with rows
        # concentrated at the torn edges rather than across the straight fall.
        n=max(3,round(n*self.rate));m=max(3,round(m*self.rate*(.73 if self.level<=1 else 1)))
        start=len(self.p);base=len(self.f)
        def grade(v):return v*(.63+.37*v) if self.level<=1 else v
        self.grid(n,m,lambda u,v:fn(u,grade(v)),mat,flip)
        if slits and self.level<=1:
            tris=np.array(self.f[base:])
            k=tris.min(1)-start
            x,y=(k%(n+1)+.5)/n,grade((k//(n+1)+.5)/m)
            tears=np.zeros(len(k),bool)
            for a,l,w in ((.086,.16,.012),(.196,.081,.013),(.325,.039,.012),(.66,.069,.015),(.863,.088,.011),(.942,.146,.018)):
                tears|=((x-a+.006*np.sin(78*y))/w)**2+((y-l)/(.043 if a>.8 else .031))**2<1
            self.f[base:]=map(tuple,tris[~tears])
        front=np.asarray(self.p[start:])
        self.edge=front[:n+1]
        tri=np.asarray(self.f[base:])-start
        norm=np.zeros_like(front)
        a,b,c=front[tri].transpose(1,0,2)
        for k in range(3):np.add.at(norm,tri[:,k],np.cross(b-a,c-a))
        self.p.extend(front-unit(norm)*.0019*self.s)
        self.uv.extend(np.array(self.uv[start:])+np.array([lining%4-mat%4,lining//4-mat//4])*.25)
        self.f.extend(map(tuple,tri[:,::-1]+start+len(front)))
        if self.level<=1:
            # Close all exposed edges, including each hole.
            edges=np.concatenate([tri[:,[i,(i+1)%3]] for i in range(3)])
            _,index,count=np.unique(np.sort(edges,axis=1),axis=0,return_index=True,return_counts=True)
            for i,j in edges[index[count==1]]:
                off=len(self.p)
                self.p.extend([self.p[start+u] for u in (i,j,i+len(front),j+len(front))])
                # Offset each selvedge strip so two overlapping cut edges
                # never share every vertex attribute after UV quantisation.
                a=.777+.014*((off//4)%13)
                b=.535+.012*((off//52)%16)
                self.uv.extend([(a,b),(a+.009,b),(a,b+.002),(a+.009,b+.002)])
                self.f.extend([(off+1,off,off+2),(off+1,off+2,off+3)])
        # Divine reindexes linked vertices during GR2 export. Drop the
        # stranded points inside cutouts before serialising indices or masks.
        triangles=np.array(self.f[base:])
        used,indices=np.unique(triangles.ravel(),return_inverse=True)
        self.p[start:]=[self.p[i] for i in used]
        self.uv[start:]=[self.uv[i] for i in used]
        self.f[base:]=map(tuple,indices.reshape(-1,3)+start)
    def skirt(self,u,v):
        b=self.b;s=self.s
        a=mix(.142+.42*(1-v)**1.37,pi,u*2)
        if u>.5:a=2*pi-mix(.142+.42*(1-v)**1.37,pi,(1-u)*2)
        low=.449+.042*cos(3*a+.26)+.087*sin(2*a)-.033*cos(a*7)+.062*worn(2*u,2)
        height=mix(b.y*low,b.y+.157*b.h,v)
        t=(height-b.y)/b.h
        p=b.point(a,max(-.236,t),.019+.013*v)
        extra=(.033*(1-v)**1.3+.012*sin(17*a+2*v)+.006*cos(29*a+1.6*v))*sat((.131-t)*4.66)
        if t>.074:p=b.point(a,t,.016+.002*v)
        p+=s*np.array([sin(a)*extra,0,-cos(a)*(.65*extra)])
        p[1]=height
        return p
    def tail(self):
        self.rag(108,24,self.skirt,ink,False,1,lining=wine)
        self.fringe(52,19,.044)
        for edge in (0,1):
            self.points(45,lambda t:self.skirt(edge,t),.003,brown)
            def fold(u,v):
                a=(.001+.017*u)*(1 if edge==0 else -1)
                p=self.skirt(edge+a,v)
                p[2]-=self.s*.0025
                return p
            self.panel(4,26,fold,blue,edge==1)
            if self.full:self.stitch(lambda u,v:fold(v,u),.69,47,cord,r=.001)
    def mantle(self,u,v):
        b=self.b;s=self.s;x=2*u-1
        low=.094+.679*u**.86-.089*sin(u*6.3)+.053*sin(17*u)+.101*worn(u,1)
        bottom=max(.102,low)*b.y
        top=b.y+b.h*(.981-.085*abs(x)**1.77)
        h=mix(bottom,top,v)
        t=(h-b.y)/b.h
        width=b.width*(1.19+.57*(1-v))
        px=x*width-b.width*(.516+.176*sin(4*v))*(1-v)
        px+=s*.016*sin(22*u+5*v)*abs(x)**4
        if v>.865:px=mix(px,b.point(pi-1.42*x,.95-.1*abs(x),.031)[0],((v-.865)/.135)**2)
        ix=105+px/(.004*s);iy=h/(.009*s)
        i,j=int(ix),int(iy)
        z=s*(.157+.057*sat((.65-t)*2.1)+.094*max(0,1-h/b.y)-.10*x*x)
        if 0<=i<210 and 0<=j<210:
            a,c=self.drape[i,j:j+2];d,e=self.drape[i+1,j:j+2]
            back=mix(mix(a,d,ix-i),mix(c,e,ix-i),iy-j)
            z+=.5*((back-z)+sqrt((back-z)**2+(.018*s)**2))
        z+=s*(.011+.010*sin(41*u+3*v)+.006*cos(65*u-4*v)+.003*cos(27*v+13*u))
        neck=b.point(pi-1.47*x,.962-.096*abs(x)**1.65,.041)
        p=np.array([px,h,z])
        return mix(p,neck,sat((v-.905)/.095)**2)
    def train(self):
        self.rag(82,30,self.mantle,blue,True,2)
        self.fringe(62,37,.079)
        # Scattered strips of intact warp hang below the long corner.
        for k in range(7):
            def strip(u,v):
                taper=.042+.958*v**.72
                x=.024+k*.043+(.5+(u-.5)*taper)*(.018+.012*cos(k))
                p=self.mantle(x,.101*v)
                p[1]-=max(0,min(p[1]-.041-.007*sin(k*3),self.b.y*(.114+.047*sin(k*2))*(.45+.53*u)))*(1-v)**1.4
                p[0]+=self.s*(.009*sin(7*v+k)-.014)*(1-v)
                p[2]+=self.s*(.003+.009*sin(9*v+k)*v*(1-v))
                return p
            self.rag(4,8,strip,ink if k%2 else blue,True,2,False)
        for j in range(2):
            def flap(u,v,j=j):
                # The two diagonal cuts follow opposite shoulders. Grade
                # by height rather than distance up the asymmetric train.
                base=self.mantle(u,0)[1]
                top=self.mantle(u,1)[1]
                edge=self.b.y+self.b.h*(.109+.385*j+(.574 if not j else -.461)*(u-.5)+.031*sin(6*u+2*j)+.041*worn(u,j+6))
                f=mix(sat((edge-base)/(top-base)),1,v)
                p=self.mantle(u,f)
                p[2]+=self.s*(.018+.016*j+.006*cos(36*u+3*v+j))*(1-v**4)
                p[0]+=self.s*(2*u-1)*(.039+.013*j)*(1-v)
                return p
            self.rag(68,15,flap,ink if not j else blue,True,2)
            self.fringe(41,j+7,.056)
        def patch(u,v):
            x=.411+.208*u-.021*v
            p=flap(x,.324+.234*v+.135*u)
            p[2]+=.009*self.s
            return p
        self.panel(19,12,patch,suede,True)
        if self.level<=1:
            for i in (0,1):
                for k in range(6):
                    a=(k+.37)/6
                    self.points(5,lambda t:patch(a+.024*t,i+.104*(t-.5)),.0016,cord)
                    self.points(5,lambda t:patch(i+.093*(t-.5),a-.036*t),.0015,cord)
        # Neck wrap turns around the lower edge of the hood and continues
        # across the gap between the two sleeve caps.
        for j in range(2):
            def cowl(u,v):
                a=(u-.5)*4.59
                rise=.063*sin(u*pi)**.63
                w,c,d=self.b.pattern.neckline
                offset=.046-.018*v-.012*j+.007*sin(a*8+5*v)+.021*sin(pi*v)
                return np.array([(w+self.s*offset)*sin(a),
                    self.b.y+self.b.h+self.s*(-.116+.066*j+.069*v+rise+.013*cos(a*3+2*v)),
                    c+(d+self.s*(offset+.062*(1-v)*max(0,cos(a))+.012))*cos(a)])
            self.panel(53,8,cowl,blue,True)
            def turn(u,v):
                p=cowl(u,0)
                p[[0,2]]*=1-.62*v
                p[1]+=self.s*(.009*v-.005*sin(v*pi))
                return p
            self.panel(53,3,turn,blue)
            self.points(57,lambda u:cowl(u,0),.0025,ink)
    def cloth_proxy(self,level):
        # The coat opens down the front. Keep its leading edges independent
        # so a step can push one side out without pulling on the other.
        obj=type(self)(self.b,self.title,self.code,level)
        masks=[];channels=[]
        # Use the particle budget of the other long coats in dialogue closeups.
        # Only the invisible simulation cages change. Preserve both open edges.
        for fn,channel,n in ((self.skirt,1,[24,19,13][level]),(self.mantle,2,[11,10,7][level])):
            m=[8,7,6][level]
            obj.grid(n,m,fn,blue,channel==2)
            for k in range(m+1):
                masks.extend([round((118 if channel==1 else 170)*sat((m-1-k)/(m-1))**1.4)]*(n+1))
                channels.extend([channel]*(n+1))
        obj.panels=np.array(channels)
        return obj,masks
    def decorate(self):
        self.arms()
        self.after_sleeves=len(self.p)
        self.torso()
        # A raised left arm on the shorter, broad builds presses the back
        # of the shoulder through the shawl just behind the sleeve cap.
        if self.code in ('DWR_M','HFL_M'):
            from Yoke import frame
            p=np.asarray(self.p)
            x,y,z=frame(self.b,p,1).T
            add=.0078*np.exp(-((x-2)/46)**2-((z-42)/44)**2)
            add*=np.clip((y+33)/58,0.,1.)
            add[self.facing]=0
            p[:,1]+=self.s*add
            self.p=list(p)
        self.fixed=len(self.p)
        self.rate=[.76,.55,.44,.34,.23][self.level]
        self.tail()
        self.cape=len(self.p)
        self.support()
        # A wet cloak hangs from the outer folds at the shoulder blades.
        # Let the depth change gradually below them, even on the light rigs.
        for i in range(208,0,-1):
            self.drape[:,i]=np.maximum(self.drape[:,i],self.drape[:,i+1]-.0032*self.s)
        self.train()
        self.panels=np.zeros(len(self.p),dtype='u1')
        self.panels[self.fixed:self.cape]=1
        self.panels[self.cape:]=2
        if len(self.p)>=65535:raise ValueError((self.name,self.after_sleeves,self.fixed,self.cape,len(self.p)))

