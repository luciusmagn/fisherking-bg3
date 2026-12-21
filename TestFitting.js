// Check navigation and both versions of every view in the local fitting room.
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm")
const page=fs.readFileSync("Fitting.html","utf8"),script=page.match(/<script>([\s\S]+)<\/script>/)[1]
const el=Object.fromEntries([...page.matchAll(/ id="(\w+)"/g)].map(([,id])=>[id,{
 getAttribute(k){return this[k]||'false'},setAttribute(k,v){this[k]=v},
 classList:{toggle(){}},style:{setProperty(k,v){this[k]=v}},selectedIndex:0
}]))
el.move.value=50
const choices=[...page.matchAll(/<select.*?<\/select>/g)].map(([s])=>[...s.matchAll(/<option>([^<>]+)<\/option>/g)].map(o=>o[1]))
const context=vm.createContext({document:{getElementById:id=>el[id]}})
vm.runInContext(script,context)
const refs=new Set(), views=new Set(), details=new Set()
function check(){
 assert(el.motif.textContent.length>38)
 assert(el.focus.textContent.startsWith('Original design'))
 for(const img of [el.reference,el.new,el.old])assert(fs.statSync(img.src).size>50000,img.src)
 assert.equal(el.reference.src,el.zoom.href)
 assert.equal(el.new.src,el.sheet.href)
 refs.add(el.reference.src);views.add(el.new.src)
}
for(const [i,path] of choices[0].entries()){
 el.house.value=path;el.house.selectedIndex=i
 for(const [j,tier] of choices[1].entries()){
    el.tier.value=tier;el.tier.selectedIndex=j;el.tier.onchange()
    assert.equal(el.frame.style['--x'],i*25+'%')
    assert(!el.detail.hidden)
    assert(fs.statSync(el.detail.href).size>50000,el.detail.href)
    details.add(el.detail.href)
    if(!j){
        assert(fs.statSync(el.seal.href).size>50000)
        if(!el.millinery.hidden)assert(fs.statSync(el.millinery.href).size>50000)
    }
    for(let k=0;k<2;k++){
        check()
        if(j===0){el.whole.onclick();check();el.whole.onclick()}
        el.turn.onclick()
    }
    for(const [btn,v] of [['before',100],['after',0],['both',50]]){
        el[btn].onclick();assert.equal(el.frame.style['--cut'],v+'%')
    }
 }
}
assert.equal(refs.size,20);assert.equal(views.size,10);assert.equal(details.size,20)
console.log("Passed 20 sheets and close-ups, ten pairs of renders, front and back navigation, divider and outfit selection.")
