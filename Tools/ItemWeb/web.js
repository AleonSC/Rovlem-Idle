// Lemrov item web: reads data.json (Tools/ItemWeb/ItemWeb.cs) and atlas.png (atlas.py). Plain script, no build step.
{
const KINDS={craft:['Recipe','#e2b54a'],gather:['Gathered','#6fae5a'],drop:['Drop or find','#d0533c'],contains:['Found inside','#b07bd6'],reward:['Quest reward','#4fa3d1'],buy:['Shop','#d9d0b8'],use:['Spent on','#c98a52']};
const HUBC={skill:'#6fae5a',monster:'#d0533c',quest:'#4fa3d1',upgrade:'#c98a52',spell:'#8d7be0',god:'#f0d070',shop:'#d9d0b8'};
const BUSY=40; // items with this many links or more are "busiest" (Coins, Feather, Bones...)
const on=Object.fromEntries(Object.keys(KINDS).map(k=>[k,true]));
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const $=id=>document.getElementById(id);
const cv=$('cv'),ctx=cv.getContext('2d'),stage=$('stage'),tip=$('tip'),S=$('side');
const atlas=new Image();atlas.src='atlas.png';
let N=[],E=[],R=[],SK={},byId=new Map(),outE=new Map(),inE=new Map(),byHash=new Map();
let focus=null,pathTo=null,pathRes=null,depth=2,group=false,hideBusy=false,mark=null,markKey=null,checksOpen=false;
let sim=null,vis=[],visE=[],tr=d3.zoomIdentity,hover=null,checks=null;
const hashOf=id=>id.replace(/[^A-Za-z0-9]+/g,'-');
const fmt=x=>x>=100?Math.round(x).toLocaleString():x>=10?x.toFixed(1).replace(/\.0$/,''):(+x.toFixed(2)).toString();

fetch('data.json').then(r=>r.json()).then(d=>{
  d.items.forEach((it,i)=>N.push({...it,item:true,ix:i}));
  d.hubs.forEach(h=>N.push({...h,item:false}));
  d.skills.forEach(s=>SK[s.id]=s);SK.combat={id:'combat',name:'Combat',color:'#d0533c'};
  R=d.recipes;
  N.forEach(n=>{byId.set(n.id,n);byHash.set(hashOf(n.id),n);outE.set(n.id,[]);inE.set(n.id,[])});
  const seen=new Set();
  d.edges.forEach(([a,b,k,l,r,c,sk,lv])=>{const key=a+'|'+b+'|'+l;if(seen.has(key)||a===b)return;seen.add(key);
    const e={s:byId.get(a),t:byId.get(b),k,l,r,c,sk,lv};E.push(e);outE.get(a).push(e);inE.get(b).push(e)});
  N.forEach(n=>{n.deg=outE.get(n.id).length+inE.get(n.id).length;n.busy=n.item&&n.deg>=BUSY;n.skill=skillOf(n)});
  $('count').textContent=d.items.length+' items · '+E.length+' links';
  $('names').innerHTML=N.filter(n=>n.item).map(n=>`<option value="${esc(n.name)}">`).join('');
  checks=runChecks();
  legend();$('load').remove();
  route();addEventListener('hashchange',route);
});

// ---------- derived facts ----------
function skillOf(n){
  if(!n.item)return n.kind==='skill'?n.id.slice(6):n.kind==='monster'?'combat':null;
  for(const e of inE.get(n.id))if((e.k==='gather'||e.k==='craft')&&SK[e.sk])return e.sk;
  for(const e of inE.get(n.id))if(e.k==='drop'&&e.sk)return e.sk;
  return null}
const sell=id=>byId.get(id)?.sell||0;
function value(r){const rec=R[r];let i=0,o=0;
  rec.ins.forEach(([id,n,x])=>{if(!x)i+=n*sell(id)});
  rec.outs.forEach(([id,mn,mx,ch])=>o+=(mn+mx)/2*ch*sell(id));return {i,o}}
const loses=r=>{const v=value(r);return v.i>0&&v.o<v.i-0.01};

// Cheapest way to get an item: the source whose highest level needed is lowest (then the smallest total).
const memo=new Map();
function best(id,stack=new Set()){
  if(memo.has(id))return memo.get(id);
  if(stack.has(id))return null;
  stack.add(id);let win=null;
  for(const e of inE.get(id)){
    const req={};const need=(sk,lv)=>{if(sk&&lv>(req[sk]||0))req[sk]=lv};need(e.sk,e.lv);let ok=true;
    const sub=x=>{const b=best(x,stack);if(!b){ok=false;return}for(const k in b.req)need(k,b.req[k])};
    if(e.k==='craft'&&e.r>=0)R[e.r].ins.forEach(([x,,opt])=>{if(!opt)sub(x)});
    else if(e.k==='craft'||e.k==='contains')sub(e.s.id);
    if(!ok)continue;
    const lv=Object.values(req),score=[lv.length?Math.max(...lv):0,lv.reduce((a,b)=>a+b,0),e.k==='reward'?1:0];
    if(!win||score[0]<win.score[0]||score[0]===win.score[0]&&(score[1]<win.score[1]||score[1]===win.score[1]&&score[2]<win.score[2]))win={req,e,score}}
  stack.delete(id);
  if(stack.size===0||win)memo.set(id,win);
  return win}
// The route that makes it: its easiest recipe, with each part made the same way (or gathered/dropped if nothing makes it).
const mmemo=new Map();
function mk(id,stack=new Set()){
  if(mmemo.has(id))return mmemo.get(id);
  if(stack.has(id))return null;
  stack.add(id);let win=null;
  for(const e of inE.get(id)){
    if(!(e.k==='craft'&&e.r>=0))continue;
    const req={};const need=(sk,lv)=>{if(sk&&lv>(req[sk]||0))req[sk]=lv};need(e.sk,e.lv);let ok=true;
    R[e.r].ins.forEach(([x,,opt])=>{if(opt||!ok)return;const b=mk(x,stack)||best(x);if(!b){ok=false;return}for(const k in b.req)need(k,b.req[k])});
    if(!ok)continue;
    const lv=Object.values(req),score=[Math.max(0,...lv),lv.reduce((a,b)=>a+b,0)];
    if(!win||score[0]<win.score[0]||score[0]===win.score[0]&&score[1]<win.score[1])win={req,e,score}}
  stack.delete(id);
  if(stack.size===0||win)mmemo.set(id,win);
  return win}
function raw(id,qty,acc,stack,d){
  const b=mk(id);
  if(b&&b.e.k==='craft'&&b.e.r>=0&&d<12&&!stack.has(id)){
    const rec=R[b.e.r],row=rec.outs.find(o=>o[0]===id),per=row?(row[1]+row[2])/2*row[3]:0;
    if(per>0){stack.add(id);rec.ins.forEach(([x,n,opt])=>{if(!opt)raw(x,n*qty/per,acc,stack,d+1)});stack.delete(id);return}}
  acc[id]=(acc[id]||0)+qty}

function runChecks(){
  const items=N.filter(n=>n.item);
  const madeBy=n=>inE.get(n.id).some(e=>e.k==='craft'&&e.r>=0);
  const unused=items.filter(n=>!outE.get(n.id).length&&!n.self);
  const lose=[];R.forEach((r,i)=>{const n=r.outs.length&&byId.get(r.outs[0][0]);if(n&&!r.name.startsWith('Quest · ')&&loses(i))lose.push([n,i])});
  return [
    {key:'nosource',name:'No source',about:'Nothing gives these: no recipe, drop, reward, shop or container. CI fails on any.',list:items.filter(n=>!inE.get(n.id).length).map(n=>[n,'no source'])},
    {key:'unused',name:'Sell fodder',about:'Nothing uses these and they have no use of their own (not worn, eaten, lit, placed...): only good for selling.',list:unused.map(n=>[n,'sells for '+n.sell+'g'])},
    {key:'deadend',name:'Dead ends',about:'Made by a recipe, then used for nothing: the work only pays in xp and coins.',list:unused.filter(madeBy).map(n=>[n,inE.get(n.id).find(e=>e.k==='craft').l])},
    {key:'losing',name:'Losing recipes',about:'Recipes whose average output sells for less than their inputs (quest steps left out).',list:lose.map(([n,i])=>{const v=value(i);return [n,SK[R[i].skill].name+': '+R[i].name+' · in '+fmt(v.i)+'g → out '+fmt(v.o)+'g']})},
  ]}

// ---------- routing ----------
function go(id){location.hash=hashOf(id)}
function goPath(a,b){location.hash=hashOf(a)+'--to--'+hashOf(b)}
function route(){
  const h=location.hash.slice(1),m=h.split('--to--');
  if(h==='checks'){focus=pathTo=null;checksOpen=true}
  else{checksOpen=false;focus=byHash.get(m[0])||null;pathTo=m[1]?byHash.get(m[1])||null:null;if(!focus)pathTo=null}
  if(!checksOpen&&!focus){mark=null;markKey=null}
  $('all').classList.toggle('sel',!focus&&!checksOpen);$('checks').classList.toggle('sel',checksOpen);
  build();side()}

// ---------- layout ----------
const hidden=n=>hideBusy&&n.busy&&n!==focus&&n!==pathTo;
function findPath(a,b,live){
  const bfs=(from,to)=>{const prev=new Map([[from,null]]);let fr=[from];
    while(fr.length){const nx=[];for(const n of fr)for(const e of outE.get(n.id)){if(!live.has(e)||prev.has(e.t))continue;prev.set(e.t,e);if(e.t===to){const p=[];let x=to;while(prev.get(x)){p.unshift(prev.get(x));x=prev.get(x).s}return p}nx.push(e.t)}fr=nx}return null};
  const f=bfs(a,b);if(f)return {edges:f,dir:1};const r=bfs(b,a);return r?{edges:r,dir:-1}:null}
function build(){
  let nodes,edges;
  const liveArr=E.filter(e=>on[e.k]&&!hidden(e.s)&&!hidden(e.t)),live=new Set(liveArr);
  pathRes=null;
  if(focus&&pathTo){
    pathRes=findPath(focus,pathTo,live);
    if(pathRes){const seq=[pathRes.dir>0?focus:pathTo,...pathRes.edges.map(e=>e.t)];nodes=seq;edges=pathRes.edges;
      const off=pathRes.dir>0?0:-(seq.length-1);seq.forEach((n,i)=>n.lvl=i+off)}
    else{nodes=[focus,pathTo];edges=[];focus.lvl=0;pathTo.lvl=1}
  }else if(focus){
    // walk upstream (sources) and downstream (uses) separately, so the chain reads left to right
    const lv=new Map([[focus,0]]),es=new Set();
    const walk=dir=>{let fr=[focus];for(let d=1;d<=depth&&fr.length;d++){const nx=[];fr.forEach(n=>{(dir<0?inE:outE).get(n.id).forEach(e=>{if(!live.has(e))return;const m=dir<0?e.s:e.t;es.add(e);if(!lv.has(m)){lv.set(m,dir*d);nx.push(m)}})});fr=nx}};
    walk(-1);walk(1);nodes=[...lv.keys()];nodes.forEach(n=>n.lvl=lv.get(n));
    const ns=new Set(nodes);edges=liveArr.filter(e=>es.has(e)&&ns.has(e.s)&&ns.has(e.t));
  }else{const used=new Set();liveArr.forEach(e=>{used.add(e.s);used.add(e.t)});nodes=N.filter(n=>!hidden(n)&&(used.has(n)||n.item));edges=liveArr;nodes.forEach(n=>n.lvl=null)}
  vis=nodes;visE=edges;
  if(sim)sim.stop();
  const H=stage.clientHeight,lay=focus!=null;
  vis.forEach(n=>{if(n.x==null||lay){n.x=(lay?n.lvl*160:0)+Math.random()*40;n.y=Math.random()*H-H/2}n.fx=n.fy=null});
  if(lay&&!pathTo)focus.fx=focus.fy=0;
  const links=visE.map(e=>({source:e.s,target:e.t}));
  sim=d3.forceSimulation(vis).alphaDecay(lay?0.04:0.02)
    .force('link',d3.forceLink(links).distance(lay?90:40).strength(lay?0.3:group?0.02:0.6))
    .force('charge',d3.forceManyBody().strength(lay?-260:-70).distanceMax(lay?600:400))
    .force('collide',d3.forceCollide(lay?30:14))
    .on('tick',draw);
  if(lay)sim.force('x',d3.forceX(n=>n.lvl*190).strength(0.8)).force('y',d3.forceY(0).strength(pathTo?0.3:0.04));
  else if(group){const C=centers();sim.force('x',d3.forceX(n=>(C[n.skill]||C._).x).strength(0.5)).force('y',d3.forceY(n=>(C[n.skill]||C._).y).strength(0.5))}
  else sim.force('x',d3.forceX(0).strength(0.03)).force('y',d3.forceY(0).strength(0.03));
  fit(lay?1:group?0.3:0.45)}
let C0=null;
function centers(){if(C0)return C0;const ids=[...Object.keys(SK)];C0={};
  ids.forEach((id,i)=>{const a=i/ids.length*Math.PI*2,r=1100;C0[id]={x:Math.cos(a)*r,y:Math.sin(a)*r*0.75}});C0._={x:0,y:0};return C0}
function fit(k){const W=stage.clientWidth,H=stage.clientHeight;tr=d3.zoomIdentity.translate(W/2,H/2).scale(k);d3.select(cv).call(zoom.transform,tr)}

// ---------- side panel ----------
function icon(n){if(n.item){const x=(n.ix%26)*32,y=Math.floor(n.ix/26)*32;return `<span class="ic" style="background-position:-${x}px -${y}px"></span>`}return `<span class="hb"><i style="border-color:${HUBC[n.kind]};background:${HUBC[n.kind]}55"></i></span>`}
function rowHtml(n,sub,extra=''){return `<div class="row" data-id="${esc(n.id)}">${icon(n)}<div><b>${esc(n.name)}</b><span>${esc(sub)}${extra}</span></div></div>`}
function bindRows(el){el.querySelectorAll('.row').forEach(r=>r.onclick=()=>go(r.dataset.id))}
function vtag(r){if(r<0||r==null)return '';const v=value(r);if(!v.i)return '';return ` · <span class="${v.o<v.i-0.01?'loss':'gain'}">in ${fmt(v.i)}g → out ${fmt(v.o)}g</span>`}
function edgeSub(e,dir){let s=e.l;if(e.k==='craft'&&e.c>0&&dir<0)s+=' · takes '+e.c;if(e.k==='craft'&&e.r>=0&&dir>0){const o=R[e.r].outs.find(x=>x[0]===e.t.id);if(o)s+=' · '+(e.c?e.c+' → ':'')+(o[1]===o[2]?o[1]:o[1]+'-'+o[2])+(o[3]<1?' ('+fmt(o[3]*100)+'%)':'')}return s}
function chips(req){const k=Object.keys(req);return k.length?'<div class="req">'+k.sort((a,b)=>req[b]-req[a]).map(s=>`<span>${esc((SK[s]||{name:s}).name)} ${req[s]}</span>`).join('')+'</div>':'<div class="meta">No level needed.</div>'}

function side(){
  if(checksOpen)return checksPanel();
  if(!focus)return intro();
  const n=focus,ins=inE.get(n.id),outs=outE.get(n.id);
  const grp=(list,pick,dir)=>{const g={};list.forEach(e=>{(g[KINDS[e.k][0]]??=[]).push(e)});
    return Object.entries(g).map(([k,es])=>`<h3>${esc(k)} (${es.length})</h3>`+es.map(e=>rowHtml(pick(e),edgeSub(e,dir),dir>0&&e.k==='craft'||dir<0&&e.k==='craft'?vtag(e.r):'')).join('')).join('')};
  let h=`<h2>${icon(n)}${esc(n.name)}</h2><div class="meta">${n.item?esc(n.cat)+(n.sell?' · sells for '+n.sell+'g':'')+' · '+n.deg+' links':esc(n.kind)+(n.info?' · '+esc(n.info):'')}</div>${n.desc?`<div class="desc">${esc(n.desc)}</div>`:''}`;
  h+=`<div class="path"><input id="pto" list="names" placeholder="Path to another item…" aria-label="Path to another item" value="${pathTo?esc(pathTo.name):''}"><button id="pgo">Path</button></div>`;
  if(pathTo)h+=pathPanel();
  if(n.item){const b=best(n.id);
    h+='<h3 style="font-size:16px">Levels to get it</h3>'+(b?chips(b.req)+`<div class="meta">via ${esc(b.e.l)}</div>`:'<div class="meta">No known way.</div>');
    const m=mk(n.id);
    if(m&&(!b||m.e!==b.e||JSON.stringify(m.req)!==JSON.stringify(b.req)))h+='<h3 style="font-size:16px">Levels to make it</h3>'+chips(m.req)+`<div class="meta">via ${esc(m.e.l)}, its parts made the same way and raw parts got the easiest way</div>`;
    if(m){const acc={};raw(n.id,1,acc,new Set(),0);const rows=Object.entries(acc).filter(([id])=>id!==n.id).sort((a,b)=>b[1]-a[1]);
      if(rows.length)h+='<h3 style="font-size:16px">Raw materials for one</h3>'+rows.map(([id,q])=>rowHtml(byId.get(id),'× '+fmt(q))).join('')+`<div class="meta">Average amounts per item made, following each part's recipe down to gathered or dropped items.</div>`}}
  h+='<h3 style="font-size:16px">Where it comes from</h3>'+(ins.length?grp(ins,e=>e.s,1):'<div class="meta">No recorded source.</div>');
  h+='<h3 style="font-size:16px">What it is used for</h3>'+(outs.length?grp(outs,e=>e.t,-1):'<div class="meta">'+(n.self?'Nothing uses it up: it has a use of its own.':'Not used in anything.')+'</div>');
  S.innerHTML=h;S.scrollTop=0;bindRows(S);
  const pto=$('pto'),run=()=>{const t=pto.value.trim().toLowerCase(),m=N.find(x=>x.item&&x.name.toLowerCase()===t)||N.find(x=>x.item&&x.name.toLowerCase().includes(t));if(m&&m!==focus)goPath(focus.id,m.id)};
  $('pgo').onclick=run;pto.onkeydown=e=>{if(e.key==='Enter')run()};pto.onchange=run}
function pathPanel(){
  if(!pathRes)return `<h3 style="font-size:16px">Path to ${esc(pathTo.name)}</h3><div class="meta">No chain links these two${hideBusy?' (busiest items are hidden: show them for more routes)':''}.</div>`;
  const es=pathRes.edges;
  return `<h3 style="font-size:16px">${pathRes.dir>0?esc(focus.name)+' leads to '+esc(pathTo.name):esc(pathTo.name)+' leads to '+esc(focus.name)} in ${es.length} step${es.length>1?'s':''}</h3>`+
    rowHtml(es[0].s,'start')+es.map(e=>rowHtml(e.t,edgeSub(e,1))).join('')}
function intro(){
  const cats={};N.forEach(n=>{if(n.item)cats[n.cat]=(cats[n.cat]||0)+1});
  S.innerHTML=`<h2>Every item, connected</h2><p class="meta">Each sprite is an item. Lines run from what goes in to what comes out: recipes, gathering, drops, quest rewards, shop buys and the things items are spent on.</p><p>Search for an item or click one to see its whole chain: sources on the left, uses on the right. Pick a second item to find the path between them.</p>`+
    '<h3>What is in it</h3>'+Object.entries(cats).sort((a,b)=>b[1]-a[1]).map(([c,n])=>`<div class="meta">${esc(c)}: <b>${n}</b></div>`).join('')+
    '<h3>Checks</h3>'+checks.map(c=>`<div class="meta">${esc(c.name)}: <b>${c.list.length}</b></div>`).join('')+'<p><button id="openchk">Open checks</button></p>'+
    '<h3>Most connected</h3>'+N.filter(n=>n.item).sort((a,b)=>b.deg-a.deg).slice(0,10).map(n=>rowHtml(n,n.deg+' links')).join('');
  S.scrollTop=0;bindRows(S);$('openchk').onclick=()=>location.hash='checks'}
function checksPanel(){
  const cur=checks.find(c=>c.key===markKey);
  S.innerHTML=`<h2>Checks</h2><p class="meta">Pick one to light those items up in the web.</p><div class="chk">`+
    checks.map(c=>`<button data-c="${c.key}" class="${c.key===markKey?'sel':''}">${esc(c.name)}<b>${c.list.length}</b></button>`).join('')+'</div>'+
    (cur?`<h3>${esc(cur.name)}</h3><p class="meta">${esc(cur.about)}</p>`+(cur.list.length?cur.list.map(([n,sub])=>rowHtml(n,sub)).join(''):'<div class="meta">None. All good.</div>'):'');
  bindRows(S);
  S.querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>{const c=checks.find(x=>x.key===b.dataset.c);
    if(markKey===c.key){markKey=null;mark=null}else{markKey=c.key;mark=new Set(c.list.map(x=>x[0]))}checksPanel();draw()})}

