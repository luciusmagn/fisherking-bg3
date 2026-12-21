"""The five harnesses. Plate edges, embroidery and fasteners follow the cut."""
from math import sin,cos,pi,sqrt
import numpy as np
from model import brown,belt,cord,quilt,ink,gold,suede,red,orange,willow,petal,wine,ivory
from Woven import uv

def wing(g,side,u,v):
    # A bias-cut panel hung from the outer hip with a single trailing point.
    # Use this same surface for both the skin and its simulation particles.
    b=g.b
    x=2*u-1
    t=x*side
    a=side*(.871+.42*v+.115*(1-v)**2)+x*(.166+.43*sin(pi*v)**.64+.183*v)
    tip=.291+.158*abs(t-.14)**1.21+.012*cos(9*t)
    y=b.y*tip*(1-v)+(b.y+b.h*(.218+.023*cos(2*a)))*v
    h=(y-b.y)/b.h
    p=b.point(a,max(-.25,h),.027)
    fold=.013*cos(4*pi*x+.97*v)+.006*cos(8*pi*x-1.6*v)
    ease=.01+.079*(1-v)+fold*(1-v**3)
    p+=g.s*np.array([sin(a)*ease,0,-cos(a)*ease])
    p[1]=y
    return p

def wings(g):
    # Sample the original opposing velvet wing prints independently so the
    # eyespot is centred just above each tip and never repeated on the back.
    x,y,w,h=uv['LastWord']
    n,m=max(6,round(g.rate*32)),max(8,round(g.rate*46))
    for sign in (-1,1):
        def face(u,v):return wing(g,sign,u,v)
        def lining(u,v):
            p=face(u,v)
            p[[0,2]]*=.989
            return p
        g.grid(n,m,face,15,False,(x+w*(.5+.307*sign-.181),y,.362*w,h))
        g.grid(n,m,lining,wine,True,(.25,0,.49,1))
        for k in (0,1):
            g.grid(1,m,lambda s,v:face(k,v)*(1-s)+lining(k,v)*s,cord,k==0)
            g.grid(n,1,lambda u,s:face(u,k)*(1-s)+lining(u,k)*s,cord,k==1)
            g.points(53,lambda t:face(k,t),.0025,cord)
            g.points(39,lambda t:face(t,k),.0026,cord)
        if g.level==0:
            for u in (.103,.31,.507,.713,.899):
                g.bead(face(u,0),(.0032,.006,.0032),petal)

