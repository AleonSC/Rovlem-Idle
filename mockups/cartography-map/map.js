// Cartography expanded map, banner restyle mockup. Three states of the same card.
const G=["WWWWWWWWWWWWWWWWWWWW","WWWWWGGGGGSSWWWWWWWW","WWWPPPPXXGSSSSSSWZZZ","WWPPPPPGGHSSSSSRSWWW","WWPPPPGGHHHHHGGRGGWW","WGPPMMGHHHHHGGGRRRGW","GGGMMMGHHLKLGGGRGGGW","MMMMMMCCLKKLLFRRFGGG","MMMMMMCCLLLFFFFRFFGG","GGMMMMMGGGCFFFFRRGGW","GGGGGGGGGGGFFFFFFRWW","UGGGGAAGGTTFFFFGGGWW","UUGGGGGGTTTGFWFGGWWW","WWWWWWWWWWWWWWIIWWWW","WWWWWWWWWWWWWWIWWWWW"];
const LV={G:1,A:5,F:10,R:15,C:20,M:25,H:30,P:35,L:40,U:45,K:50,X:60,S:70,Z:85};
const at=(c,r)=>G[r][c], K=(c,r)=>c+','+r, TP=28;
const chartable=(c,r)=>!'TWI'.includes(at(c,r));
const nb=(c,r)=>[[1,0],[-1,0],[0,1],[0,-1]].map(([x,y])=>[c+x,r+y]).filter(([x,y])=>x>=0&&y>=0&&x<20&&y<15);
function tiles(o){ // o: charted Set, level, target, picked, prog{key:frac}, poi key
 let h='';
 for(let r=0;r<15;r++)for(let c=0;c<20;c++){
  if(!chartable(c,r))continue;const k=K(c,r);let cls;
  if(o.charted.has(k))cls='';
  else{const reach=nb(c,r).some(([x,y])=>at(x,y)=='T'||o.charted.has(K(x,y)));cls=!reach?'fog':LV[at(c,r)]<=o.level?'reach':'rlock';}
  if(k==o.target)cls+=' target';if(k==o.picked)cls+=' picked';
  const p=o.prog[k];
  h+=`<div class="t ${cls}" style="left:${c*TP}px;top:${r*TP}px">${k==o.poi?'<div class="poi"></div>':''}${p!=null?`<div class="pb"><i style="width:${p*100}%"></i></div>`:''}</div>`;}
 const [mc,mr]=(o.target||o.picked).split(',').map(Number);
 return h+`<img class="mk" src="map_marker.png" style="left:${(mc+.5)*TP}px;top:${(mr+.6)*TP}px;${o.target?'':'opacity:.6'}">`;
}
const tag=(t,c='')=>`<span class="tag ${c}">${t}</span>`;
const sec=(t,n='')=>`<div class="sec">${t}${n?`<small>${n}</small>`:''}<i></i></div>`;
const bar=(f)=>`<div class="bar"><i style="width:${f*100}%;background:var(--gold)"></i></div>`;
const ribbon=(t,off)=>`<div class="ribbon big ${off?'off':''}"><img class="tl" src="tail_l.png"><img class="tr" src="tail_r.png"><button><span class="dia"></span>${t}<span class="dia"></span></button></div>`;
function card(o,s){
 return `<div class="bc mapcard"><div class="fold-btn"><img src="chevron_up.png"></div>
 <div class="mapv">${tiles(o)}
  <div class="mapcap"><span class="dia"></span>${s.cap}<span class="dia"></span></div>
  <div class="mapbtns"><div class="segw">AUTO EXPLORE<div class="seg"><span class="${o.auto?'':'sel'}">Off</span><span class="${o.auto?'sel':''}">On</span></div></div></div>
 </div>
 <div class="side2">
  <div class="hd">${tag(s.status,s.statusC||'')}<span class="co">TILE ${s.tile}</span></div>
  <h1>${s.title}</h1><div class="desc">${s.desc}</div>${s.why?`<div class="why">${s.why}</div>`:''}
  <div class="box node"><div class="frame"><img src="${s.art}.png"><span class="tag ft">LV ${s.lv}</span></div>
   <div class="col"><h2>${s.node}</h2>
    <div class="timer"><i style="width:${s.tp*100}%"></i><span><img src="icon_time.png">${s.sec}</span><span><img src="icon_xp.png">${s.xp}</span></div>
    <div class="cnt"><i style="width:${s.done/s.of*100}%"></i><span>${s.mastT} ${s.done} / ${s.of}</span></div></div></div>
  ${s.reward?`<div class="rw"><span class="lbl">REWARD</span>${s.reward}</div>`:''}
  ${ribbon(s.act,s.off)}<div class="acthint">${s.hint}</div>
  ${sec('PROGRESS')}
  <div class="prog"><span class="n">${s.terr} tiles</span>${bar(s.tc/s.tt)}<span class="v">${s.tc} / ${s.tt}</span>
   <span class="n">All land charted</span>${bar(s.lc/197)}<span class="v">${s.lc} / 197</span>
   <span class="n">Points of interest</span>${bar(s.pf/14)}<span class="v">${s.pf} / 14</span></div>
  <div class="legend"><span><i class="sw" style="background:#5d7a3e"></i>Charted</span><span><i class="sw" style="border-color:var(--gb);background:rgba(52,48,44,.4)"></i>In reach</span><span><i class="sw" style="border-color:var(--dim);background:#2a2724"></i>Locked</span><span><i class="sw" style="background:#28262499;border-color:#3e342b"></i>Uncharted</span><span><img src="map_poi.png" style="width:14px;height:14px">Point of interest</span></div>
 </div></div>`;
}
const set=a=>new Set(a);
const S=[
 [{charted:set([]),level:1,picked:'8,11',prog:{},auto:false},
  {cap:'Click a gold-edged tile to pick it, click again to survey',status:'IN REACH',tile:'8,11',title:'Grassland',desc:'Traverse the open fields around town, pacing out every hedge and hill.',art:'survey_grassland',lv:1,node:'Grassland',tp:0,sec:'3.0s',xp:'8 xp',mastT:'SURVEYS',done:0,of:20,act:'SURVEY HERE',hint:'or click the tile again',terr:'Grassland',tc:0,tt:71,lc:0,pf:0}],
 [{charted:set(['8,11','7,11','7,12','6,12','8,10','7,10','6,11','5,12','4,12','9,10']),level:4,target:'6,10',prog:{'6,10':.65,'5,11':.2},auto:true,poi:'7,10'},
  {cap:'Surveying Grassland (6,10) · 13 / 20',status:'SURVEYING',tile:'6,10',title:'Grassland',desc:'Traverse the open fields around town, pacing out every hedge and hill.',art:'survey_grassland',lv:1,node:'Grassland',tp:.55,sec:'1.4s',xp:'8 xp',mastT:'SURVEYS',done:13,of:20,act:'SURVEY FASTER',hint:'each click adds a little progress',terr:'Grassland',tc:10,tt:71,lc:10,pf:1}],
 [{charted:set(['8,11','7,11','7,12','6,12','8,10','7,10','6,11','5,12','4,12','9,10','6,10','5,11']),level:6,picked:'7,10',prog:{'7,10':.25},auto:true,poi:'7,10'},
  {cap:'Old Barn found! Explore it for a one-time reward',status:'POINT OF INTEREST',tile:'7,10',title:'Old Barn',desc:'A leaning barn, door off its hinges. Something has been living in the hayloft.',art:'survey_grassland',lv:5,node:'Search the old barn',tp:0,sec:'3.0s',xp:'80 xp',mastT:'EXPLORE',done:4,of:16,
   reward:`<span class="chipi"><img src="coins.png">250</span><span class="chipi"><img src="wheat_seed.png">5 Wheat seed</span>`,act:'EXPLORE',hint:'once explored, the sign fades',terr:'Grassland',tc:12,tt:71,lc:12,pf:1}],
];
const TITLES=['A · Tile in reach: big SURVEY HERE ribbon','B · Surveying: the same spot becomes SURVEY FASTER','C · Point of interest: EXPLORE, with its reward'];
document.getElementById('out').innerHTML=S.map((s,i)=>`<div class="shot" id="s${i}"><div class="lead"><b>${TITLES[i]}</b></div>${card(...s)}</div>`).join('');
