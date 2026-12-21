// Edge of the world mockup (built on the big-map mockup): an ice wall rings the 60x45 world, the firmament lies beyond.
// One sea gate in the east wall, The Crack (rows 20-23), lets a ship out to the firmament.
const G=WORLD.rows, OX=WORLD.ox, OY=WORLD.oy, COLS=60, ROWS=45, TP=40, SW=1178, SH=638;
const M=4;
const LV={G:1,A:5,F:10,R:15,C:20,M:25,H:30,P:35,L:40,U:45,K:50,X:60,S:70,Z:85};
const at=(c,r)=>G[r][c], K=(c,r)=>c+','+r, P=k=>k.split(',').map(Number);
const water=ch=>'WI'.includes(ch);
const inHome=(c,r)=>c>=OX&&c<OX+20&&r>=OY&&r<OY+15;
const homeDist=(c,r)=>Math.max(OX-c,c-(OX+19),OY-r,r-(OY+14),0);
const lv=(c,r)=>inHome(c,r)?LV[at(c,r)]:40+homeDist(c,r)*2; // past Homeland, level climbs with distance
const nb4=(c,r)=>[[1,0],[-1,0],[0,1],[0,-1]].map(([x,y])=>[c+x,r+y]).filter(([x,y])=>x>=0&&y>=0&&x<COLS&&y<ROWS);
const I=(n,cls='')=>`<img class="${cls}" src="${n}.png">`;
const tag=(t,c='')=>`<span class="tag ${c}">${t}</span>`;
const bar=f=>`<div class="bar"><i style="width:${Math.max(f*100,2)}%;background:var(--gold)"></i></div>`;
const ribbon=(t,off)=>`<div class="ribbon big ${off?'off':''}"><img class="tl" src="tail_l.png"><img class="tr" src="tail_r.png"><button><span class="dia"></span>${t}<span class="dia"></span></button></div>`;

// ---- the mid-game state the shots share ----
function midGame(o){
 const charted=new Set(), sea=new Set();
 for(let r=OY;r<OY+15;r++)for(let c=OX;c<OX+20;c++)if(!'TWI'.includes(at(c,r))&&LV[at(c,r)]<=40)charted.add(K(c,r));
 ['26,25','27,24','29,24'].forEach(k=>charted.delete(k)); // a few left
 if(o.west)for(let r=OY+6;r<=OY+11;r++)for(let c=OX-2;c<OX;c++)if(!water(at(c,r)))charted.add(K(c,r));
 if(o.skipper)for(let r=OY+13;r<=OY+16;r++)for(let c=OX+3;c<=OX+15;c++)if(water(at(c,r))&&(r<OY+16||c<OX+11))sea.add(K(c,r));
 const landfall=new Set();
 if(o.landfall)for(let r=37;r<=41;r++)for(let c=24;c<=30;c++)if(!water(at(c,r)))landfall.add(K(c,r));
 if(o.landfall)for(let r=OY+17;r<=36;r++)for(let c=26;c<=28;c++)if(water(at(c,r)))sea.add(K(c,r)); // the route out
 return Object.assign({},o,{charted,sea,landfall,level:46});
}
function revealed(st){
 const v=new Set(), add=(c,r,d)=>{for(let y=r-d;y<=r+d;y++)for(let x=c-d;x<=c+d;x++)if(x>=0&&y>=0&&x<COLS&&y<ROWS)v.add(K(x,y));};
 for(let r=OY;r<OY+15;r++)for(let c=OX;c<OX+20;c++)v.add(K(c,r));
 st.charted.forEach(k=>add(...P(k),3)); st.sea.forEach(k=>add(...P(k),2)); st.landfall.forEach(k=>add(...P(k),1));
 return v;
}
function tileClass(st,c,r,v){
 const k=K(c,r), ch=at(c,r);
 if(!v.has(k)||ch=='T')return null;
 if(water(ch)){
  if(st.sea.has(k))return 'seadone';
  if(!st.skipper)return null;
  const near=nb4(c,r).some(([x,y])=>st.sea.has(K(x,y))||(st.charted.has(K(x,y))));
  if(!near)return null;
  return homeDist(c,r)<=2?'sea':'sealock'; // a skiff works the near waters; a ship goes further
 }
 if(st.charted.has(k))return '';
 if(st.landfall.has(k))return 'landfall';
 const reach=nb4(c,r).some(([x,y])=>at(x,y)=='T'||st.charted.has(K(x,y)));
 return !reach?'fog':lv(c,r)<=st.level?'reach':'rlock';
}
function tiles(st,v){
 let h='';
 for(let r=0;r<ROWS;r++)for(let c=0;c<COLS;c++){
  let cls=tileClass(st,c,r,v); if(cls==null)continue;
  const k=K(c,r); if(k==st.picked)cls+=' picked'; if(k==st.target)cls+=' target';
  if(cls.trim()==''&&k!=st.poi)continue;
  h+=`<div class="t ${cls}" style="left:${c*TP}px;top:${r*TP}px">${k==st.poi?'<div class="poi"></div>':''}</div>`;}
 const m=st.target||st.picked;
 if(m){const [mc,mr]=P(m);h+=`<img class="mk" src="map_marker.png" style="left:${(mc+.5)*TP}px;top:${(mr+.6)*TP}px;width:${26/ (st.s<.6?st.s*1.6:1)}px;height:${26/(st.s<.6?st.s*1.6:1)}px">`;}
 (st.labels||[]).forEach(l=>h+=`<div class="rlabel ${l[3]||''}" style="left:${l[1]*TP}px;top:${l[2]*TP}px;font-size:${l[3]?28/st.s*.4:34/st.s*.4}px">${l[0]}</div>`);
 return h;
}
// Fog: one value per tile, smoothed and broken up by cloud noise so its edge reads as mist, not squares.
function hash(x,y){let h=(x*374761393+y*668265263)>>>0;h=Math.imul(h^(h>>>13),1274126177)>>>0;return ((h^(h>>>16))>>>0)/4294967295;}
function vnoise(x,y,cell){const gx=x/cell,gy=y/cell,x0=Math.floor(gx),y0=Math.floor(gy);let fx=gx-x0,fy=gy-y0;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);
 const a=hash(x0,y0),b=hash(x0+1,y0),c=hash(x0,y0+1),d=hash(x0+1,y0+1);return (a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy;}
