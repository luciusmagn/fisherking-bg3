"""Cross-check exported BG3 diagnostics against the current packaged data."""
from pathlib import Path
import re, json, hashlib, collections
def read(name):return Path('evidence',name+'.txt').read_text(encoding="utf-8-sig")
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
pak=digest(Path('Fisherking.pak'))
stage=next(p.parent for p in sorted(Path("build").glob('*/Fisherking.pak'),key=lambda p:-p.stat().st_mtime) if p.stat().st_size==Path("Fisherking.pak").stat().st_size and digest(p)==pak)
from Wardrobe.Heirlooms import sites,records,treasure
regalia=read('regalia')
assert len(regalia.splitlines())==34 and regalia.count('FITTING complete')==2
assert re.findall(r'FITTING (\w+) rolled=3 equipped=3 passives=3',regalia)==[t for t in sites if t!='TatteredNoble']*2
assert len(set(d['icon'] for d in records.values()))==48
tables=next((stage/'check').glob('Public/*/Stats/Generated/TreasureTable.txt'))
assert tables.read_text(encoding="utf-8-sig").strip()==treasure().strip()
assert 'FITTING' not in next((stage/'check').glob('Mods/*/ScriptExtender/Lua/BootstrapServer.lua')).read_text(encoding='utf-8')
sources=json.loads(Path('tools/loot/list.json').read_text(encoding="utf-8"))
for k,(table,_,hint) in sites.items():
    match,=[r for r in sources if table in r[4]]
    assert match[0] in [('WLD',),('SCL',),('BGO','CTY')][records[k]['act']-1]
    assert match[1]==('character' if hint.startswith('Buy ') else 'item')
print("Matched historical tests for 15 sets and verified all 16 current level placements against the game data.")
data=json.loads((stage/'effects.json').read_text(encoding="utf8"))['data']
native=read('native')
probe=read('early-probe')
earlier=read('release')
live=read('verdant')
actors=read('actors')
paths={'May','Enthraller','Warden','Ruler','Wayfarer'}
assert set(re.findall(r'^QA respec native=(\w+)/',native,re.M))==paths
assert {int(v) for v in re.findall(r'^QA level native=Wayfarer/(\d+)',native,re.M)}==set(range(1,21))
for source in (probe,native,earlier,live):
    pairs=re.findall(r'^QA fixture .+?loaded=(\w+)/(\d+) .*?misses=0 ',source,re.M)
    assert len(pairs)==25 and set(pairs)=={(k,str(f)) for k in paths for f in (1,3,9,12,20)}
assert 'summon=1 ally=1 str=12 HP=6' in probe
assert len(re.findall(r'^PASS spirit ',probe,re.M))==5
assert 'FK_LUCKY,FK_BLEST,FK_RESTORED' in probe
for marker in ('FKB_land_', 'FK_HEXED','FK_JINX','SLEEP','FK_WARD','FK_PASS','FK_PRISON','BANISHED','FRIGHTENED','CHARMED','FK_AEGIS','FKT_HP12','FK_RETURN','Committed Wayfarer 1 bonus','CAST Projectile_FKX_lashFire'):
    assert marker in actors,marker
cross=re.search(r'QA travelled=([.0-9]+) endDistance=([.0-9]+) travel=false spell=0',earlier)
assert cross and float(cross[1])>5 and float(cross[2])<1.5
assert 'FK_ENMITY' in earlier and 'FK_AEGIS' in earlier
for source in (read('catalog'),actors,earlier,live):
    assert 'QA catalog complete entries=186 spells=212 misses=0' in source
save_path=Path('evidence/clean-save.json')
if save_path.exists():
    save=json.loads(save_path.read_text(encoding="utf-8-sig"))
    assert save['classes']==[dict(Main='FK_Fisherking',Sub='FK_Wayfarer')] and save['rank']==1
    assert save['level_cap_package']
    for action in ('Shout_FK_HoldCourt','Target_FKX_lamp_', 'Target_FKX_steward_', 'Target_FKX_war_', 'Shout_FKX_procession_'):
        assert any(ref.startswith(action) for ref in save['serialized_references']), action
assert not re.search(r'^FAIL |^MISSING |misses=[1-9]',live,re.M)
for category,keys in [('veil',{v[0] for v in data['veils']}),('hex',{v[0] for v in data['hexes']}),('office',{'Cupbearer','Groom','Valet','Lamplighter','Mouthpiece'})]:
    rows=re.findall(r'^PASS '+category+r' (\w+) (\S+) spells=(\d+) pollMs=(\d+)',live,re.M)
    assert {v[0] for v in rows}==keys
    print(category,len(keys),'names',len(rows),'configurations',sum(int(v[2]) for v in rows),'spell grants',dict(collections.Counter(v[3] for v in rows)))
for n,strength in ((4,12),(3,10)):
    assert set(map(int,re.findall(r'CHECK spirit seat=(\d+) str='+str(strength)+r' ally=1 summon=1',live)))==set(range(1,n+1))
    assert f'CHECK serving={n} nextSeat={n}' in live
assert 'CHECK serving=0 ' in live
assert set(re.findall(r'CHECK reaction Interrupt_FK_(\w+)_1_1 ',live))=={'interdictB','stay','wards','eye'}
for loan in ('court','girdle'):
    assert f'CHECK loan={loan} owner=false target=true' in live
assert 'CHECK return stored=true status=true' in live and 'CHECK return distance=0.0 status=false cleared=true' in live
combat=read('combat')
assert not re.search(r'^FAIL |^MISSING |misses=[1-9]',combat,re.M)
for mark in ('[FK_RALLY,DISENGAGE,FKT_HP9]','[FRIGHTENED,FK_RENOUNCE,FK_NOHIDE]',
             'CHARMED,FK_CHARM,FK_RENOUNCE,FK_JINX','CAST Shout_FKX_sustain_',
             'loan=girdle owner=false target=true ownerhp=false targethp=true',
             'owner=1 wearer=1 enemy=1 ally=1 ownerHP=8 friendHP=11 girdle=1 used=short',
             'friendHP=7 girdle=0 used=nil stay=true','DEATH_WARD','FKU_stay'):
    assert mark in combat,mark
household=json.loads(Path('evidence/household-save.json').read_text(encoding="utf-8-sig"))
assert household['classes']==[dict(Main='FK_Fisherking',Sub='FK_Wayfarer')]
assert household['level_cap_package'] and not household['traders_drop_all_loot']
assert household['party_members_without_classes']==3
for slot in (2,3,4):
    assert any(ref.startswith(f'Target_FKX_steward{slot}_') for ref in household['serialized_references'])
expiry=read('expiry')
assert expiry.count('PASS spirit ')==10
assert 'CHECK spirit seat=2 str=10 ally=1 summon=1' in expiry
assert re.findall(r'CHECK serving=(\d+) nextSeat=(\d+)',expiry)==[('0','2'),('1','3'),('0','3')]
print('Historical checks and current diagnostic coverage matched. Local release SHA256',pak)
