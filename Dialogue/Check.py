"""Independent check of the actual packed graph. Remove the added choices, compare to vanilla."""
from .Voice import ET, tag, digest, groups, classes, decoded, convert, val, field, equivalence, Counter
import json
from pathlib import Path
from copy import deepcopy
from .Routes import check_packed

def verify(root):
    scenes=groups()
    assert {p.relative_to(root).as_posix() for p in root.rglob('*') if 'Story' in p.parts and p.is_file()}==set(scenes)
    pub=next((root/'Public').glob('Fisherking_*'))
    strings={e.get('contentuid'):e.text for e in ET.parse(root.parent/'strings.xml').iter('content')}
    cls=ET.parse(pub/'ClassDescriptions/ClassDescriptions.lsx').find('.//node[@id="ClassDescription"]')
    assert val(cls.find('children/node[@id="Tags"]'),'Object')==tag and val(cls,'Name')=='FK_Fisherking'
    packed=pub/'Tags'/(tag+'.lsf')
    test=root.parent/'dialogue'/'packedTag.lsx'
    convert(packed,test)
    data=ET.parse(test).find('.//node[@id="Tags"]')
    assert val(data,'UUID')==tag and val(data,'Name')=='FISHERKING'
    assert strings[field(data,'DisplayName').get('handle')]=='Fisherking'
    assert {'Dialog','Class','Code'}<={val(n,'Name') for n in data.findall('.//node[@id="Category"]')}
    lookup=classes()
    manifest=json.loads((root.parent/'dialogue.json').read_text('utf-8'))
    assert {s['path'] for s in manifest['scenes']}==set(scenes)
    counts=Counter()
    generated=set()
    for s in manifest['scenes']:
        path=s['path']
        assert digest(root/path)==s['sha256']
        # Build.ps1 first proves these binaries identical to the ones unpacked.
        test=root.parent/'dialogue'/Path(path).stem/'test.lsx'
        graph=ET.parse(test).getroot()
        base=decoded(path)
        def nodes(t):return t.find(".//region[@id='dialog']/node/children/node[@id='nodes']/children")
        def index(t):return {val(n,'UUID'):n for n in nodes(t)}
        def menus(n):return n.findall("children/node[@id='children']/children")
        actual,original=index(graph),index(base)
        check_packed(actual,s['options'],lookup,tag,val)
        assert set(actual)-set(original)=={r['id'] for r in s['options']}
        assert len(nodes(graph))==len(nodes(base))+len(scenes[path])
        assert len(s['options'])==len(scenes[path])
        for r,expected in zip(s['options'],scenes[path],strict=True):
            assert all(r[k]==v for k,v in expected.items())
            new,old=r['id'],r['option']
            obj=actual[new]
            ref=original[old]
            assert new not in generated and r['line'] not in generated
            generated.update([new,r['line']])
            assert val(obj,'constructor') in ('TagQuestion','ActiveRoll')
            skill=val(obj,'Skill') or val(obj,'Ability')
            assert r['skill']==skill and bool(skill)==(r['choice']=='ActiveRoll')
            counts[skill or 'ordinary']+=1
            assert val(obj,'constructor')==r['choice']==val(ref,'constructor')
            # Every original parent must offer the class version next to its sibling.
            found=0
            for key,parent in actual.items():
                for menu in menus(parent):
                    for i,c in reversed(list(enumerate(menu))):
                        if val(c,'UUID')==new:
                            assert i+1<len(menu) and val(menu[i+1],'UUID')==old,(path,key,old,i, [val(q,'UUID') for q in menu])
                            menu.remove(c)
                            found+=1
            assert found==sum(val(c,'UUID')==old for n in original.values() for menu in menus(n) for c in menu)>0
            nodes(graph).remove(obj)
            # Restore just the allowed differences, then compare every field.
            field(obj,'UUID').set('value',old)
            [txt]=obj.findall(".//node[@id='TagText']")
            [before]=ref.findall(".//node[@id='TagText']")
            assert val(txt,'LineId')==r['line']!=val(before,'LineId')
            assert field(txt,'TagText').get('version')=='1'
            assert strings[field(txt,'TagText').get('handle')]==expected['text']
            for name in ('LineId','TagText'):
                field(txt,name).attrib=field(before,name).attrib.copy()
            check=obj.find("children/node[@id='checkflags']")
            [group]=[x for x in check.findall('children/node') if val(x,'type')=='Tag']
            [f]=[x for x in group.findall('children/node') if val(x,'UUID')==tag]
            assert val(f,'value')=='True' and val(f,'paramval')==val(obj,'speaker')
            if r['source']:
                field(f,'UUID').set('value',lookup[r['source']])
            else:
                check.find('children').remove(group)
                if not len(check.find('children')):check.remove(check.find('children'))
            equivalence(ref,obj,path)
        equivalence(base,graph,path)
    print('Dialogue verified. Original graph intact in',len(scenes),'scenes.',dict(counts))
    (root.parent/'verified-voice.json').write_text(json.dumps(dict(packageSha256=digest(root.parent/'Fisherking.pak'),counts=counts,**manifest),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