function fogCanvas(v,scale,m=0){
 const W=(COLS+2*m)*scale,H=(ROWS+2*m)*scale, cv=document.createElement('canvas'); cv.width=W;cv.height=H;
 const cx=cv.getContext('2d'), im=cx.createImageData(W,H);
 const f=(c,r)=>{c-=m;r-=m;if(c<-m||r<-m||c>=COLS+m||r>=ROWS+m)return 1;c=Math.min(COLS-1,Math.max(0,c));r=Math.min(ROWS-1,Math.max(0,r));return v.has(K(c,r))?0:1;};
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
  const tx=x/scale-.5, ty=y/scale-.5, c0=Math.floor(tx), r0=Math.floor(ty), fx=tx-c0, fy=ty-r0;
  let a=(f(c0,r0)*(1-fx)+f(c0+1,r0)*fx)*(1-fy)+(f(c0,r0+1)*(1-fx)+f(c0+1,r0+1)*fx)*fy;
  const n=vnoise(x,y,scale*1.6)*.6+vnoise(x,y,scale*.5)*.4;
  a=Math.min(1,Math.max(0,(a-.5+ (n-.5)*.55)*2.2+.5));
  const i=(y*W+x)*4, shade=18+n*22;
  im.data[i]=shade+6;im.data[i+1]=shade+3;im.data[i+2]=shade;im.data[i+3]=a*236;
 }
 cx.putImageData(im,0,0); cv.className='fog'; return cv;
}
// ---- the panel ----
function strip(h){
 return `<div class="bc strip"><div class="frame"><img src="cartography.png"><span class="tag ft">LV ${h.lv}</span></div>
 <div class="who"><div class="nm">CARTOGRAPHY<small>${h.xp}</small></div>${bar(h.xf)}<div class="pf"><img src="icon_proficiency.png">Cartography proficiency ${h.pf}</div></div>
 <div class="chips"><div class="chipp">Land ${bar(Math.min(1,h.lc/1200))}<b>${h.lc} / ?</b></div><div class="chipp sea">Sea ${bar(Math.min(1,h.sc/900))}<b>${h.sc}</b></div><div class="chipp">Points of interest <b>${h.pc}</b></div></div>
 <div class="rt"><div class="btn it">${I('treasure_map')}MAP TABLE</div><div class="ibn">${I('icon_about')}</div></div></div>`;
}
const HEAD={lv:46,xp:'41,200 / 47,800 xp',xf:.62,pf:'54%',lc:171,sc:0,pc:9};
const legend=st=>`<div class="legend"><span><i class="sw" style="background:#5d7a3e"></i>Charted</span><span><i class="sw" style="border-color:var(--gb);background:rgba(52,48,44,.4)"></i>In reach</span><span><i class="sw" style="border-color:var(--dim);background:#2a2724"></i>Locked</span>${st.skipper?'<span><i class="sw sea"></i>Sea (Sailing)</span>':''}<span><i class="sw" style="background:#1a1714;border-color:#1a1714"></i>Unknown</span></div>`;
function minimap(st,v,view){
 const id='mm'+Math.random().toString(36).slice(2);
 setTimeout(()=>{const cv=document.getElementById(id);const cx=cv.getContext('2d');const img=new Image();img.onload=()=>{cx.imageSmoothingEnabled=false;cx.drawImage(img,0,0,600,450);cx.imageSmoothingEnabled=true;cx.drawImage(fogCanvas(v,4),0,0,600,450);};img.src='big_world.png';},0);
 const s=200/(COLS*TP), x=-view.x/view.s*s, y=-view.y/view.s*s, w=SW/view.s*s, h=SH/view.s*s;
 return `<div class="minimap"><canvas id="${id}" width="600" height="450"></canvas><div class="vp" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px"></div></div>`;
}
function view(s,c,r){return {s,x:SW/2-c*TP*s,y:SH/2-r*TP*s};}
function stage(st,cap,vw,d,extra=''){
 const v=revealed(st); st.s=vw.s;
 const fog=fogCanvas(v,8,M), fid='f'+Math.random().toString(36).slice(2);
 setTimeout(()=>document.getElementById(fid).appendChild(fog),0);
 const shift=d?-(354/2):0;
 return `<div class="stage" style="${vw.s<.5?'background:#25211c':''}"><div class="world" id="${fid}" style="transform:translate(${vw.x+shift}px,${vw.y}px) scale(${vw.s})"><img class="rim" src="rim.png"><div class="img"></div>${tiles(st,v)}${rimPick(st)}</div>${quip(st,vw,shift)}
  <div class="mapcap" style="${d?'left:412px':''}"><span class="dia"></span>${cap}<span class="dia"></span></div>
  <div class="zoom" style="${d?'right:368px':''}"><div>+</div><div>−</div><div class="home">${I('cartography')}</div></div>
  <div class="ov bl"><div class="segw">AUTO EXPLORE<div class="seg"><span class="sel">Off</span><span>On</span></div></div></div>
  ${d?'':`<div class="ov bc2">${legend(st)}</div>`+minimap(st,v,vw)}
  ${extra}${d?drawer(d):''}</div>`;
}
function drawer(d){
 return `<div class="drawer"><div class="x">${I('icon_close')}</div>
  <div class="hd">${tag(d.status,d.statusC||'')}<span class="co">TILE ${d.tile}</span></div>
  <div class="hero"><div class="frame"><img src="${d.art}.png">${tag('LV '+d.lv,'ft')}</div>
   <h1>${d.title}</h1><div class="terr">${d.terr}</div></div>
  <div class="desc">${d.desc}</div>
  ${d.why?`<div class="why">${I('lock')}${d.why}</div>`:''}
  <div class="timer"><i style="width:0%"></i><span>${I('icon_time')}${d.sec}</span><span>${I('icon_xp')}${d.xp}</span></div>
  <div class="cnt"><i style="width:${(d.done/d.of||0)*100}%"></i><span>${d.cntT} ${d.done} / ${d.of}</span></div>
  ${d.gives?`<div class="gives">${d.gives}</div>`:''}
  ${ribbon(d.act,d.off)}<div class="acthint">${d.hint}</div></div>`;
}
const toast=(art,t,s)=>`<div class="toast">${I(art)}<div><b>${t}</b><span>${s}</span></div></div>`;