// ---------- drawing ----------
function size(){const r=devicePixelRatio||1;cv.width=stage.clientWidth*r;cv.height=stage.clientHeight*r;draw()}
new ResizeObserver(size).observe(stage);
function rel(n){if(mark&&!focus)return mark.has(n);if(!hover)return true;if(n===hover)return true;return visE.some(e=>(e.s===hover&&e.t===n)||(e.t===hover&&e.s===n))}
function draw(){
  const r=devicePixelRatio||1,lay=focus!=null;
  ctx.setTransform(r,0,0,r,0,0);ctx.clearRect(0,0,cv.width,cv.height);
  ctx.translate(tr.x,tr.y);ctx.scale(tr.k,tr.k);
  const sz=lay?32:20,ink=getComputedStyle(document.body).color,bg=getComputedStyle(document.body).backgroundColor;
  if(group&&!lay){ctx.font='700 56px Cinzel,serif';ctx.textAlign='center';ctx.globalAlpha=0.6;
    for(const id in SK){const ns=vis.filter(n=>n.skill===id);if(!ns.length)continue;
      const x=ns.reduce((a,n)=>a+n.x,0)/ns.length,y=Math.min(...ns.map(n=>n.y));ctx.fillStyle=SK[id].color;ctx.fillText(SK[id].name,x,y-30)}}
  const dim=mark&&!lay;
  for(const e of visE){const hot=hover&&(e.s===hover||e.t===hover);
    ctx.globalAlpha=dim?0.05:hover?(hot?0.95:0.06):(lay?0.75:0.4);ctx.strokeStyle=KINDS[e.k][1];ctx.lineWidth=(hot||pathTo?2.4:1.2)/Math.sqrt(tr.k);
    ctx.beginPath();ctx.moveTo(e.s.x,e.s.y);
    if(lay){const mx=(e.s.x+e.t.x)/2;ctx.bezierCurveTo(mx,e.s.y,mx,e.t.y,e.t.x,e.t.y)}else ctx.lineTo(e.t.x,e.t.y);ctx.stroke();
    if(lay||hot){const a=Math.atan2(e.t.y-e.s.y,e.t.x-e.s.x),aa=lay?0:a,bx=e.t.x-Math.cos(aa)*sz*.6,by=e.t.y-Math.sin(aa)*sz*.6;
      ctx.fillStyle=KINDS[e.k][1];ctx.beginPath();ctx.moveTo(bx,by);ctx.lineTo(bx-8*Math.cos(aa-.4),by-8*Math.sin(aa-.4));ctx.lineTo(bx-8*Math.cos(aa+.4),by-8*Math.sin(aa+.4));ctx.fill();
      if(lay&&e.k==='craft'&&e.c>1&&ctx.globalAlpha>0.3){ctx.fillStyle=ink;ctx.font='600 12px "Alegreya Sans",sans-serif';ctx.textAlign='center';ctx.fillText('×'+e.c,bx-16,by-5)}}}
  ctx.imageSmoothingEnabled=false;
  for(const n of vis){const on=rel(n);ctx.globalAlpha=on?1:dim?0.08:0.15;
    const s=n===focus||n===pathTo?sz*1.6:sz;
    if(n.item){
      if(group&&!lay&&n.skill&&SK[n.skill]){ctx.fillStyle=SK[n.skill].color;ctx.globalAlpha*=0.55;ctx.fillRect(n.x-s/2-2,n.y-s/2-2,s+4,s+4);ctx.globalAlpha=on?1:0.15}
      if(n===focus||n===hover||n===pathTo||dim&&on){ctx.fillStyle=dim&&on?'#c0392b':'#c8962e';ctx.fillRect(n.x-s/2-3,n.y-s/2-3,s+6,s+6);ctx.fillStyle=bg;ctx.fillRect(n.x-s/2-1,n.y-s/2-1,s+2,s+2)}
      ctx.drawImage(atlas,(n.ix%26)*32,Math.floor(n.ix/26)*32,32,32,n.x-s/2,n.y-s/2,s,s)}
    else{const h=s*0.45;ctx.fillStyle=n.kind==='skill'&&SK[n.skill]?SK[n.skill].color:HUBC[n.kind];ctx.strokeStyle='#8a6420';ctx.lineWidth=1.5;ctx.beginPath();ctx.moveTo(n.x,n.y-h);ctx.lineTo(n.x+h,n.y);ctx.lineTo(n.x,n.y+h);ctx.lineTo(n.x-h,n.y);ctx.closePath();ctx.fill();ctx.stroke()}
    if((lay||tr.k>1.6||n===hover||!n.item&&tr.k>0.7||dim&&on&&tr.k>0.8)&&ctx.globalAlpha>0.5){ctx.fillStyle=ink;ctx.font=`${n===focus?600:400} ${Math.max(11,13/Math.sqrt(tr.k))}px "Alegreya Sans",sans-serif`;ctx.textAlign='center';ctx.fillText(n.name,n.x,n.y+s/2+13)}}
  ctx.globalAlpha=1}

