"""Chased metal fittings and folded petals in a local tangent frame."""
import numpy as np
from math import sin,cos,pi
from scipy.interpolate import PchipInterpolator

def normal(v):
    return v/np.linalg.norm(v)

def brooch(g,a,t,offset,gold,size=1.):
    # Use the seam's average pitch so the cup keeps its own shape on the bust.
    at=lambda x,y:g.b.point(a+x,t+y,offset)
    right=normal(at(.084,0)-at(-.084,0))
    front=normal(np.cross(at(0,.039)-at(0,-.039),right))
    up=np.cross(right,front)
    scale=.001*min(1.13,max(.76,g.s))*size
    origin=at(0,0)+front*scale*.9
    def local(x,y,z):
        return origin+scale*(right*x+up*y+front*z)
    def loft(rows,n,m,point):
        profile=PchipInterpolator(np.linspace(0,1,len(rows)),rows,axis=0)
        table=profile(np.linspace(0,1,m+1))
        def surface(u,v):
            angle=2*pi*u
            return point(sin(angle),cos(angle),table[round(v*m)],v)
        g.grid(n,m,surface,gold,False,(.22,.25,.27,.39))
    # Hammered foot, turned knop, continuous scalloped bowl and rolled lip.
    # Each row specifies elevation, half breadth and depth in millimetres.
    cup=[(-18,.12,.1),(-17.8,6.1,1.18),(-17.1,6.9,1.49),
         (-16.45,6.45,1.65),(-15.9,4.14,1.15),(-14.65,1.48,1.21),
         (-13.4,1.28,1.55),(-12.4,2.1,1.88),(-11.5,1.6,1.6),
         (-10.7,2.36,1.77),(-9.8,5.75,2.45),(-8.2,8.52,3.05),
         (-6.5,10.26,3.22),(-4.3,11.58,3.18),(-2.2,12.31,2.97),
         (-1.6,12.68,2.36),(-1.16,12.65,2.08),(-.74,13.43,2.69),
         (.1,13.68,2.88),(.75,13.35,2.21),(1.05,12.7,1.34),(1.1,.1,.16)]
    def bowl(x,z,row,v):
        y,w,d=row
        ribs=max(0,1-((y+5.9)/4.5)**2)**.7
        relief=.51*ribs*cos(5.5*pi*x)*max(0,z)
        return local(x*w,y+.49*x*x*v,d*z+relief+.39)
    loft(cup,40 if g.full else 16,42 if g.full else 21,bowl)
    # Slender gold reeds with a fluted grain head on each rising stem.
    for k in (-1,0,1):
        def tine(x,z,row,v):
            y,w,depth,bend=row
            ridge=(1-abs(x))**2*max(z,0)*min(1,w/2)
            return local(k*bend+x*w,y*(.801 if k else 1)-k*x*w*.31,
                         .3+depth*z+.87*ridge+.42*sin(pi*v))
        blade=[(-1.9,2.68,1.05,5.3),(.8,2.33,1.5,6.4),(3.1,1.42,1.32,7.36),
               (8.5,1.12,1.16,9.37),(12.3,1.18,1.21,11.02),
               (13.7,1.65,1.5,11.67),(14.6,2.12,1.74,12.06),
               (16.2,2.5,1.81,12.87),(18.7,2.46,1.59,13.98),
               (21.5,1.65,1.,15.4),(24.8,.07,.07,17.4)]
        loft(blade,16 if g.full else 8,24 if g.full else 10,tine)
    # Concealed shank seats the rigid pin in the centre of the seam.
    g.tube([local(0,-5,-13.7),local(0,-5,1.2)],.0026,gold)