// ---- the edge ----
function late(o){
 const charted=new Set(), sea=new Set();
 for(let r=0;r<ROWS;r++)for(let c=0;c<COLS;c++){const ch=at(c,r); if(ch=='T')continue;
  if(water(ch)){ if(r<=33) sea.add(K(c,r)); }
  else if(r<=33) charted.add(K(c,r)); }
 return Object.assign({skipper:true,landfall:new Set(),level:99},o,{charted,sea,landfall:new Set()});
}
const rimPick=st=>{ if(!st.rim)return ''; const [c,r]=P(st.rim);
 return `<div class="t picked rimt" style="left:${c*TP}px;top:${r*TP}px"></div><img class="mk" src="map_marker.png" style="left:${(c+.5)*TP}px;top:${(r+.6)*TP}px">`; };
const quip=(st,vw,shift)=>{ if(!st.quip)return ''; const [c,r]=P(st.rim);
 const x=vw.x+shift+(c+.5)*TP*vw.s, y=vw.y+(r+(st.quipBelow?1.3:-.2))*TP*vw.s;
 return `<div class="quip ${st.quipBelow?'below':''}" style="left:${x}px;top:${y}px"><div class="who"><span class="dia"></span>YOU<span class="dia"></span></div>${st.quip}</div>`; };
