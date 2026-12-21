"""Formal regalia. Each faced panel follows the same skirt as the cloth driver."""
from math import sin,cos,pi
import numpy as np
from model import gold,cord,blue,ink,wine,ivory,willow,red,petal,linen,suede,rose,orange
from Woven import uv

def raise_panel(p,f):
    p=p.copy()
    p[[0,2]]*=1+f
    return p

def gate_lock(g,center):
    # Each vertical bar terminates on the arch. The brass escutcheon sits
    # on the surface of the silver crosspiece and has a recessed dark ward.
    def seat(a,t,d=.062):return g.b.point(center+a,t,d)
    for k in range(-2,3):
        a=k*.083
        g.points(23,lambda t:seat(a,.292+(.35+.097*max(0,1-(a/.166)**2)**.5)*t),.00345,cord)
    g.points(52,lambda t:seat(.166*cos(t*pi),.642+.097*sin(pi*t)),.004,cord)
    for t in (.292,.422):
        g.points(20,lambda v:seat(.332*v-.166,t),.0041,cord)
    def plate(u,v):
        x=2*u-1
        a=x*.098*(1-.14*abs(2*v-1)**7)
        return seat(a,.387+.071*v,.072+.003*sin(pi*u)*sin(pi*v))
    g.grid(max(4,round(10*g.rate)),max(4,round(8*g.rate)),plate,gold,False,(.22,.21,.17,.14))
    for k in (0,1):
        g.points(12,lambda t:plate(k,t),.0027,suede)
        g.points(12,lambda t:plate(t,k),.0027,suede)
    g.bead(seat(0,.432,.076),(.0054,.0055,.0049),ink)
    g.grid(4,4,lambda u,v:seat((u-.5)*(.053-.036*v),.401+.029*v,.078),ink,False,(.24,.32,.057,.086))

def underdress(g):
    i=g.i
    P=g.skirt
    # Marigold folds and the folded ivory judicial robe need close-set ribs
    # even above the knee. Keep the individual crests through the near LOD.
    n=[192,144,112,176,208][i]
    cloth=[ivory,wine,linen,ivory,linen][i]
    g.grid(round(n*g.rate/.68),max(6,round(34*g.rate)),P,cloth)
    def hem(u,v):return raise_panel(P(u,.094*v),-.23*v)
    g.panel(n,4,hem,cloth,True)
    g.points(153,lambda u:P(u,0),.0029,g.metal)
    if g.level<2:
        g.points(136,lambda u:P(u,.019),.0021,g.metal)
    if i==0:
        for j in range(-5,5):
            def split(u,v):
                return raise_panel(P(.5+(j+.076+.848*u)/36,.033+.89*v),.009+.021*sin(u*pi))
            g.grid(max(3,round(7*g.rate)),max(5,round(25*g.rate)),split,orange if j%2 else ivory,False,(.41,0,.056,1))
            g.points(26,lambda v:split(.057,v),.0026,gold)

def layer(g,fn,mat,rect,metal,n,m):
    # A turned edge with its own underside. Map along the warp of the panel.
    a,b=max(5,round(n*g.rate)),max(5,round(m*g.rate))
    g.grid(a,b,fn,mat,False,rect)
    def inner(u,v):return raise_panel(fn(u,v),-.016)
    lining=wine if mat==15 else mat
    g.grid(a,b,inner,lining,True,(.11,0,.47,1))
    for k in (0,1):
        g.grid(1,b,lambda t,v:raise_panel(fn(k,v),-.016*t),lining,k==0,(.09,0,.008,1))
        g.grid(a,1,lambda u,t:raise_panel(fn(u,k),-.016*t),lining,k==1,(0,.25,1,.009))
        g.points(41,lambda v:fn(k,v),.00255,metal)
    g.points(32,lambda u:fn(u,0),.0028,metal)
    if not g.level:g.stitch(fn,.025,23,metal,r=.00092)

