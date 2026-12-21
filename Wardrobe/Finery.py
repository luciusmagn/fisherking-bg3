"""Travelling clothes, battle dress and formal regalia, fitted to the local game rigs."""
from Equipment import *
from Collections import collection, houses, lines
from model import Path
import os,subprocess,hashlib
from Cloth import export as link_cloth
from math import atan2
from concurrent.futures import ProcessPoolExecutor,as_completed
dye=[[blue,rose,red,willow,ink],[wine,wine,red,willow,ink],[blue,wine,red,willow,ink]]
ground=[[brown,belt,brown,willow,ink],[belt,quilt,quilt,brown,quilt],[linen,wine,red,ivory,ink]]
class Order:
    def __init__(self,body,title,code,lod=0):
        self.title=title
        p,line=collection[title]
        self.house=p
        self.i=i=houses.index(p)
        self.tier=t=list(lines).index(line)
        self.road,self.war,self.court=(t==j for j in range(3))
        super().__init__(body,p,code,lod)
        self.name='FK_'+title+self.kind+'_'+code
        self.accent=dye[t][i]
        self.base=ground[t][i]
        self.metal=cord if i==4 or (i==1 and t==1) else gold
        self.leather=[brown,belt,brown,suede,belt][i] if not self.court else [suede,wine,brown,willow,ink][i]
        self.cloth=[[brown,belt,brown,brown,ink],[wine,belt,brown,willow,quilt],[blue,wine,linen,ivory,linen]][t][i]
        self.level=lod
        self.rate=[1,.72,.48,.33,.23][lod]
    def points(self,n,at,r,mat):
        self.tube([at(t) for t in np.linspace(0,1,n)],r,mat)
    def oval(self,at,a,v,w,h,r,mat):
        self.points(23,lambda t:at(a+w*cos(t*2*pi),v+h*sin(t*2*pi)),r,mat)
    def flower(self,pt,size=1):
        for j in range(5):
            phi=j*.4*pi
            self.bead(pt+self.s*size*np.array([.011*sin(phi),.011*cos(phi),-.001]),.007*size,petal)
        self.bead(pt+self.s*size*np.array([0,0,-.005]),.006*size,gold)

class Hose(Order,Trousers):
    def __init__(self,body,title,code,lod=0):
        super().__init__(body,title,code,lod)
        from Cuts import legs
        if title in legs:
            self.own_cut=True
            self.own=legs[title](self)
    def breeches(self,at,side,k,h):
        # A double galloon with darted knee gussets. The thorn on the left
        # leg stays in the front panel inherited from the starter pattern.
        P=lambda u,v:at(u,k+(h-k)*v,.0033)
        w=[.031,.057,.076][self.tier]
        for j,c in enumerate([self.accent,self.metal]):
            if j and self.level>1:continue
            def galloon(u,v):
                return P(.435+(u-.5)*w*(1-.83*j)+.01*sin(4*v+self.i),.008+.91*v)
            self.patch(4,22,lambda u,v:galloon(u,v)+np.array([.0018*side*j,0,0]),c,side<0)
        if self.level>2:return
        for j in range(2+self.i):
            self.points(15,lambda t:P(.15+t*.235,.07+.051*j+.063*abs(2*t-1)),.0028,self.accent if j%2==0 else self.metal)
        if self.war:
            for j in range(3):
                def lamella(u,v):
                    return at(.09+.307*u,k+(h-k)*(.08*j+.105*v+.067*abs(2*u-1)),.006+.002*j)
                self.patch(18,4,lamella,self.base,side<0)
                self.points(25,lambda t:lamella(t,0),.003,self.metal)