def seat(mesh,faces,span,full):
    """Seat the raised metal after laying on the sash, leaves and fastening."""
    from Yoke import height
    lo,hi=span
    n,m,rings=(40,42,17*25) if full else (16,21,9*11)
    cup=mesh[lo:lo+(n+1)*(m+1)].reshape(m+1,n+1,3)
    end=lo+(n+1)*(m+1)+3*rings
    row=cup[26 if full else 13]
    center=row.mean(0)
    front=normal(row[0]-row[n//2])
    right=normal(row[n//4]-row[3*n//4])
    up=np.cross(right,front)
    local=(mesh-center)@np.column_stack([right,front,up])*1000
    metal=faces[(faces[:,0]>=lo)&(faces[:,0]<end)]
    adjacent=(abs(local[:,0])<50)&(abs(local[:,2])<60)
    cloth=faces[((faces[:,0]<lo)|(faces[:,0]>=hi))&np.any(adjacent[faces],1)]
    top=height(local,metal,1,-35)
    back=height(local,cloth,1,-35)
    mask=(top>-50)&(back>-50)
    if not mask.any():raise ValueError('Brooch has no supporting panel')
    # Keep the entire front proud of the cloth, and keep the shank embedded
    # on thin coats. All points move as one casting, preserving the chasing.
    gap=top[mask]-back[mask]
    offset=max(1.7-np.min(gap),4.3-np.median(gap))
    mesh[lo:hi]+=front*(offset*.001)

def blossom(g,center,axis,size,ivory,gold,outward=False):
    # Five individually veined and dished petals. The split in each rounded
    # tip and the twist along the edge catch side light, including on the band.
    radius=.001*size*g.s
    out=normal(np.asarray(axis,dtype=float))
    right=normal(np.cross(out,[0,1,0]))
    up=np.cross(right,out)
    detail=g.full
    for j in range(5):
        phase=j*.4*pi+.09*sin(2.83*j)
        across=cos(phase)*right-sin(phase)*up
        along=sin(phase)*right+cos(phase)*up
        def petal(u,v):
            x=2*u-1
            r=.6+15.2*v*(1-.055*cos(x*pi)*v**3-.14*x*x*v)
            w=(.47+6.88*sin(pi*v)**.47*(.40+.91*v))*x
            d=1.6+.33*j+(2.2*x*x+.91*x*sin(phase)+.36*cos(9*x))*sin(pi*v)+2.2*v*v
            return center+radius*(along*r*(.98+.055*sin(j))+across*w+out*d)
        g.grid(8 if detail else 4,9 if detail else 4,petal,ivory,False,(.41,.4,.06,.09))
        g.grid(5 if detail else 3,6 if detail else 3,lambda u,v:petal(u,v)-.7*radius*out,ivory,True,(.41,.4,.06,.09))
    g.bead(center+out*radius*3.1,.00325*size,gold)
    if detail:
        # A spray of fine pollen-tipped filaments against the white corolla.
        for j in range(8):
            phase=j*.25*pi
            axis=(cos(phase)*right+sin(phase)*up)
            high=6.9+1.3*sin(phase*3)
            tip=center+radius*(axis*(4.6+.72*cos(j*2.7))+out*high)
            root=center+radius*(axis*.76+out*3)
            g.tube([root,root*.57+tip*.43-out*.52*radius,tip],.00039*size,ivory,4)
            def pollen(u,v):
                q=(v-.5)*3.12
                return tip+radius*(.91*cos(q)*(right*cos(2*pi*u)+up*sin(2*pi*u))+out*.86*sin(q))
            # The grains were first drawn facing in, and the older outfits are
            # corrected after fitting. A pattern cut on its own asks for them outward.
            g.grid(5,4,pollen,gold,not outward,(.34,.42,.09,.07))

def hawthorn(g,willow,cord,petal,gold):
    """A pinned sprig follows the slope of the left breast above the flax."""
    at=lambda x,y,z:g.b.point(.31+x,.746+y,z)
    right=normal(at(.06,0,.022)-at(-.06,0,.022))
    front=normal(np.cross(at(0,.034,.022)-at(0,-.034,.022),right))
    up=np.cross(right,front)
    center=at(0,0,.032)
    # Project twig and leaf bases onto the actual garment, including its
    # curvature. The large flower sits proud, supported by its own stalk.
    mm=.001*g.s
    def pos(x,y,z):
        xscale=mm/max(.085,np.linalg.norm(at(.08,0,.022)-at(-.08,0,.022))/.16)
        p=at(x*xscale,y/590.,.016)
        return p+front*z*mm
    anchor=pos(0,0,9)
    g.tube([pos(-1,-33,-2),pos(1,-23,3),pos(1,-11,5),anchor,pos(-3,12,4),pos(-9,27,4)],.00158,willow,6)
    for j,(sx,sy,ex,ey,width) in enumerate([(0,-8,-31,10,9),(-3,8,-20,35,10),(0,-4,23,17,8),(-5,17,4,43,9)]):
        dx=ex-sx;dy=ey-sy
        L=np.hypot(dx,dy)
        def leaf(u,v):
            a=2*u-1
            w=width*(sin(pi*v)**.73)*(.87-.18*cos(v*pi*6)+.035*cos(39*v))
            turn=3.1*sin(pi*v)*(-1)**j
            x=sx+v*dx+dy/L*(w*a+turn)
            y=sy+v*dy-dx/L*(w*a+turn)
            z=4+sin(pi*v)*(4.7-2.7*abs(a)+a*cos(7*v)+.45*sin(27*v))+v*v*(j-1)*1.12
            return pos(x,y,z)
        for flip in (False,True):g.grid(8 if g.full else 3,18 if g.full else 7,leaf,willow,flip,(.15,.22,.21,.36))
        if g.full:
            g.tube([leaf(.5,t) for t in np.linspace(0,.92,14)],.00055,cord,4)
            for sign in (-1,1):
                for t in (.26,.48,.62):
                    g.tube([leaf(.5+sign*v*.38,t+.151*v) for v in np.linspace(0,1,6)],.00028,cord,3)
    blossom(g,anchor,front,1.14,petal,gold)
    if g.full:
        tip=pos(-21,-3,10)
        g.tube([pos(-1,-18,4),pos(-11,-9,6),tip],.0011,willow)
        g.bead(tip,(.0044,.0049,.0042),petal)
