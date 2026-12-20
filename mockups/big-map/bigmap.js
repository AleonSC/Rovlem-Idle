// Big map mockup: a 60x45 world, Homeland (today's 20x15 map) in the middle. Pan and zoom; fog over what you
// haven't reached; Sailing (from Skipper) charts the sea and finds landfalls.
const G=WORLD.rows, OX=WORLD.ox, OY=WORLD.oy, COLS=60, ROWS=45, TP=40, SW=1178, SH=638;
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
function fogCanvas(v,scale){
 const W=COLS*scale,H=ROWS*scale, cv=document.createElement('canvas'); cv.width=W;cv.height=H;
 const cx=cv.getContext('2d'), im=cx.createImageData(W,H);
 const f=(c,r)=>(c<0||r<0||c>=COLS||r>=ROWS)?1:(v.has(K(c,r))?0:1);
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
 <div class="chips"><div class="chipp">Land ${bar(h.lc/1043)}<b>${h.lc} / ?</b></div><div class="chipp sea">Sea ${bar(h.sc/300)}<b>${h.sc}</b></div><div class="chipp">Points of interest <b>${h.pc}</b></div></div>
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
 const fog=fogCanvas(v,8), fid='f'+Math.random().toString(36).slice(2);
 setTimeout(()=>document.getElementById(fid).appendChild(fog),0);
 const shift=d?-(354/2):0;
 return `<div class="stage" style="${vw.s<.5?'background:#25211c':''}"><div class="world" id="${fid}" style="transform:translate(${vw.x+shift}px,${vw.y}px) scale(${vw.s})"><div class="img"></div>${tiles(st,v)}</div>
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
  <div class="cnt"><i style="width:${d.done/d.of*100}%"></i><span>${d.cntT} ${d.done} / ${d.of}</span></div>
  ${d.gives?`<div class="gives">${d.gives}</div>`:''}
  ${ribbon(d.act,d.off)}<div class="acthint">${d.hint}</div></div>`;
}
const toast=(art,t,s)=>`<div class="toast">${I(art)}<div><b>${t}</b><span>${s}</span></div></div>`;

const ST=o=>midGame(o);
const SEA_T={title:'Chart the Waters',terr:'SOUTH SHALLOWS · SAILING',art:'sailing',sec:'5.0s',xp:'30 Sailing xp',done:6,of:15,cntT:'SOUNDINGS',
 desc:'Take your skiff out past the breakers and sound the depths, buoy by buoy. Every stretch you chart lets you sail further.',
 gives:'Each stretch charted has a small chance of a <b>landfall</b>: an island no one has mapped, which Cartography can then survey.'};
const SHOTS=[
 ['A · Same map, bigger world. Opens on what you\'ve charted; drag to move, wheel or pinch to zoom, the map button centres on town. Fog hides what you haven\'t reached; the minimap shows where you are',
  ()=>strip(HEAD)+stage(ST({west:true,skipper:false}),'Drag to move · scroll to zoom',view(.72,OX+10,OY+7.5))],
 ['B · Zoomed all the way out: Homeland in the middle, the land you\'ve pushed into beyond its edge, fog over the rest. No borders or scene switches: the land just keeps going, and new areas get added into the fog',
  ()=>strip(HEAD)+stage(Object.assign(ST({west:true,skipper:true,landfall:true}),{labels:[['HOMELAND',OX+10,OY+1.6]]}),'Zoomed out · the whole world',view(.355,30,22.5))],
 ['C · Before Sailing\'s Skipper rank the sea is just water: clicking it says what it takes. (Sailing 31, still a Deckhand)',
  ()=>strip(HEAD)+stage(ST({west:true,skipper:false,picked:K(OX+8,OY+14)}),'Open sea · tile '+(OX+8)+','+(OY+14),view(1,OX+8,OY+11),
   Object.assign({},SEA_T,{status:'OPEN SEA',statusC:'sea',tile:(OX+8)+','+(OY+14),lv:40,done:0,why:'Needs Sailing rank Skipper (your own skiff)',act:'SKIPPER',off:true,hint:'Build a skiff (Crafting) to claim Skipper at Sailing 40'}))],
 ['D · Skipper: sea next to charted land or charted water gets a blue edge. Click one and the drawer offers a Sailing action. A skiff works the near waters (bright); the deep sea (faint) needs a Captain\'s ship',
  ()=>strip(Object.assign({},HEAD,{sc:38}))+stage(ST({west:true,skipper:true,picked:K(OX+11,OY+16)}),'Chart the Waters · tile '+(OX+11)+','+(OY+16),view(1,OX+9,OY+13),
   Object.assign({},SEA_T,{status:'IN REACH',statusC:'sea',tile:(OX+11)+','+(OY+16),lv:40,act:'SET SAIL',hint:'Sails the skiff out; Sailing XP'}))],
 ['E · A landfall: the fog lifts off an island. Its tiles get gold edges for Cartography (you sail there to survey them)',
  ()=>strip(Object.assign({},HEAD,{sc:61}))+stage(ST({west:true,skipper:true,landfall:true}),'Landfall · Saltmere Isle',view(.85,27,35),null,
   toast('sailing','LANDFALL!','Your skiff sighted land to the south: Saltmere Isle'))],
 ['F · Pushing past Homeland\'s west coast: charting an edge tile lifts the fog beyond it. Levels climb the further out you go (here 42, 44, 46...)',
  ()=>strip(HEAD)+stage(ST({west:true,skipper:false,picked:K(OX-3,OY+9)}),'Westmarch · tile '+(OX-3)+','+(OY+9),view(1,OX-4,OY+8.5),
   {status:'IN REACH',tile:(OX-3)+','+(OY+9),lv:lv(OX-3,OY+9),title:'Westmarch Pines',terr:'WESTMARCH',art:'survey_pines',sec:'6.0s',xp:'48 xp',done:3,of:20,cntT:'SURVEYS',
    desc:'Past the last hedge of Homeland the pines close in, dark and old. No map has gone this far.',
    gives:'The first land past Homeland. Chart <b>5 Westmarch tiles</b> to open a new Woodcutting node.',act:'SURVEY HERE',hint:'or click the tile again'})],
];
document.getElementById('out').innerHTML=SHOTS.map((s,i)=>`<div class="shot" id="s${i}"><div class="lead"><b>${s[0]}</b></div>${s[1]()}</div>`).join('');
