"""Named print areas of the cloth atlas. UV coordinates start at the lower hem."""
from math import sin,cos,pi
import numpy as np
from scipy.ndimage import map_coordinates
from Yoke import height

# Pearls and petals occupy the middle of swatch 15. Use the clear borders for
# the printed fabrics, with a gutter between each pair of designs.
uv={'ranks':(.01,.012,.98,.292),'scarf':(.018,.582,.242,.402),
    'arch':(.292,.584,.336,.398),'yoke':(.652,.582,.33,.402),
    'ocher':(.71,.376,.16,.11),'rush':(.017,.337,.238,.212)}
for j,title in enumerate(('Fordkeeper','WoundedCrown','LivingCourt','GoldenHerald',
                         'Whisper','SilverTongue','LastWord','WarCry')):
    uv[title]=(.008+.25*(j%4),.012 if j<4 else .551,.234,.356 if j<4 else .434)
def panel(g,n,m,fn,key,flip=False):
    g.grid(n,m,fn,15,flip,uv[key])

def seal(g,a,t,offset):
    # Lay flat ochre threads against the finished jacket. Unlike the clasp,
    # these satin stitches bend with the panel and have no metal shank.
    at=lambda x,y:g.b.point(a+x,t+y,offset)
    unit=lambda p:p/np.linalg.norm(p)
    right=unit(at(.08,0)-at(-.08,0))
    front=unit(np.cross(at(0,.04)-at(0,-.04),right))
    up=np.cross(right,front)
    origin=at(0,0)
    mm=.001*np.clip(g.s,.8,1.14)
    grid=(np.asarray(g.p)-origin)@np.column_stack([right,front,up])/mm
    faces=np.asarray(g.f)
    use=(abs(grid[:,0])<45)&(abs(grid[:,2])<53)
    cover=height(grid,faces[use[faces].any(axis=1)],1,-35)
    def line(points,w=1.1,taper=.24):
        p=np.array(points)
        delta=np.gradient(p,axis=0)
        across=delta[:,::-1]*[1,-1]/np.linalg.norm(delta,axis=1)[:,None]
        def thread(u,v):
            i=round(v*(len(p)-1))
            radius=w*(1-(1-taper)*abs(2*v-1)**5)
            x,y=p[i]+across[i]*(u*2-1)*radius
            d=map_coordinates(cover,[[35+x],[35+y]],order=1)[0]
            if abs(d)>44:d=0
            lift=.22+.58*sin(pi*u)+.13*sin(54*v)
            return origin+mm*(right*x+up*y+front*(d+lift))
        panel(g,4 if g.full else 2,len(p)-1,thread,'ocher')
    def straight(a,b,w):
        line(np.linspace(a,b,13 if g.full else 5),w,.39)
    straight((-12.6,0),(12.6,0),1.05)
    line([(11.6*cos(q),-9*sin(q)) for q in np.linspace(0,pi,24 if g.full else 10)],1.26,.66)
    straight((0,-8),(0,-14),1.24)
    straight((-5.7,-14),(5.7,-14),1.1)
    for k in (-1,0,1):
        peak=21-abs(k)*3
        def reed(v):return (k*(3.25+8*v+1.24*v*v),peak*v)
        line([reed(v) for v in np.linspace(0,.81,12)],.82,.48)
        line([reed(v) for v in np.linspace(.59,1,13)],1.97,.045)
        if g.full:
            for j in range(3):
                x,y=reed(.65+.083*j)
                for side in (-1,1):
                    straight((x,y),(x+k*1.41+1.97*side,y+2.7),.48)
