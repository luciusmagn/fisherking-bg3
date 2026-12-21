"""Material fields for the starter fabrics and the three collections."""
from model import *
from scipy.ndimage import gaussian_filter
from PIL import Image
import subprocess
R=np.random.default_rng(42)
royal='--regalia' in sys.argv
palette='344858 b36439 694633 bda687 623e41 a86d70 303847 9c978f 7b7845 af875a 914330 c4ae8f d1a051 4f3526 a78460 efe0c8'.split()
if royal:
 palette='2a415b a46132 65412b dac5a8 501e2c 945c6a 22293c 48434a 495931 966839 882620 cab683 d7a755 34231f a19685 f3e6c6'.split()
noble='--noble' in sys.argv
if noble:
 assert not royal
 # Rain cape, harness, hide, bindings, waistcoat, muffler, coat, iron,
 # trousers, mend, madder, raw edge, crown, sole, flax and deep lining.
 palette='292627 4d3c32 3a302a 9a826a 402d2a 584a41 353131 86776a 403a36 695546 873530 766051 e4ad54 2a211e a78668 211d20'.split()
n=1024
y,x=np.indices((n,n),dtype=np.float32);tau=2*pi
def noise(r):
 from scipy.ndimage import zoom
 stride=2**max(0,int(np.log2(r/2)))
 a=gaussian_filter(R.standard_normal((n//stride,n//stride),dtype=np.float32),r/stride)
 if stride>1:a=zoom(a,stride,order=3)
 return a/a.std()
def ridge(z,w=1):
 return np.exp(-np.square(z/w))
def run(z,pitch):
 return np.abs((z+.5*pitch)%pitch-.5*pitch)
fields={'BM':np.zeros((n*4,n*4,4),'uint8'),'NM':np.zeros((n*4,n*4,4),'uint8'),'PM':np.zeros((n*4,n*4,4),'uint8'),'MSK':np.zeros((n*4,n*4,4),'uint8')}
for i,hexcode in enumerate(palette):
 c=np.array(list(bytes.fromhex(hexcode)))
 s=np.s_[i//4*n:(i//4+1)*n,i%4*n:(i%4+1)*n]
 broad=noise(60)*.038+noise(15)*.029+noise(4)*.032
 nap=noise(.55);u=x+.85*noise(9);v=y+.75*noise(11)
 height=.08*nap
 rough=194;metal=0;shade=1+broad+.047*nap
 if i in (belt,brown,orange) or (royal and i==suede) or (not royal and i in (wine,suede)):
    rough=142 if i==belt else 169
    pores=noise(1.3);grain=np.abs(pores)
    height+=.18*grain+.105*noise(4)
    shade+=.057*grain+.06*noise(6)
    # Broken creases and scratches follow the grain of stretched leather.
    cracks=noise(18)
    scratch=ridge(cracks,.052)*np.clip(.46+noise(46)*.51,0,1)
    highlight=ridge(cracks-.11,.084)
    shade+=.069*highlight-.19*scratch
    height-=.51*scratch
    rough+=broad*125+38*scratch
    if i==suede or i==wine:
        # Soft buckskin and the thin, oiled mulberry jack have fine pores,
        # much lower relief and a matte finish compared with the harness.
        height*=.44
        shade=1+.64*(shade-1)
        rough=203+16*noise(13)
 elif i==gold:
    height*=.28;shade=1+broad+.035*noise(.5)
    rough=89;metal=226
 elif i==willow and not royal:
    # Broken twill with strands travelling in opposite directions.
    q=run(u+3*np.sin(v/97),118)
    strand=v+q*2.7+6*np.sin(v/73)
    k=np.sin(tau*strand/97)
    h=run(strand,97)
    height+=.54*np.sin(h*.032)-.33*ridge(q,4)+.21*np.cos(strand*.49)
    shade+=.09*k-.12*ridge(h,11)-.054*ridge(q,4)+.045*np.sin(strand*.49)+.042*np.cos(strand*.17);rough=165
 else:
    # Warp and weft cross in pairs. A second yarn in the twill catches
    # light diagonally, with sparse irregular slubs along individual yarns.
    warp=np.sin(u*1.66+.23*np.sin(v*.17))
    weft=np.sin(v*1.67+.27*np.sin(u*.13))
    cross=.5+.5*np.cos((u-v)*.417)
    weave=warp*cross+weft*(1-cross)
    slubs=ridge(run(u+.51*np.sin(v*.07),17),.95)*np.maximum(0,noise(18)-.45)
    height+=weave*.19+slubs*.21;shade+=weave*.09+slubs*.093
    # Uneven dye uptake along the yarns leaves fine directional streaks.
    # Matte linen and felt get much broader highlights than dressed hide.
    if i in (linen,rose,wine,ivory,blue,ink,quilt,suede,red):
        fleck=gaussian_filter(nap,(.65,7.2))
        welt=gaussian_filter(nap,(13.,.84))
        shade+=.32*fleck+.225*welt
        height+=.33*fleck+.23*welt
        rough=219 if i in (linen,ivory,rose,quilt) else 208
        if i==rose:
            gauze=run(u-.18*v,8.05)
            shade+=.049*np.cos(.768*(v+.15*u))-.063*ridge(gauze,1.3)
            height+=.052*np.cos(.768*(v+.15*u))
    if i in [quilt,ivory]:
        a=run(u+2.5*np.sin(v/54),32 if i==ivory else 43)
        valley=ridge(a,4)
        height-=1.6*valley+.63*ridge(a,10)
        shade-=.23*valley+.082*ridge(a,10)
        shade+=.20*(a<1.46)*((v%10)>3)
    if i==cord:
        shade+=.11*np.sin((u+v)*.8)
        height+=.17*np.sin((u+v)*.8)
    if i in (linen,ink,rose):
        shade+=.03*np.sin(x*.17)+.02*np.sin(y*.2)
        height+=.19*noise(10)
 # Relief at the scale of a whole panel survives mipmapping in the character creator.
 selvedge=np.minimum(y-.035*n,.965*n-y)+.6*noise(7)
 seam=np.zeros_like(x)
 thread=np.zeros_like(x)
 if i not in (cord,gold,petal):
    a=selvedge
    eye=run(u,10 if i in (belt,blue,brown,wine,ivory) else 14)
    # Recessed needle holes, raised flax running stitch and a burnished edge.
    groove=ridge(a-16,3.8)
    thread=ridge(a-16,1.67)*np.clip((eye-1)*1.6,0,1)
    seam=.52*groove+.42*ridge(a-4,2.4)+.19*ridge(a-14,17)
    height+=1.12*thread-1.17*groove+.83*ridge(a-8,3.8)
    edge=np.clip(.55+.35*noise(12)+.14*nap,0,1)
    scuff=edge*(.43*ridge(a,19)+.18*ridge(a,53))
    shade+=scuff-seam
    rough=rough-28*scuff+28*seam
    # Cast light into the high side of a crease, darken the recessed side.
    if i not in (belt,willow,quilt):
        if i in (linen,ink,rose):
            fold=v+37*np.sin(u*.019+v*.011)+8*np.cos(u*.042-v*.03)
            amp=.63+.33*np.cos(u*.043+v*.008)
        else:
            fold=v+56*np.sin(u*.011+v*.004)+11*np.cos(v*.021+u*.026)
            amp=.36+.23*np.cos(u*.032-v*.013)
        crease=run(fold,151)
        bands=amp*(ridge(crease-24,17)-1.4*ridge(crease,11))
        height+=bands*(.72 if i in (brown,orange) else 1.17)
        shade+=bands*(.046 if i in (brown,orange) else .109)
    if i in (blue,wine,red,ink,suede):
        # A narrow stamped chevron and a dotted border on the cut edge.
        motif=ridge(a-29-.87*run(u,24),1.18)+ridge(a-41,1.22)
        shade+=motif*.16
        height+=motif*.69
        thread+=.43*ridge(a-35,1.4)*ridge(run(u,24),1.56)
 if (noble and i==orange) or (not royal and i in (linen,quilt,ivory,blue,rose,ink,red,willow,wine,suede,brown,belt,gold)):
    # Uneven dye and worn fibres. Mix three physical scales so these don't
    # disappear when the game samples the next two texture mip levels.
    # A separate generator keeps all the old swatches reproducible.
    rng=np.random.default_rng(550+i)
    def field(h,w):
        tile=gaussian_filter(rng.standard_normal(x.shape,dtype=np.float32),(h,w))
        return tile/(tile.std()+1.e-7)
    fade=field(17,21)*.72+field(7,6)*.44+field(2.4,2.1)*.25
    if i==gold:
        shade*=1+.077*fade+.044*field(1.3,1.3)
        height+=.070*field(.9,2.9)
        rough+=18+16*fade
    elif i in (wine,brown,belt,suede,orange):
        wrinkles=field(4.5,15)+.25*field(1.1,2.1)
        lines=ridge(wrinkles,.14)*np.clip(.46+.49*fade,0,1)
        wear=field(1.8,2.7)
        strength=.51 if i==suede else .76 if i==wine else 1
        shade*=np.clip(1+strength*(.104*fade+.079*wear-.24*lines),.58,1.44)
        height+=strength*(.11*wear-.41*lines)
        rough+=8-10*fade
    else:
        fibres=.73*field(1.15,9)+.53*field(6,1.4)+.47*field(2.3,3.8)
        speck=field(.83,1.3)
        fray=np.maximum(0,(fibres-.72))*np.clip(.62+.62*speck,0,1)
        strength=1 if i in (blue,rose,willow,linen) else .76
        shade*=np.clip(1+strength*(.098*fade+.079*fibres+.17*fray),.56,1.56)
        height+=strength*(.15*fibres+.25*fray+.15*fade)
        rough+=9*fade+15*fray
        if i in (quilt,ivory):
            # Interrupt each longitudinal channel with recessed needle holes.
            dash=valley*(.54+.46*np.cos(tau*v/9))
            height-=dash*1.22
            shade*=1-dash*.27
            thread+=.33*dash
 if royal:
    # Damask with alternating leaf sprays. The raised warp catches the light
    # while the worn hollows keep their base dye colour.
    if i in (wine,blue,ink,linen,rose,red,ivory,willow):
        # A half-drop repeat of palmettes with a stalk, three paired
        # leaflets and a rosette. Leave plain ground between sprays.
        pitch=158.72
        ax=run(x-35.84+.28*(u-x),pitch)
        ay=(y+pitch*.5*(np.floor((x-35.84)/pitch+.5)%2)+.32*(v-y))%pitch-pitch/2
        spray=ridge(ax,1.16)*np.clip((58-np.abs(ay))/3,0,1)
        fill=np.zeros_like(ax)
        for j in range(3):
            length=51-5*j
            f=np.clip((ax-1)/length,0,1)
            mid=-55+24*j+f*39+5*np.sin(f*pi*1.72)
            th=(8.8-j)*np.maximum(0,np.sin(pi*f))**.72
            blade=(ax>=1)&(ax<length+1)
            spray+=blade*(ridge(np.abs(ay-mid)-th,1.15)+.62*ridge(ay-mid,1.08))
            fill+=blade*np.clip(th-np.abs(ay-mid),0,1)
        phi=np.arctan2(ay-42,ax)
        blossom=ridge(np.hypot(ax,ay-42)-12-4*np.cos(6*phi),1.52)
        spray+=blossom+ridge(np.hypot(ax,ay-42)-4,1.25)
        lace=np.minimum(1,spray)*np.clip((a-34)/20,0,1)
        satin=fill*(.65+.35*np.sin((ay+ax*.68)*1.76))
        height+=.81*lace+.38*satin
        shade+=.116*lace+.061*satin
        thread+=lace*(.22 if i in (linen,red,blue,ivory) else .087)+.032*satin
        rough-=lace*43+14*satin+18
    if i in (quilt,orange,gold,cord):
        metal={quilt:184,orange:156,gold:218,cord:174}[i]
        patina=noise(30)
        etch=ridge(run(v+12*np.cos(u/18),68)-7,1.8)
        edge=run(u+v*.63,112)
        mark=.51*ridge(edge-14+6*np.cos(v*.07),1.6)+ridge(edge-3,1.4)
        if i==gold:mark*=.25
        height=.15*nap+.3*noise(4)-.63*mark+.56*etch
        rough=101+19*patina+39*mark-22*etch
        shade=1+broad+.056*patina-.19*mark+.16*etch+.04*noise(1)
        thread*=.28
 if noble:
    # Abrasion follows the actual cut edges. Use the same field for colour,
    # roughness and normal relief so a soaked fold catches the light.
    worn=noise(25)*.64+noise(4)*.36
    if i in (quilt,gold):
        pit=np.clip(worn-1,0,1)
        height=.05*nap+.11*noise(4)-pit*.28
        metal=228 if i==gold else 183
        rough=77+12*worn if i==gold else 134+31*worn
        shade=1+.07*nap-.28*pit+noise(13)*.045
        seam*=0
        thread*=0
    elif i in (blue,ink,linen,rose,willow,suede,red,ivory,wine,petal):
        warp=u+.8*noise(5)+6*np.sin(v*.016)
        waft=v+.7*noise(6)+4*np.cos(u*.028)
        weave=.5*np.cos(warp*1.54)+.5*np.cos(waft*1.48)+.32*np.sin((warp-waft)*.72)
        lint=gaussian_filter(nap,(.56,5.6))+gaussian_filter(nap,(4.1,.71))
        edge=np.minimum.reduce([u-36,988-u,v-36,988-v])
        fray=ridge(edge+7*worn,24)*np.clip(.65+worn+.68*nap+.7*lint,0,1)
        sand=np.maximum(0,noise(1.3)-1.44)*np.clip(worn+.19,0,1)
        water=np.clip(.26-.47*noise(75)-.24*worn+.31*ridge(edge,82),0,1)
        rain=np.clip(noise(2.5)-1.99,0,1)*water
        shade=np.clip(1.05+broad*1.6+.13*weave+.35*lint+.10*nap+.15*worn+.45*sand+.72*fray-.22*water,.42,2.1)
        height=.17*weave+.20*lint+.19*nap+.31*worn+.5*fray+.19*sand+2*rain
        seam*=0
        thread=.09*fray+.075*sand+.08*rain
        rough=214-49*water+19*fray-114*rain
        if i in (blue,ink,wine,rose,willow):
            # Larger areas of exposed yarn survive the mip chain. A salt line
            # forms a little way back from the hem as the soaked wool dries.
            wear=np.clip(.54+.29*fade+.29*worn+.1*lint,0,1)
            dist=edge+12*fade+6*lint
            rub=ridge(dist,56)*wear
            salt=ridge(dist-49,6)*wear
            leak=ridge(run(warp+.084*waft,61),.95)*ridge(dist,83)
            scuff=np.clip(.68*fade+.45*lint+.65*worn-.98,0,1)
            tear=ridge(worn-.36*fade,.044)*np.clip(fade-.4,0,1)
            folds=field(8,63)*.70+field(3,27)*.49
            pull=ridge(folds+.27,.22)*np.clip(.85+.3*fade,0,1)
            droplets=ridge(worn-1.42,.15)*np.clip(lint+.39,0,1)*water
            thread+=.16*rub+.09*salt+.21*leak+.10*scuff+.095*tear+.05*droplets
            shade*=np.clip(1+.12*fade+.085*folds-.21*pull-.28*tear,.51,1.52)
            height+=.34*folds-.69*pull-.53*tear+.35*rub+.66*leak+.81*droplets
            rough+=23*rub-82*droplets
        if i==suede:
            thread+=.11*ridge(edge,50)
    elif i in (orange,brown,belt):
        # Split grain at flex points, softened edges on the old harness.
        curl=field(2,21)+.41*fade
        stress=ridge(curl,.15)*np.clip(.56+.36*worn,0,1)
        thread=.091*stress+.057*np.clip(worn-.57,0,1)+.041*ridge(selvedge,16)
        shade*=np.clip(.91+.14*fade+.11*worn-.39*scratch,.46,1.28)
        height+=.18*curl-.43*stress
        rough=183+16*fade+12*worn
    else:
        shade*=1+.135*worn+.16*ridge(selvedge,28)
        rough=rough+12*worn
        thread*=.31
 gy,gx=np.gradient(height)
 col=shade[:,:,None]*c
 thread=np.clip(thread[:,:,None],0,.87)
 for channel in (col,thread,height,gx,gy,metal,rough):
    if not np.isfinite(channel).all():raise ValueError(f'Invalid material in swatch {i}')
 fields['BM'][s][:,:,:3]=np.clip(col*(1-thread)+np.array([244,201,138])*thread,0,255)
 fields['BM'][s][:,:,3]=255
 k=127/np.sqrt(1+gx*gx+gy*gy)
 fields['NM'][s]=np.clip(np.stack([x*0,128-gy*k,x*0+255,128-gx*k],axis=2),0,255)
 fields['PM'][s]=np.clip(np.stack([x*0+metal,rough+12*nap,235+10*height-85*seam,x*0+255],axis=2),0,255)
 # The native character material reads these mask colours as dye channels.
 masks=['ff8000','ff0080','8000ff','ff8080','ff8000','ff0000','ff8000','ff0000',
        'ff8000','8000ff','ff0000','ff8080','00ff80','0000ff','8080ff','0080ff']
 fields['MSK'][s]=[*bytes.fromhex(masks[i]),255]
from Prints import weave
if not noble:weave(fields,royal)
for key,data in fields.items():
 if '--colour-only' in sys.argv and key!='BM':continue
 name=('FK_Noble_' if noble else 'FK_Regalia_' if royal else 'FK_Court_')+key
 Image.fromarray(data).save(cache/(name+'.png'))
for key in fields:
 if '--colour-only' in sys.argv and key!='BM':continue
 name=('FK_Noble_' if noble else 'FK_Regalia_' if royal else 'FK_Court_')+key
 subprocess.run([str(tools/'texconv.exe'),'-y','-dx10','-f','BC7_UNORM_SRGB' if key=='BM' else 'BC7_UNORM','-o',str(cache),str(cache/(name+'.png'))],check=True)