def tasset(g,at,tint,j):
    i=g.i
    def lift(x,y,d):
        p=at(x,y)
        p[[0,2]]*=1+d
        return p
    # Aspect-correct weathered leather strips, plus a turned lining at the
    # hem. Keep the tabard stripes in their own dye groups.
    n=max(4,round(13*g.rate))
    m=max(5,round(24*g.rate))
    width=[.42,.27,.15,.23,.21][i]
    g.grid(n,m,at,tint,False,(.37*(j%2),0,width,1))
    g.grid(n,2,lambda u,v:lift(u,v*.135,-.086*v),tint,True,(0,0,width,.13))
    if i==4 and j in (3,4):
        for k in range(3):
            def silk(u,v):
                return lift((k+.22+.53*u)/3,v,.014)
            g.grid(max(2,n//3),m,silk,ivory,False,(.1+.2*k,0,.061,1))
        return
    if g.level>=3:return
    if i==2:
        # A sheaf on each of the long pteruges. Split gold point and two rivets.
        g.points(16,lambda t:lift(.5,.113+.35*t,.014),.00158,gold)
        for s in (-1,1):
            g.bead(lift(.5+s*.316,.825,.015),.0042,gold)
            if g.level==0:
                for k in range(4):
                    g.points(5,lambda t:lift(.5+s*(.194-.018*k)*t,.163+.065*k+.096*t+.008*sin(pi*t),.017),.00164,gold)
    elif i==3:
        for k in range(3):
            g.points(19,lambda v:lift(.23+.245*k+.034*sin(9*v+k),.028+.925*v,.009),
                     .0023 if k==1 else .0012,suede if j%2==0 else brown)
    elif i==1:
        g.bead(lift(.5,.017,.007),(.004,.009,.004),petal)
    elif i==0:
        g.points(29,lambda v:lift(.055,v,.011),.0019,cord)
        g.points(29,lambda v:lift(.945,v,.011),.0019,cord)

def binding(g):
    i=g.i
    material=[belt,wine,red,brown,ink][i]
    metal=[belt,cord,gold,suede,cord][i]
    def arc(a):
        return [-.029*cos(a*2),-.097*cos(a)**6,.039*sin(a+.5),-.096*sin(a),-.068*cos(a)**8][i]
    base=g.wrap(.154,.242,material,.049,hem=arc,hi=arc,trim=metal,n=80,m=7,
                wave=lambda a,v:.004*sin(12*v+2*a)*sin(pi*v))
    if g.level<=1:
        g.stitch(base,.137,81,cord,r=.001)
        g.stitch(base,.863,81,cord,r=.001)
    if i==2:
        for k in range(3):
            g.points(61,lambda v:base(.24+v*.52,.31+.19*k+.13*sin(9*v+k)),.0032,belt)
    if i in (0,4):
        for sign in (-1,1):
            for j in range(4):
                g.bead(base(.5+sign*(.034+.043*j),.49),.0046,metal if i==4 else cord)

def cuirass(g):
    i=g.i
    M=g.metal
    p=g.b.point
    def line(fn,r,mat,n=31):g.points(n,fn,r,mat)
    if i==4:
        # Recessed flutes and two nested pointed arches across the cuirass.
        def ripple(a,v):return .0048*cos(40*a)+.0018*cos(80*a)
        g.wrap(.095,.986,quilt,.032,wave=ripple,n=128,m=31,trim=cord)
        for side in (-1,1):
            for k in range(7):
                a=.15708*(k+.5)
                def flute(v):
                    return p(side*(a+.046*sin(pi*v)),.23+.46*v-.057*a,.046)
                line(flute,.0025 if k%2 else .0033,cord)
            for k in range(3):
                def arch(t):
                    a=(1.16-.274*k)*sin(pi*.5*t)
                    return p(side*a,.805-.058*k-.223*t**1.4,.052+.006*k)
                line(arch,.0053 if k==0 else .0031,cord)
                g.bead(arch(1),.0061,cord)
            def bar(t):return p(side*.247,.255+.34*t,.06)
            line(bar,.0044,cord)
        line(lambda t:p(.247*cos(pi*t),.595+.117*sin(pi*t),.06),.0042,cord)
        for a in (-.122,0,.122):line(lambda t:p(a,.255+(.457-abs(a)*.151)*t,.06),.003,cord)
        # Pierced ward on the lock escutcheon.
        g.wrap(.365,.447,gold,.069,n=10,m=6,span=(-.122,.122),trim=cord)
        g.bead(p(0,.415,.081),.007,belt)
        line(lambda v:p(0,.385+.029*v,.084),.0038,belt,6)
        return
    if i==2:
        # A blackened cuirass under the chevrons, articulated at the waist.
        g.wrap(.275,.994,quilt,.035,wave=lambda a,v:.006*cos(4*a)*sin(v*pi),n=84,m=26,trim=gold)
        for j in range(3):
            def arc(a):return .061*abs(sin(a))-.043*cos(2*a)
            g.wrap(.146+.081*j,.295+.081*j,quilt,.044+.003*j,hem=arc,hi=arc,
                   n=76,m=6,trim=gold,top=False)
        for side in (-1,1):
            for k in (0,1):
                line(lambda v:p(side*(.625+.201*v+.068*k),.308+.405*v,.049),.0028,gold)
            for j in range(5):g.bead(p(.681*side,.327+j*.073,.054),.0049,gold)
        return
    if i==3:
        bark(g)
        return
    # Tarnished rivets on high arched brigandine. The speaker wears smaller
    # scalloped plackarts ending in a pearl at each central point instead.
    for j in range(6):
        h=.088+.124*j
        def cut(a):
            if i==1:return .115*abs(sin(2*a))-.039*cos(6*a)+.016*cos(8*a+.36*j)
            return .103*abs(sin(a))-.045*cos(3*a)+.018*cos(7*a+j*.37)
        plate=g.wrap(h,h+.223,g.base,.023+.0044*j,hem=cut,hi=cut,n=92,m=7,
                     trim=cord if i==1 else belt,top=False)
        if g.level==0:g.stitch(plate,.083,63,M,r=.00092)
        if i==1:
            for side in (-1,1):
                for k in range(3):
                    u=.5+side*(.033+.069*k)
                    g.bead(plate(u,.076),.0038,cord)
            for u in (0,.25,.5,.75):
                g.bead(plate(u,.013),(.0042,.009,.0042),petal)
        elif g.level<2:
            for k in range(-5,6):
                for v in (.125,.375):
                    g.bead(plate(.5+.037*k+.018*(v>.2),v),.0039,cord)

def bark(g):
    # Diagonal cherry bark with uneven, curling edges and pale sapwood.
    # Use the same angle and height for each vein so it lies on its scale.
    p=g.b.point
    for j in range(6):
        def seam(a):return .133*sin(a-.39)+.022*cos(a*4+j*.47)+.009*sin(a*8+j)
        def grain(a,v):return .0027*sin(12*a+4*v)+.0045*(1-v)**2
        h=.087+.121*j
        plate=g.wrap(h,h+.231,brown,.018+.004*j,hem=seam,hi=seam,n=87,m=7,
                     trim=suede,wave=grain,top=False)
        if g.level<3:
            for k in range(3):
                def vein(t):
                    a=-1.24+t*2.48
                    v=.12+.107*k+.047*sin(8*a+k+2*j)
                    return p(a,h+seam(a)+.231*v,.022+.004*j+grain(a,v))
                g.points(48,vein,.00155 if k else .0026,belt if k else gold)
            if j in (2,4):g.bead(plate(.437,.036),(.005,.014,.006),gold)
    # A layered oak mantle. Model the scalloped outline, midrib and convex
    # lamina on the outside, then turn the underside back into the shoulder.
    for side in (-1,1):
        for j in range(7):
            root=.393+j*.208
            length=.278+.048*cos(j*2.1)
            def leaf(u,v):
                width=(.013+.236*sin(pi*v)**.65)*(.837+.163*cos(v*pi*8))
                a=side*(root+.228*(1-v))+(u*2-1)*width
                t=.931-length*(1-v)+.022*cos(j*1.67)-.038*max(0,j-3)*v**2
                d=.053+.079*(1-v)+.013*sin(pi*u)+.009*cos(j*2.6)-.043*v**5
                return p(a,t,d)
            n=max(3,round(6*g.rate));m=max(5,round(16*g.rate))
            g.grid(n,m,leaf,willow,False,(.1,.24,.17,.34))
            def under(u,v):
                q=leaf(u,v)
                q[[0,2]]*=.983
                return q
            g.grid(n,m,under,willow,True,(.1,.24,.17,.34))
            g.points(27,lambda v:leaf(.5,v),.0014,suede)
            if g.level==0:
                for k in range(3):
                    for s in (-1,1):
                        g.points(5,lambda t:leaf(.5+s*.448*t,.37+.183*k-.162*t),.0011,suede)
            if j in (0,2) and g.level<2:g.flower(leaf(.49,.58),1.27)
