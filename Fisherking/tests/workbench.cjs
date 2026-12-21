// The generated HTML runs offline. A small DOM double exercises event wiring and rules without a browser.
const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
const script=fs.readFileSync('Fisherking.html','utf8').split('<script>')[1].split('</script>')[0];
const elements={},events={},noop=()=>{};
function element(id){
 return elements[id]??={id,innerHTML:'',value:'',classList:{toggle:noop},focus:noop,scrollIntoView:noop,
  setAttribute:noop,addEventListener:(k,cb)=>events[id+k]=cb,getContext:()=>new Proxy({},{get:()=>noop})};
}
const ctx=vm.createContext({document:{getElementById:element,querySelector:element,addEventListener:(k,cb)=>events[k]=cb},confirm:()=>true});
const run=x=>vm.runInContext(x,ctx);
run(script);
const click=id=>events.actionsclick({target:{id}});
const change=(key,val)=>events.contentchange({target:{dataset:key,value:val}});
const key=k=>events.keydown({target:{tagName:'DIV'},key:k,preventDefault:noop});
for(let i=1;i<=20;i++){
 element('lvl').onchange({target:{value:String(i)}});
 assert.equal(run('draft.level'),i);
 assert.equal(run('validate(draft)'),'');
 assert.equal(element('content').innerHTML.split('data-i=').length-1,run('draft.positions.length'));
 element('weave').onclick();assert.equal(run('validate(draft)'),'');
 click('commit');
}
for(let i=0;i<6;i++) {run('reset(D.presets['+i+'])');assert.equal(run('validate(draft)'),'')}
run("reset(D.presets[2])");
key('ArrowDown');key('ArrowLeft');key('ArrowUp');key('ArrowRight');
assert.equal(run('draft.positions[0].e'),2);assert.equal(run('state.positions[0].e'),1);
click('commit');assert.equal(run('paid'),true);
key('ArrowLeft');assert.equal(run('draft.positions[0].e'),2);
click('advance');assert.equal(run('paid'),false);
element('weave').onclick();change({veil:'1'},'web');change({slot:'1'},'Wrist');
click('commit');assert.equal(run('state.positions[1].slot'),'Wrist');
element('book').onclick();assert.equal(element('cards').innerHTML.split('class="card pane"').length-1,50);
element('filter').onchange({target:{value:'Voice'}});assert.equal(element('cards').innerHTML.split('class="card pane"').length-1,8);
element('allocate').onclick();run("reset(D.presets[5])");
click('burn');click('burn');assert.equal(run('free(state)'),0);click('rest');assert.equal(run('free(state)'),2);
element('weave').onclick();change({veil:'1'},'mandate');assert.equal(run('validate(draft)'),'');
change({veil:'1'},'war');assert.ok(run('validate(draft)').includes('once'));
change({veil:'1'},'mandate');click('commit');assert.equal(run('state.positions[1].id'),'mandate');
assert.ok(run("D.veils.every(v=>Number.isFinite(1)&&!terms({id:v.id,slot:v.slot[0],e:5},state).includes('NaN'))"));
console.log('Workbench logic passed (20 levels, 6 presets, 50 entries, keyboard, slots, burn, rest and commit).');
run("reset(D.presets[2]);focus=4;render()");
const issue=id=>events.contentclick({target:{id}});
assert.match(element('content').innerHTML,/4 attendants · 6 m reach/);
issue('jobLamplighter');assert.ok(run("orders.has('Lamplighter')&&!paid"));
issue('call');assert.ok(!run('called'));
issue('call');assert.ok(run("called&&orders.has('Lamplighter')"));
click('advance');assert.equal(run('orders.size'),0);
run('move(1,2);move(4,1)');click('commit');
assert.ok(run("paid&&terms(state.positions[4],state).startsWith('5 attendants')"));
issue('jobLamplighter');assert.ok(run("paid&&orders.has('Lamplighter')"));
console.log('Free orders, recall, and simultaneous redistribution passed.');