// ---------- input ----------
function pick(ev){const [px,py]=d3.pointer(ev,cv),[x,y]=tr.invert([px,py]),R0=(focus?20:13)/Math.min(1,tr.k)+2;let b=null,bd=R0*R0;
  for(const n of vis){const d=(n.x-x)**2+(n.y-y)**2;if(d<bd){bd=d;b=n}}return b}
const zoom=d3.zoom().scaleExtent([0.05,8]).filter(ev=>!ev.button&&!(ev.type==='mousedown'&&pick(ev))).on('zoom',ev=>{tr=ev.transform;draw()});
d3.select(cv).call(zoom).on('dblclick.zoom',null);
d3.select(cv).call(d3.drag().container(cv).subject(ev=>{const n=pick(ev.sourceEvent);return n?{n,x:ev.x,y:ev.y}:null})
  .on('start',ev=>{ev.subject.moved=false;sim.alphaTarget(0.2).restart();const n=ev.subject.n;n.fx=n.x;n.fy=n.y})
  .on('drag',ev=>{ev.subject.moved=true;const n=ev.subject.n,[x,y]=tr.invert(d3.pointer(ev.sourceEvent,cv));n.fx=x;n.fy=y})
  .on('end',ev=>{sim.alphaTarget(0);const n=ev.subject.n;if(n!==focus){n.fx=n.fy=null}if(!ev.subject.moved)go(n.id)}));