const HEAD99={lv:99,xp:'13,034,431 xp',xf:1,pf:'100%',lc:1043,sc:812,pc:31};
const WALL={status:'THE EDGE',statusC:'ice',tile:'25,-1',lv:'?',title:'The Ice Wall',terr:'NORTH RIM',art:'ice_wall',sec:'8.0s',xp:'250 xp',done:0,of:'?',cntT:'SURVEYS',
 desc:'A cliff of ice, higher than any spyglass can follow, running all the way around the world. The maps all agree: there is nothing past it. The maps were drawn by people who never got past it.',
 act:'SURVEY ANYWAY',hint:'It will not chart. You can try.'};
const SKYT={status:'THE SKY',statusC:'ice',tile:'61,22',lv:60,title:'The Firmament',terr:'THE CRACK · EAST RIM · SAILING',art:'firmament',sec:'10.0s',xp:'250 Sailing xp',done:0,of:'?',cntT:'SOUNDINGS',
 desc:'Through the one gap in the wall the sea runs on, flat and calm, until it meets the sky. The sky, it turns out, is a ceiling.',
 act:'SAIL INTO IT',hint:'Needs a Captain\'s ship (Sailing 60)'};
const SHOTS=[
 ['A · Late game, zoomed all the way out: an ice wall rings the whole world, and past it the firmament (a starry glass dome). Fog hides both until you chart near the edge. One gap, The Crack, breaks the east wall',
  ()=>strip(HEAD99)+stage(late({}),'Zoomed out · the whole world',view(.29,30,22.5))],
 ['B · Click the wall: the drawer treats it as a tile, but its surveys never move off 0 and its level is "?". The first try gives an achievement and a joke item; every try gives XP and a remark',
  ()=>strip(HEAD99)+stage(late({rim:'25,-1'}),'The Ice Wall · north rim',view(1,25,2.5),
   Object.assign({},WALL,{gives:'Never charts. First try: the <b>Edge of the World</b> achievement and a <b>Suspiciously Flat Pebble</b>. Every try: XP and a remark from you.'}))],
 ['C · After a survey: the player says something (a speech bubble over the pennant, a new line each try, never the same twice in a row). The first time also gives the reward toast',
  ()=>strip(HEAD99)+stage(late({rim:'25,-1',quip:'"Tallest wall I\'ve ever seen. The map says: \'ignore this.\' I\'m going to respect that."',quipBelow:true}),'The Ice Wall · north rim',view(1,25,2.5),
   Object.assign({},WALL,{done:0,gives:'Tried <b>1</b> time. Surveys: still 0. The wall: unimpressed.'}),
   toast('achievements','EDGE OF THE WORLD','Achievement · and you found a Suspiciously Flat Pebble'))],
 ['D · The Crack: the one gap in the wall. Charted sea reaches it, and past it the sea runs flat into the sky. A Captain\'s ship (Sailing 60) can sail into the firmament',
  ()=>strip(HEAD99)+stage(late({rim:'61,22'}),'The Crack · east rim',view(1,58,22),
   Object.assign({},SKYT,{gives:'Never charts. First voyage: a <b>Chip of Firmament</b>. Every voyage: Sailing XP and a remark from you.'}))],
 ['E · Sailing into it: the bowsprit bonks the sky',
  ()=>strip(HEAD99)+stage(late({rim:'61,22',quip:'"Bowsprit hit the sky. Sky didn\'t move. Writing that down as \'solid, rude.\'"'}),'The Crack · east rim',view(1,58,22),
   Object.assign({},SKYT,{gives:'Sailed into it <b>1</b> time. The sky: still there.'}),
   toast('firmament_chip','A PIECE OF THE SKY','You chipped off a Chip of Firmament'))],
];
document.getElementById('out').innerHTML=SHOTS.map((s,i)=>`<div class="shot" id="s${i}"><div class="lead"><b>${s[0]}</b></div>${s[1]()}</div>`).join('');