def sleeve(g,side):
    i=g.i
    M=g.metal
    tint=[blue,wine,linen,ivory,linen][i]
    arm=g.sleeve(side,-.183,.975,tint,.005,M,.016 if i!=4 else .024)
    if i in (0,1,4):
        # A V opening on the outside of the forearm. The lower selvedge
        # grows longer and falls under its own weight towards the wrist.
        cut=g.b.pattern.sleeve(side)
        def drop(u,v):
            w=v**1.58
            a=(u-.5)*(2*pi-[1.63,.66,.97][(0,1,4).index(i)]*w)+pi
            k=.5-.5*cos(a)
            t=.11+v*((.54 if i==0 else .645)+.202*k)
            r=.014-.019*max(0,1-v*6)**2+w*(.027+.009*sin(9*a+2*v)+(.119 if i==1 else .068)*k)
            return arm(a/(2*pi),(t+.183)/1.158)+g.s*(cut.radial@np.array([cos(a)*r,sin(a)*r]))
        def inside(u,v):return drop(u,v)*.974+cut.center(.11+.71*v)*.026
        n=max(9,round(38*g.rate));m=max(6,round(18*g.rate))
        mat=[linen,rose,ink][(0,1,4).index(i)]
        g.grid(n,m,drop,mat,side<0)
        g.grid(n,m,inside,g.base,side>0)
        for k in (0,1):
            g.grid(n,1,lambda u,w:drop(u,k)*(1-w)+inside(u,k)*w,M,(side>0)==bool(k),(0,.39,1,.009))
            g.grid(1,m,lambda w,v:drop(k,v)*(1-w)+inside(k,v)*w,M,(side>0)!=bool(k),(.3,0,.009,1))
            g.points(24,lambda v:drop(k,v),.0027,M)
        g.points(49,lambda u:drop(u,1),.0032,M)
        g.points(47,lambda u:drop(u,.94),.0022,M)
        if i==1 and g.level<2:
            for j in range(13):
                g.bead(drop(j/12,1),(.0038,.0068,.004),petal)
                g.points(16,lambda t:drop(j/12,.05+.944*t),.00158,gold)
    for j in (0,1):
        g.points(34,lambda t:arm(t,.86+.083*j+.026*cos(6*pi*t)),.00265,M)

def ornaments(g):
    i=g.i
    p=g.b.point
    if i==2:
        # A laurel baldrick from the right hip to a chased sun at the left shoulder.
        def sash(u,v):
            return p(-1.248+2.18*u+.137*v,.203+.558*u**2.91+.102*v,.067+.002*cos(12*v)-.031*(1-u)**5)
        g.grid(max(10,round(52*g.rate)),max(3,round(9*g.rate)),sash,wine,False,(0,.27,1,.22))
        for k in (0,1):g.points(52,lambda t:sash(t,k),.0031,gold)
        if g.level<2:
            for j in range(16):
                for d in (-1,1):
                    def leaflet(u,v):
                        q=sash(.008+.061*j+.046*v,.49+d*(.358*v+.104*sin(pi*v)*(2*u-1)))
                        return raise_panel(q,.017+.009*sin(pi*u))
                    g.grid(4,5,leaflet,gold,d>0,(.42,.3,.04,.05))
        C=p(.877,.796,.08)
        def sun(u,v):
            a=u*2*pi
            r=(.042+.004*cos(18*a))*v
            return C+g.s*np.array([r*sin(a),r*cos(a),-.017*(1-v*v)-.006*v*cos(18*a)])
        g.panel(58,9,sun,gold,False,True)
        for r in (.53,.82):g.points(58,lambda u:sun(u,r),.0026,orange)
    if i==3 and g.level<2:
        # Small buds following the existing sprays, each held by a curved stem.
        original=g.full
        g.full=False
        for side in (-1,1):
            for j in range(5):
                a=side*(.481+j*.191)
                t=.765+.064*cos(a*7)+.031*sin(j*4)
                g.points(9,lambda v:p(a-side*.12*(1-v),t-.073*(1-v),.046+.036*v),.0025,willow)
                g.flower(p(a,t,.081),.72+.16*sin(a*3.1))
        g.full=original
    if i==4:
        # A pleated fan over the yoke with a turned silver rim.
        def fan(u,v):
            a=(2*u-1)*1.61
            return p(a,.71+.173*v+.052*abs(sin(a)),.067+.007*sin(50*a))
        g.grid(round(144*g.rate),max(3,round(11*g.rate)),fan,ink,False,(0,.36,1,.24))
        for k in (0,1):g.points(128,lambda u:fan(u,k),.0028,cord)
        g.points(64,lambda u:p(2.07*(u-.5),.778+.06*(2*u-1)**2,.082),.0032,cord)

