from pathlib import Path
import math,sys,re,html,json,os
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Paragraph,Table,TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont

base=Path(__file__).resolve().parent
D=json.loads((base/'data/catalogue.json').read_text(encoding='utf-8'))
items={v['id']:v for v in D['veils']+D['hexes']}
names={k:v['name'] for k,v in items.items()}
names.update(land='Land',staff='Attendants',regal='Presence')
pages=[]
for block in re.split(r'^# ',(base/'docs/Design.src').read_text(encoding='utf-8'),flags=re.M)[1:]:
    line,*body=block.split('\n')
    section,title=line.split(' | ')
    nodes=[]; i=0
    while i<len(body):
        s=body[i].strip(); i+=1
        if not s: continue
        if s.startswith('> '): nodes.append(('lead',s[2:]))
        elif s.startswith('## '): nodes.append(('heading',s[3:]))
        elif s.startswith('! '): nodes.append(('note',*s[2:].split(' | ')))
        elif s.startswith('['): nodes.append(('link',*s.split(' | ')))
        elif s.startswith('|'):
            rows=[s]
            while i<len(body) and body[i].startswith('|'):rows.append(body[i]);i+=1
            nodes.append(('table',[[a.strip() for a in t.strip('|').split('|')] for t in rows]))
        elif s=='@levels':
            data=[['F','V','C','Feat','Hex','Bind unlocked','Class feature']]
            for r in D['levels']:
                data.append([str(r['level']),str(r['veils']),str(r['capacity']),'Yes' if r['feat'] else '','Pick' if r['hex'] else '',r['bind'],r['feature']])
            nodes.append(('table',data))
        elif s=='@presets':
            for p in D['presets']:
                spread=', '.join(names[r['id']]+' '+str(r['e']) for r in p['positions'] if r['e'] or r['id'] not in ['staff','land','regal'])
                spare=p['level']-sum(r['e'] for r in p['positions'])
                learned=', '.join(names[k] for k in p['known'])
                nodes.append(('entry',p['name'],f"F{p['level']}    /    {p['mode']}    /    {p['save']}    /    {spare} free",spread+'. '+p['intent']+('  **Learned**   '+learned+'.' if learned else '')))
        elif s.startswith('@'):
            table,a,b=s[1:].split()
            for v in D[table][int(a):int(b)]:
                if table=='veils':
                    meta=' or '.join(v['slot'])+'   /   '+v['activation']
                    nodes.append(('entry',v['name'],meta,v['base'],'**Essence**   '+v['invest'],'**Bind**   '+v['bind']))
                else:
                    label={'friend':'Ally','foe':'Enemy','utility':'Utility','grand':'Grand','major':'Major'}[v['tag']]
                    meta=f"F{v['min']}   /   "+label+'   /   '+v['activation']
                    nodes.append(('entry',v['name'],meta,v['effect']+('   **Middle bind**   '+v['middle'] if v['middle']!='-' else '')))
        else: nodes.append(('body',s))
    pages.append((section,title,nodes))
md=['# The Fisherking','A PC class design for Baldur’s Gate 3, levels 1 to 20. Draft 0.2.','The numbers are untested proposals. This is a rulebook and offline reference, not an installed mod.']
for section,title,nodes in pages:
    md+=['## '+title]
    for k,*v in nodes:
        if k=='entry':md+=['### '+v[0],'*'+v[1]+'*']+v[2:]
        elif k=='table':
            rows=['| '+' | '.join(l)+' |' for l in v[0]]
            rows.insert(1,'| '+' | '.join(['---']*len(v[0][0]))+' |');md+=['\n'.join(rows)]
        elif k=='note':md+=['> **'+v[0]+'**  '+v[1]]
        elif k=='link':md+=['['+v[0].replace('[','').replace(']','.')+']('+v[1]+')  '+v[2]]
        else:md+=[dict(heading='### ',lead='> ',body='')[k]+v[0]]
(base/'docs/Fisherking.md').write_text('\n\n'.join(md)+'\n',encoding='utf-8')
if os.name=='nt':
    fontdir=Path(os.environ['WINDIR'])/'Fonts'
    fontfiles=['segoeui.ttf','seguisb.ttf','times.ttf','timesi.ttf']
else:
    fontdir=Path('/usr/share/fonts/truetype')
    fontfiles=['open-sans/OpenSans-Regular.ttf','open-sans/OpenSans-Semibold.ttf','liberation/LiberationSerif-Regular.ttf','liberation/LiberationSerif-Italic.ttf']
for name,source in zip(('Sans','Bold','Roman','Italic'),fontfiles):
    fm.registerFont(TTFont(name,str(fontdir/source)))
