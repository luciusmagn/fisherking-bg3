"""Offline armour catalogue assembled from the game's item records and local renders."""
from pathlib import Path
from base64 import b64encode
from html import escape as e
from Wardrobe.Heirlooms import records,sites
from Wardrobe.Collections import lines, houses

names=dict(zip(houses,('Wayfarer','Enthraller','Voice of the Ruler','May King','Warden')))
arc={'Road':'On the road','War':'In battle','Court':'At court'}
out=['''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fisherking • The royal wardrobe</title>
<style>
*{box-sizing:border-box}html{background:#121c20;color:#e8e7dd;color-scheme:dark;font:16px/1.5 system-ui,sans-serif}
body{margin:auto;max-width:1170px;padding:3rem clamp(14px,4vw,48px)}
a,summary,b,small{color:#ebc688}a:hover,summary:hover{color:white}header p{max-width:67ch;margin:1.25rem 0}small,output{letter-spacing:.13em;text-transform:uppercase;font:600 .75rem system-ui;letter-spacing:.13em}
h1,h2,h3,h4{font-family:Georgia,serif;font-weight:400;margin:0;color:#fff4db;line-height:1.13}
h1{font-size:clamp(2.6rem,6vw,4.7rem);margin:.5rem 0}h2{font-size:2.55rem;margin:0 0 1.15rem}h3{font-size:2.1rem;margin:.25rem 0}h4{font-size:1.4rem}
nav,.heading{display:flex;align-items:center;gap:.7rem;flex-wrap:wrap}nav{background:#16272b;position:sticky;top:0;padding:12px;box-shadow:0 3px 15px #10191aa6;z-index:1;border-block:1px solid #736144}
select,button,input{color:#f9edda;background:#0f1c20;border:1px solid #6b7974;border-radius:4px;padding:.65rem;font:inherit;min-width:0}input{flex:1;min-width:9rem}button,summary,select{cursor:pointer}output{color:#b4d7cf}
section{padding-top:2.6rem}article{display:grid;grid-template-columns:30% auto;gap:clamp(15px,3vw,38px);padding:2rem 0;border-top:1px solid #3c5154;align-items:center}
figure{margin:0}figure img{display:block;width:100%;aspect-ratio:4/7;object-fit:cover;object-position:var(--x) center;border:1px solid #a48b6a;border-radius:48% 48% 5px 5px/21% 21% 5px 5px}
figcaption{display:flex;align-items:center;justify-content:space-evenly;gap:.45rem;margin-top:.7rem;font-size:.88rem}
.item{display:grid;grid-template-columns:76px auto;gap:14px;padding:.95rem 0;border-bottom:1px solid #2e4345}
.item img{width:100%;border-radius:4px;background:radial-gradient(#37494b,#10191b)}
.item p{margin:.35rem 0 0}.item em{display:block;color:#aabeba;font:italic 1rem/1.45 Georgia;margin-top:.5rem}
details{padding:.8rem 1rem;background:#1a3033;margin-top:1rem}details p{margin:.7rem 0 0}summary{font-weight:600}
[hidden]{display:none!important}.heading{justify-content:space-between}footer{margin-top:2rem;border-top:1px solid #736144;padding:2rem 0}
@media(max-width:720px){article{display:block}figure{max-width:245px;margin:0 auto 1.5rem}.item{grid-template-columns:55px auto}nav{position:static}body{padding-top:1.5rem}}
</style>
<body><header><small>Fisherking &nbsp; / &nbsp; Field guide</small><h1>The royal wardrobe</h1>
<p>Sixteen sets await you beyond the nautiloid. Each has three pieces in one location. Open a hint to find it, or follow the road and discover it for yourself.</p>
<p>The coat includes trousers and any mantle. Add your Dexterity modifier to its AC. Only the matching path can awaken the coat’s perk. Anyone can use the boots and headwear independently. Prices are base values in gold, before trading modifiers.</p></header>
<nav aria-label="Filter armour"><select id="path" aria-label="Path"><option value="">All paths</option>''']
out.extend(f'<option value="{h}">{e(label)}</option>' for h,label in names.items())
out.append('''</select><select id="act" aria-label="Act"><option value="">All acts</option><option value="1">Act I</option><option value="2">Act II</option><option value="3">Act III</option></select>
<select id="source" aria-label="Source"><option value="">All sources</option><option>Merchant</option><option>Chest</option></select>
<input type="search" aria-label="Name or effect" placeholder="Name or effect"><button id="clear">Reset</button><output aria-live="polite">16 sets</output></nav>''')
for act,(line,titles) in enumerate(lines.items(),1):
    for side in ('front','back'):
        assert Path(f'art/{line}-{side}.png').is_file()
    out.append(f'<section><small>Act {"I"*act}</small><div class="heading"><h2>{arc[line]}</h2><p>Group view &nbsp; <a href="art/{line}-front.png">Front</a> · <a href="art/{line}-back.png">Back</a></p></div>')
    if line=='Road':titles=[*titles,'TatteredNoble']
    for i,title in enumerate(titles):
        solo=title=='TatteredNoble'
        image='Noble' if solo else line
        _,place,hint=sites[title]
        src='Merchant' if hint.startswith('Buy ') else 'Chest'
        coat=records[title]
        path=coat["path"]
        label=e(coat['name'])
        assert path==('Wayfarer' if solo else houses[i]) and coat['act']==act
        out.append(f'''<article id="{title}" data-path="{path}" data-act="{act}" data-source="{src}">
        <figure style="--x:{50 if solo else i*25}%"><img src="art/{image}-front.png" alt="{label}" loading="lazy">
        <figcaption><button>Show back</button><a href="art/{image}-front.png">Full view</a></figcaption></figure>
        <div><small>{names[path]} &nbsp; / &nbsp; {coat['rarity'].replace('VeryRare','Very rare')}</small>
        <div class="heading"><h3>{label}</h3><a href="art/Tailoring/{title}.png" aria-label="Close-up of {label}">Close-up</a></div>''')
        for part,slot in [('',f'Light armour · {coat["ac"]} AC + DEX'),('Boots','Boots'),('Head','Headwear')]:
            key=title+part
            r=records[key]
            icon=b64encode(Path('tools/armour/out',key+'.png').read_bytes()).decode('ascii')
            header=f'<h4>{e(r["name"])}</h4>' if part else ''
            out.append(f'''<div class="item"><img loading="lazy" alt="" src="data:image/png;base64,{icon}">
                <div>{header}<small>{slot} &nbsp; / &nbsp; {r["value"]} gp</small>
                <p><b>{e(r["perk"])}</b> &nbsp; {e(r["tip"])}</p><em>{e(r["description"])}</em></div></div>''')
        ref=' <a href="https://bg3.wiki/wiki/Uncovered_Mysteries">Amulet location</a>' if title=='Whisper' else ''
        out.append(f'<details><summary>{src} · Where to find this set</summary><p><b>{e(place)}</b> &nbsp; {e(hint)}{ref}</p></details></div></article>')
    out.append('</section>')