cv.addEventListener('pointermove',ev=>{const n=pick(ev);if(n!==hover){hover=n;draw()}
  cv.style.cursor=n?'pointer':'grab';
  if(n){const b=stage.getBoundingClientRect();tip.style.display='block';tip.style.left=Math.min(ev.clientX-b.left+14,b.width-200)+'px';tip.style.top=(ev.clientY-b.top+14)+'px';
    const sk=n.skill&&SK[n.skill]?' · '+SK[n.skill].name:'';
    tip.innerHTML=`<b>${esc(n.name)}</b><br><span style="color:var(--mute)">${n.item?esc(n.cat):esc(n.kind)}${esc(sk)} · ${inE.get(n.id).length} in · ${outE.get(n.id).length} out</span>`}else tip.style.display='none'});
cv.addEventListener('pointerleave',()=>{hover=null;tip.style.display='none';draw()});
atlas.onload=draw;

function legend(){const L=$('legend');
  L.innerHTML=Object.entries(KINDS).map(([k,[n,c]])=>`<label><input type="checkbox" data-k="${k}" checked><i style="background:${c}"></i>${n}</label>`).join('')+
    `<label class="tog"><input type="checkbox" id="grp">Group by skill</label><label><input type="checkbox" id="busy">Hide busiest (${N.filter(n=>n.busy).length})</label>`;
  L.querySelectorAll('[data-k]').forEach(i=>i.onchange=()=>{on[i.dataset.k]=i.checked;build();if(focus)side()});
  $('grp').onchange=e=>{group=e.target.checked;build()};
  $('busy').onchange=e=>{hideBusy=e.target.checked;build();if(focus)side()};
  $('busy').parentNode.title=('Hides '+N.filter(n=>n.busy).map(n=>n.name).join(', '))}

