"""Pattern colour, dye channel and thread relief for the native BG3 textile shader."""
from Woven import uv
from math import sin,cos,pi
import numpy as np
from scipy.ndimage import gaussian_filter

def marks(key,x,y):
    # Coordinates on the garment run from the left edge to the right, bottom to top.
    ochre='c99446'; flax='efdbaf'; rust='b76032'; blood='8d2f29'
    pale='dac5a0'; black='251b27'
    cloth={'scarf':'a86d70','ranks':'914330','arch':'2b3649','yoke':'35495a',
           'ocher':'ae6f24','rush':'9d914b','Fordkeeper':'243d49','GoldenHerald':'89251f',
           'WoundedCrown':'241b25','LivingCourt':'62818b','Whisper':'663844',
           'LastWord':'412634','SilverTongue':'582133','WarCry':'84251e'}
    color=np.zeros((*x.shape,3),float)+list(bytes.fromhex(cloth[key]))
    sel=np.zeros_like(x)
    def paint(alpha,rgb):
        f=np.clip(alpha,0,1)
        color[:]+=f[:,:,None]*(np.array(list(bytes.fromhex(rgb)))-color)
        np.maximum(sel,f,out=sel)
    def stroke(points,c,w=.006):
        # Evaluate a curved path in narrow windows so the full atlas can be
        # generated on machines with modest memory.
        for (u,v),(s,t) in zip(points,points[1:]):
            a=s-u;b=t-v
            k=np.clip(((x-u)*a+(y-v)*b)/max(1e-8,a*a+b*b),0,1)
            d=np.hypot(x-u-k*a,y-v-k*b)
            paint(.5+(w-d)*210,c)
    def birdfeather(ax,ay,bx,by,r,c,vein):
        a,b=bx-ax,by-ay
        f=np.clip(((x-ax)*a+(y-ay)*b)/(a*a+b*b),0,1)
        across=((x-ax)*b-(y-ay)*a)/np.hypot(a,b)
        mid=across-r*.38*np.sin(pi*f)
        fringe=.915+.085*np.sin(107*f+np.abs(mid)*210)
        d=r*fringe*np.sin(pi*f)**.74-abs(mid)
        inside=(f>.001)&(f<.999)
        paint((.6+180*d)*inside,c)
        paint((.43+225*(.0028-abs(mid)))*inside,vein)
    def moth(u,v,w,h):
        # Uneven radial filaments, broken halo and a warm, frayed inner ring.
        q=(x-u)/w;r=(y-v)/h
        phi=np.arctan2(r,q)
        d=np.hypot(q,r)+.027*np.sin(phi*7)+.018*np.sin(phi*17)
        barb=.081*np.sin(39*phi+d*1.6)+.072*np.sin(66*phi)
        paint(np.clip(1.44-d,0,.54)*(.6+.58*np.sin(73*phi+4*d)),'dda183')
        paint(np.clip((1.02-d+barb)*8,0,1)*np.clip(.77+.46*np.sin(7*phi),0,1),'2d1927')
        paint(11*(.81-d+.61*barb),'b07459' if key!='scarf' else '874851')
        paint(13*(.624-d+.45*barb),'d29877' if key!='scarf' else 'b37369')
        paint(15*(.488-d+.3*barb),black)
        paint(11*(.32-np.hypot(q-.064,r+.033)),'36253b')
    if key=='ranks':
        for j in range(3):
            half=.072+.004*j
            paint((abs(x-.5)<half)*np.clip(230*(.052-abs(y-.112-j*.277-.4*abs(x-.5)/.15)),0,1),flax)
    if key=='arch':
        r=np.sqrt(((x-.5)/.36)**2+((y-.57)/.317)**2)
        paint((y>.57)*(.58+180*(.042-abs(r-1))),flax)
        for u in np.linspace(.14,.86,6):
            top=.575+.317*np.sqrt(max(0,1-((u-.5)/.36)**2))
            stroke([(u,.151),(u,top)],flax,.013)
        stroke([(.101,.143),(.899,.143)],flax,.018)
        for u in (.076,.924):
            for v in (.084,.916):paint(np.hypot(x-u,y-v)<.016,ochre)
    if key=='yoke':
        paint((y<.94)&(y>.62)&(abs(x-.5)<.231*(y-.618)),rust)
        stroke([(.437,.91),(.5,.665),(.563,.91),(.437,.91)],ochre,.006)
        birdfeather(.5,.674,.546,.083,.045,'5488a4',flax)
    if key=='scarf':moth(.5,.178,.327,.105)
    if key in ('Whisper','SilverTongue','LastWord'):
        for sign in (-1,1):
            # Two plum wings leave the velvet down the middle uninterrupted.
            wing=sign*(x-.5)
            if key=='Whisper' and sign==1:continue
            paint((wing>.172+.19*y)*.54,'341e35')
            for j in range(13):
                end=.5+sign*(.134+.029*j)
                stroke([(.5+.04*sign,.99),(.5+.15*sign,.72),(end,.035)],'965465',.0024)
            u=.5+sign*(.314 if key!='Whisper' else .272)
            for k in range(16):
                xx=u+.013*(k-8)
                stroke([(xx,.232),(xx+.009*sin(k),.035+.05*sin(k*2))],'ad7257',.0026)
            moth(u,.273 if key!='Whisper' else .212,.153 if key!='Whisper' else .208,.142)
    if key=='GoldenHerald' or key=='WarCry':
        for k in range(3):
            d=(.142 if key=='GoldenHerald' else .612)+.105*k
            arch=abs(x-.5)*(-.32 if key=='GoldenHerald' else .36)
            paint((abs(x-.5)<.397)*(.5+260*(.022-abs(y-d-arch))),ochre)
    if key in ('GoldenHerald','Fordkeeper'):
        dive=key=='Fordkeeper'
        c='4290a9' if dive else flax
        cy=.48 if dive else .557
        for sign in (-1,1):
            for j in range(8):
                bx=.5+(.071+j*.043)*sign
                by=cy+.36-.024*j-.00146*j*j
                birdfeather(.50+sign*.026,cy,bx,by,.042-.001*j,c,rust if dive else ochre)
        birdfeather(.508,cy-.185,.494,cy+.126,.062,rust if dive else flax,ochre)
        if dive:
            paint(np.hypot((x-.497)*.93,y-.328)<.054,c)
            paint((y<.322)&(y>.114)&(abs(x-.5-.27*(.32-y))<.122*(y-.11)),pale)
            paint(np.hypot(x-.52,y-.314)<.014,black)
        else:
            paint(np.hypot(x-.516,y-.659)<.06,c)
            paint((x>.54)&(x<.639)&(abs(y-.659+.2*(x-.54))<(.64-x)*.287),ochre)
            paint(np.hypot(x-.538,y-.674)<.011,black)
            for j in range(5):birdfeather(.5,.48,.36+j*.07,.237+.031*abs(j-2),.034,c,ochre)
    if key in ('LivingCourt','WoundedCrown'):
        tree=key=='WoundedCrown'
        c=pale if tree else 'e6bb65'
        stroke([(.49,.955),(.51,.81),(.486,.588),(.514,.51),(.50,.37)],c,.012 if tree else .006)
        for sign in (-1,1):
            for j in range(7):
                xx=.5+sign*(.074+.054*j)
                y0=.57+.024*j
                if tree:
                    stroke([(.5,y0),(.5+sign*.052,.716+j*.022),(xx,.85-.018*j),(xx+.02*sign,.778-.028*j)],c,.005)
                    for k in (-1,0,1):
                        tx=xx+.022*k
                        stroke([(xx,.85-.018*j),(tx+.041*sign,.741-.032*j),(tx,.412-.022*j+.071*sin(14*j+k))],c,.003)
                y1=.18+.035*sin(14*j)
                stroke([(.496,.425 if tree else .74-.054*j),(.52+sign*.075,.311),(xx,y1)],c,.006)
                for k in (-1,1):
                    stroke([(xx,y1),(xx+k*.044,.114),(xx+k*.072,.014)],blood if tree else c,.0048)
                if not tree:
                    for k in range(5):
                        v=.073+.019*k
                        birdfeather(xx,v,xx+.031*(-1)**k,v+.045,.012,flax,ochre)
    if key=='ocher':sel[:]=1.
    if key=='rush':
        # Four strips of dried rush, from pale straw to green. Individual
        # capillaries run the whole length, including around the crossings.
        index=np.minimum((x*4).astype(int),3)
        p=4*x-index
        t=p+.016*np.sin(8*y+5*x)+.011*np.sin(19*y+x*2)
        grain=.5*np.cos(73*t)+.27*np.cos(111*t+1.6)+.23*np.sin(194*t+.48*np.sin(6*y))
        value=.83+.19*np.sin(pi*p)+.14*grain+.07*np.cos(17*t+y)+.026*np.cos(32*y+8*p)
        colors=np.array([[156,143,69],[120,122,53],[178,148,72],[133,130,68]])
        color[:]=colors[index]*value[:,:,None]
        sel[:]=np.clip(.36+.35*grain+.24*np.cos(17*t+y),0,1)
    return color,sel

