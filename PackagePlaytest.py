"""Bundle the tested private playtest and recheck all archive members."""
import hashlib
import json
import re
import zipfile
from pathlib import Path
from Wardrobe.Collections import collection

assets=[
    'Fisherking.pak',
    'Veilbook.html',
    'Regalia.html','RoyalVoice.html','evidence/dialogue.json','evidence/vanilla-choices.json','art/ThornGuard-back.png','evidence/noble-trial.txt',
    'evidence/armour.json',
    'evidence/fitting.json',
    'evidence/shoulders.json',
    'evidence/poses-all.json','evidence/weave.json',
    'evidence/mantles.json',
    'evidence/waists.json',
    'evidence/regalia.txt',
    *[f'art/{c}-{v}.png' for c in ('Road','War','Court') for v in ('front','back')],
    'COURT.md',
    'COURT-TESTS.md',
    'evidence/new-creation.json',
    'evidence/clean-save.json',
    'evidence/procession.webp',
    'evidence/native.txt',
    'evidence/early-probe.txt',
    'evidence/catalog.txt',
    'evidence/actors.txt',
    'evidence/release.txt',
    'evidence/verdant.txt',
    'evidence/combat.txt',
    'evidence/expiry.txt',
    'evidence/household-save.json',
    'art/mod_publish_logo.png',
    'art/CourtIcons.png',
    'evidence/starter-armour.json',
    'art/Starter-front.png',
    'art/Starter-back.png',
    'art/Set-front.png',
    'art/Set-back.png',
    'art/Tailoring/Ferryman.png',
    'art/Noble-front.png','art/Noble-back.png',
    'art/Tailoring/Murmur.png',
    'art/Tailoring/Ranks.png',
    'art/Tailoring/Coppicer.png',
    'art/Tailoring/Watch.png',
    *[f'art/Tailoring/{name}.png' for name in collection],
    *[f'art/Tailoring/{name}.png' for name in ('Reeds','Wreath','Veil','Ferryman-seal','Watch-seal','Ranks-seal','Murmur-seal','Coppicer-seal')],
]
out=Path('release/Fisherking-Court-Playtest.zip')
out.parent.mkdir(exist_ok=True)
models=json.loads(Path('evidence/armour.json').read_text(encoding="utf-8"))
pak_hash=hashlib.sha256(Path('Fisherking.pak').read_bytes()).hexdigest()
voice=json.loads(Path('evidence/dialogue.json').read_text('utf-8'))
assert voice['packageSha256']==pak_hash and sum(voice['counts'].values())==sum(len(s['options']) for s in voice['scenes'])
if models["packageSha256"]!=pak_hash or len(models["models"])!=1176:
    raise ValueError("Recheck this build with Wardrobe/CheckModels.py")
if len({entry["sha256"] for entry in models["models"]}) != 1176:
    raise ValueError("Two body fits share a model. Check the exported meshes.")
fits={}
for entry in models['models']:
    fits.setdefault((entry['path'],entry['body']),set()).add(entry['part'])
if len(fits)!=294 or any(parts!={'Body','Legs','Boots','Head'} for parts in fits.values()):
    raise ValueError("Incomplete armour set")
seams=json.loads(Path('evidence/fitting.json').read_text())['collar_tests']
shoulders=json.loads(Path('evidence/shoulders.json').read_text())
poses=json.loads(Path('evidence/poses-all.json').read_text())
mantles=json.loads(Path('evidence/mantles.json').read_text())
waists=json.loads(Path('evidence/waists.json').read_text())
checks={Path(r['mesh']).stem for r in models['models'] if r['part']=='Body' and
        r['path'] in collection and (collection[r['path']][1]=='Court' or r['path'] in ('Hedgewalker','Turnkey','FirstCall'))}
if len(checks)!=112 or {r['name'] for r in waists}!=checks or any(r['inside'] or not (r['points'] or r.get('none')) for r in waists):
    raise ValueError('Check that the shirt hems sit under the waistbands')
later={Path(m['mesh']).stem for m in models['models'] if m['part']=='Body' and m['path'] in collection}
if len(later)!=224 or {(r['name'],r['level']) for r in mantles}!={(n,k) for n in later for k in range(5)}:
    raise ValueError('Missing back or hip panel checks')
for r in mantles:
    # An outfit cut to its own sheet may wear nothing from the shoulders: its rows say none.
    if 'tails' in r:
        if r['tails']!=2:raise ValueError('Check the split tail on The Last Word')
    elif r['inside'] or not (r['points'] or r.get('none')):
        raise ValueError('Check mantle overlap on '+r['name'])
names={Path(r['mesh']).stem for r in models['models'] if r['part']=='Body'}
if len(names)!=294 or {(r['name'],r['level']) for r in seams}!={(n,k) for n in names for k in range(5)}:
    raise ValueError("Missing collar test")
if {(r['name'],r['level'],r['side']) for r in shoulders}!={(n,k,s) for n in names for k in range(5) for s in (-1,1)}:
    raise ValueError("Missing shoulder test")
if {(r['name'],r['degrees'],r['side']) for r in poses}!={(n,a,s) for n in names for a in (-44,-22,28) for s in (-1,1)}:
    raise ValueError("Missing arm rotation test")
if any(r['minMm']<=0 for r in shoulders) or any(r['inside'] or r['uncovered'] and
    (not r['name'].startswith('FK_Ranks_') or r['side']!=-1 or r['degrees']!=28) for r in poses):
    raise ValueError("Check shoulder clearance and sleeve edges")
if pak_hash not in Path('COURT-TESTS.md').read_text(encoding="utf-8").split("## Earlier class build")[0]:
    raise ValueError("Update the armour playtest report for the current package.")
for guide in (Path("COURT.md"), Path("COURT-TESTS.md")):
    for link in re.findall(r'\]\(([^)]+)\)', guide.read_text(encoding="utf-8")):
        target=link.partition('#')[0]
        if target and "://" not in target and target not in assets:
            raise ValueError(f"{guide} links to a missing playtest asset {target}")
temp=out.with_suffix('.partial.zip')
checks=[]
with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED) as z:
    for name in assets:
        data=Path(name).read_bytes()
        if len(data)<60 or b'sk-or-v1-' in data:
            raise ValueError(f'Check release asset {name}')
        checks.append(hashlib.sha256(data).hexdigest()+'  '+name)
        z.writestr(name,data,compress_type=zipfile.ZIP_STORED if name.endswith('.pak') else zipfile.ZIP_DEFLATED)
    z.writestr('SHA256SUMS.txt','\n'.join(checks)+'\n')
with zipfile.ZipFile(temp) as z:
    if z.testzip() or any(z.read(name)!=Path(name).read_bytes() for name in assets):
        raise ValueError('Playtest ZIP does not match the tested files')
temp.replace(out)
print(checks[0],out.stat().st_size)

