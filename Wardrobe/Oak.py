"""The Thorn Guard's train. Lobed leaves grow in opposed sprays along a gilded bough."""
from model import np,pi,sin,cos,willow,suede,gold

def canopy(g):
    # Work in the same cut as the train. All of these vertices will be driven
    # by its cloth proxy. A central ridge and alternating lobes catch sidelight.
    P=g.mantle
    def point(u,v,z):
        q=P(u,v)
        q[2]+=g.s*z
        return q
    def axis(t):return .5+.021*sin(t*11+.5)
    def blade(r,k,side,root,height,reach,width,j):
        n=(4,4,4,2,2)[g.level]
        m=(20,14,9,7,5)[g.level]
        phase=j*2.39996
        skew=.027*cos(phase)
        # One slightly larger terminal lobe, with a notched shoulder at its base.
        def pos(u,v):
            x=u*2-1
            q=(v+.021*x*sin(phase+v*5)*sin(pi*v))
            lobes=(.79+.21*cos(8*pi*q-2.29)) if g.level<2 else 1
            w=(.027+sin(pi*v)**.59)*(.99-.29*v)*lobes
            w*=1+.105*x*sin(phase+8*v)
            bend=(1-v)*(.63+.37*(1-v))
            a=root+reach*bend+skew*sin(pi*v)+x*width*w
            b=height-(1-v)*(.198+.021*sin(phase)+.014*(2-k))+.017*side*x*w
            # The petiole lands on the train. Tips sit above the succeeding row.
            relief=.005+.035*(1-v)+.0035*(2-k)+.006*cos(phase)*sin(pi*v)
            relief+=w*(.010*(1-abs(x))+.0045*x*x*cos(11*v+phase)+.003*x*sin(phase))
            relief+=.010*(1-v)**6*(.7+sin(phase))+.003*sin(8*pi*q-2.29)*abs(x)*w
            return point(a,b,relief)
        # Give each a back. Coarser inner tessellation shares the perimeter.
        i=len(g.p)
        g.grid(n,m,pos,willow,True,(.116+.08*(j%6),.065+.033*(j%5),.3,.73))
        def underside(u,v):
            a=round(n*u)+(n+1)*round(m*v)
            return g.p[i+a]-np.array([0,0,.0013*g.s])
        g.grid(n,m,underside,willow,False,(.17,.096,.32,.71))
        if g.level>1:return
        # Flat tapered vascular ribbons, matching the actual triangulation.
        # Subdivide along the original blade rows to keep them attached in folds.
        def sample(u,v):
            x=n*u;y=m*v
            a=min(n-1,int(x));b=min(m-1,int(y))
            x-=a;y-=b
            w=i+a+b*(n+1)
            p,q=g.p[w:w+2];s,t=g.p[w+n+1:w+n+3]
            return p+(q-p)*x+(s-p)*y+(t-q-s+p)*max(0,x+y-1)+[0,0,.00075*g.s]
        def rib(u,v):
            return sample(.5+(u-.5)*(.016+.035*v),.06+.88*v)
        g.grid(1,m,rib,suede,True,(.4,.51,.01,.17))
        if g.level==0:
            for a in range(3):
                for f in (-1,1):
                    def lateral(u,v):
                        z=.30+.244*a+.012*f*sin(phase)-.153*v
                        return sample(.5+f*.42*v,z+(u-.5)*(.011-.006*v)*f)
                    g.grid(1,4,lateral,willow if a==2 else suede,False,(.22,.04,.021,.081))
    j=0
    for r in range(7):
        y=.249+.116*r
        for side in (-1,1):
            for k in range(3):
                root=axis(y)+side*(.064+k*.133+.009*cos(j*4))
                height=y+.024*k-.027*abs(r-3)/4+.013*cos(j*1.72)
                blade(r,k,side,root,height,side*(.101+.038*cos(j*1.8)),.109+.015*sin(j+1),j)
                j+=1
    # Gilt stem and spiral side shoots lie over the central butt joint.
    def stem(v):return point(axis(v),v,.043+.004*sin(16*v)-.042*(abs(2*(v-.051)/.869-1)**14))
    g.points(142,lambda t:stem(.051+.869*t),.0037,gold)
    if g.level>1:return
    for r in range(10):
        side=(-1)**r
        y=.854-.076*r
        def scroll(t):
            a=pi*.62+t*2.28*pi
            v=y+.033*(1-.82*t)*sin(a)-.038*t
            x=axis(v)+side*(.086+.079*cos(a)*(1-.83*t))*(1-(1-t)**5)
            return point(x,v,.043+.003*cos(6*t+r))
        g.points(82,scroll,.00185,gold)
        for k in (-1,1):
            def bud(u,v):
                x=axis(y)+side*(.005+.065*(1-v)+.013*k*sin(pi*v))
                return point(x+(2*u-1)*.017*sin(pi*v),y+.025*(1-v)*k,.043+.005*sin(pi*u))
            g.panel(3,6,bud,gold,k>0)