def weave(fields,royal):
    rng=np.random.default_rng(937)
    for name,(u,v,w,h) in uv.items():
        if royal != name[0].isupper():continue
        pos=1024*(3+.035+.93*u);base=1024*(3+.965-.93*v)
        width=.93*w*1024;ht=.93*h*1024
        yy,xx=np.mgrid[int(base-ht)-6:int(base)+7,int(pos)-6:int(pos+width)+7]
        rect=np.s_[yy[0,0]:yy[-1,0]+1,xx[0,0]:xx[0,-1]+1]
        x=np.clip((xx-pos)/width,0,1);y=np.clip((base-yy)/ht,0,1)
        col,mask=marks(name,x,y)
        nap=rng.normal(size=xx.shape)
        grain=gaussian_filter(nap,(.65,4.0))
        pattern=np.sin(1.63*xx+.19*np.sin(.18*yy))*.5+np.sin(1.74*yy+.31*np.sin(xx*.12))*.5
        stain=gaussian_filter(nap,11)
        wear=np.clip(.92+stain*2.9+.12*grain,.62,1.)
        sel=mask*wear
        tone=1.+.069*nap+.18*grain+1.29*stain+.105*pattern
        if name in ('WoundedCrown','LivingCourt','GoldenHerald'):
            tone+=.089*sel*np.sin(xx*.568+yy*1.77)
        elif name not in ('ranks','arch','scarf','yoke','ocher'):
            tone+=.037*np.cos(33*x+5*y)
        relief=sel*(.51 if name in ('ranks','scarf','Whisper','LastWord','SilverTongue') else 1.31)
        dz,dx=np.gradient(.21*pattern+.082*nap+gaussian_filter(relief,.55)+.13*grain)
        k=127/np.sqrt(1+dz**2+dx**2)
        fields['BM'][rect][:,:,:3]=np.clip(col*tone[:,:,None],0,255)
        fields['PM'][rect][:,:,:3]=np.clip(np.stack([sel*(41 if royal else 0),213-37*sel+9*nap,236+6*nap],2),0,255)
        fields['NM'][rect]=np.clip(np.stack([0*x,128-dz*k,255+0*x,128-dx*k],2),0,255)
        ground='ff0000' if name in ('ranks','GoldenHerald','WarCry','scarf') else 'ff8000'
        target='ff8080' if name in ('ranks','arch','GoldenHerald') else '00ff80'
        a=np.array(list(bytes.fromhex(ground)));b=np.array(list(bytes.fromhex(target)))
        fields['MSK'][rect][:,:,:3]=a if name=='rush' else a+(b-a)*mask[:,:,None]
        assert np.isfinite(tone).all() and (mask>.3).sum()>10,name
