"""Add class options to the player's own compiled conversations. No changes to Steam Data."""
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
import xml.etree.ElementTree as ET
import hashlib, json, os, re, subprocess, uuid
base = Path('tools/dialog')
source = Path(__file__).with_name('lines.json')
divine = Path('tools/Packed/Tools/divine.exe').resolve()
tag = str(uuid.uuid5(uuid.UUID('a4d76e62-b18c-46c1-8bf2-54571171d449'),'FisherkingDialogueTag'))

def convert(a,b):
    b.parent.mkdir(parents=True,exist_ok=True)
    env = dict(os.environ,DOTNET_ROOT=str(Path('tools/dotnet').resolve()))
    p=subprocess.run([str(divine),'-g','bg3','-a','convert-resource','-s',str(a.resolve()),'-d',str(b.resolve())],
                     env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
    if p.returncode or '[ERROR]' in p.stdout or not b.exists():
        raise ValueError((a,p.stdout))

def groups():
    scenes=defaultdict(list)
    for row in json.loads(source.read_text('utf-8-sig')):
        path=row['scene']
        assert re.fullmatch(r'Mods/Gustav(?:Dev)?/Story/DialogsBinary/[\w. /-]+\.lsf',path) and '..' not in path
        scenes[path].append(row)
    return scenes

def field(n,key):
    return n.find("attribute[@id='%s']"%key)

def val(n,key):
    a=field(n,key)
    return a.get('value') if a is not None else None

def children(n):
    c=n.find('children')
    return c if c is not None else ET.SubElement(n,'children')

def classes():
    mapping={}
    for p in Path("tools/Shared/Public").glob("*/ClassDescriptions/ClassDescriptions.lsx"):
        for c in ET.parse(p).findall('.//node[@id="ClassDescription"]'):
            if not val(c,'ParentGuid'):
                x=c.find("children/node[@id='Tags']")
                if x is not None:mapping[val(c,'Name')]=val(x,'Object')
    return mapping

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def decoded(scene):
    raw=base/scene
    dest=base/'decoded'/(digest(raw)+'.lsx')
    if not dest.is_file():convert(raw,dest)
    return ET.parse(dest).getroot()

def equivalence(a,b,scene):
    # Compare values and ordering, including empty nodes and adjacency keys.
    def key(n):
        return (n.tag,sorted(n.attrib.items()),(n.text or '').strip(),len(n))
    for x,y in zip(a.iter(),b.iter(),strict=True):
        if key(x)!=key(y):raise ValueError((scene,key(x),key(y)))

def make_tag(root,pub,cl,tr,xml):
    template=ET.parse(base/'bard.lsx').getroot()
    n=template.find(".//node[@id='Tags']")
    desc='The realm goes where you go. Whoever seeks your protection has a claim upon you.'
    for k,v in dict(Name='FISHERKING',UUID=tag,Description=desc).items():
        field(n,k).set('value',v)
    for k,v in dict(DisplayName='Fisherking',DisplayDescription=desc).items():
        field(n,k).attrib.update(handle=tr('royal'+k,v).split(';')[0],version='1')
    cls=cl.find(".//node[@id='ClassDescription']")
    assert not val(cls,'ParentGuid') and val(cls,'Name')=='FK_Fisherking'
    ET.SubElement(ET.SubElement(children(cls),'node',id='Tags'),'attribute',id='Object',type='guid',value=tag)
    xml(pub/'ClassDescriptions/ClassDescriptions.lsx',cl)
    work=root.parent/'dialogue'
    xml(work/'tag.lsx',template)
    dest=pub/'Tags'/(tag+'.lsf')
    convert(work/'tag.lsx',dest)
    convert(dest,work/'tagCheck.lsx')
    equivalence(template,ET.parse(work/'tagCheck.lsx').getroot(),'tag')

def edit(tree,rows,lookup):
    container=tree.find(".//region[@id='dialog']/node/children/node[@id='nodes']/children")
    nodes={val(n,'UUID'):n for n in container if n.get('id')=='node'}
    edges=defaultdict(list)
    for key,n in nodes.items():
        menu=n.find("children/node[@id='children']/children")
        if menu is not None:
            for c in menu:
                if c.get('id')=='child':edges[val(c,'UUID')].append((key,menu,c))
    for r in rows:
        k=r['option']
        original=nodes[k]
        copy=deepcopy(original)
        assert val(copy,'constructor')==r['choice'] and val(copy,'Root')!='True' and not val(copy,'GroupID'),r
        assert edges[k] and r['id'] not in nodes
        field(copy,'UUID').set('value',r['id'])
        [entry]=copy.findall(".//node[@id='TagText']")
        text=field(entry,'TagText')
        assert text.get('handle') and text.get('type')=='TranslatedString',r
        text.attrib.update(handle=r['handle'],version='1')
        field(entry,'LineId').set('value',r['line'])
        check=copy.find("children/node[@id='checkflags']")
        tags=[n for n in check.findall("children/node[@id='flaggroup']") if val(n,'type')=='Tag']
        speaker=val(copy,'speaker')
        assert speaker and int(speaker)>=0,r
        if r['source']:
            flags=[f for g in tags for f in g.findall("children/node[@id='flag']") if val(f,'UUID')==lookup[r['source']]]
            [flag]=flags
            assert val(flag,'value')=='True' and val(flag,'paramval')==speaker,(r,speaker,ET.tostring(flag))
            field(flag,'UUID').set('value',tag)
        else:
            assert not tags,r
            group=ET.SubElement(children(check),'node',id='flaggroup',key='type')
            ET.SubElement(group,'attribute',id='type',type='FixedString',value='Tag')
            flag=ET.SubElement(children(group),'node',id='flag',key='UUID')
            for name,kind,value in [('UUID','FixedString',tag),('value','bool','True'),('paramval','int32',speaker)]:
                ET.SubElement(flag,'attribute',id=name,type=kind,value=value)
        container.insert(list(container).index(original)+1,copy)
        r['parents']=[key for key,_,_ in edges[k]]
        r['speaker']=int(speaker)
        r['outcomes']=[val(c,'UUID') for c in original.findall("children/node[@id='children']/children/node[@id='child']")]
        r['skill']=val(original,'Skill') or val(original,'Ability')
        for key,menu,c in edges[k]:
            extra=deepcopy(c)
            field(extra,'UUID').set('value',r['id'])
            menu.insert(list(menu).index(c),extra)

def scenes_into(root,uid,tr,xml):
    scenes=groups()
    lookup=classes()
    ids=set()
    for rows in scenes.values():
        for r in rows:
            k=r['option']
            assert k not in ids
            ids.add(k)
            r.update(id=uid('option:'+k),line=uid('dialogue:'+k),handle=tr('say:'+k,r['text']).split(';')[0])
    def process(item):
        scene,rows=item
        tree=decoded(scene)
        edit(tree,rows,lookup)
        work=root.parent/'dialogue'/Path(scene).stem
        xml(work/'edit.lsx',tree)
        convert(work/'edit.lsx',root/scene)
        convert(root/scene,work/'test.lsx')
        equivalence(tree,ET.parse(work/'test.lsx').getroot(),scene)
        return dict(path=scene,base=digest(base/scene),sha256=digest(root/scene),options=rows)
    with ThreadPoolExecutor(max_workers=5) as pool:
        result=list(pool.map(process,scenes.items()))
    print('Royal Voice',len(result),'conversations,',len(ids),'choices')
    (root.parent/'dialogue.json').write_text(json.dumps(dict(tag=tag,scenes=result),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def bake(root,pub,cl,uid,tr,xml):
    make_tag(root,pub,cl,tr,xml)
    scenes_into(root,uid,tr,xml)

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=5) as pool:
        for x in pool.map(decoded,groups()):pass
    print(tag,classes())
