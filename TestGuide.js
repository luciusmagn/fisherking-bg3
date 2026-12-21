// Run the embedded offline guide without starting BG3 or opening a browser.
const fs=require("node:fs"), vm=require("node:vm"),assert=require("node:assert/strict")
const page=fs.readFileSync("Veilbook.html","utf8"), script=page.match(/<script>([\s\S]+)<\/script>/)[1]
class Element {
 constructor(tag){this.tag=tag;this.children=[];this.value='';this.style={};this.textContent=''}
 setAttribute(k,v){this[k]=v}
 appendChild(x){this.children.push(x)}
 replaceChildren(){this.children=[]}
 set max(n){this.limit=n;if(+this.value>n)this.value=n}
}
const ids=Object.fromEntries([...page.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],new Element(m[1])]))
ids.level.value=9;ids.amount.value=2
const ctx=vm.createContext({document:{documentElement:{style:{setProperty(){}}},getElementById:id=>ids[id],createElement:t=>new Element(t)}})
vm.runInContext(script,ctx)
assert.equal(ids.list.children.length,50)
assert.equal(ids.crests.children.length,5)
function set(id,v){ids[id].value=v;ids[id].oninput()}
function details(){return ids.detail.children.find(x=>x.id==='effect').children}
for(const f of [1,2,5,9,10,15,17,20]){
 set('level',f);set('amount',ids.amount.limit)
 for(let i=0;i<50;i++){
  ids.list.children[i].onclick()
  assert(details()[0].children[0].textContent.length)
  for(const slot of ids.detail.children.filter(x=>x.tag=='button').slice(0,-1)){
   slot.onclick()
   const bind=ids.detail.children.filter(x=>x.tag=='button').at(-1)
   if(!bind.disabled){bind.onclick();assert(details().length>0)}
  }
 }
}
set('search','Annexation');assert.equal(ids.list.children.length,1)
set('filter','Feet');assert.equal(ids.list.children.length,0)
set('search','');assert(ids.list.children.length>=4)
set('level',1);assert.equal(ids.amount.value,1)
console.log("Veilbook tests passed for all 50 veils, multi-slot binds, level caps, empty results and search.")


assert.equal(ids.paths.children.length,5)
assert.equal(ids.hexes.children.length,22)
assert.equal(ids.offices.children.length,5)
const tiles=ids.gallery.children
assert.equal(tiles.length,386)
assert.equal(new Set(tiles.map(r=>r.children[0].style.backgroundPosition)).size,tiles.length)
set('category','Training');assert.equal(ids.gallery.children.length,49)
set('category','Hex');assert.equal(ids.gallery.children.length,22)
set('category','Equipment perk');assert.equal(ids.gallery.children.length,63)
set('category','Veil');assert.equal(ids.gallery.children.length,50)
set('category','');set('lookup','Gorget of the Wyrm');assert.equal(ids.gallery.children.length,7)
set('lookup','Manifest Attendant');assert.equal(ids.gallery.children.length,17)
console.log('Verified the illustrated index, unique sprite positions, category filters and name search.')