out.append(r'''<p id="none" hidden>No matching sets. Try clearing a filter or searching for a shorter phrase.</p>
<footer><a href="Veilbook.html">Veilbook</a> &nbsp; / &nbsp; <a href="COURT.md#starting-armour">Starter outfits</a>
<p>The renders show the armour on invisible forms. Lighting, cloth and fit vary in the game. Install before starting your campaign for the best chance to see all the gear. Loot and traders you already visited may keep their old stock.</p></footer>
<script>
const all=s=>[...document.querySelectorAll(s)],one=s=>document.querySelector(s)
const filters=all('select'),search=one('input'),suits=all('article')
for(const b of all('figure button'))b.onclick=()=>{
 const fig=b.closest('figure'),im=fig.querySelector('img'),back=im.src.endsWith('-back.png')
 im.src=im.src.replace(/-(front|back)\.png$/,back?'-front.png':'-back.png')
 fig.querySelector('a').href=im.src
 b.textContent=back?'Show back':'Show front'
}
function refresh(){
 let count=0
 for(const item of suits){
   item.hidden=filters.some(x=>x.value && item.dataset[x.id]!==x.value)||
     !item.textContent.toLowerCase().includes(search.value.trim().toLowerCase())
   if(!item.hidden)count++
 }
 for(const s of all('section'))s.hidden=!s.querySelector('article:not([hidden])')
 one('output').textContent=count+(count===1?' set':' sets')
 one('#none').hidden=count>0
}
for(const f of [...filters,search])f.oninput=refresh
one('#clear').onclick=()=>{for(const f of [...filters,search])f.value=''; refresh()}
refresh()
</script></body></html>''')
page='\n'.join(out)
assert page.count('<article ')==16 and page.count('class="item"')==48 and page.count('data-source="Merchant"')==5
assert all(e(r['name']) in page and e(r['tip']) in page and e(r['description']) in page for r in records.values())
Path('Regalia.html').write_text(page,encoding='utf-8')
print('Armour guide checked all 48 items and 16 sources.')