fm.registerFontFamily('Sans',normal='Sans',bold='Bold',italic='Sans',boldItalic='Bold')
W,H=A4;M=43;A=W-2*M
ink='#152F33'; muted='#466263';teal='#125D5F';gold='#93622F';cream='#FCFAF4';sage='#E7F1EB';rich='#103439';pale='#E9D19D';line='#C7D6CF';baseY=H-112
out=Path(sys.argv[1]) if len(sys.argv)>1 else base/'Fisherking.pdf'
c=canvas.Canvas(str(out),pagesize=A4,pageCompression=1)
c.setTitle('The Fisherking | A Baldur’s Gate 3 class, levels 1 to 20')
c.setAuthor('Fisherking design draft')
c.setSubject('Akashic veilweaving, class progression and PC implementation notes')
def fill(x):c.setFillColor(HexColor(x))
def stroke(x,lw=1):c.setStrokeColor(HexColor(x));c.setLineWidth(lw)
def text(x,y,s,font='Sans',size=11,color=ink,align='left',track=0):
    width=fm.stringWidth(s,font,size)+track*max(0,len(s)-1)
    if align=='center':x-=width/2
    if align=='right':x-=width
    t=c.beginText(x,y);t.setFont(font,size);t.setCharSpace(track);t.setFillColor(HexColor(color));t.textOut(s);t.setCharSpace(0);c.drawText(t)
def box(x,y,w,h,color):
    fill(color);c.rect(x,y,w,h,fill=1,stroke=0)
def emblem(x,y,scale,col):
    c.saveState();c.translate(x,y);c.scale(scale,scale);stroke(col,2.1);c.setLineJoin(1)
    p=c.beginPath();p.moveTo(-35,14)
    for a,b in [(-14,4),(0,28),(14,4),(35,14),(25,-11),(-25,-11),(-35,14)]:p.lineTo(a,b)
    c.drawPath(p)
    for i in [-18,-25]:
        p=c.beginPath();p.moveTo(-27,i);p.curveTo(-9,i+9,9,i-9,27,i);c.drawPath(p)
    fill(col)
    for a,b in [(-36,19),(0,34),(36,19)]:c.circle(a,b,1.9,fill=1,stroke=0)
    c.restoreState()