class Sabatons(Order,Boots):
    def __init__(self,body,title,code,lod=0):
        super().__init__(body,title,code,lod)
        from Cuts import boots
        if title in boots:
            self.own_cut=True
            self.turned=boots[title](self)
    def greave(self,shaft,shoe,cuff,side):
        if hasattr(self,'turned'):
            return self.turned['trim'](self,shaft,shoe,cuff,side)
        i=self.i
        body=self.base if self.war else self.leather
        def at(u,v,d=.015):return shaft(u,v,d*self.s)
        # Match the contour to the folded cuff, with a different cut on each pair.
        def panel(u,v):
            x=2*u-1
            r=[.177,.14,.212,.176,.153][i]
            end=[.78+.18*(1-abs(x)),.94-.22*x*x,.83+.17*cos(x*pi/2),.86+.125*cos(2*pi*x),.94-.043*x*x][i]
            return at(.5+x*r*(.61+.39*v),.026+v*end+.04*abs(x)*(1-v),.013+.004*cos(3*x))
        if not self.road or i==4:
            self.patch(24,18,panel,body if i!=4 else ink,side<0)
            for x in (0,1):self.points(26,lambda v:panel(x,v),.0033,self.metal)
            for y in (0,1):self.points(29,lambda u:panel(u,y),.004,self.metal)
        for z in [0,1]:
            self.ring(cuff,z,.0037,self.metal if not self.road else self.accent)
        if self.level>2:return
        if self.war:
            for j in range(3):
                self.patch(28,4,lambda u,v:shoe(.26+.48*u,1.14+.2*j+.215*v,.005),body,side<0)
                self.points(29,lambda u:shoe(.26+.48*u,1.14+.20*j,.007),.004,self.metal)
        else:
            self.points(29,lambda u:shoe(.29+.42*u,1.34+.076*sin(u*pi),.003),.0036,self.metal)
            self.stitch(lambda u,v:shoe(.29+.42*u,1.377+.075*sin(u*pi)+.04*v,.003),.5,26,cord)
        if self.road:
            for j in range(2+i):
                def strap(u,v):
                    return at(u,.087+(.57/(1+i))*j+.072*v+(-1)**j*.055*sin(2*pi*u),.009+j*.0006)
                self.patch(36,4,strap,self.accent if i<4 else belt,side<0)
                self.ring(strap,.94,.0024,cord)
                self.bead(strap(.716,.47),.006,self.metal)
        def P(u,v):return panel(u,v)+self.s*np.array([side*.004*(2*u-1),0,-.002])
        if i==0:
            for j in (-1,1):
                for a in range(4):
                    self.points(16,lambda t:P(.5+j*(.04+.39*t),.21+a*.119+.15*t*t),.0031,self.metal)
            self.bead(P(.5,.71),(.012,.017,.007),blue)
        elif i==1:
            for j in range(5):
                for q in (-1,1):
                    self.points(13,lambda t:P(.5+q*.31*(2*t-1),.124+.141*(j+t)),.0027,rose)
                    self.bead(P(.5+q*.31,.124+.141*j),.0046,petal)
            self.oval(P,.5,.882,.21,.091,.0026,self.metal)
        elif i==2:
            for j in range(3):
                self.points(21,lambda t:P(.08+.84*t,.38+.153*j+.126*abs(2*t-1)),.005,gold)
            for j in (-1,1):
                self.points(22,lambda t:P(.5+j*.33*t,.10+.29*t),.004,gold)
        elif i==3:
            self.points(37,lambda t:P(.5+.295*t*cos(t*11),.5+.34*t*sin(t*11)),.004,gold)
            if self.level<2:self.flower(P(.5,.756),.73)
        else:
            for j in range(5):
                self.points(15,lambda t:P(.176+.162*j,.23+t*(.41+.103*sin(pi*j/4))),.0033,self.metal)
            self.points(24,lambda t:P(.176+.648*t,.64+.103*sin(pi*t)),.0033,self.metal)
            self.bead(P(.5,.37),(.012,.016,.005),self.metal)
        if self.level<2:
            for v in (.18,.72):
                self.oval(lambda u,t:at(u,t,.007),.72,v,.039,.037,.003,self.metal)
                self.tube([at(.72,v,0),at(.72,v,.008)],.0046,self.metal)
                self.bead(at(.72,v,.008),.0049,self.metal)
            self.stitch(cuff,.8,45,self.metal,r=.0012)