// search
const q=$('q'),sug=$('sug');let hits=[],sel=0;
function showSug(){const t=q.value.trim().toLowerCase();if(!t){sug.style.display='none';return}
  hits=N.filter(n=>n.name.toLowerCase().includes(t)).sort((a,b)=>a.name.toLowerCase().indexOf(t)-b.name.toLowerCase().indexOf(t)||a.name.length-b.name.length).slice(0,12);sel=0;
  sug.innerHTML=hits.map((n,i)=>`<div class="${i?'':'on'}" data-id="${esc(n.id)}" role="option">${icon(n)}<span>${esc(n.name)} <small style="color:var(--mute)">${esc(n.item?n.cat:n.kind)}</small></span></div>`).join('')||'<div>No match</div>';
  sug.style.display='block';sug.querySelectorAll('[data-id]').forEach(d=>d.onmousedown=e=>{e.preventDefault();pickHit(byId.get(d.dataset.id))})}
function pickHit(n){if(!n)return;q.value='';sug.style.display='none';q.blur();go(n.id)}
q.addEventListener('input',showSug);q.addEventListener('blur',()=>setTimeout(()=>sug.style.display='none',100));
q.addEventListener('keydown',e=>{const rows=sug.querySelectorAll('[data-id]');if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();sel=(sel+(e.key==='ArrowDown'?1:-1)+rows.length)%rows.length;rows.forEach((r,i)=>r.classList.toggle('on',i===sel))}
  else if(e.key==='Enter')pickHit(hits[sel]);else if(e.key==='Escape'){q.value='';showSug()}});

const mainEl=document.querySelector('main'),fold=$('fold');
function setShut(v){mainEl.classList.toggle('shut',v);fold.setAttribute('aria-expanded',String(!v));fold.querySelector('span').textContent=v?'Show details':'Hide details';try{localStorage.setItem('lemrov-web-shut',v?'1':'')}catch(e){}}
fold.onclick=()=>setShut(!mainEl.classList.contains('shut'));
try{if(localStorage.getItem('lemrov-web-shut'))setShut(true)}catch(e){}
$('all').onclick=()=>{history.replaceState(null,'',location.pathname+location.search);route()};
$('checks').onclick=()=>location.hash='checks';
document.querySelectorAll('[data-d]').forEach(b=>b.onclick=()=>{depth=+b.dataset.d;document.querySelectorAll('[data-d]').forEach(x=>x.classList.toggle('sel',x===b));if(focus&&!pathTo)build()});
}