def dest(n):return 'leaf'+str(n)
def cover():
    c.bookmarkPage(dest(1));c.addOutlineEntry('Contents',dest(1))
    box(0,0,W,H,cream);box(0,393,W,H-393,rich)
    stroke('#B19460',.7);c.line(41,H-57,W-41,H-57)
    text(42,H-45,'BALDUR’S GATE 3', 'Bold',9,pale,track=1.6);text(W-42,H-45,'PC CLASS DESIGN     /     0.2','Bold',9,pale,'right',1.4)
    for j in range(25):
        p=c.beginPath()
        for i in range(-1,152):
            x=i*4; y=395+4*j+(9+j*.44)*math.sin((x+j*2)/82)+6*math.cos(x/44-j*.11)
            if i==-1:p.moveTo(x,y)
            else:p.lineTo(x,y)
        stroke('#326363' if j%5 else '#65918A',.45 if j%5 else .7);c.drawPath(p)
    box(0,0,W,393,cream)
    stroke('#57817B',.8);c.circle(W/2,H-152,55,stroke=1,fill=0)
    emblem(W/2,H-154,1.12,pale)
    text(W/2,H-277,'The Fisherking','Roman',61,cream,'center')
    text(W/2,H-309,'Veilweaving, hexes and a kingdom that moves with you','Italic',18.5,pale,'center')
    text(W/2,H-351,'LEVELS 1 TO 20     /     MOUSE AND KEYBOARD','Bold',9.4,cream,'center',1.6)
    text(M,345,'Inside the draft','Roman',26,ink)
    links=[(2,'First day and progression'),(4,'Shaping and essence'),(7,'Land, court and Peerless Hex'),(10,'Eight Voice veils'),(12,'Twenty-two other veils'),(18,'Basic, major and grand hexes'),(22,'Six builds and a worked turn'),(24,'Balance and playtest maths'),(25,'The desktop editor'),(26,'Implementation and saves'),(31,'Build plan and tests'),(33,'Adaptations and sources')]
    for j,(n,name) in enumerate(links):
        x=M+(j//6)*(A/2+6);y=306-31*(j%6)
        text(x,y,f'{n:02}','Bold',10,gold);text(x+27,y,name,'Sans',10.8,ink)
        stroke(line,.6);c.line(x,y-9,x+A/2-13,y-9);c.linkRect('',dest(n),(x,y-8,x+A/2-13,y+15),relative=0,thickness=0)
    text(M,86,'An adaptation of James Ray’s Pathfinder class and the Akashic Mysteries rules.','Italic',13,teal)
    text(M,62,'Proposed numbers and engineering notes. Companion code runs offline.','Sans',10,muted)
    text(M,45,'Game integration and encounter balance await in-game testing.','Sans',10,muted)
    c.showPage()
def head(n,section,title):
    c.bookmarkPage(dest(n));c.addOutlineEntry(title,dest(n))
    box(0,0,W,H,cream);box(0,H-6,W,6,rich)
    emblem(M+10,H-40,.29,gold)
    text(M+31,H-43,'THE FISHERKING','Bold',8.4,teal,track=1.45)
    text(W-M,H-43,section.upper(),'Bold',8.4,teal,'right',1.2)
    stroke(line,.75);c.line(M,H-58,W-M,H-58)
    size=30
    while fm.stringWidth(title,'Roman',size)>A-2:size-=.4
    text(M,H-94,title,'Roman',size,rich)
    c.line(M,43,W-M,43)
    text(M,25,'CONTENTS','Bold',8.5,teal,track=1.1)
    c.linkRect('',dest(1),(M,13,M+90,40),relative=0,thickness=0)
    text(W/2,25,'BG3   /   PC CLASS DRAFT    0.2','Sans',8.2,muted,'center',.7)
    text(W-M,24,f'{n:02}','Bold',10,gold,'right')
def para(s,sz=10.6,font='Sans',color=ink,leading=1.385):
    s=html.escape(s,quote=False)
    s=re.sub(r'\*\*(.+?)\*\*',lambda z:'<font name="Bold" color="'+teal+'">'+z.group(1)+'</font>',s)
    return Paragraph(s,ParagraphStyle('copy',fontName=font,textColor=HexColor(color),fontSize=sz,leading=sz*leading,splitLongWords=1,spaceAfter=0))
def layout(nodes,num,size,show=False):
    y=baseY;lead=1.39;gap=size*.75
    def add(o,w=A,x=M,after=0):
        nonlocal y
        _,h=o.wrap(w,1000)
        if show:o.drawOn(c,x,y-h)
        y-=h+after
    entries=sum(1 for x in nodes if x[0]=='entry')
    for k,*v in nodes:
        if k=='lead':add(para(v[0],size+2.9,'Italic',teal,1.23),after=gap*1.55)
        elif k=='heading':
            y-=gap*.32
            add(para(v[0],size+6,'Roman',rich,1.14),after=gap*.65)
        elif k=='body':add(para(v[0],size),after=gap)
        elif k=='entry':
            if show:stroke(line,.65);c.line(M,y,W-M,y)
            y-=.8*gap
            small=entries>4
            add(para(v[0],size+(4.5 if small else 6.5),'Roman',rich,1.1),after=2)
            add(para(v[1],size-.9,'Bold',gold,1.25),after=.56*gap)
            for paragraph in v[2:]:
                add(para(paragraph,size,leading=1.31 if small else 1.37),after=gap*.33)
            y-=gap*(.57 if small else .95)
        elif k=='note':
            p=para('**'+v[0]+'**   '+v[1],size-.1)
            _,h=p.wrap(A-26,1000)
            if show:box(M,y-h-20,A,h+20,sage);box(M,y-h-20,2,h+20,teal)
            y-=10;add(p,A-26,M+13,10+gap)
        elif k=='table':
            rows=v[0]; n=len(rows[0]); first=rows[0][0]
            widths={2:[.242,.758],3:[.26,.32,.42],5:[.35,.15,.15,.17,.18],6:[.075,.07,.155,.235,.215,.25],7:[.052,.05,.05,.071,.071,.19,.516]}[n]
            if first=='Receptacle':widths=[.32,.155,.155,.18,.19]
            if first=='Office':widths=[.19,.81]
            width=[x*A for x in widths];sz=size-(.65 if n>=5 else .45)
            data=[[para(x,sz,'Bold' if i==0 or j==0 else 'Sans',cream if not i else teal if not j else ink,1.33) for j,x in enumerate(r)] for i,r in enumerate(rows)]
            t=Table(data,colWidths=width)
            pad=4.15*size/10.6 if n==7 else 5.85*size/10.6
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor(rich)),('ROWBACKGROUNDS',(0,1),(-1,-1),[HexColor('#EFF2E9'),HexColor(cream)]),('LINEBELOW',(0,1),(-1,-1),.4,HexColor(line)),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),pad),('BOTTOMPADDING',(0,0),(-1,-1),pad),('LEFTPADDING',(0,0),(-1,-1),5 if n>3 else 8),('RIGHTPADDING',(0,0),(-1,-1),4 if n>3 else 7)]))
            add(t,after=gap*1.42)
        elif k=='link':
            y0=y
            add(para(v[0],size,'Bold',teal,1.23),after=1)
            add(para(v[2],size-.55,'Sans',ink,1.28),after=gap)
            if show:c.linkURL(v[1],(M,y+gap,W-M,y0),relative=0,thickness=0)
    return y
cover()
for num,(section,title,nodes) in enumerate(pages,2):
    head(num,section,title)
    size=11.45
    while layout(nodes,num,size)<49 and size>8.6:size-=.06
    bottom=layout(nodes,num,size,True)
    print(f'{num:2}  {size:4.2f} {bottom:3.0f}   {title}')
    assert bottom>48
    c.showPage()
c.save()