class Crown(Order,Head):
    def diadem(self,at):
        from Cuts import heads
        if self.title in heads:
            self.own_cut=True
            return heads[self.title](self,at)
        i=self.i
        m=self.metal
        w=[.012,.025,.02][self.tier]
        def A(theta,v,d=.005):
            extra=.006*max(0,cos(theta))**4 if self.code.startswith('DGB') and self.i in (0,1,3) else 0
            return at(theta,v,d+extra)
        def band(u,v):
            a=2*pi*u-pi
            return A(a,(v-.5)*w+.004*cos((4+i)*a),.003)
        self.patch(64,6,band,self.base)
        self.patch(64,4,lambda u,v:band(u,v)*.982+np.array([0,self.b.r.bones['Head_M'][1]*.018,0]),belt,True)
        for y in (0,1):self.ring(band,y,.0028,m)
        if self.level<2:
            for j in range(24):
                a=j*pi/12
                self.bead(A(a,0,.006),.0037,petal if i==1 else m)
        if i==0:
            # Kingfisher's temples, thorn crown, or filigree ears of grain.
            for j in (-1,1):
                for k in range(5):
                    a=.156+k*.206
                    def feather(u,v):
                        return A(j*(a+(.53 if self.road else .253)*v),.006+(.03+.013*self.tier)*v-.003*k+.013*(2*u-1)*sin(pi*v),.009+.008*v+.003*sin(u*pi))
                    self.patch(6,11,feather,[blue,belt,gold][self.tier],j<0)
                    self.points(15,lambda t:feather(.5,t),.0023,m)
            for k in (-1,0,1):
                self.points(12,lambda t:A(k*(.054+.115*t),.003+.053*t-.016*abs(k)*t,.012+t*.007),.0027,m)
                self.bead(A(k*.169,.056-.016*abs(k),.019),(.004,.012,.004),gold)
            self.bead(A(0,0,.012),(.011,.013,.008),m)
            self.bead(A(0,0,.017),(.007,.009,.006),[blue,red,petal][self.tier])
            if self.war:
                for k in range(2):
                    self.points(115,lambda t:A(2*pi*t,.009*sin(t*55+k*pi),.009+.003*cos(55*t+k*pi)),.0041,belt)
                for k in range(13):
                    a=k*2*pi/13
                    self.points(5,lambda t:A(a+.079*t,.009+.019*t,.009+.013*t),.0029,gold)
        if i==1:
            # A floating, bead-set aureole and graduated drops beneath both temples.
            if not self.road:
                for j in range(2):
                    def aureole(t):
                        return A(2*pi*t,.015+.079*sin(pi*t)**2+j*.026,.016+.039*sin(pi*t)**2+j*.006)
                    self.points(108,aureole,.002,m)
                    if self.level<2:
                        for k in range(17):self.bead(aureole(k/17),.004+(k%2)*.002,petal if self.court else red)
            for j in (-1,1):
                for k in range(3):
                    self.points(39,lambda t:A(j*(.055+1.23*t),.002-.014*(k+1)*sin(t*pi)+.009*t,.009+.004*k),.0019,m)
                    a=j*(1.09+k*.23)
                    low=.079+.026*k
                    self.points(15,lambda t:A(a,-t*low,.012+.011*t),.0019,m)
                    self.bead(A(a,-low,.023),(.005,.012,.005),petal if k!=1 else rose)
            self.bead(A(0,-.012,.01),(.009,.014,.006),wine)
            self.bead(A(0,-.013,.014),(.006,.009,.005),petal)
        if i==2:
            if self.war:
                # The crest has a metal spine, overlapping horsehair blades and a nasal ridge.
                def shell(u,v):
                    p=A((u-.5)*pi*2,.011,.012)
                    h=self.b.r.bones['Head_M'][1]
                    ang=v*1.564
                    p[[0,2]]*=cos(ang)
                    p[1]=h+(p[1]-h)*(1-v)+self.s*(.102*v+.098*sin(ang))
                    return p
                self.patch(60,19,shell,quilt)
                for a in (.25,.5,.75,1):self.points(22,lambda t:shell(a,t),.004,gold)
                h=self.b.r.bones['Head_M'][1]
                for j in range(33 if self.level<2 else 13):
                    u=j/(32 if self.level<2 else 12)
                    a=(u-.4)*2.65
                    def crest(x,v):
                        q=a+.1*(2*x-1)+.26*v*v
                        return np.array([.013*sin(j*8)+.004*sin(4*v),.126+(.054+.125*v)*cos(q),(.081+.141*v)*sin(q)])*self.s+[0,h,0]
                    for flip in (True,False):self.patch(3,10,crest,wine if j%3==0 else red,flip)
            for j in (-1,1):
                for k in range(6):
                    a=.08+.21*k
                    def laurel(u,v):
                        return A(j*(a+v*.28),.002+.035*v+.009*(2*u-1)*sin(pi*v),.008+.005*sin(pi*u)+v*.008)
                    self.patch(6,9,laurel,m,j<0)
                    self.points(13,lambda t:laurel(.5,t),.0017,orange)
                for k in range(3):self.points(19,lambda t:A(j*.33*t,.019*t-.013+k*.009,.016),.003,gold)
        if i==3:
            for k in range(3):
                self.points(117,lambda t:A(2*pi*t,.013*sin(12*pi*t+k*2.095),.011+.004*cos(12*pi*t+k*2.095)),.0052,brown if self.war else willow)
            for k in range(16 if self.level<2 else 8):
                a=k*2*pi/(16 if self.level<2 else 8)
                for j in (-1,1):
                    def leaf(u,v):
                        return A(a+.216*v,.008+.028*v*j+.013*(2*u-1)*sin(pi*v),.013+.01*v+.005*sin(pi*u))
                    self.patch(6,7,leaf,willow,True)
                if self.war:
                    for side in (-1,1):
                        self.points(11,lambda t:A(a+side*.078*t,.012+.051*t,.012+.013*sin(pi*t)),.0036,brown)
                elif self.court or k%2==0:
                    if self.level<2:
                        from Insignia import blossom
                        blossom(self,A(a,0,.019),[sin(a),.12,-cos(a)],1.03,petal if k%4 else red,gold)
                    else:self.bead(A(a,0,.026),.006,gold)
        if i==4:
            # A living portcullis, a ring of tablets or the key of the gate.
            for j in range(19 if not self.road else 9):
                a=j*2*pi/(19 if not self.road else 9)
                up=.062+.023*cos(4*a)**2 if self.war else .037 if self.court else .017
                self.points(9,lambda t:A(a,-.009+(up+.009)*t,.009+.009*t),.0035,m)
                self.bead(A(a,up,.018),.0046,m)
                if self.court:
                    self.oval(lambda x,y:A(x,y,.012),a,.012,.11,.016,.0029,gold)
            if self.war:self.points(91,lambda t:A(2*pi*t,.05,.016),.0037,quilt)
            self.oval(lambda x,y:A(x,y,.016),0,.005,.117,.012,.003,m)
            self.points(9,lambda t:A(0,-.007-.026*t,.016),.003,m)
            self.points(6,lambda t:A(.077*t,-.026,.016),.003,m)
