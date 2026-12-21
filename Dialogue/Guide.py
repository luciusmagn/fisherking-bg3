"""Spoiler-light player index. Keep chapter contents closed until the reader opens them."""
import json,re,html
from pathlib import Path
src=json.loads(Path('evidence/dialogue.json').read_text('utf-8'))
places=json.loads(Path(__file__).with_name('places.json').read_text('utf-8'))
assert set(places)=={s['path'] for s in src['scenes']}
blocks=[]
chapters={'Nautiloid':('Tutorial',),'Act I':('Act1','Act1b'),'Act II':('Act2',),'Act III':('Act3',),'Camp and companions':('Companions','Camp')}
total=0
for act,parts in chapters.items():
    byplace={}
    for scene in src['scenes']:
        if scene['path'].split('/')[4] in parts:
            byplace.setdefault(places[scene['path']],[]).extend(scene['options'])
    count=sum(map(len,byplace.values()))
    total+=count
    out=[f'<details><summary>{act} <small>{count} choices</small></summary>']
    for place,rows in sorted(byplace.items()):
        out.append(f'<section><h2>{html.escape(place)}</h2>')
        choices={}
        for r in rows:
            key=(r['text'],r['source'] or 'Shared',r['skill'])
            choices[key]=choices.get(key,0)+1
        for (text,branch,skill),n in choices.items():
            label=branch+' branch'+(' · '+skill if skill else '')+(f' · {n} variants' if n>1 else '')
            say=html.escape(text,quote=False).replace('&lt;i&gt;','<i>').replace('&lt;/i&gt;','</i>')
            out.append(f'<p>{say}</p><small>{label}</small>')
        out.append('</section>')
    blocks.append(''.join(out)+'</details>')
assert total==sum(src['counts'].values())
baseline=json.loads(Path('evidence/vanilla-choices.json').read_text('utf-8'))
options=[r for s in src['scenes'] for r in s['options']]
coverage=dict(choices=len(options),scenes=len(src['scenes']),lines=len({r['text'] for r in options}),rolls=sum(r['choice']=='ActiveRoll' for r in options))
stats={**baseline['classes'],'Fisherking':coverage,'Earlier build':baseline['previousSingleClass']}
metrics={'choices':'Choices','lines':'Distinct lines','scenes':'Conversations','rolls':'Rolls'}
views=[]
for field,label in metrics.items():
    ranking=sorted(stats.items(), key=lambda item:-item[1][field])
    peak=ranking[0][1][field]
    bars=[]
    for name,row in ranking:
        kind='ours' if name=='Fisherking' else 'earlier' if name=='Earlier build' else 'base'
        bars.append(f'<li class="{kind}"><span>{name}</span><b><i style="width:{100*row[field]/peak:.3f}%"></i></b><strong>{row[field]}</strong></li>')
    views.append(f'<input type="radio" name="measure" id="{field}" {"checked" if not views else ""}><label for="{field}">{label}</label><ol aria-label="{label}">'+''.join(bars)+f'<li class="median">Vanilla median <strong>{baseline["median"][field]:g}</strong></li></ol>')
compare=f"""<details class="compare"><summary>Compare classes</summary>
<p>Compare Fisherking with all twelve base classes. Of the original 88 choices, 87 had a route for a single-class Fisherking. The missing route at the burning inn is now open.</p>
<div class="bars">{''.join(views)}</div>
<p>Counts cover {baseline["files"]:,} compiled English dialogue files in BG3 {baseline["build"]}. Each option needs a menu entry, a direct class check on the speaker and a route from a conversation start without another base class. Deity and subclass options count only if they also require the base class. The same words can appear in alternate scenes. Distinct lines count the first English wording of each choice once. A single campaign will only encounter a subset.</p>
</details>"""
headline=f'<p class="coverage">{total} choices · {coverage["scenes"]} conversations · {coverage["rolls"]} rolls</p>'
Path('RoyalVoice.html').write_text("""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>The Fisherking’s Voice</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#112228;color:#f2e7d6;font:18px/1.5 Georgia,serif}main{max-width:760px;margin:6vh auto;padding:0 6% 3rem}header,small,footer{font:15px/1.55 system-ui;color:#b1ccce}header{color:#f3ce88;letter-spacing:3px}
h1,h2,summary{font-weight:400;color:#f3ce88}h1{font-size:clamp(35px,6vw,57px);line-height:1.04;margin:15px 0 24px}summary{cursor:pointer;font-size:26px;padding:14px 0;border-top:1px solid #827356}summary small{float:right;margin-top:8px}section{border-left:2px solid #916f46;padding:0 0 0 20px;margin:12px 0 32px}h2{font-size:18px;margin:0}section p{font-size:21px;margin:.45em 0}footer{margin-top:24px}details[open] summary{color:#ffebbe}
main{width:93%;max-width:780px;padding:0 12px 3rem}.coverage{font-size:clamp(16px,2.1vw,20px);color:#e4c997}
.compare p,.bars{font:15px/1.5 system-ui;color:#b1ccce}.bars{display:flex;flex-wrap:wrap;gap:8px;font-variant-numeric:tabular-nums}.bars input{position:absolute;opacity:0;width:1px;height:1px}.bars input:focus-visible+label{outline:2px solid white;outline-offset:3px}.bars label{cursor:pointer;background:#21383c;padding:6px 12px;border-radius:4px}.bars input:checked+label{color:#152425;background:#f3ce88}.bars ol{display:none;list-style:none;padding:0;margin:13px 0 0;width:100%;order:2}.bars input:checked+label+ol{display:block}.bars li{display:grid;grid-template-columns:7.4em auto 2.5em;gap:8px;align-items:center;margin-bottom:8px}.bars strong{text-align:right;font-weight:550}.bars b,.bars i{display:block;height:9px;background:#1f363b;border-radius:2px}.bars i{background:#75a7a5}.bars .ours{color:#ffdc99;font-weight:bold}.bars .ours i{background:#f3ce88}.bars .earlier i{background:#a18760}.bars li.median{border-top:1px solid #485b5b;padding-top:10px;display:flex;justify-content:space-between}
@media(max-width:540px){summary{font-size:21px}summary small{font-size:13px;margin-top:5px}.bars label{padding:5px 9px}.bars{font-size:14px}section p{font-size:18px}}
</style><main><header>FISHERKING &nbsp; / &nbsp; FIELD GUIDE</header>
<h1>The Fisherking’s Voice</h1>
"""+headline+compare+"""<p>Lead with a Fisherking of any path. Open a chapter to see the choices and their checks. Chapters contain spoilers.</p>"""+''.join(blocks)+"""<footer>Each entry names the branch that supplies the roll and response. Some choices share a line across different versions of the encounter. Earlier decisions, origin, companions and quest state still matter.</footer></main></html>""",encoding='utf-8')
