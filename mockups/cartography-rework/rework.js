// Cartography rework mockup: the map is the whole panel; a node drawer slides in on the right when a tile is
// picked; the Map table (treasure maps, scouting reports, sea charts) is a button that opens a window.
const G=["WWWWWWWWWWWWWWWWWWWW","WWWWWGGGGGSSWWWWWWWW","WWWPPPPXXGSSSSSSWZZZ","WWPPPPPGGHSSSSSRSWWW","WWPPPPGGHHHHHGGRGGWW","WGPPMMGHHHHHGGGRRRGW","GGGMMMGHHLKLGGGRGGGW","MMMMMMCCLKKLLFRRFGGG","MMMMMMCCLLLFFFFRFFGG","GGMMMMMGGGCFFFFRRGGW","GGGGGGGGGGGFFFFFFRWW","UGGGGAAGGTTFFFFGGGWW","UUGGGGGGTTTGFWFGGWWW","WWWWWWWWWWWWWWIIWWWW","WWWWWWWWWWWWWWIWWWWW"];
const LV={G:1,A:5,F:10,R:15,C:20,M:25,H:30,P:35,L:40,U:45,K:50,X:60,S:70,Z:85};
const at=(c,r)=>G[r][c], K=(c,r)=>c+','+r, TP=40;
const chartable=(c,r)=>!'TWI'.includes(at(c,r));
const nb=(c,r)=>[[1,0],[-1,0],[0,1],[0,-1]].map(([x,y])=>[c+x,r+y]).filter(([x,y])=>x>=0&&y>=0&&x<20&&y<15);
const I=(n,cls='')=>`<img class="${cls}" src="${n}.png">`;
function tiles(o){
 let h='';
 for(let r=0;r<15;r++)for(let c=0;c<20;c++){
  if(!chartable(c,r))continue;const k=K(c,r);let cls;
  if(o.charted.has(k))cls='';
  else{const reach=nb(c,r).some(([x,y])=>at(x,y)=='T'||o.charted.has(K(x,y)));cls=!reach?'fog':LV[at(c,r)]<=o.level?'reach':'rlock';}
  if(k==o.target)cls+=' target';if(k==o.picked)cls+=' picked';
  const p=o.prog[k];
  h+=`<div class="t ${cls}" style="left:${c*TP}px;top:${r*TP}px">${k==o.poi?'<div class="poi"></div>':''}${p!=null?`<div class="pb"><i style="width:${p*100}%"></i></div>`:''}</div>`;}
 const m=o.target||o.picked;
 if(m){const [mc,mr]=m.split(',').map(Number);h+=`<img class="mk" src="map_marker.png" style="left:${(mc+.5)*TP}px;top:${(mr+.6)*TP}px">`;}
 return h;
}
const tag=(t,c='')=>`<span class="tag ${c}">${t}</span>`;
const bar=f=>`<div class="bar"><i style="width:${Math.max(f*100,2)}%;background:var(--gold)"></i></div>`;
const ribbon=(t,off)=>`<div class="ribbon big ${off?'off':''}"><img class="tl" src="tail_l.png"><img class="tr" src="tail_r.png"><button><span class="dia"></span>${t}<span class="dia"></span></button></div>`;
const legend=`<div class="legend"><span><i class="sw" style="background:#5d7a3e"></i>Charted</span><span><i class="sw" style="border-color:var(--gb);background:rgba(52,48,44,.4)"></i>In reach</span><span><i class="sw" style="border-color:var(--dim);background:#2a2724"></i>Locked</span><span><img src="map_poi.png" style="width:14px;height:14px">Point of interest</span></div>`;
function strip(h){
 return `<div class="bc strip"><div class="frame"><img src="cartography.png"><span class="tag ft">LV ${h.lv}</span></div>
 <div class="who"><div class="nm">CARTOGRAPHY<small>${h.xp}</small></div>${bar(h.xf)}<div class="pf"><img src="icon_proficiency.png">Cartography proficiency ${h.pf}</div></div>
 <div class="chips"><div class="chipp">All land ${bar(h.lc/197)}<b>${h.lc} / 197</b></div><div class="chipp">Points of interest ${bar(h.pc/15)}<b>${h.pc} / 15</b></div></div>
 <div class="rt"><div class="btn it">${I('treasure_map')}MAP TABLE${h.lv<25?tag('LV 25','d cnt2'):''}</div><div class="ibn">${I('icon_about')}</div></div></div>`;
}
function drawer(d){
 return `<div class="drawer"><div class="x">${I('icon_close')}</div>
  <div class="hd">${tag(d.status,d.statusC||'')}<span class="co">TILE ${d.tile}</span></div>
  <div class="hero"><div class="frame"><img src="${d.art}.png">${tag('LV '+d.lv,'ft')}</div>
   <h1>${d.title}</h1><div class="terr">${d.terr}</div></div>
  <div class="desc">${d.desc}</div>
  ${d.why?`<div class="why">${I('lock')}${d.why}</div>`:''}
  <div class="timer"><i style="width:${d.tp*100}%"></i><span>${I('icon_time')}${d.sec}</span><span>${I('icon_xp')}${d.xp}</span></div>
  <div class="cnt"><i style="width:${d.done/d.of*100}%"></i><span>${d.cntT} ${d.done} / ${d.of}</span></div>
  ${d.reward?`<div class="rw">REWARD ${d.reward}</div>`:''}
  ${d.gives?`<div class="gives">${d.gives}</div>`:''}
  ${ribbon(d.act,d.off)}<div class="acthint">${d.hint}</div></div>`;
}
function stage(o,cap,d){
 return `<div class="stage"><div class="mapv ${d?'left':'center'}">${tiles(o)}</div>
  <div class="mapcap" style="${d?'left:420px':''}"><span class="dia"></span>${cap}<span class="dia"></span></div>
  ${d?'':`<div class="zoom"><div>+</div><div>−</div></div>`}
  <div class="ov bl"><div class="segw">AUTO EXPLORE<div class="seg"><span class="${o.auto?'':'sel'}">Off</span><span class="${o.auto?'sel':''}">On</span></div></div></div>
  ${d?'':`<div class="ov br">${legend}</div>`}
  ${d?drawer(d):''}</div>`;
}
function recipe(r,lv){
 const locked=lv<r.lv;
 return `<div class="rec ${r.sel?'sel':''} ${locked?'locked':''}"><div class="frame"><img src="${r.art}.png">${tag('LV '+r.lv,'ft'+(locked?' d':''))}</div>
  <h2>${r.name}</h2>
  <div class="timer"><i style="width:${(r.tp||0)*100}%"></i><span>${I('icon_time')}${r.sec}</span><span>${I('icon_xp')}${r.xp}</span></div>
  <div class="ins">${r.ins.map(i=>`<div class="in ${i.low?'low':''}">${I(i.art)}<b>${i.n}</b><small>/ ${i.have}</small></div>`).join('')}</div>
  <div class="out">${r.out}</div>
  ${locked?`<div class="btn" style="color:var(--dim)">${I('lock')}&nbsp; LEVEL ${r.lv}</div>`:`<div class="btn ${r.sel?'':'pri'}">${r.sel?'STOP':'DRAW'}</div>`}</div>`;
}
function mapTable(lv){
 const R=[
  {name:'Treasure Map',art:'draw_treasure_map',lv:25,sec:'10.0s',xp:'30 xp',tp:.4,sel:true,ins:[{art:'parchment',n:2,have:148},{art:'glyph_earth',n:1,have:63}],out:'<b>1 Treasure Map</b>: open it for coins, gold ore and gems'},
  {name:'Scouting Report',art:'draw_scouting_report',lv:30,sec:'6.0s',xp:'26 xp',ins:[{art:'parchment',n:1,have:148},{art:'glyph_air',n:2,have:0,low:true}],out:'<b>2 Scouting Reports</b>'},
  {name:'Sea Chart',art:'draw_sea_chart',lv:40,sec:'7.0s',xp:'34 xp',ins:[{art:'parchment',n:2,have:148},{art:'glyph_water',n:2,have:12}],out:'<b>1 Sea Chart</b>: your own boat\'s voyages carry one'}];
 return `<div class="veil"></div><div class="bc win"><div class="whead"><div class="plank big"><span>◆ MAP TABLE ◆</span></div><div class="x">${I('icon_close')}</div></div>
  <div class="wsub">Draw maps from parchment and glyph ink.</div>
  <div class="recs">${R.map(r=>recipe(r,lv)).join('')}</div></div>`;
}
const set=a=>new Set(a);
const C10=['8,11','7,11','7,12','6,12','8,10','7,10','6,11','5,12','4,12','9,10'];
const H1={lv:4,xp:'210 / 388 xp',xf:.54,pf:'6%',lc:10,pc:1};
const GRASS={title:'Grassland',terr:'GRASSLAND',art:'survey_grassland',lv:1,desc:'Traverse the open fields around town, pacing out every hedge and hill.',sec:'3.0s',xp:'8 xp'};
const SHOTS=[
 ['A · Opens maximized: the map is the whole panel. No node sections; the slim strip keeps level, progress and the MAP TABLE button',
  ()=>strip(H1)+stage({charted:set(C10),level:4,prog:{},auto:false,poi:'7,10'},'Click a gold-edged tile to see it',null)],
 ['B · Click a tile: its node slides in on the right (the map slides left to make room). Click again or the ribbon to survey',
  ()=>strip(H1)+stage({charted:set(C10),level:4,picked:'6,10',prog:{},auto:false,poi:'7,10'},'Grassland · tile 6,10',
   Object.assign({status:'IN REACH',tile:'6,10',tp:0,cntT:'SURVEYS',done:13,of:20,act:'SURVEY HERE',hint:'or click the tile again'},GRASS))],
 ['C · Surveying one tile while looking at another: the point of interest shows its reward and EXPLORE',
  ()=>strip(H1)+stage({charted:set(C10),level:4,target:'6,10',picked:'7,10',prog:{'6,10':.65,'7,10':.25},auto:true,poi:'7,10'},'Surveying Grassland (6,10) · 14 / 20',
   {status:'POINT OF INTEREST',tile:'7,10',title:'Old Barn',terr:'GRASSLAND',art:'survey_grassland',lv:5,desc:'A leaning barn, door off its hinges. Something has been living in the hayloft.',sec:'3.0s',xp:'80 xp',tp:0,cntT:'EXPLORE',done:4,of:16,
    reward:`<span class="chipi">${I('coins')}250</span><span class="chipi">${I('wheat_seed')}5 Wheat seed</span>`,act:'EXPLORE',hint:'once explored, the sign fades'})],
 ['D · A locked tile: what it needs and what charting its land opens; the main action greys out',
  ()=>strip(H1)+stage({charted:set(C10.concat(['10,10'])),level:4,picked:'10,9',prog:{},auto:false,poi:'7,10'},'Copper Hills · tile 10,9',
   {status:'LOCKED',statusC:'d',tile:'10,9',title:'Copper Hills',terr:'WILD LANDS',art:'survey_copper_hills',lv:20,desc:'Rolling hills streaked green with copper. Old mine shafts dot the slopes.',why:'Needs Cartography level 20',sec:'4.0s',xp:'22 xp',tp:0,cntT:'SURVEYS',done:0,of:20,
    gives:'Chart <b>5 Copper Hills tiles</b> to open the <b>Copper Hills Seam</b> in Mining (copper and tin, 2 each).',act:'LEVEL 20',off:true,hint:'16 levels to go'})],
 ['E · MAP TABLE opens a window with the three maps; the map stays behind it',
  ()=>strip({lv:27,xp:'1,240 / 3,000 xp',xf:.41,pf:'31%',lc:84,pc:7})+stage({charted:set(C10),level:27,prog:{},auto:false,poi:'7,10'},'Click a gold-edged tile to see it',null)+mapTable(27)],
];
document.getElementById('out').innerHTML=SHOTS.map((s,i)=>`<div class="shot" id="s${i}"><div class="lead"><b>${s[0]}</b></div>${s[1]()}</div>`).join('');
