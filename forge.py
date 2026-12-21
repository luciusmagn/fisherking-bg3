"""Fisherking native BG3 test build. Run with Build.ps1."""
from pathlib import Path
import xml.etree.ElementTree as ET
import uuid, itertools, re, sys
from Wardrobe import items as wardrobe
import Iconography
from PIL import Image, ImageOps

root = Path(sys.argv[1])
modid = 'a4d76e62-b18c-46c1-8bf2-54571171d449'
folder = 'Fisherking_'+modid
mod = root/'Mods'/folder
pub = root/'Public'/folder
engine = Path('Fisherking/engine')
loc = ET.Element('contentList')
def uid(k):
    return str(uuid.uuid5(uuid.UUID(modid),k))
translations={}
def tr(k,value):
    if value in translations:return translations[value]
    h='h'+uid(k).replace('-','g')
    translations[value]=h+';1'
    ET.SubElement(loc,'content',contentuid=h,version='1').text=value
    return h+';1'
def write(p, data):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(data,encoding='utf-8')
def xml(p,x):
    ET.indent(x)
    write(p,'<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(x,encoding='unicode'))
def attr(n,k,v,t='LSString'):
    ET.SubElement(n,'attribute',id=k,type=t,value=str(v))
def table(path,region,kind,rows):
    x=ET.fromstring(f'<save><version major="4" minor="7" revision="1" build="0"/><region id="{region}"><node id="root"><children/></node></region></save>')
    for row in rows:
        n=ET.SubElement(x.find('.//children'),'node',id=kind)
        for k,v in row.items():
            attr(n,k,v,'guid' if k.endswith('UUID') else 'int32' if isinstance(v,int) else 'FixedString' if k=='Name' else 'LSString')
    xml(pub/path,x)
meta=ET.fromstring('<save><version major="4" minor="7" revision="1" build="0"/><region id="Config"><node id="root"><children><node id="Dependencies"/><node id="ModuleInfo"/></children></node></region></save>')
info=meta.find(".//node[@id='ModuleInfo']")
for key,val in dict(Author='Fisherking project',Name='Fisherking',Description="James Ray’s Fisherking for levels 1–20. Five paths. Requires BG3 Script Extender.",Folder=folder,UUID=modid,Type='Add-on',MD5='',Version64=144115188075855873).items():
    attr(info,key,val,'int64' if key=='Version64' else 'FixedString' if key in ['Type','UUID'] else 'LSString')
attr(info,'NumPlayers',4,'uint8')
attr(info,'PublishHandle',0,'uint64')
for k in ('CharacterCreationLevelName','LobbyLevelName','MenuLevelName','StartupLevelName','PhotoBooth'):
    attr(info,k,'','FixedString')
ET.SubElement(ET.SubElement(ET.SubElement(info,'children'),'node',id='PublishVersion'),'attribute',id='Version64',type='int64',value='144255927717549775')
xml(mod/'meta.lsx',meta)
textures=ET.fromstring('<save><version major="4" minor="8" revision="0" build="10" lslib_meta="v1,bswap_guids,lsf_keys_adjacency"/><region id="config"><node id="config"><children><node id="entries"><children/></node></children></node></region></save>')
cl=ET.parse(engine/'ClassDescriptions/ClassDescriptions.lsx').getroot()
node=cl.find(".//node[@id='ClassDescription']")
cid=node.find("attribute[@id='UUID']").get('value')
tid=node.find("attribute[@id='ProgressionTableUUID']").get('value')
attr(node,'CharacterCreationPose','0f07ec6e-4ef0-434e-9a51-1353260ccff8','guid')
attr(node,'ClassEquipment','EQP_CC_FK_Ferryman','FixedString')
attr(node,'LearningStrategy',1,'uint8')
attr(node,'ClassHotbarColumns',8,'int32')
attr(node,'CommonHotbarColumns',6,'int32')
attr(node,'ItemsHotbarColumns',2,'int32')
for k,v in [('DisplayName','Fisherking'),('Description','Where you stand, your realm takes root. Choose a sovereign path. Use Hold Court to prepare your powers, move essence and bind veils. The May King uses Wisdom. Other paths use Charisma.')]:
    node.find(f"attribute[@id='{k}']").set('handle',tr('class'+k,v).split(';')[0])
xml(pub/'ClassDescriptions/ClassDescriptions.lsx',cl)
table('CharacterCreationPresets/AbilityDistributionPresets.lsx','AbilityDistributionPresets','AbilityDistributionPreset',
      [dict(ClassUUID=cid,UUID=uid('scores'),Charisma=15,Dexterity=15,Constitution=14,Wisdom=10,Intelligence=8,Strength=8)])
skills='Persuasion, Perception, Insight, Arcana, History, Deception, Intimidation'
table('Lists/SkillLists.lsx','SkillLists','SkillList',[dict(Name='Fisherking',Skills=skills,UUID=uid('skills'))])
table('DefaultValues/Skills.lsx','DefaultValues','DefaultValue',[dict(Add=skills.replace(', ',';'),TableUUID=tid,UUID=uid('default'),Level=1)])
table('DefaultValues/Abilities.lsx','DefaultValues','DefaultValue',[dict(Add='Charisma;Dexterity',SelectorId='AbilityBonus',TableUUID=tid,UUID=uid('bonus'),Level=1)])
gear='WPN_Quarterstaff ARM_Leather_Body ARM_Shoes WPN_LightCrossbow OBJ_Potion_Healing OBJ_Scroll_Revivify OBJ_Keychain OBJ_Bag_AlchemyPouch ARM_Camp_Body ARM_Camp_Shoes OBJ_Backpack_CampSupplies'
stats={}
def entry(id,kind,title,desc,icon,base='',**fields):
    assert id not in stats
    lines=[f'new entry "{id}"',f'type "{kind}Data"']
    if kind=='Spell': lines.append(f'data "SpellType" "{id.split("_")[0]}"')
    if kind=='Status': lines.append('data "StatusType" "BOOST"')
    if base: lines.append(f'using "{base}"')
    # Resolve after computing stat IDs so art changes preserve saved spell references.
    fields.update(DisplayName=tr(id,title),Description=tr(id+'.desc',desc),Icon=Iconography.resolve(id,title,icon))
    lines.extend(f'data "{k}" "{v}"' for k,v in fields.items())
    stats[id]='\n'.join(lines)+'\n'


import csv,json,math,hashlib,shutil
def catalog(name):
    with open('Fisherking/data/'+name+'.psv',encoding='utf-8-sig') as f:
        return list(csv.DictReader(f,delimiter='|'))
levels=catalog('levels')
veils=catalog('veils')
hexes=catalog('hexes')
for line in Path('extra.psv').read_text(encoding='utf-8-sig').splitlines():
    k,name,slot,tip=line.split('|')
    if slot.isdigit():hexes.append(dict(id=k,name=name,min=slot,tag='utility',effect=tip))
    else:veils.append(dict(id=k,name=name,slot=slot,base=tip))
import CourtText as copybook
paths=copybook.paths
for h in hexes:h['effect']=copybook.hex_text[h['id']]
def I(k):return 'FKI_'+k
def nodeadd(parent,kind,**fields):
    n=ET.SubElement(parent,'node',id=kind)
    for k,data in fields.items():
        v,t=data if isinstance(data,tuple) else (data,'LSString')
        if t=='loc':ET.SubElement(n,'attribute',id=k,type='TranslatedString',handle=v.split(';')[0],version='1')
        else:attr(n,k,v,t)
    return n
def region(doc,id,rootid='root'):
    return ET.SubElement(ET.SubElement(ET.SubElement(doc,'region',id=id),'node',id=rootid),'children')
def doc():return ET.fromstring('<save><version major="4" minor="7" revision="1" build="0"/></save>')
def dds(img,dest):
    dest.parent.mkdir(exist_ok=True,parents=True)
    img.save(dest,pixel_format='DXT5')
    assert Image.open(dest).size==img.size
def render():
    cover=Path('art/mod_publish_logo.png')
    with Image.open(cover) as image:
        assert image.format=='PNG' and image.size==(1280,720)
        image.verify()
    shutil.copyfile(cover,mod/'mod_publish_logo.png')
    crests={}
    for key in ['Fisherking',*paths]:
        im=Image.open('Crown.png' if key=='Fisherking' else 'art/'+key+'.png').convert('RGBA')
        crests['Path_'+key]=ImageOps.pad(im,(512,512),method=Image.Resampling.LANCZOS)
        for res,size in [('Assets',152),('AssetsLowRes',76)]:
            for sub in ('','hotbar'):
                path=mod/'GUI'/res/'ClassIcons'/sub/('FK_'+key+'.DDS')
                dds(ImageOps.pad(im,(size,size),method=Image.Resampling.LANCZOS),path)
                if res=='Assets':
                    obj=nodeadd(textures.find(".//node[@id='entries']/children"),'Object',MapKey=(path.relative_to(mod/'GUI').with_suffix('.png').as_posix(),'FixedString'))
                    nodeadd(ET.SubElement(obj,'children'),'entries',h=(size,'int16'),w=(size,'int16'),mipcount=(1,'int8'))
    xml(root.parent/'metadata.lsx',textures)
    for title,_ in wardrobe.all_designs.values():
        for piece in ('','Boots','Head'):
            crests['Kit_'+title+piece]=Image.open(wardrobe.art/(title+piece+'.png')).convert('RGBA')
    side=Iconography.SIDE
    atlas=Image.new('RGBA',(side,side))
    uv=doc()
    cells=region(uv,'IconUVList')
    info=region(uv,'TextureAtlasInfo')
    texture='Assets/Textures/Icons/FisherkingAtlas.dds'
    nodeadd(info,'TextureAtlasIconSize',Height=(64,'int32'),Width=(64,'int32'))
    nodeadd(info,'TextureAtlasPath',Path=(texture,'string'),UUID=(uid('atlas'),'FixedString'))
    nodeadd(info,'TextureAtlasTextureSize',Height=(side,'int32'),Width=(side,'int32'))
    sheets=Iconography.sheets()
    for i,keys in enumerate(sheets+[list(crests)]):
        if i<len(sheets):
            sheet=Image.open(f'art/Sheet{i+1}.png').convert('RGBA')
            assert sheet.size==(2048,2048) and sheet.getextrema()[3]==(0,255)
        for j,key in enumerate(keys):
            a,b=j%4*512,j//4*512
            cell=crests[key] if key in crests else sheet.crop((a,b,a+512,b+512))
            row,col=divmod(i*16+j,side//64)
            x,y=col*64,row*64
            assert y+64<=side
            atlas.paste(cell.resize((64,64),Image.Resampling.LANCZOS),(x,y))
            nodeadd(cells,'IconUV',MapKey=(I(key),'FixedString'),**{k:(v/side,'float') for k,v in zip(('U1','U2','V1','V2'),(x+.5,x+63.5,y+.5,y+63.5))})
            for sub,size in [('Tooltips/Icons',380),('ControllerUIIcons/skills_png',144)]:
                dds(cell.resize((size,size),Image.Resampling.LANCZOS),root/'Public/Game/GUI/Assets'/sub/(I(key)+'.DDS'))
    dds(atlas,pub/texture)
    xml(pub/'GUI/FisherkingAtlas.lsx',uv)
    bank=doc()
    bank.find('version').set('lslib_meta','v1,bswap_guids,lsf_keys_adjacency')
    nodeadd(region(bank,'TextureBank','TextureBank'),'Resource',ID=(uid('atlas'),'FixedString'),Name='FisherkingAtlas',SourceFile=f'Public/{folder}/{texture}',Template=('FisherkingAtlas','FixedString'),Streaming=('true','bool'),Type=(1,'int32'),SRGB=('false','bool'),Width=(side,'int32'),Height=(side,'int32'),Depth=(1,'int32'))
    xml(root.parent/'bank.lsx',bank)
def passive(k,name,tip,icon,boost='',hidden=False):
    entry(k,'Passive',name,tip,I(icon),Properties='IsHidden' if hidden else 'Highlighted',Boosts=boost)

persist='IgnoreResting;DisableOverhead'
def status(k,name,tip,icon,boost='',**fields):
    if k in stats:return k
    args=dict(StackId=k,StackType='Overwrite',Boosts=boost,StatusGroups='SG_RemoveOnRespec')
    if k in ('FK_ASSIGNED','FK_PASS'):args.update(StackType='Stack',StackId='')
    args.update(fields)
    entry(k,'Status',name,tip,I(icon),**args)
    return k
def unlock(ids,ability='Charisma'):
    return ';'.join('UnlockSpell('+i+',AddChildren,,,'+ability+')' for i in ids)
def apply(k,duration=1):return f'ApplyStatus({k},100,{duration})'
def selfapply(k,duration=1):return f'ApplyStatus(SELF,{k},100,{duration})'
def combine(*fs):return ';'.join(str(x) for x in fs if x)
def keyhash(value):return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()[:12]
def temp(n):
    k='FKT_HP'+str(n)
    return status(k,'Royal Favour',f'{n} temporary hit points.','patent',f'TemporaryHP({n})',StackId='TEMPORARY_HP',RemoveConditions='not HasTemporaryHP()')
def gate(k):return f"not HasStatus('{k}')"
def cond(*terms):return ' and '.join(x for x in terms if x)
def combatlock(k,name,rest):
    flags='IgnoreResting;' if rest=='turn' else ''
    return status('FKL_'+k,name,'This power is spent.','move',StatusPropertyFlags=flags+'DisableOverhead;DisablePortraitIndicator',TickType='StartTurn')
action='ActionPoint:1'
bonus='BonusActionPoint:1'
ally='Character() and Ally() and not Dead()'
party=ally+' and Player() and not Summon()'
other=party+' and not Self()'
living=party+" and not Tagged('UNDEAD') and not Tagged('CONSTRUCT')"
enemy='Character() and Enemy() and not Dead()'
voiced=gate('SILENCED')
both='Character() and not Dead()'
events={}
powers={}
loans={}
tips={}
previews={}
def spell(k,title,desc,icon,base='Target_Guidance',cost=action,props='',target=None,r=None,rest='',speak=False,flags='',req='',tag='',id=None,inherit=False,**kw):
    tp=base.split('_')[0]
    fields=dict(Level=0,MemoryCost=0,UseCosts=cost,Cooldown='',SpellStyleGroup='Class',DescriptionParams='',TooltipUpcastDescription='',TooltipUpcastDescriptionParams='',TooltipOnSave='',TooltipStatusApply='',SpellContainerID='',ContainerSpells='',Requirements='',RequirementConditions=cond(voiced if speak else '',req),TooltipDamageList='',SpellFlags='IgnoreSilence'+(';'+flags if flags else ''))
    if tp=='Shout':
        fields.update(SpellFlags=fields['SpellFlags']+';NoCameraMove',AIFlags='CanNotUse')
    if target!=None:fields['TargetConditions']=target
    if r!=None:fields['TargetRadius']=r
    if not inherit:fields.update(SpellProperties=costlock(fields,k,title,rest,props))
    elif rest:costlock(fields,k,title,rest,'')
    fields.update(kw)
    id=id or tp+'_FKX_'+k+'_'+keyhash([title,desc,icon,base,fields,tag])
    # Keep the original fingerprint of this order in existing saved spellbooks.
    if k=='mandate':desc=desc.replace('Command up to 1 foes.', 'Command one foe.')
    if id not in stats:entry(id,'Spell',title,desc,I(icon),base,**fields)
    detail=[cost.split(':')[0].replace('BonusActionPoint','Bonus action').replace('ReactionActionPoint','Reaction').replace('ActionPoint','Action') if cost else 'Free']
    if r:detail.append(str(r)+' m')
    if rest:detail.append({'short':'short rest','long':'long rest','turn':'once a turn'}[rest])
    tips[id]=title+'   /   '+'   /   '.join(detail)+'\n'+desc
    if tag or rest in ('short','long'):events[id]=[tag,rest,k]
    return id
def shout(k,title,desc,icon,**kw):return spell(k,title,desc,icon,'Shout_ActionSurge',**kw)
def hit(k,title,desc,icon,base,damage,dt,r,extra='',**kw):
    return spell(k,title,desc,icon,base,target=enemy,r=r,flags='IsHarmful'+(';IsMelee' if r<=2 else ''),SpellSuccess=combine(f'DealDamage({damage},{dt},Magical)',extra),SpellFail='',DamageType=dt,TooltipDamageList=f'DealDamage({damage},{dt})',**kw)
def save(k,title,desc,icon,ability,success,fail='',dc=0,r=12,base='Target_DissonantWhispers',target=enemy,**kw):
    return spell(k,title,desc,icon,base,target=target,r=r,SpellRoll=kw.pop('SpellRoll',f'not SavingThrow(Ability.{ability},SourceSpellDC()+{dc})'),SpellSuccess=success,SpellFail=fail,TooltipAttackSave=ability,DamageType='None',flags='IsHarmful',**kw)
def pulse(k,title,desc,icon,rad,ability,success,fail='',target=enemy,**kw):
    return save(k,title,desc,icon,ability,success,fail,base='Shout_ActionSurge',r=None,target=target,AreaRadius=math.ceil(rad),**kw)
def grant(key,ids,boost='',**kw):
    # The server looks up only precompiled effects. Bind spells to the correct casting stat.
    head=key.split(':')[0]
    source=next((v for v in veils+hexes if v['id']==head),None)
    if head=='hex':source=next(v for v in hexes if v['id']==key.split(':')[1])
    if source:label,tip,art=source['name'],source.get('base') or source['effect'],source['id']
    elif ids:
        label,_,tip=tips[ids[0]].partition('\n')
        label=label.split('   /')[0]
        art=re.search('data "Icon" "FKI_(.+?)"',stats[ids[0]])[1]
    else:label,tip,art='Essence','Invested in your court.','move'
    sig=keyhash([ids,boost,kw])
    if source and ids:
        # A non-Fisherking borrower has no court of their own. Route a borrowed
        # action back to this exact power, including linked targeting choices.
        eligible=loans.setdefault('FKV_'+sig+'W',{})
        for spell_id in ids:
            children=re.findall('data "ContainerSpells" "([^"]+)"',stats[spell_id])
            for child in [spell_id]+[c for group in children for c in group.split(';')]:
                if child in events: eligible[child]=events[child][2]
    for a in ('C','W') if ids else ('C',):
        effect='FKV_'+sig+a
        status(effect,label,tip,art,combine(boost,unlock(ids,'Wisdom' if a=='W' else 'Charisma')),StatusPropertyFlags=persist+';DisablePortraitIndicator;DisableCombatlog',**kw)
    powers[key]='FKV_'+sig+('?' if ids else 'C')
def link(k,title,desc,icon,base,variants,**kw):
    # Child factories receive the parent identifier for linked targeting.
    parent=base.split('_')[0]+'_FKX_'+k+'_'+keyhash([title,desc,variants[0],kw])
    if parent not in stats:
        ids=variants[1](parent)
        spell(k,title,desc,icon,base,flags='IsLinkedSpellContainer',ContainerSpells=';'.join(ids),id=parent,**kw)
    return parent


# A shared status keeps expenditure across all E values and cast modes.
def costlock(fields,k,title,rest,props):
    if not rest:return props
    if rest=='turn':
        fields['Cooldown']='OncePerTurn'
        sid=combatlock(k,title,rest)
        fields['RequirementConditions']=cond(fields.get('RequirementConditions'),gate(sid))
        return combine(props,'IF(Combat(context.Source)):'+selfapply(sid))
    sid=status('FKU_'+k,title,'Rest to use this again.','retry',StatusPropertyFlags='DisableOverhead;DisablePortraitIndicator',StatusGroups='')
    fields['RequirementConditions']=cond(fields.get('RequirementConditions'),gate(sid))
    return props
def tag(k,boost,icon,desc='',**kw):
    if not desc:
        desc={'Introduction':'A formal introduction improves your Persuasion checks.','Diplomatic Overture':'Move farther after disengaging.','Stay of Execution':'Temporary hit points protect you for one turn.',"Thurston's Bladewards":'The next blow you suffer deals less damage.','Enraptured':'You cannot take reactions while you hear the song.'}.get(k)
    if not desc:
        desc={'Chilled Footing':'Your walking speed is reduced by the ice.','Pack Bond':'Gain +1 Armour Class while near the veilweaver.','Confidence':'You cannot be frightened.' if 'Immunity' in boost else 'Advantage on Wisdom saves.','Cooling Water':'You resist fire damage.','Lamplighter':'A spectral lantern lights your way.','Mended Armour':'Your armour has been reinforced, increasing Armour Class.','Court Dress':'An illusory disguise improves your Deception checks.','Ride the Wind':'Your movement increases for one turn.','Royal Message':'Advantage on Wisdom and Intelligence saves.','Mindlink':'Advantage on Insight and Perception checks.'}.get(k)
        if not desc:
            desc={'song':'Immune to fear and charm.','cup':'You resist poison damage.','pest':'Attackers have disadvantage against you.'}.get(icon)
    return status('FKB_'+icon+'_'+keyhash([k,boost,desc,kw]),k,desc or k,icon,boost,**kw)
def aura(condition,sid):
    return f'TARGET:IF({condition}):ApplyStatus({sid},100,-1)'
def skill(s,v):return f'Skill({s},{v})'
def move(n):return f'ActionResource(Movement,{n:g},0)'
def dr(dt,n):return f'DamageReduction({dt},Flat,{n})'
def resist(dt):return f'Resistance({dt},Resistant)'
def deal(d,dt):return f'DealDamage({d},{dt},Magical)'
def strike(d,dt):return deal(d,dt),deal('('+d+')/2',dt)
def unlock_summon(k,name,icon,uuid,dur,desc,extra,**kw):
    return spell(k,name,desc,icon,'Target_FindFamiliar',props=f"GROUND:Summon({uuid},{dur},,,'FK_{k}',UNSUMMON_ABLE,SHADOWCURSE_SUMMON_CHECK,{extra})",target=f"CanStand('{uuid}') and not Character() and not Self()",r=9,**kw)
noreact='ActionResourceBlock(ReactionActionPoint)'
still='ActionResourceBlock(Movement)'
blindmark=status('FK_NOHIDE','Revealed','Cannot become invisible.','helm','StatusImmunity(INVISIBLE)',OnApplyFunctors='RemoveStatus(INVISIBLE)')
locked=status('FK_PRISON','Iron Bonds','Movement and reactions are blocked.','jail',still+';'+noreact)
rally=status('FK_RALLY','Rally','Gain speed and a better attack roll.','shout',move(3)+';RollBonus(Attack,1)')
status('FK_PAID','Essence moved','You have redistributed this turn.','move',TickType='StartTurn',OnApplyFunctors='UseActionResource(SELF,BonusActionPoint,1)',StatusPropertyFlags='DisableOverhead')
status('FK_SWAPPED','Royal Prerogative','You have swapped a veil.','prerog',OnApplyFunctors='UseActionResource(SELF,ActionPoint,1)')
for k in ('off','dismiss'):
    status('FK_FLAG_'+k,'Lowered Aura' if k=='off' else 'Household Dismissed',{'off':'Your aura is inactive.','dismiss':'Your household is dismissed.','loan':'A friend bears your verdant veil.','exempt':'The Warden permits free passage.'}.get(k,'A court effect is active.'),'jail' if k=='exempt' else 'shape',StatusPropertyFlags=persist)
status('FK_COVEN','Royal Coven','Veil and hex save difficulty increases by 1.','coven','SpellSaveDC(1)')
status('FK_SANCTION','Malefic Sanction','Can receive your chosen hex as a bonus action.','sanction')
status('FK_FAMILIAR','Leaf Spirit','This companion carries the May King’s magic.','leshy','Skill(Nature,1)')
status('FK_HOUND','Spectral Hound','Bound to the voice of its sovereign.','war','Resistance(Necrotic,Resistant)')
status('FK_RENOUNCE','Disoriented','No reactions or opportunity attacks.','interdict',noreact)
status('FK_CHARM','Enthralling Voice','Charmed by a sovereign voice.','charm','',StatusGroups='SG_Charmed;SG_RemoveOnRespec')
status('FK_MIEN','Divine Mien','Unable to act or move. Damage breaks the audience.','mien',still+';'+noreact+';ActionResourceBlock(ActionPoint);ActionResourceBlock(BonusActionPoint)')
status('FK_TORMENT','Enmity Unending','Cannot regain hit points.','enmity','BlockRegainHP(Living)')
def core():
    for t in range(1,5):
        def forms(parent):
            return [spell('lash'+el,'Lashing Elements · '+el,f'Deal {t}d8 {el.lower()} damage.','lash'+el,'Projectile_ChromaticOrb_'+el,target=enemy,r=18,flags='IsHarmful',SpellContainerID=parent,SpellSuccess=deal(f'{t}d8',el),TooltipDamageList=deal(f'{t}d8',el)) for el in ['Acid','Cold','Fire']]
        lasher=link('lash','Lashing Elements',f'Make a ranged spell attack for {t}d8 acid, cold or fire damage.','lash','Projectile_ChromaticOrb',(t,forms))
        grant(f'lash:{t}',[lasher])
    shout('open','Hold Court','Open your court. Shape veils after resting or move essence at any time. In combat, confirming a transfer costs a bonus action. Requires Script Extender.','open',cost='',id='Shout_FK_HoldCourt',tag='open')
    for key in ['off','dismiss']:
        for on in [True,False]:
            label=('Call Household' if on else 'Dismiss Household') if key=='dismiss' else ('Raise Aura' if on else 'Lower Aura')
            sid='FK_FLAG_'+key
            item=shout(key,label,'Toggle the court without refreshing spent powers.', ('staff' if on else 'standDown') if key=='dismiss' else 'land',cost='' if key=='dismiss' else bonus,props='RemoveStatus('+sid+')' if on else selfapply(sid,-1),req=f"HasStatus('{sid}')" if on else gate(sid),tag='toggle')
            grant('toggle:'+key+str(int(on)),[item])
    for n in range(1,25):temp(n)
core()
def veil_interrupt(k,e,b):
    """Offer the same limited power through the native Reactions menu."""
    near=lambda who,d: f'not DistanceToEntityGreaterThan({d},context.ObserverPosition,context.{who})'
    friend='Ally(context.Target,context.Observer) and not Self(context.Target,context.Observer)'
    spoken="not HasStatus('SILENCED',context.Observer)"
    context='OnPreDamage'
    key=k
    lock='FKU_'+k
    duration=-1
    if k=='wards':
        name='Thurston’s Bladewards'
        types=['Slashing','Piercing','Bludgeoning'][:1+e//3]
        who='Self(context.Target,context.Observer)'
        if b:who=f'({who} or ({friend} and {near("Target",6)}))'
        check=who+' and ('+' or '.join('context.HitDescription.MainDamageType == DamageType.'+dt for dt in types)+')'
        note=f'Reduce incoming {", ".join(types).lower()} damage by {2+e}.'+(' Protect yourself or an ally within 6 m.' if b else ' Protect yourself.')
        effect=f'AdjustRoll(OBSERVER_TARGET,-{2+e})'
        lock='FKL_wards'
        duration=1
    elif k=='stay':
        name='Stay of Execution'
        check=f'{spoken} and {friend} and {near("Target",9+e)}'
        note=f'Prevent 1d8 + {2*e} damage to another ally within {9+e} m.'+(' Also grant Death Ward for one turn.' if b else '')
        effect=f'AdjustRoll(OBSERVER_TARGET,-(1d8+{2*e}))'+(';ApplyStatus(OBSERVER_TARGET,DEATH_WARD,100,1)' if b else '')
    elif k=='eye':
        name='Eye of the Oracle'
        context='OnPostRoll'
        save_check=f'(HasInterruptedSavingThrow() and {friend} and {near("Target",12+e)} and IsFlatValueInterruptInteresting({4+e//2}))'
        attack_check=f'(HasInterruptedAttack() and not Self(context.Source,context.Observer) and Ally(context.Source,context.Observer) and {near("Source",12+e)} and IsFlatValueInterruptInteresting({4+e//2},context.Source))'
        check=f'({save_check} or {attack_check})' if b else save_check
        note=f'Add 1d4 + {e//2} to a companion’s saving throw'+(' or attack roll' if b else '')+f' within {12+e} m.'
        effect=f'AdjustRoll(1d4+{e//2})'
    elif k=='interdict' and b:
        name='Summary Prohibition'
        key='interdictB'
        lock='FKU_interdictB'
        context='OnPostRoll'
        check=f'{spoken} and HasInterruptedAttack() and Enemy(context.Source,context.Observer) and {friend} and {near("Source",12+e)} and IsFlatValueInterruptInteresting({1+e//2},context.Source)'
        note=f'Subtract {1+e//2} from an attack against an ally. The attacker loses reactions for one turn.'
        effect=f'AdjustRoll(OBSERVER_OBSERVER,-{1+e//2});ApplyStatus(OBSERVER_SOURCE,FK_RENOUNCE,100,1)'
    else:return '', ''
    note+=(' Once per turn.' if duration==1 else ' Shares its short rest use with the manual power.')
    condition=f"IsAbleToReact(context.Observer) and not AnyEntityIsItem() and not HasStatus('{lock}',context.Observer) and ({check})"
    id='Interrupt_FK_'+key+'_'+str(e)+'_'+str(int(b))
    if id not in stats:
        entry(id,'Interrupt',name,note,I(k),InterruptContext=context,InterruptContextScope='Nearby',
              Container='YesNoDecision',Conditions=condition,Cost='ReactionActionPoint:1',
              Properties=f'{effect};ApplyStatus(OBSERVER_OBSERVER,{lock},100,{duration})',
              InterruptDefaultValue='Ask;Enabled',EnableContext='OnStatusApplied;OnStatusRemoved')
    return 'UnlockInterrupt('+id+')','Reaction · '+note
def veil(v,e,t,b,slot):
    k,name=v['id'],v['name']
    h=e//2
    dc=int(e>=3)
    ids=[]; boosts=[]; p={}
    def add(*a):ids.extend(a)
    def buff(*q):boosts.extend(q)
    def boon(text,boost,turns,**kw):
        return spell(k,name,text,k,props=apply(tag(name,boost,k,text),turns),target=other,**kw)
    def deb(text,boost,turns=1):return apply(tag(name,boost,k,text),turns)
    def aoe(radius,sid,which=enemy):
        p.update(AuraRadius=math.ceil(radius),AuraStatuses=aura(which+f' and not DistanceToTargetGreaterThan({radius:g})',sid))
    def personal(boost,turns,desc,**kw):
        add(shout(k,name,desc,k,props=selfapply(tag(name,boost,k,desc),turns),**kw))
    def atk(base,d,dt,r=2,extra='',note='',**kw):
        add(hit(k,name+(' · '+note if note else ''),f'Deal {d.replace("SpellCastingAbilityModifier","casting modifier")} {dt.lower()} damage. '+v['base'].split('.')[0]+'.',k,base,d,dt,r,extra,**kw))
    def breath(dt,distance,dmg,shape='Cone'):
        add(spell(k,name+' · '+dt+' '+shape,f'Exhale {dmg} {dt.lower()} damage in a {distance} m {shape.lower()}. Dexterity saves halve damage.',k,'Zone_BurningHands',rest='short',flags='IsHarmful',Range=distance,Shape=shape,Angle=60 if shape=='Cone' else 0,SpellSuccess=deal(dmg,dt),SpellFail=deal('('+dmg+')/2',dt),SpellRoll=f'not SavingThrow(Ability.Dexterity,SourceSpellDC()+{dc})',DamageType=dt,TooltipDamageList=deal(dmg,dt)))
    if k=='annex':
        r=2+math.ceil(e/2);push=3 if e>=3 else 1.5
        add(spell(k,name,f'Claim a {r} m circle. Push enemies {push} m on a failed Strength save. Allies Disengage.'+(' Block enemy reactions.' if e>=6 else ''),k,'Target_Shatter',target='not Dead()',r=12,AreaRadius=r,AoEConditions=both,speak=True,SpellRoll=f'SpellAutoResolveOnAlly(Ability.Strength,SourceSpellDC()+{dc},true)',SpellSuccess=combine(f'IF(Enemy()):Force({push},TargetToEntity)', 'IF(Enemy()):'+apply('FK_RENOUNCE') if e>=6 else ''),SpellFail='',DamageType='None',TooltipAttackSave='Strength',props='IF(Ally()):ApplyStatus(DISENGAGE,100,1)'))
        if b:add(spell('border','Declare Border','Tangle the ground at the boundary for two turns.',k,'Target_Entangle',rest='short',r=12,AreaRadius=r,speak=True,inherit=True))
    elif k=='war':
        sid=status('FK_WAR'+str(e),name,f'Allied strikes add 1d4 + {e} force damage.','war')
        add(spell(k,name,f'Mark a quarry for two turns. The first allied weapon hit each round adds 1d4 + {e} force damage.'+(' Two attackers may trigger this.' if e>=4 else ''),k,'Target_Guidance',target=enemy,r=18,props=apply(sid,2),speak=True,flags='IsHarmful',tag='war'))
        if b:add(unlock_summon('hound','Call War Hound',k,'9beee5c9-279e-49d8-a4a8-18f9ee0b1519',3,'Call a wolf for three turns while a quarry is marked.','FK_HOUND',cost=bonus,rest='short',speak=True,req="HasStatus('FK_QUARRY')"))
    elif k=='interdict':
        effect=deb(f'Lose reactions and take −{1+h} on attacks.',noreact+f';RollBonus(Attack,{-1-h})')
        add(save(k,name,'Forbid reactions and hinder attacks. On a save, you Disengage.',k,'Wisdom',effect,selfapply('DISENGAGE'),dc,r=12+e,speak=True))
        if b:add(save('interdictB','Summary Prohibition','Give the same order as a bonus action.',k,'Wisdom',effect,dc=dc,r=12+e,speak=True,cost=bonus,rest='short'))
    elif k=='mandate':
        for mode in ['Halt','Approach']+(['Drop'] if b else []):
            count=1+e//3
            add(save(k,name+' · '+mode,f'Command up to {count} foes. Wisdom negates. The orders share a short rest charge.',k,'Wisdom',apply('DISARM' if mode=='Drop' else 'COMMAND_'+mode.upper()),dc=dc,base='Target_Command_'+mode,target=enemy+" and not Tagged('UNDEAD')",r=12+e,speak=True,rest='short',AmountOfTargets=count))
    elif k=='overture':
        add(spell(k,name,f'Disengage an ally and grant {1.5+e} m of movement. Aid Persuasion outside battle.',k,props=combine(apply('DISENGAGE'),apply(tag(name,move(1.5+e),k)),'IF(not Combat(context.Source)):'+apply(tag('Introduction',skill('Persuasion',1+dc),k),10)),target=other,r=12,speak=True))
        if b:add(shout('parley','Grand Parley','End fear and allow nearby allies to Disengage.',k,props='TARGET:RemoveStatus(FRIGHTENED);TARGET:ApplyStatus(DISENGAGE,100,1)',AreaRadius=9,target=other,rest='short',speak=True))
    elif k in ('stay','wards','eye','cinch'):
        if k=='cinch':
            d=f'{t+1}d6+{e}'
            add(save(k,name,'Punish an enemy caster with psychic backlash. Intelligence halves the damage.',k,'Intelligence',combine(deal(d,'Psychic'),apply('FK_RENOUNCE') if b else ''),deal('('+d+')/2','Psychic'),dc,r=12+e,rest='short',cost=bonus,target=enemy+" and HasStatus('FK_CAST')"))
        elif k=='wards':
            reduction=combine(*[dr(dt,2+e) for i,dt in enumerate(['Slashing','Piercing','Bludgeoning']) if e>=i*3])
            add(spell(k,name,f'Reduce incoming physical damage by {2+e} until hit or for one round. Extra types unlock at 3 and 6 essence.',k,props=apply(tag(name,reduction,k,RemoveEvents='OnDamage')),target=party if b else 'Self()',r=6 if b else 2,cost='ReactionActionPoint:1',rest='turn'))
        elif k=='stay':
            add(spell(k,name,f'Grant another party member 1d8 + {2*e} + your casting modifier temporary HP for one turn.'+(' Also grant Death Ward.' if b else ''),k,r=9+e,target=other,cost='ReactionActionPoint:1',props=combine(apply(tag(name,f'TemporaryHP(1d8+SpellCastingAbilityModifier+{2*e})',k,StackId='TEMPORARY_HP')),apply('DEATH_WARD',1) if b else ''),rest='short',speak=True))
        else:add(boon('Foretell the next round. Add a die to saves'+(' and attacks.' if b else '.'),f'RollBonus(SavingThrow,1d4+{h})'+(f';RollBonus(Attack,1d4+{h})' if b else ''),1,cost='ReactionActionPoint:1',r=12+e,rest='short'))
    elif k=='patent':
        add(spell(k,name,f'Commission an ally. Their next strike protects a nearby companion with {2+e} temporary HP.',k,target=other,r=12,cost=bonus,props=combine(apply(status('FK_PATENT'+str(e),name,'Your next hit protects an ally.',k),2),apply('DISENGAGE') if b else ''),tag='patent',speak=True))
    elif k=='song':
        song=tag(name,'StatusImmunity(FRIGHTENED);StatusImmunity(CHARMED)',k,OnApplyFunctors='RemoveStatus(FRIGHTENED);RemoveStatus(CHARMED)' if b else '')
        radius=4.5+e
        sid=tag(name,'',k,'Allies resist fear and charm. Foes lose reactions.',AuraRadius=math.ceil(radius),AuraStatuses=combine(aura(ally,song),aura(enemy,tag('Enraptured',combine(noreact,move(-3) if e>=3 else ''),k))),RemoveConditions="HasStatus('SILENCED')",RemoveEvents="OnStatusApplied")
        add(shout(k,name,'Sing for three turns. Allies are protected from fear and charm and nearby enemies lose reactions. Silence ends the song.',k,props=selfapply(sid,3),rest='short',flags='IsConcentration',speak=True))
    elif k=='spear':
        atk('Target_InflictWounds',f'{t}d10+SpellCastingAbilityModifier+{e}','Radiant',extra=apply('FK_SANCTION'),tag='melee')
        if b:atk('Projectile_FireBolt',f'{t}d10+{e}','Radiant',12,note='Hurl')
    elif k=='darts':
        atk('Projectile_FireBolt',f'{t}d8+{2*e}','Force',18)
        if b:atk('Projectile_FireBolt',f'{t}d8+{2*e}','Force',18,note='Split',AmountOfTargets=2,rest='short')
    elif k=='storm':
        for dt in ['Lightning']+(['Thunder'] if e>=3 else []):
            atk('Target_InflictWounds',f'{t}d8+{e}'+('+SpellCastingAbilityModifier' if b and slot=='Hands' else ''),dt,extra=combine(selfapply('DISENGAGE'),apply('FK_SANCTION')),note=dt,tag='melee')
        if b and slot=='Wrist':add(save(k,'Forked Storm','Leap to a second enemy with a bolt of lightning.',k,'Dexterity',*strike(f'{t}d6','Lightning'),r=3,rest='short',cost=bonus))
    elif k=='web':
        add(save(k,name,'Slow an enemy for a turn. Dexterity negates.',k,'Dexterity',deb('Movement reduced by 3 m.',move(-3)),dc=dc,r=12+e))
        add(spell(k,'Reel In','Draw an ally towards you.',k,props=f'Force(-{min(6,1.5+1.5*h)},OriginToEntity,Neutral,false,true)',target=other,r=12+e))
        if b and slot=='Hands':add(spell('swing','Silken Swing','Swing to a visible spot within 6 m.',k,'Target_MistyStep',cost=bonus,inherit=True,rest='short',r=6))
        if b and slot=='Wrist':add(save('snare','Cocoon','Enweb an enemy for a turn.',k,'Dexterity',apply('WEB'),rest='short',r=12+e))
    elif k=='boots':
        buff(move(1.5+e*.5))
        if b:
            add(shout(k,'Fleet Escape','Disengage as a bonus action.',k,cost=bonus,props=selfapply('DISENGAGE')),shout('sprint','Full Retreat','Dash and Disengage together.',k,cost=bonus,props=combine(selfapply('DASH'),selfapply('DISENGAGE')),rest='short'))
    elif k=='snow':
        buff('StatusImmunity(PRONE_ICE)')
        aoe(1.5+e*.5,tag('Chilled Footing',move(-3 if e>=4 else -1.5),k))
        if b:add(pulse(k,'Winter Pulse','Release a pulse of cold. Constitution halves damage.',k,1.5+.5*e,'Constitution',*strike(f'{t}d6+{e}','Cold'),rest='short'))
    elif k=='helm':
        buff(skill('Perception',1+h),skill('Insight',1+h),'Initiative(1)' if b else '')
        add(save(k,'Sentinel’s Watch','Prevent invisibility for two turns.',k,'Wisdom',apply(blindmark,2),r=12+e,cost=bonus,rest='short'))
    elif k=='gaze':
        shaken=deb('Take a penalty on attack rolls.',f'RollBonus(Attack,{-min(3,1+h)})')
        add(save(k,name,'Shake a visible enemy for one turn.',k,'Wisdom',shaken,dc=dc,r=12+e,target=enemy+" and not IsImmuneToStatus('FRIGHTENED')"))
        if b:add(save('fear','Terrifying Gaze','Frighten a foe or shake it on a save.',k,'Wisdom',apply('FRIGHTENED'),shaken,dc,r=12+e,rest='short'))
    elif k=='earth':
        d=f'{t+1}d6+{2*e}'
        add(save(k,name,'Break the ground in a 3 m circle. Dexterity halves damage.'+(' Spare allies.' if e>=3 else ''),k,'Dexterity',combine(deal(d,'Bludgeoning'),apply('PRONE') if b else ''),deal('('+d+')/2','Bludgeoning'),dc,base='Target_Shatter',target='not Dead()',r=15,AreaRadius=3,AoEConditions=enemy if e>=3 else both,props='GROUND:CreateSurface(3,2,Mud)',rest='short'))
    elif k=='brooch':
        buff(dr('Lightning',2+2*e))
        if e>=3:buff(dr('Thunder',2+2*e))
        if b and slot=='Shoulders':add(pulse(k,'Gale Reprisal','Drive adjacent enemies back 3 m.',k,3,'Strength','Force(3,OriginToEntity)',cost='ReactionActionPoint:1',rest='short'))
        if b and slot=='Neck':add(boon('Lend lightning protection for one turn.',dr('Lightning',2+2*e),1,cost='',rest='turn',r=6))
    elif k=='gorget':
        for dt in ('Acid','Cold','Fire'):
            breath(dt,9 if e>=4 else 6,f'{t+2}d6+{2*e}')
            if b and slot=='Neck':breath(dt,12,f'{t+2}d6+{2*e}+SpellCastingAbilityModifier','Line')
        if b and slot=='Shoulders':buff(resist('Fire'))
    elif k=='crown':
        add(spell(k,name,'Undermine a foe’s mental saves for one turn.',k,target=enemy,props=deb('Weaker mental saves.',combine(*[f'RollBonus(SavingThrow,{-1-dc},{a})' for a in ('Intelligence','Wisdom','Charisma')])),r=12+e,flags='IsHarmful'))
        if b:add(save('crush','Crush Defiance','Deal psychic damage and deny reactions on a failed save.',k,'Wisdom',combine(deal(f'{t}d6','Psychic'),apply('FK_RENOUNCE')),rest='short',r=12+e))
    elif k=='collar':
        add(boon('Improve a companion’s next attack.',f'RollBonus(Attack,{1+dc})',1,r=9+e,cost=bonus))
        if b:add(spell(k,'Urgent Instruction','Help an ally from a distance.',k,'Target_Help',inherit=True,r=9+e,rest='short'))
    elif k=='pendant':
        buff(skill('AnimalHandling',1+h))
        aoe(4.5+e,tag('Pack Bond','AC(1)',k),'Summon() and Ally()')
        if b:add(spell(k,'Trade Places','Exchange positions with your summon.',k,r=4.5+e,target='Summon() and Ally()',cost=bonus,rest='short',tag='exchange'))
    elif k=='girdle':
        buff('Advantage(SavingThrow,Strength)' if b else skill('Athletics',1))
        if b and slot=='Body':buff('StatusImmunity(PRONE)')
    elif k=='heart':
        buff(dr('Necrotic',2+2*e),'StatusImmunity(FRIGHTENED)' if e>=4 else 'Advantage(SavingThrow,Wisdom)')
        if b:add(spell(k,'Heart Still Beating','Survive the next lethal blow with 1 HP.',k,props=apply('DEATH_WARD',-1),target='Self()',rest='long',cost=''))
    elif k=='vest':
        buff(skill('Intimidation',1+h),skill('Persuasion',1+h))
        if b:add(shout(k,'Maharaja’s Rally','End fear and grant temporary HP to nearby allies.',k,props=f'TARGET:{apply(temp(13+e),10)};TARGET:RemoveStatus(FRIGHTENED)',target=other,AreaRadius=9,rest='long'))
    elif k=='shroud':
        aoe(3+e*.5,tag(name,'',k,'Bleeding creatures take necrotic damage.',TickType='StartTurn',TickFunctors=deal(f'1d4+{e}','Necrotic')),enemy+" and HasStatus('BLEEDING') and not Tagged('UNDEAD') and not Tagged('CONSTRUCT')")
        if b:add(pulse(k,'Rend','Rip nearby foes. Constitution halves damage and prevents bleeding.',k,3+e*.5,'Constitution',combine(deal('5d6','Necrotic'),apply('BLEEDING',2)),deal('5d6/2','Necrotic'),rest='short'))
    elif k=='robe':
        buff(skill('Stealth',1+h))
        if b:add(shout(k,'Forgotten Name','Turn invisible for two turns.',k,props=selfapply('INVISIBLE',2),rest='long'))
    else:
        extra_veil(k,name,e,t,b,slot,buff,add,atk,aoe,breath,boon,deb)
    key=f'{k}:{slot}:{t}:{e}:{int(b)}'

    passive=[]
    for part in combine(*boosts).split(';'):
        if not part:continue
        rule,raw=part[:-1].split('(',1)
        arg=raw.split(',')
        if rule=='Skill':line=f'+{arg[1]} {arg[0]}'
        elif rule=='DamageReduction':line=f'Reduce {arg[0].lower()} damage by {arg[2]}'
        elif rule=='Resistance':line=f'Resist {arg[0].lower()} damage'
        elif rule=='StatusImmunity':line='Immune to '+raw.replace('_',' ').lower()
        elif rule=='ActionResource':line=f'+{arg[1]} m movement'
        elif rule=='DarkvisionRangeMin':line=f'Darkvision {raw} m'
        elif rule=='Advantage':line='Advantage on '+arg[-1]+(' saves' if arg[0]=='SavingThrow' else ' checks')
        elif rule=='CriticalHit':line='Immune to critical hits'
        elif rule=='RollBonus':line=f'+{arg[1]} ranged weapon attacks'
        else:line=f'+{raw} {rule}'
        passive.append(line)
    special=dict(snow=f"Slow nearby foes within {1.5+e*.5:g} m.",pendant=f"Allied summons within {4.5+e:g} m gain +1 AC.",
      girdle=f"Gain {3+2*e} temporary HP when combat starts, once per short rest.",
      vest=f"When combat starts, a nearby ally gains {2+e} temporary HP once per short rest.",
      robe="Distant enemies have disadvantage against you at the start of combat.",
      spike=f"Deal {1+e} piercing damage to a nearby attacker once a round.",
      shroud=f"Bleeding foes within {3+e*.5:g} m suffer 1d4 + {e} necrotic damage.",
      confidence=f"Allies within {3+e} m "+("resist fear." if b else "have advantage on Wisdom saves."))
    if k in special:passive.append(special[k])
    reaction,note=veil_interrupt(k,e,b)
    if reaction:buff(reaction)
    previews[key]='\n\n'.join(filter(None,['  ·  '.join(passive),note]+[tips[i] for i in ids]))


    grant(key,ids,combine(*boosts),**p)

def extra_veil(k,name,e,t,b,slot,buff,add,atk,aoe,breath,boon,deb):
    m=1+e//2
    dc=int(e>=3)
    if k=='bard':buff(skill('Performance',m),'Advantage(SavingThrow,Constitution)' if b else skill('Persuasion',1))
    elif k=='snake':buff(dr('Piercing',m),resist('Poison'),'StatusImmunity(POISONED)' if b else '')
    elif k=='horse':
        buff(skill('AnimalHandling',m),move(m))
        if b:add(boon('Accelerate a companion for two turns.',move(3+m),2,r=9,cost=bonus,rest='short'))
    elif k=='lava':
        buff(dr('Fire',2+e*2),'StatusImmunity(BURNING)' if b else '')
        if b:add(spell(k,'Molten Step','Leap through heat.',k,'Target_MistyStep',r=6+e,rest='short',cost=bonus,inherit=True))
    elif k=='pest':
        buff(skill('Stealth',m))
        add(shout(k,name,'Hide your outline in a swarm. Foes have disadvantage on their attacks.',k,cost=bonus,props=selfapply(tag(name,'Disadvantage(AttackTarget)',k),1+int(b)),rest='short'))
    elif k=='tabi':
        buff(skill('Acrobatics',m),skill('Stealth',m))
        if b:add(shout(k,'Stalker’s Flight','Disengage in a blur.',k,cost=bonus,props=selfapply('DISENGAGE')))
    elif k=='taur':
        buff(skill('Athletics',m),'Advantage(SavingThrow,Strength)')
        if b:add(pulse(k,'Stampede','Push close foes away.',k,2,'Strength',f'Force({3+e},OriginToEntity)',rest='short',cost=bonus))
    elif k=='horn':atk('Target_InflictWounds',f'{t}d8+{e}','Piercing',extra=combine(apply('PRONE') if b else '',apply('FK_SANCTION')),tag='melee')
    elif k=='bangle':add(pulse(k,name,'Charm nearby enemies until harmed. Wisdom negates.',k,3+e,'Wisdom',apply('CHARMED',1+int(b)),rest='short',dc=dc))
    elif k=='cannon':atk('Projectile_FireBolt',f'{t}d10+{2*e}','Piercing',18+e,extra=deb('Exposed','AC(-1)') if b else '')
    elif k=='tentacle':atk('Target_InflictWounds',f'{t}d8+{e}','Psychic',3,extra=combine(deb('Weakened will.',f'RollBonus(SavingThrow,{-m},Charisma)',2 if b else 1),apply('FK_SANCTION')),tag='melee')
    elif k=='mantle':breath('Psychic',9 if b else 6,f'{t+2}d6+{2*e}')
    elif k=='spike':
        buff(skill('Athletics',m))
        if b:buff('StatusImmunity(ENSNARED)')
    elif k=='vorpal':
        buff(dr('Slashing',m),'CriticalHit(AttackTarget,Success,Never)' if b else 'AC(1)')
    elif k in ('brass','frost'):
        dt='Fire' if k=='brass' else 'Cold'
        atk('Projectile_FireBolt' if k=='brass' else 'Projectile_RayOfFrost',f'{t}d8+{2*e}',dt,18)
        if b:buff(resist(dt))
    elif k=='dream':
        buff(skill('Arcana',m),skill('History',m),skill('Religion',m))
        if b:buff('StatusImmunity(SLEEP)')
    elif k=='hawk':buff('DarkvisionRangeMin(24)',skill('Perception',m),'RollBonus(RangedWeaponAttack,1)' if b else '')
    elif k=='wealth':
        buff(skill('Deception',m),skill('Insight',m))
        if b:buff('Advantage(Skill,Persuasion)')
    elif k=='confidence':
        buff(skill('Persuasion',m))
        aoe(3+e,tag('Confidence','StatusImmunity(FRIGHTENED)' if b else 'Advantage(SavingThrow,Wisdom)',k),ally)
    else:raise KeyError(k)

# Hex variants share target marks regardless of investment or bind.
status('FK_QUARRY','Living Quarry','Your war hound can answer your call.','war')
status('FK_CAST','Exposed Spellweaver','Vulnerable to backlash.','cinch')
status('FK_WARD','Ward','+2 Armour Class until hit.','ward','AC(2)',RemoveEvents='OnDamage')
status('FK_WARD_M','Ward','+2 Armour Class and reduce the first hit.','ward','AC(2);DamageReduction(All,Flat,1d8)',RemoveEvents='OnDamage')
status('FK_BLEST','Fortune','Advantage on attacks and saves.','fortune','Advantage(AttackRoll);Advantage(AllSavingThrows)')
status('FK_JINX','Misfortune','Disadvantage on attacks.','misfortune','Disadvantage(AttackRoll)')
status('FK_RETRY','Second Petition','Repeat one hex on this creature.','retry')
status('FK_FLIGHT','Royal Flight','Fly for three turns.','flight','UnlockSpell(Projectile_Fly)')
status('FK_AEGIS','Castle','Gain +2 AC against ranged attacks.','castle','IF(DistanceToTargetGreaterThan(3)):AC(2)')
status('FK_ROAD','King’s Road','You can travel between the endpoints.','roads',unlock([shout('transit','Travel the Road','Move to the opposite end of the road.','transit',tag='transit',cost='')]))
status('FK_RETURN','Audience','Return to the position you left.','court',unlock([shout('return','Return from Court','Resume your former position.','court',tag='return',cost='')]))
marks={'evil':'FK_HEXED','slumber':'FK_DREAM','heal':'FK_RESTORED','misfortune':'FK_LUCKLESS','fortune':'FK_LUCKY','ward':'FK_WARDED'}
for k,mark in marks.items():
    label={'evil':'Under the Eye','slumber':'Dreamer','heal':'Royal Mercy'}.get(k,'Royal Seal · '+k.title())
    status(mark,label,'This Fisherking has already used this hex on you today.',k,StackId='',StackType='Stack',StatusGroups='',StatusPropertyFlags='DisableOverhead')
def hexpower(v,t,e,b,mode='normal',reach=False):
    k=v['id']; name=v['name']
    dc=int(e>=2)+int(e>=6)
    mid=b=='middle'
    high=b=='high'
    low=b=='low' and k in marks
    cost=bonus if mode=='sanction' else action
    title=('Sanction · ' if mode=='sanction' else 'Peerless · ' if b!='none' else '')+name
    ids=[];boost=''
    def add(*a):ids.extend(a)
    def hexsave(key,title,note,ability,yes,no='',**kw):
        if high:kw['SpellRoll']=f'not SavingThrow(Ability.{ability},SourceSpellDC()+{dc},false,true)'
        return save(key,title,note,kw.pop('art',k),ability,yes,no,dc,**kw)
    if k in marks:
        mark=marks[k]
        who={'heal':living,'ward':other,'fortune':party}.get(k,enemy)
        test=f"not HasStatus('{mark}',context.Target,context.Source)"
        if low:test=f"({test} or HasStatus('FK_RETRY',context.Target,context.Source))"
        if mode=='sanction':test+=" and HasStatus('FK_SANCTION',context.Target,context.Source)"
        if k=='slumber':test+=" and not HasStatus('SG_Unconscious') and not Tagged('UNDEAD') and not IsImmuneToStatus('SLEEP')"
        conditions=cond(who,test)
        hp=2*e*(2 if high else 1)
        markp=combine(apply(mark,-1),apply(temp(hp),-1) if hp and v['tag']=='friend' else '','RemoveStatus(FK_RETRY)' if low else '')
        distance=18 if t==4 else 15 if reach or t>=3 else 12
        kw=dict(cost=cost,target=conditions,r=distance,tag='hex:'+k)
        if k=='evil':
            def evilforms(parent):
                children=[]
                for opt,stat in [('Armour Class','AC(-#)'),('Attack Rolls','RollBonus(Attack,-#)')]:
                    def penalty(n,d):
                        sid=tag('Evil Eye',stat.replace('#',str(n)),k,f'−{n} to {opt}.')
                        return apply(sid,d)
                    children.append(hexsave(k,title+' · '+opt,f'−2 to {opt} for {2+mid} turns. A successful save reduces this to −1 for one turn.','Wisdom',penalty(2,2+mid),penalty(1,1),art='eyeGuard' if opt=='Armour Class' else 'eyeStrike',SpellContainerID=parent,props=markp,**kw))
                return children
            add(link(k,title,'Weaken attacks or armour once per target each long rest.',k,'Target_DissonantWhispers',([t,e,b,mode,distance],evilforms),target=conditions,r=distance,cost=cost,SpellRoll='',SpellSuccess='',SpellFail=''))
        if k in ('misfortune','slumber'):
            add(hexsave(k,title,'Sleep for one turn. Damage wakes the target.' if k=='slumber' else 'Disadvantage on attacks for up to two turns. Wisdom negates.','Wisdom',apply('SLEEP',1) if k=='slumber' else apply('FK_JINX',2),props=markp,**kw))
        if k in ('fortune','ward','heal'):
            if k=='heal':
                kw['r']=9 if mode=='remote' else 1.5
                hpstr=f'RegainHitPoints({t+mid}d8+SpellCastingAbilityModifier)'
                add(spell(k,title,'Restore hit points to a living party member.'+(f' Grant {hp} temporary HP.' if hp else ''),k,'Target_CureWounds',props=combine(hpstr,markp),TooltipDamageList=hpstr,**kw))
            else:
                add(spell(k,title,'Give advantage on attacks and saves.' if k=='fortune' else 'Gain +2 AC until hit, for up to three turns.',k,props=combine(markp,apply('FK_BLEST',2) if k=='fortune' else apply('FK_WARD_M' if mid else 'FK_WARD',3)),**kw))
        if low and mode=='normal':
            add(spell('retry','Second Petition · '+name,'Burn one free essence to retry this hex on a marked target.', 'retry',target=who+f" and HasStatus('{mark}',context.Target,context.Source)",r=12,cost='',tag='retry',props=apply('FK_RETRY',1),rest='long',req="HasStatus('FK_RESERVE')"))
    elif k=='prerog':
        add(shout(k,'Royal Prerogative','Open the court to exchange one veil in the same slot. Confirm once per long rest.',k,cost='',tag='swap'))
    elif k=='flight':
        add(shout(k,'Feather Fall','Descend safely for ten turns.',k,cost=bonus,props=selfapply('FEATHER_FALL',10)))
        if t>=2:add(shout(k,name,'Fly for three turns with concentration.',k,cost=bonus,props=selfapply('FLY',3),rest='short',flags='IsConcentration'))
    elif k=='cup':
        add(spell(k,'King’s Cup · Cure','Cure poison and restore hit points.',k,target=living,props='RemoveStatus(POISONED);RegainHitPoints(1d6+SpellCastingAbilityModifier)',rest='short'))
        add(spell(k,'King’s Cup · Fortify','Resist poison and gain temporary hit points.',k,target=living,props=combine(apply(temp(2*t),10),apply(tag(name,resist('Poison'),k),10)),rest='short'))
    elif k=='cackle':
        add(shout(k,name,'Extend your Evil Eye, Ward and Misfortune effects in range by one turn, once per application.',k,cost=bonus,tag='cackle',speak=True))
    elif k in ('sanction','will','servant'):
        return
    elif k=='coven':
        add(spell(k,name,'Raise a fellow sovereign’s save DC by one for one turn.',k,target=other+" and HasPassive('FK_Rank_01')",r=9,props=apply('FK_COVEN')))
    elif k=='castle':
        add(spell(k,name,'Place a protective court for three rounds. Allies within 4.5 m gain ranged defence and 12 temporary HP on first entry.',k,'Target_Shatter',target='not Dead()',r=12,AreaRadius=5,AoEConditions=party,SpellRoll='',SpellSuccess='',SpellFail='',rest='long',tag='castle',flags='IsConcentration',props=selfapply('FK_CASTLE',3)))
    elif k=='roads':
        add(spell(k,name,'Mark a visible destination. Nearby party members may cross once each during the next two turns.',k,'Target_MistyStep',target="CanStand('') and not Character() and not Self()",r=18,cost=bonus,rest='short',tag='roads',props=selfapply('FK_ROAD_OWNER',2)))
    elif k=='court':
        add(spell(k,name,'Bring a companion to your side. They can return to their starting point.',k,target=other,r=18+e,rest='short',props=combine(apply('FK_RETURN',2 if mid else 1),apply(temp(2*e*(2 if high else 1)),-1) if e else ''),tag='court'))
    elif k=='agony':
        pain=tag(name,noreact,k,'Take psychic damage next turn.',TickType='StartTurn',TickFunctors=deal(f'{2+mid}d8','Psychic'))
        add(hexsave(k,title,'Deal 4d8 psychic damage and inflict lingering agony. Constitution halves the strike and negates agony.','Constitution',combine(deal('4d8','Psychic'),apply(pain,1)),deal('4d8/2','Psychic'),r=15,rest='short'))
    elif k=='dominion':
        add(shout(k,name,'Arm the border. Burn free essence and a reaction to hex enemies who cross your boundary.',k,cost='',props=selfapply('FK_DOMINION',-1),tag='dominion'))
    elif k=='mien':
        add(pulse(k,name,'Arrest nearby foes for two turns. Damaging one ends the entire audience.',k,12,'Wisdom',apply('FK_MIEN',2),rest='long'))
    elif k=='legacy':
        add(spell(k,name,'Call a sentinel to defend a fallen ally for three rounds.',k,'Target_GuardianOfFaith',r=9,props="GROUND:Summon(d243badc-a763-4d9e-8037-2da9c3e39d5e,3,Projectile_AiHelper_Summon_Strong,,'FK_Legacy',GUARDIAN_OF_FAITH_AURA,SHADOWCURSE_SUMMON_CHECK)",target="CanStand('d243badc-a763-4d9e-8037-2da9c3e39d5e') and not Character()",cost='ReactionActionPoint:1',rest='long',req="HasStatus('FK_FALL')",tag='legacy'))
    elif k=='enmity':
        add(spell(k,name,'Curse a 6 m circle for three rounds. Foes starting a turn here suffer necrotic damage.',k,'Target_Shatter',target='not Dead()',AreaRadius=6,r=12,AoEConditions=enemy,SpellRoll='',SpellSuccess='',SpellFail='',rest='long',tag='enmity',props=selfapply('FK_ENMITY',3)))
    else:raise KeyError(k)
    grant(f'hex:{k}:{t}:{e}:{b}:{mode}'+(':reach' if reach else ''),ids,boost)


offices={'Cupbearer':'douse','Lamplighter':'lamp','Valet':'valet','Groom':'groom','Mouthpiece':'page'}
def steward():
    # Keep the household's elven regalia and portrait. Supply an independent
    # summon stat block, actions, and a distinct name in the party sidebar.
    x=doc()
    x.find('version').set('lslib_meta','v1,bswap_guids,lsf_adjacency')
    base=json.loads(Path('retainers.json').read_text(encoding='utf-8-sig'))['forms']['ELF']['FEMALE']
    nodeadd(region(x,'Templates','Templates'),'GameObjects',
        MapKey=(uid('steward'),'FixedString'),Type=('character','FixedString'),
        Name='FK_Royal_Attendant',ParentTemplateId=(base,'FixedString'),
        DisplayName=(tr('Steward.Title','Royal Attendant'),'loc'),
        Stats=('FK_Royal_Attendant','FixedString'),SpellSet=('FK_AttendantActions','FixedString'),
        # The illusion parent forces death on expiry. A party summon needs
        # ordinary dismissal and the same departure effect as a familiar.
        ForceLifetimeDeath=('False','bool'),
        DeathEffect=('bc26118a-6fab-4aee-a576-d90b96b25775','guid'),
        IsLootable=('False','bool'),IsEquipmentLootable=('False','bool'),
        CanFight=('True','bool'),IsInspector=('False','bool'),LevelName=('','FixedString'))
    xml(root.parent/'steward.lsx',x)
    write(pub/'Stats/Generated/Data/Attendant.txt','''new entry "FK_Royal_Attendant"
type "Character"
using "_Summons"
data "Vitality" "6"
data "Strength" "10"
data "XPReward" "40806669-8c6b-4068-8bc4-07e4981bb020"
data "GameSize" "Medium"
data "Passives" "DarknessRules"
data "ActionResources" "ActionPoint:1;BonusActionPoint:1;Movement:9"
data "DifficultyStatuses" ""
''')
    write(pub/'Stats/Generated/SpellSet.txt','''new spellset "FK_AttendantActions"
add spell "Target_Help"
add spell "Projectile_Jump"
add spell "Shout_Dash"
add spell "Shout_Disengage"
add spell "Throw_Throw"
''')

def realm():
    steward()
    status('FK_SPIRIT_RECALL','Recalled to Court','The spirit returns to the royal household.','steward',OnApplyFunctors='Unsummon()',StatusPropertyFlags='DisableOverhead;DisableCombatlog')
    status('FK_PROCESSION','Royal Procession','Your attendants have taken visible form. Entering battle disperses the procession.','procession',StatusPropertyFlags='DisableOverhead')
    status('FK_RETAINER','Royal Attendant','A spectral member of the royal household.','procession','ActionResourceBlock(ActionPoint);ActionResourceBlock(BonusActionPoint);ActionResourceBlock(ReactionActionPoint)',StatusEffect='d798b3cf-15ab-4911-9884-82799e6fd3ef',StatusPropertyFlags='DisableOverhead;DisableCombatlog;IgnoreResting')
    grant('procession',[shout('procession','Royal Procession','Display your household outside combat for ten turns. Call again to disperse them. Your attendants continue to take orders while unseen.','procession',tag='procession',cost='',Requirements='!Combat')])
    for k,n,art,tip in [
        ('RESERVE','Free Essence','move','Uninvested essence is available to burn.'),
        ('DOMINION','Spiritual Dominion','dominion','Your border is armed. A passing foe can trigger a hex at the cost of essence and a reaction.'),
        ('FALL','Legacy','legacy','An ally has fallen in your territory. You can call a guardian.'),
        ('ROAD_OWNER','Builder of Roads','roads','Your party can travel between the ends of your road.'),
        ('CASTLE','Castle','castle','You maintain a sanctuary. Companions within 4.5 m are protected against distant attacks.'),
        ('ENMITY','Enmity Unending','enmity','Enemies who begin a turn inside the cursed ground suffer necrotic damage.'),
        ('ASSIGNED','Royal Attendant','staff','A member of the royal household stands ready to serve you.'),
        ('INSPIRE','Free Redistribution','shout','Your next transfer this turn costs no bonus action.'),
        ('PASS','Safe Passage','jail','The Warden permits you to pass freely through the containment field.')]:
        status('FK_'+k,n,tip,art,StatusPropertyFlags='DisableOverhead;DisablePortraitIndicator' if k in ('RESERVE','ASSIGNED') else 'DisableOverhead')
    for f in (1,5,9,13,17):
        for e in range(8):
            rad=(4.5 if f<9 else 6 if f<17 else 9)+1.5*((e+1)//2)
            step=(1.5 if f<5 else 3 if f<13 else 4.5)+(1.5 if e>=2 else 0)
            n=1+int(f>=5)+int(f>=13)+e//2
            for mode in ('Flourish','Suffer','Containment'):
                for stat in (['Dexterity','Wisdom','Constitution'] if mode!='Containment' else ['Dexterity']):
                    icon='land' if mode!='Containment' else 'jail'
                    if mode=='Containment':
                        who=both+" and not Self() and not HasStatus('FK_PASS',context.Target,context.Source)"
                        q=1+int(f>=5)+int(f>=13)+e//2
                        boost=combine(move(-min(6,step)),f'RollBonus(RangedWeaponAttack,{-q})')
                        text=f'Reduce movement and impose −{q} on ranged weapon attacks. Safe Passage exempts allies.'
                    else:
                        good=mode=='Flourish'
                        who=ally+' and not Self()' if good else enemy
                        sign=1 if good else -1
                        boost=combine(move(step*sign),f'RollBonus(SavingThrow,{sign*n},{stat})',('Advantage(Skill,Acrobatics)' if good else 'Disadvantage(Skill,Acrobatics);Disadvantage(Skill,Athletics)') if e>=6 else '')
                        text=f'{n*sign:+} on {stat} saves and {step*sign:+g} m movement.'
                    label={'Flourish':'My People Will Flourish','Suffer':'My Enemies Will Suffer','Containment':'Containment Field'}[mode]
                    sid=tag(label,boost,icon,text,StackId='FK_TERRITORY')
                    k=f'area:{f}:{e}:{mode}:{stat}'
                    powers[k]=status('FK_AURA_'+keyhash(k),label,f'{rad:g} m radius. '+text,icon,AuraRadius=math.ceil(rad),AuraStatuses=aura(who+f' and not DistanceToTargetGreaterThan({rad:g})',sid),StatusPropertyFlags=persist,StackId='FK_LAND')
    for e in range(8):
        for s in ('Persuasion','Deception','Intimidation'):
            sid=tag('Regal Presence','Advantage(Skill,'+s+')','regal','Advantage on '+s+' checks.')
            grant(f'regal:{s}:{e}',[shout('regal','Regal Presence','Burn one free essence to gain advantage on '+s+' for ten turns.','regal',cost='',Requirements='!Combat',props=selfapply(sid,10),tag='burn',rest='short',req="HasStatus('FK_RESERVE')")],skill(s,1+e//2))
        service=f'A spirit of the royal household. Strength {10+2*e}. Can Help allies and throw objects.'
        spirit=status('FK_STEWARD_'+str(e),'Royal Attendant',service,'steward',f'Ability(Strength,{2*e})' if e else '',StatusEffect='d798b3cf-15ab-4911-9884-82799e6fd3ef')
        grant('staff:'+str(e),[unlock_summon('steward','Manifest Attendant','steward',uid('steward'),10,f'Call a spectral retainer to your side for 10 turns. Direct her to Help allies or throw objects. Strength {10+2*e}.',spirit,cost='',rest='short')])
        # A separate summon group keeps each portrait controllable. Only the
        # next unused seat appears in Common. The first retains its saved ID.
        for seat in range(2,18):
            name=f'Manifest Attendant · {seat}'
            tip=f'Call another retainer for 10 turns. Strength {10+2*e}. Each attendant can serve once per short rest.'
            grant(f'staff:{e}:{seat}',[unlock_summon('steward'+str(seat),name,'steward',uid('steward'),10,tip,spirit,cost='',rest='short')])
        for office,k in offices.items():
            kw=dict(target=party,cost='',r=15,rest='turn')
            kw['target']+=" and HasStatus('FK_ASSIGNED',context.Target,context.Source)"
            ids=[]
            if k=='douse':
                ids.append(spell('rain','Cupbearer · Pour Water','Fill a 2 m circle with water. Creatures inside become Wet for two turns.','rain','Target_CreateWater',r=6+e,AreaRadius=2,props='ApplyStatus(WET,100,2);GROUND:CreateSurface(2,0,Water)',rest='turn',cost=bonus))
                kw['target']+=" and (HasStatus('BURNING') or HasStatus('ACID'))" if e>=2 else " and HasStatus('BURNING')"
                ids.append(spell(k,'Cupbearer · Douse','Quench Burning. At 2 essence also wash off Acid. At 4 grant fire resistance.',k,props=combine('RemoveStatus(BURNING)','RemoveStatus(ACID)' if e>=2 else '',apply(tag('Cooling Water',resist('Fire'),k)) if e>=4 else ''),**kw))
            elif k=='lamp':
                ids.append(spell('lights','Lamplighter · Dancing Lights','Set a light to hover over a point for ten turns.','lights','Target_DancingLights',r=12+e,inherit=True,rest='short',cost='',flags='IsConcentration'))
                light=tag('Lamplighter',f'GameplayLight({6 if e>=2 else 3},false,0.1)',k,StatusEffect='9e863d8f-a1f5-4f68-88ca-ddb56828c8d8')
                ids.append(spell(k,'Lamplighter · Lantern','Carry a spectral lantern until the household is dismissed or the light is recalled.',k,props=apply(light,-1),tag='light',**kw))
                if e>=4:ids.append(pulse('flare','Lamplighter · Flare','Expose creatures in a flash of light.',k,6,'Dexterity',apply(blindmark),cost='',rest='short'))
            elif k=='valet':
                ids.append(spell('mend','Valet · Mend Armour','Reinforce a charge’s armour for three turns. Gain +1 AC, or +2 at four essence.','mend',props=apply(tag('Mended Armour','AC('+str(1+int(e>=4))+')',k),3),target=kw['target'],r=15,cost='',rest='short'))
                ids.append(spell(k,'Valet · Court Dress','Give your charge an illusory court disguise and a social advantage.',k,props=combine(apply(tag('Court Dress',skill('Deception',2 if e>=4 else 1),k),10),apply('DISGUISE_SELF_HUMAN_MALE',10)),Requirements='!Combat',**kw))
            elif k=='groom':ids.append(spell(k,'Groom · Ride the Wind','Speed your charge along the road.',k,props=apply(tag('Ride the Wind',move(3+e*.5),k),1),**kw))
            else:ids.append(spell(k,'King’s Mouthpiece','Send word to your charge. Advantage on their next round of mental saves.',k,props=apply(tag('Royal Message','Advantage(SavingThrow,Wisdom);Advantage(SavingThrow,Intelligence)',k),1),**kw))
            if k=='groom':ids.append(spell('stride','Groom · Road Blessing','Give a charge 3 m extra movement until a long rest.','stride','Target_Longstrider',target=kw['target'],r=15,props=apply('LONGSTRIDER',-1),cost='',Requirements='!Combat',rest='short'))
            if k=='page':ids.append(spell('mindlink','King’s Mouthpiece · Mindlink','For ten turns, give a charge advantage on Insight and Perception.','mindlink',target=kw['target'],r=15,props=apply(tag('Mindlink','Advantage(Skill,Insight);Advantage(Skill,Perception)',k),10),cost='',rest='short'))
            grant(f'office:{office}:{e}',ids)
    grant('feast',[shout('feast','Royal Feast','Fortify nearby companions for the day with Heroes’ Feast.','feast',target=party,AreaRadius=9,props='TARGET:ApplyStatus(HEROES_FEAST,100,-1)',rest='long',Requirements='!Combat')])
    grant('may',[unlock_summon('leshy','Leaf Spirit','leshy','4521a4d1-0940-41de-b4c2-0314b8c8f32d','Permanent','Call a woodland spirit in the shape of a tiny frog. It can convey your healing.','FK_FAMILIAR',rest='short'),spell('mulch','Fertile Mulch','Feed your familiar and restore 2d6 HP.','leshy',target="Ally() and Summon()",r=6,props='RegainHitPoints(2d6)',rest='long')])
    grant('share',[spell('share','Lend Verdant Veil','Lend a prepared veil or shaped hex to an adjacent companion. Its powers work within your land and share your remaining uses.','share',target=other,tag='share',r=1.5)])
    grant('reclaim',[shout('reclaim','Reclaim Verdant Veil','Return the shared veil to yourself.','reclaim',cost=bonus,tag='reclaim')])
    grant('warden',[spell('secure','Secure','Bar a door or chest with an arcane lock.','secure','Target_ArcaneLock',r=6,inherit=True,rest='short'),spell('pass','Safe Passage','Exempt an ally from your containment field. Assign up to your Charisma modifier.','jail',target=other,r=12,cost='',tag='pass')])
    grant('signet',[save('signet','Warden’s Signet','Burn one free essence. Shackle a creature for two turns.','signet','Dexterity',apply(locked,2),rest='long',tag='burn',req="HasStatus('FK_RESERVE')")])
    grant('guards',[spell('guards','Guards and Wards','Protect an approach with a warding glyph.','secure','Target_GlyphOfWarding_Thunder',inherit=True,rest='long')])
    grant('cell',[save('cell','Iron Cell','Burn one essence to imprison an adjacent creature for three turns. Wisdom negates.','cell','Wisdom',apply('BANISHED',3),r=2,rest='long',tag='burn',req="HasStatus('FK_RESERVE')")])
    def trained(key,effect):
        return "IF(HasPassive('FK_Drill_"+key+"',context.Source)):"+effect
    for f in (1,3,5,9,13,17):
        rad=6 if f==1 else 8+2*sum(f>=x for x in (5,9,13,17))
        rally_effect=combine('TARGET:ApplyStatus(FK_RALLY,100,1)',selfapply('FK_INSPIRE'),
            'TARGET:'+trained('withdraw',apply('DISENGAGE')),
            'TARGET:'+trained('courage','RemoveStatus(FRIGHTENED)'),
            'TARGET:'+trained('bulwark',apply(temp(3+2*(f//5)),2)))
        fear_effect=combine(apply('FRIGHTENED'),trained('cow',apply('FK_RENOUNCE')),
            trained('yield',f'Force({3 if f<9 else 4.5},OriginToEntity)'),
            trained('expose',apply(blindmark,2)))
        grant('ruler:'+str(f),[
            shout('rally','Warleader · Rally',f'Allies within {rad} m gain movement and +1 to attacks. Redistribute freely this turn.','shout',target=ally,AreaRadius=rad,props=rally_effect,cost=bonus,speak=True,rest='short'),
            save('glory','Gladiator · Strike Fear','Frighten a foe for one turn and redistribute freely.','shout','Wisdom',fear_effect,r=rad+3,props=selfapply('FK_INSPIRE'),speak=True,cost=bonus,rest='short')])
    charm='FKInfluence'
    heard=enemy+" and not IsImmuneToStatus('CHARMED') and not HasStatus('SILENCED')"
    enthral=combine(apply('CHARMED',2),apply('FK_CHARM',2),trained('hush',apply('FK_RENOUNCE')),
                    trained('doubt',apply('FK_JINX',1)),trained('lure','Force(-3,OriginToEntity,Neutral,false,true)'))
    grant('enthral',[save('charm','Enthralling Voice','Spend 1 Influence to charm a creature for two turns.','charm','Wisdom',enthral,cost=action+';'+charm+':1',speak=True,target=heard)])
    grant('mass',[pulse('mass','Enmassing Voice','Spend 3 Influence to charm foes in a 6 m circle for two turns.','charm',6,'Wisdom',enthral,cost=action+';FKInfluence:3',speak=True,target=heard),
        shout('sustain','Sustain Voice','Renew your active voice charms within 12 m for two turns without spending Influence. Silenced creatures cannot hear you.','charm',target=heard+" and HasStatus('CHARMED',context.Target,context.Source) and HasStatus('FK_CHARM',context.Target,context.Source)",AreaRadius=12,props='TARGET:ApplyStatus(CHARMED,100,2);TARGET:ApplyStatus(FK_CHARM,100,2)',cost=action,speak=True,rest='turn')])
realm()
grant('nature',[shout('speech','Beloved by Nature','Speak with animals until your next long rest.','leshy',props=selfapply('PETPAL',-1),cost=action,rest='long',Requirements='!Combat')])


talents=[]
for s,level in [('HideousLaughter',1),('Command_Halt',1),('DissonantWhispers',1),('HealingWord',1),('HoldPerson',3),('CrownOfMadness',3),('Blindness',3),('Invisibility',3),('BestowCurse_Attack',5),('Slow',5),('Confusion',7),('PhantasmalKiller',7),('Banishment',7),('ResilientSphere',7),('DominatePerson',9),('HoldMonster',9),('IrresistibleDance',11),('FleshToStone',11),
                ('Command_Approach',1),('Command_Flee',1),('Command_Drop',1),('Command_Grovel',1),('Heroism',1),('CompelledDuel',1),('CalmEmotions',3),('PhantasmalForce',3),('Silence',3),('HypnoticPattern',5)]:
    cost=(level+1)//2
    key='FK_Mind_'+s
    name=re.sub(r'([a-z])([A-Z])',r'\1 \2',s.replace('_',' · ')).replace('Hideous Laughter','Hideous Laughter')
    active='Target_FKX_Thought_'+s
    desc=f'Use {name} with your voice for {cost} Influence.'
    entry(active,'Spell',name,desc,I('charm'),'Target_'+s,UseCosts=(bonus if s=='HealingWord' else action)+f';FKInfluence:{cost}',MemoryCost=0,Level=0,SpellContainerID='',ContainerSpells='',RequirementConditions=voiced,SpellStyleGroup='Class')
    passive(key,'Blended Training · '+name,desc,'talent',unlock([active]))
    talents.append((key,level))
martial=[]
for key,title,desc,boost in [
 ('archer','Sure Aim','Gain +2 on ranged weapon attacks.','RollBonus(RangedWeaponAttack,2)'),
 ('guard','Shield Wall','Gain proficiency with shields and medium armour.','Proficiency(Shields);Proficiency(MediumArmor)'),
 ('weapons','Arsenal','Learn to wield martial weapons.','Proficiency(MartialWeapons)'),
 ('swift','Advance','Move 3 m farther.','ActionResource(Movement,3,0)'),
 ('watch','First Watch','Gain +2 initiative.','Initiative(2)'),
 ('riposte','Reprisal','Gain a second reaction.','ActionResource(ReactionActionPoint,1,0)'),
 ('stance','Stand Firm','Gain advantage on Strength saves and Athletics checks.','Advantage(SavingThrow,Strength);Advantage(Skill,Athletics)'),
 ('resolve','Unbroken','Become immune to Frightened.','StatusImmunity(FRIGHTENED)'),
 ('presence','Bellow','Gain advantage on Intimidation.','Advantage(Skill,Intimidation)'),
 ('iron','Armour Drill','Reduce slashing damage by 2.',dr('Slashing',2)),
 ('spur','Spur On','Disengage as a bonus action.',unlock([shout('spur','Spur On','Disengage as a bonus action.','groom',props=selfapply('DISENGAGE'),cost=bonus)])),
 ('focus','Battle Focus','Gain advantage on Constitution saving throws.','Advantage(SavingThrow,Constitution)')]:
    key='FK_Drill_'+key
    martial.append(key)
    passive(key,title,desc,'shout',boost)
cries=[]
for key,title,desc,icon in [
 ('withdraw','Orderly Withdrawal','Rally also lets allies Disengage for one turn.','groom'),
 ('courage','Stand Together','Rally removes Frightened from affected allies.','confidence'),
 ('bulwark','Shield the Line','Rally grants 3 temporary HP for two turns. This rises to 5 at level 5, 7 at 13 and 9 at 17.','wards'),
 ('cow','Break Their Nerve','Strike Fear also blocks reactions for one turn on a failed save.','gaze'),
 ('yield','Give Ground','Strike Fear pushes a frightened target back 3 m, or 4.5 m from level 9.','annex'),
 ('expose','Call Them Out','A foe frightened by Strike Fear cannot turn invisible for two turns.','helm')]:
    id='FK_Drill_'+key
    passive(id,title,desc,icon)
    cries.append(id)
for key,title,desc,icon in [
 ('hush','Hushed Court','Your single and mass voice charms block reactions for one turn on a failed save.','interdict'),
 ('doubt','Sow Doubt','Your voice charms also impose disadvantage on attacks for one turn.','misfortune'),
 ('lure','Beckoning Voice','Your voice charms also pull affected creatures up to 3 m closer.','overture')]:
    id='FK_Drill_'+key
    passive(id,title,desc,icon)
    talents.append((id,1))
curses=[]
for k,n,b,tip in [('lame','Lame',combine(move(-3),'StatusImmunity(PRONE)'),'Lose 3 m of movement. You cannot be knocked prone.'),('sight','Clouded Sight','DarkvisionRangeMin(24);Disadvantage(Skill,Perception);StatusImmunity(BLINDED)','Perception checks have disadvantage. See in darkness and resist Blindness.'),('haunted','Haunted','Initiative(-2);SpellSaveDC(1)','Lose 2 initiative. Increase your save DC by 1.')]:
    key='FK_Curse_'+k
    passive(key,n,tip,'curse',b)
    curses.append(key)
for h in hexes:
    passive('FK_Learn_'+h['id'],h['name'],h['effect'],h['id'])
for f,x in enumerate(levels,1):
    passive(f'FK_Rank_{f:02d}','Essence' if f==1 else f'Fisherking {f}', 'Imbue your powers with essence. Use Hold Court to redistribute it freely while exploring or once per turn as a bonus action. Burned points return when you rest.','Path_Fisherking',hidden=f>1)
for k,(name,desc,icon) in paths.items():
    passive('FK_Path_'+k,name,desc,'Path_'+k)
features={}
for rank,who,icon,title,tip in copybook.features:
    key='FK_Feature_'+title.replace(' ','').replace('’','')
    passive(key,title,tip,icon)
    for path in paths if who=='*' else who.split():features.setdefault((path,rank),[]).append(key)
for rank,row in enumerate(levels,1):
    if row['bind']:
        slot=row['bind']
        key='FK_Bind_'+slot
        icon=dict(Hands='spear',Feet='boots',Head='helm',Wrist='earth',Voice='song',Shoulders='brooch',Headband='eye',Neck='collar',Belt='girdle',Chest='heart',Body='robe')[slot]
        passive(key,'Chakra Bind · '+slot,'Awaken the additional power of a veil shaped in your '+slot+' slot. In Hold Court, hover over the veil to see its effects. Click its bind to switch it on or off during preparation.',icon)
        for path in paths:
            if path!='Enthraller':features.setdefault((path,rank),[]).append(key)
for n in range(1,11):
    status('FK_INFLUENCE_'+str(n),'Force of Personality',f'Your Charisma adds {n} Influence to your daily pool.','charm',f'ActionResource(FKInfluence,{n},0)',StatusPropertyFlags=persist+';DisablePortraitIndicator;DisableCombatlog')
def describe(k,display,tip,id):
    return nodeadd(pd,'ProgressionDescription',Description=(tip,'loc'),DisplayName=(display,'loc'),ProgressionTableId=(id,'guid'),Type=(k,'FixedString'),UUID=(uid('summary'+k),'guid'))
dcfile=doc()
pd=region(dcfile,'ProgressionDescriptions')
def translated(node,k):
    return node.find("attribute[@id='"+k+"']").get('handle')
describe('FK_Fisherking',translated(node,'DisplayName'),translated(node,'Description'),tid)
ET.SubElement(node,'attribute',id='SubclassTitle',type='TranslatedString',handle=tr('subtitle','Sovereign Path').split(';')[0],version='1')
prog=ET.parse(engine/'Progressions/Progressions.lsx').getroot()
pg=prog.find('.//children')
pg[:]=sorted(pg,key=lambda row:row.find("attribute[@id='IsMulticlass']").get('value')=='true')
for row in pg:
    n=int(row.find("attribute[@id='Level']").get('value'))
    if n==1:
        sel='AddSpells('+uid('first')+')'
        if row.find("attribute[@id='IsMulticlass']").get('value')=='false':
            sel+=';SelectSkills('+uid('skills')+',2);SelectAbilityBonus(b9149c8e-52c8-46e5-9cb6-fc39301c05fe,AbilityBonus,2,1)'
        attr(row,'Selectors',sel)
        children=ET.SubElement(nodeadd(ET.SubElement(row,'children'),'SubClasses'),'children')
        for k in paths:nodeadd(children,'SubClass',Object=(uid('sub'+k),'guid'))
table('Lists/SpellLists.lsx','SpellLists','SpellList',[dict(Name='Fisherking',UUID=uid('first'),Spells='Shout_FK_HoldCourt')])
lists=[]; defaults=[]
for label,desc in [('Royal Hex','Learn a new hex. Target limits belong to this character.'),('Blended Training','Choose mind magic or a martial technique.'),('Combat Training','Choose a martial talent.'),('Jailer and Jail','Choose a curse and its compensating gift.')]:
    nodeadd(pd,'ProgressionDescription',SelectorId=('FK_'+label.replace(' ',''),'FixedString'),UUID=(uid('pick'+label),'guid'),DisplayName=(tr('label'+label,label),'loc'),Description=(tr('help'+label,desc),'loc'))
for k,(name,desc,icon) in paths.items():
    display=tr('title'+k,name); detail=tr('info'+k,desc)
    tableid=uid('table'+k)
    ab=5 if k=='May' else 6
    nodeadd(cl.find('.//children'),'ClassDescription',Name=('FK_'+k,'FixedString'),UUID=(uid('sub'+k),'guid'),ParentGuid=(cid,'guid'),ProgressionTableUUID=(tableid,'guid'),DisplayName=(display,'loc'),Description=(detail,'loc'),ShortName=(display,'loc'),LearningStrategy=(1,'uint8'),PrimaryAbility=(ab,'uint8'),SpellCastingAbility=(ab,'uint8'),CharacterCreationPose=('0f07ec6e-4ef0-434e-9a51-1353260ccff8','guid'))
    describe('FK_'+k,display,detail,tableid)
    def pick(label,ids,n=1):
        sel='FK_'+label.replace(' ','')
        guid=uid(k+label+str(f))
        lists.append(dict(Name=sel+k+str(f),UUID=guid,Passives=','.join(ids)))
        defaults.append(dict(Add=';'.join(ids),Level=f,SelectorId=sel,TableUUID=tableid,UUID=uid('default'+guid)))
        return f'SelectPassives({guid},{n},{sel})'
    for f,x in enumerate(levels,1):
        selectors=[]; boosts=[];passives=[]
        if f==1:passives.append('FK_Path_'+k)
        passives.extend(features.get((k,f),[]))
        if int(x['hex']) and not (k=='May' and f==2 or k=='Warden' and f in (4,8,12,20)):
            available=['FK_Learn_'+h['id'] for h in hexes if int(h['min'])<=f
                and not (k in ('May','Warden') and h['id']=='servant')
                and not (k=='Enthraller' and h['id'] in ('prerog','sanction','will'))
                and not (k=='Ruler' and h['id'] in ('dominion','cackle'))]
            selectors.append(pick('Royal Hex',available))
        if k=='May' and f==1:boosts+=['Proficiency(Scimitars)','ProficiencyBonus(Skill,Nature)','ProficiencyBonus(Skill,Survival)']
        if k=='Warden' and f==4:selectors.append(pick('Jailer and Jail',curses))
        if k=='Ruler' and (f==1 or f%2==0):selectors.append(pick('Combat Training',martial+cries,2 if f==1 else 1))
        if k=='Enthraller':
            selectors.append(pick('Blended Training',[a for a,m in talents if m<=f]+martial,3 if f==1 else 1))
            boosts.append('ActionResource(FKInfluence,1,0)')
            # The Charisma bonus is applied in refresh with a numeric resource boost.
        if not (selectors or boosts or passives):continue
        row=nodeadd(pg,'Progression',Level=(f,'uint8'),Name='FK_'+k,ProgressionType=(1,'uint8'),TableUUID=(tableid,'guid'),UUID=(uid('level'+k+str(f)),'guid'))
        for field,val in [('Boosts',boosts),('Selectors',selectors),('PassivesAdded',passives)]:
            if val:attr(row,field,combine(*val))
xml(pub/'ClassDescriptions/ClassDescriptions.lsx',cl)
xml(pub/'Progressions/ProgressionDescriptions.lsx',dcfile)
xml(pub/'Progressions/Progressions.lsx',prog)
table('Lists/PassiveLists.lsx','PassiveLists','PassiveList',lists)
table('DefaultValues/Passives.lsx','DefaultValues','DefaultValue',defaults)
res=doc()
nodeadd(region(res,'ActionResourceDefinitions'),'ActionResourceDefinition',Description=(tr('pooldesc','Spend Influence to shape minds. Recover all points on a long rest.'),'loc'),DisplayName=(tr('pool','Influence'),'loc'),MaxLevel=(0,'uint32'),Name=('FKInfluence','FixedString'),ReplenishType=('Rest','FixedString'),ShowOnActionResourcePanel=('false','bool'),UUID=(uid('pool'),'guid'))
xml(pub/'ActionResourceDefinitions/ActionResourceDefinitions.lsx',res)
for v in veils:
    for s in v['slot'].split(','):
        for t,e,b in itertools.product(range(1,5),range(8),[False,True]):
            veil(v,e,t,b,s)
for v in hexes:
    k=v['id']
    peer=v['tag'] in ('foe','friend')
    for t in range(1,5):
        for e,b in ([(0,'none')]+list(itertools.product(range(8),['unbound','low','middle','high'])) if peer else [(0,'none')]):
            hexpower(v,t,e,b)
            if k in ('evil','misfortune','slumber'):hexpower(v,t,e,b,'sanction')
            if k=='heal':hexpower(v,t,e,b,'remote')
            if t==2 and k in marks and k!='heal':
                hexpower(v,t,e,b,reach=True)
                if k in ('evil','misfortune','slumber'):hexpower(v,t,e,b,'sanction',reach=True)
status('FK_PAY_REACTION','Dominion','Spend a reaction to hex an intruder.','dominion',OnApplyFunctors='UseActionResource(SELF,ReactionActionPoint,1)')
status('FK_HIDDEN','Concealment','Distant attackers have disadvantage until you attack or cast a spell.','robe','IF(DistanceToTargetGreaterThan(3)):Disadvantage(AttackTarget)',RemoveEvents='OnAttack;OnSpellCast')
for n in [1,2]:status('FK_GAZE'+str(n),'Evil Eye',f'−{n} to attack rolls.','evil',f'RollBonus(Attack,-{n})',StackId='FK_GAZE')
def lua(val):
    if isinstance(val,dict):return '{'+','.join('['+lua(k)+']='+lua(v) for k,v in val.items())+'}'
    if isinstance(val,list):return '{'+','.join(lua(v) for v in val)+'}'
    return json.dumps(val,ensure_ascii=False)
wardrobe.passives(entry,status,powers,I)
se=mod/'ScriptExtender'
write(se/'Config.json',json.dumps(dict(RequiredVersion=29,ModTable='Fisherking',FeatureFlags=['Lua'])))
game=dict(offices=copybook.offices,officeIcons=Iconography.OFFICES,levels=[[int(x['veils']),int(x['capacity'])] for x in levels],paths={uid('sub'+k):k for k in paths},names={k:info[0] for k,info in paths.items()},classid=cid,
 veils=[[v['id'],v['name'],v['slot'],v['base'],v.get('invest',''),v.get('bind','')] for v in veils],
 hexes=[[v['id'],v['name'],v['tag'],v['effect'],int(v['min'])] for v in hexes],marks=marks)
write(se/'Lua/Data.lua','return '+lua(game))
write(se/'Lua/Retainers.lua','return '+lua(json.loads(Path('retainers.json').read_text(encoding='utf-8-sig'))))
write(se/'Lua/Preview.lua','return '+lua(previews))
write(se/'Lua/Effects.lua','return '+lua(dict(events=events,powers=powers,loans=loans,lights=[k for k in stats if k.startswith('FKB_lamp_')],eyes=[k for k in stats if k.startswith('FKB_evil_')])))
for file in Path('runtime').glob('*.lua'):shutil.copyfile(file,se/'Lua'/file.name)
write(root.parent/'effects.json',json.dumps(dict(data=game,events=events,powers=powers)))
write(pub/'Stats/Generated/Data/Fisherking.txt','\n'.join(stats.values()))
from Dialogue.Voice import bake
bake(root,pub,cl,uid,tr,xml)
wardrobe.make(root,pub,cl,gear,doc,region,nodeadd,attr,uid,tr,xml,write,I)
xml(root.parent/'Fisherking.xml',loc)
print(len(stats),'stats',len(loc),'strings',len(powers),'configurations')
render()