def formal(g):
    i=g.i
    P=g.skirt
    underdress(g)
    for side in (-1,1):
        # x increases from the centre of the robe to the wearer's side.
        def panel(u,v):
            x=u if side>0 else 1-u
            if i==0:
                # Parted silk, cut diagonally above the saffron underskirt.
                a=.011+.127*(1-v)**1.66+x*(.342-.12*(1-v)**1.66)
                edge=.07+.188*(1-x)**6+.044*cos(6*pi*x)
            elif i==1:
                a=.064+.045*v+x*(.221-.114*v)
                edge=.021+.086*abs(x-.41)+.016*cos(pi*6*x)
            elif i==2:
                # Long front opening with mitred corners above the knee.
                a=.012+.062*(1-v)**2+.309*x
                edge=.17+.111*(1-x)**8+.033*x
            elif i==3:
                a=.016+.059*(1-v)**2+.124*x
                edge=.052+.14*abs(2*x-1)**1.7+.15*(1-x)**4+.032*side
            else:
                a=.061+.075*x+.004*cos(v*5.7)
                edge=.051+.01*sin(pi*x)
            w=edge+v*(.997-edge)
            drape=.085+.027*sin(pi*x)+.013*sin(9*x+2*v)
            if i==1:drape+=.18*(1-v)**1.6
            if i==4:drape=.123+.008*cos(x*14)
            return raise_panel(P(.5+side*a,w),drape)
        mat=[linen,15,red,willow,ink][i]
        rect=(.08,0,[.72,.44,.74,.34,.184][i],1.)
        if i==1:
            x,y,w,h=uv['SilverTongue']
            rect=(x+w*(.5+.314*side-.175),y,.35*w,h)
        layer(g,panel,mat,rect,g.metal,[64,42,62,34,22][i],42)
        def mark(x,y):return raise_panel(panel(x,y),.016)
        if i==4:
            # A sequence of lancet gates, each with a slotted brass ward.
            for h in (.06,.375,.697):
                for k in range(5):
                    x=(k-2)*.154
                    g.points(11,lambda v:mark(.5+x,h+v*(.212-.098*abs(x)**1.33)),.00225,cord)
                for s in (-1,1):
                    g.points(10,lambda v:mark(.5+s*.31*(1-v*v),h+.192+.062*v),.0027,cord)
                g.points(11,lambda v:mark(.19+.62*v,h),.003,cord)
                if g.level<2:
                    g.grid(6,4,lambda u,v:mark(.365+.27*u,h+.074+.036*v),gold,False,(.36,.41,.13,.12))
                    g.bead(raise_panel(mark(.5,h+.096),.018),(.0038,.0063,.004),ink)
        if i==3 and g.level<3:
            # Fiddleheads stitched into the same flowing panel as the leaves.
            for h in (.06,.35,.64):
                def stem(t):
                    a=t*pi*2.37
                    return mark(.5+.301*(1-.83*t)*sin(a),h+.145-.113*(1-.83*t)*cos(a))
                g.points(42,stem,.0026,ivory)
                for k in range(5):
                    g.points(8,lambda t:mark(.53+.17*sin(pi*k/4)+.158*t,h+.033+.025*k+.049*t),.0018,gold)
        if i in (0,2):
            for k in (.027,.973):
                g.points(41,lambda t:mark(k,t),.002,gold)
            if g.level<2:
                for j in range(10):
                    y=.039+.087*j
                    x=.044 if side>0 else .956
                    for d in (-1,1):
                        g.points(8,lambda t:mark(x+d*.022*sin(pi*t),y+.061*t),.00179,gold)
        if i==3:
            def petalcoat(u,v):
                x=u if side>0 else 1-u
                a=.12+.199*x+.035*(1-v)*sin(pi*v)
                edge=.09+.152*(2*x-1)**2+.047*side
                return raise_panel(P(.5+side*a,edge+v*(.99-edge)),.139+.011*cos(9*pi*x))
            layer(g,petalcoat,linen,(.27,0,.47,1),gold,38,32)
    # The mending tracks the outer layer of the skirt. The judicial stole
    # hangs over the mend, so leave those stitches on the underlying ivory.
    def mend(x,y):
        off=(.142 if i!=4 else .012)+.011*sin(y*13)
        if i==1:off=.026
        if i==0:off=.045+.096*min(1,max(0,(y-.2)*10))
        u=[.405,.451,.411,.409,.463][i]+.007*cos(12*y)+x
        return raise_panel(P(u,y),off)
    g.points(49,lambda v:mend(0,.15+.833*v),.00224,red)
    if g.level<2:
        for j in range(18):
            g.points(6,lambda t:mend(.016*(t-.5),.198+.041*j+.013*t),.00128,red)
        for j in range(7):
            g.points(16,lambda t:mend((-1)**j*(.033*t+.006*sin(8*t)),.279+.106*j-.134*t),.00193,red)

