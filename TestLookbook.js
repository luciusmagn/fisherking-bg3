// Exercise the script, labels and local links from the generated field guide.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict')
const page = fs.readFileSync('Regalia.html','utf8')
const selects = Array.from(page.matchAll(/<select id="(\w+)"/g), m=>({id:m[1], value:''}))
assert.deepEqual(selects.map(x=>x.id), ['path','act','source'])
const sections = [], articles = [], buttons = []
for(const [,block] of page.matchAll(/<section>([\s\S]+?)<\/section>/g)){
    const rows = []
    sections.push({querySelector:selector=>{
        assert.equal(selector,'article:not([hidden])')
        return rows.find(row=>!row.hidden)
    }})
    for(const [,id,path,act,source,item] of block.matchAll(/<article id="(\w+)" data-path="(\w+)" data-act="(\d)" data-source="(\w+)">([\s\S]+?)<\/article>/g)){
        const row = {id, dataset:{path,act,source}, textContent:item.replace(/<[^>]+>/g,' ')}
        assert.equal(+act,sections.length)
        assert.equal((item.match(/class="item"/g)||[]).length,3)
        assert(item.includes('<details><summary>'+source+' · Where to find this set</summary>'))
        articles.push(row)
        rows.push(row)
        const src = item.match(/<img src="([^"]+)"/)[1]
        const img = {src}, a = {href:src}
        buttons.push({img,a,closest:selector=>{
            assert.equal(selector,'figure')
            return {querySelector:k=>({img,a})[k]}
        }})
    }
    assert.equal(rows.length,sections.length===1?6:5)
    assert.equal(new Set(rows.map(r=>r.dataset.path)).size,5)
}
assert.equal(articles.length,16)
assert.equal(new Set(articles.map(r=>r.id)).size,16)
for(const [,link] of page.matchAll(/href="([^"#]+)/g)) if(!link.startsWith('https://')) assert(fs.existsSync(link),link)
const detailLinks=[...page.matchAll(/href="art\/Tailoring\/(\w+)\.png"/g)].map(m=>m[1])
assert.equal(new Set(detailLinks).size,16)
for(const name of detailLinks)assert(page.includes('<article id="'+name+'"'))
const single={input:{value:''},output:{},'#none':{},'#clear':{}}
const lists={select:selects,article:articles,'figure button':buttons,section:sections}
vm.runInNewContext(page.match(/<script>([\s\S]+?)<\/script>/)[1],{document:{
    querySelector:k=>single[k],querySelectorAll:k=>lists[k]
}})
function check(n,acts) {
    assert.equal(single.output.textContent,n+(n===1?' set':' sets'))
    assert.equal(articles.filter(r=>!r.hidden).length,n)
    assert.equal(sections.filter(s=>!s.hidden).length,acts)
    assert.equal(single['#none'].hidden,n>0)
}
function change(f,v){f.value=v;f.oninput()}
const [path,act,source]=selects
check(16,3)
change(source,'Chest');check(11,3)
change(path,'Wayfarer');change(act,'1');check(2,1)
change(single.input,'Tattered Noble');check(1,1)
assert.equal(articles.find(r=>!r.hidden).id,'TatteredNoble')
single['#clear'].onclick()
change(source,'Merchant');check(5,3)
change(act,'3');check(3,1)
change(path,'May');check(1,1)
assert.equal(articles.find(r=>!r.hidden).id,'MayRevel')
change(single.input,'  PoPpEr ');check(1,1)
change(single.input,'Impartial Mind');check(0,0)
single['#clear'].onclick();check(16,3)
change(single.input,'impartial mind');check(1,1)
assert.equal(articles.find(r=>!r.hidden).id,'HighJustice')
for(const b of buttons){
    const original=b.img.src
    for(const side of ['back','front']){
        b.onclick()
        assert.equal(b.img.src,original.replace('front',side))
        assert(fs.existsSync(b.img.src))
        assert.equal(b.a.href,b.img.src)
        assert.equal(b.textContent,side==='back'?'Show front':'Show back')
    }
}
console.log('Wardrobe tests passed for act, path, source, effect and merchant search, reset, hints and all 16 front/back controls.')
