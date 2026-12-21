"""Travel fittings. All offsets are measured in metres on the human pattern."""
from math import sin,cos,pi
import numpy as np
from model import gold,cord,quilt,brown,belt,suede,rose,linen,willow,petal,orange,blue,wine

def scales(g,cap,k):
    # Tapered, dished brass scales. Each row overlaps the rivets of the next.
    for j in range(11):
        middle=(j+.5*(k%2))/11
        def leaf(u,v):
            x=2*u-1
            a=middle+.047*x*(.76+.24*v)
            t=.134+v*(.892-.25*x*x)
            r=g.s*(.005+.007*sin(pi*u)+.007*v)
            point=cap(a,t)
            axis=g.b.pattern.sleeve(1).radial
            return point+r*(axis@np.array([cos(a*2*pi),sin(a*2*pi)]))
        g.grid(max(3,round(10*g.rate)),max(2,round(6*g.rate)),leaf,gold,True,(.21,.38,.16,.17))
        if g.level<2:
            g.points(11,lambda u:leaf(u,1),.00195,orange)
            g.bead(leaf(.5,.21),.0037,brown)

def keyring(g):
    p=g.b.point
    # Keep the ledger rectangular, with a folded spine, a separate page block
    # and a cover lip. Seat the two suspension loops over the waist strap.
    C=p(.792,.164,.092)
    def book(u,v,z):
        x=(u-.5)*.117
        return C+g.s*np.array([x*.74+.67*z,(v-.68)*.17+.114*x,.67*x-.74*z])
    for v in (.18,.82):
        g.points(12,lambda t:book(v,.94+.15*t,-.015+.025*sin(pi*t)),.006,belt)
    for z in (-.011,.011):
        g.grid(9,12,lambda u,v:book(u,v,z),brown,z<0,(.11,0,.68,1))
        for k in (0,1):
            g.points(12,lambda t:book(t,k,z),.0032,belt)
            g.points(12,lambda t:book(k,t,z),.0032,belt)
    for k in (0,1):
        g.grid(9,3,lambda u,v:book(u,k,.022*v-.011),linen,k==1)
        g.grid(3,11,lambda u,v:book(k,v,.022*u-.011),belt if k else linen,k==0)
    g.grid(10,6,lambda u,v:book(u,.69+.31*v-.17*sin(pi*u),.015),belt)
    g.bead(book(.5,.585,.018),.007,gold)
    for j in range(5):g.points(8,lambda t:book(.24+.13*j,.132+.163*t,.013),.0026,suede)
    g.points(21,lambda t:book(.5+.26*cos(pi*t),.291+.136*sin(pi*t),.013),.0027,suede)
    # Chased bow, collar rings and a double bit, hanging from a closed loop.
    C0=p(-.719,.164,.111)
    def key(x,y,z=0):return C0+g.s*np.array([x-.132*y,y,.22*y+z])
    g.points(28,lambda v:key(0,.031+.046*cos(2*pi*v),.027*sin(2*pi*v)+.025),.006,belt)
    for h in (.023,.031):g.points(38,lambda v:key(.82*h*cos(2*pi*v),h*sin(2*pi*v)-.028),.0042,cord)
    g.points(14,lambda v:key(0,-.055-.128*v),.0076,cord)
    for h in (-.063,-.074,-.134,-.175):
        g.points(16,lambda v:key(.009*cos(2*pi*v),h,.009*sin(2*pi*v)),.0036,quilt)
    for h in (-.149,-.166):g.points(6,lambda v:key(.03*v,h),.006,cord)
    g.points(7,lambda v:key(.027,-.179+.031*v),.0046,cord)

def shoots(g):
    # The companion sits astride the wicker with legs hanging down the front.
    P=g.b.point(1.151,.895,.071)
    def local(x,y,z):
        return P+g.s*np.array([.88*x+.476*z,y,.476*x-.88*z])
    g.bead(local(0,.029,0),(.031,.041,.025),willow)
    g.bead(local(0,.082,.01),(.043,.043,.041),suede)
    for d in (-1,1):
        g.bead(local(d*.016,.085,.048),.005,belt)
        g.bead(local(d*.016-.0014,.086,.052),.00182,petal)
        g.points(12,lambda t:local(d*(.022+.018*t),.049-.049*t,.008+.028*t),.0075,brown)
        g.bead(local(d*.04,0,.036),(.009,.008,.01),suede)
        g.points(15,lambda t:local(d*(.009+.011*t),.008-.092*t*t,.016+.044*sin(t*2.15)),.008,suede)
        g.bead(local(d*.021,-.085,.054),(.009,.008,.014),brown)
    g.points(14,lambda t:local(.032*(t-.5),.067+.022*(t-.5)**2,.048),.00194,brown)
    g.bead(local(0,.078,.05),.004,cord)
    for j in range(9):
        def leaf(u,v):
            a=2*pi*j/9+.74*(u-.5)*sin(pi*v)**.61
            r=.055*sin(v*1.73)
            return local(r*sin(a),.143-.048*v+.006*cos(j)*v+.005*sin(pi*u),.01+r*cos(a))
        g.panel(8,8,leaf,willow,False,True)
        g.points(12,lambda v:leaf(.5,v),.00131,suede)
    g.points(13,lambda v:local(.011*sin(3*v),.138+.037*v,.009),.003,brown)
    for d in (-1,1):g.bead(local(d*.018,.174,.011),(.024,.008,.011),willow)

def scarf(g,fabric):
    i=g.i
    # The loose edges and their stitches follow the actual cut of the cowl.
    # Avoid standing a separate welt above the folds at the armholes.
    def hem(a):
        return [.135,.146,0,.059,.127][i]*sin(a+(1.12 if i==0 else .44))+.021*sin(4*a)
    def folds(a,v):
        return .008*cos((14 if i!=3 else 8)*v+2.6*sin(a*2))-.018*v**4
    cloth=g.wrap(.705 if i==3 else .638,1.015,fabric,.052,hem=hem,wave=folds,m=23,n=94)
    if i!=3:
        facing=[orange,wine,cord,belt,belt][i]
        def edge(u,v):
            q=cloth(u,.119*v)
            q[[0,2]]*=1+.017*sin(pi*v)+.008
            return q
        g.grid(max(14,round(94*g.rate)),4,edge,facing,False,(0,.24,1,.046))
        g.stitch(edge,.53,101,cord,r=.00105)
        g.points(95,lambda u:edge(u,.06),.0025,facing)
        return
    for j in range(7):
        def twig(t):
            v=.17+.083*j+.106*cos(12*pi*t+j*pi)
            q=cloth(t,v)
            q[[0,2]]*=1.078+.029*sin(12*pi*t+j*pi)
            return q
        g.points(142,twig,.0049 if j%2 else .0035,brown if j%2 else suede)
    for j in range(6):
        a=.337+j*.057
        g.points(12,lambda t:cloth(a+.01*sin(pi*t),.41+.36*t)+g.s*np.array([0,.034*t,-.025]),.0028,willow)
        g.bead(cloth(a,.77)+g.s*np.array([0,.034,-.025]),(.006,.009,.006),petal)
