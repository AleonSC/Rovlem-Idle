// The Home as one big cut-open house you pan and zoom, with the map's side window for furniture. Everything here is a
// mock-up of the feel; nothing is saved. World sizes match gen.py.
const T=8,HX=316,HY=62,WW=1200,WH=760,RW=272,RH=208,WALL=96,COLS=17,WR=6,ROWS=13;
const pic={};const ready=Promise.all(Object.keys(ART).map(k=>new Promise(r=>{const i=new Image();i.onload=r;i.src=ART[k];pic[k]=i})));
const BB={}; // each sprite's drawn part, 0..1 of its square
ready.then(()=>ITEMS.forEach(({id})=>{const c=document.createElement('canvas');c.width=c.height=32;const x=c.getContext('2d');x.drawImage(pic[id],0,0);const d=x.getImageData(0,0,32,32).data;let a=32,b=32,e=0,f=0;for(let i=0;i<1024;i++)if(d[i*4+3]>40){const u=i%32,v=i>>5;a=Math.min(a,u);e=Math.max(e,u+1);b=Math.min(b,v);f=Math.max(f,v+1)}BB[id]=[a/32,b/32,e/32,f/32]}));
const DEF={};ITEMS.forEach(i=>{const n=i.ins.reduce((a,x)=>a+x[1],0);i.sec=Math.min(12,2.5+n*.25);i.xp=Math.round((8+i.lv*1.2)/(3+i.lv/25)*i.sec);DEF[i.id]=i});
const ROOM={hall:{n:'Hall',x:0,y:1},workshop:{n:'Workshop',x:1,y:1,door:'oak_door'},cellar:{n:'Cellar',x:0,y:2,door:'trapdoor'},upstairs:{n:'Upstairs',x:0,y:0,door:'staircase'}};
const ORDER=['hall','workshop','cellar','upstairs'];
for(const r of ORDER){ROOM[r].px=HX+T+ROOM[r].x*(RW+T);ROOM[r].py=HY+T+ROOM[r].y*(RH+T)}
const DECOR=[['wall_whitewash','Whitewash',5000],['wall_green_stripes','Green Stripes',15000],['wall_red_damask','Red Damask',40000],['wall_oak_panels','Oak Panelling',80000],['wall_marble','Marble',200000],['wall_gilded','Gilded',500000],
 ['floor_flagstone','Flagstones',5000],['floor_checker','Checker Tiles',20000],['floor_parquet','Parquet',60000],['floor_mmarble','Marble',150000],['floor_royal_carpet','Royal Carpet',300000]];
const P=(id,c,r,o={})=>({id,c,r,...o});
const demo=()=>({lv:33,coins:86400,
 bank:{oak_bookshelf:1,oak_chair:2,plain_table:1,potted_fern:3,wall_shelf:2,window:1,crate:4,wooden_stool:2,red_rug:1,hill_painting:1,stone_hearth:1},
 mats:{plank:64,plank_oak:41,plank_willow:22,brick:9,window_pane:3,cloth:12,thread:30,weeds:18,nails_copper:40,nails_bronze:55,nails_iron:26,nails_steel:4,bar_gold:1},
 own:{wall_green_stripes:1,floor_parquet:1},wall:{workshop:'wall_oak_panels'},floor:{},ribs:['bandit','wyvern'],
 rooms:{hall:[P('window',1,1),P('ribbon_board',4,1,{rib:['goblin','skeleton',null]}),P('hill_painting',11,1),P('oak_door',15,5),P('stone_hearth',7,6),P('oak_bookshelf',1,6),P('red_rug',7,7),P('oak_chair',10,9),P('plain_table',11,9),P('oak_chair',13,9,{flip:1}),P('potted_fern',13,6),P('wall_shelf',14,2),P('crate',0,12),P('wooden_stool',5,8),P('potted_fern',16,12)],
  workshop:[P('window',3,1),P('wall_shelf',8,2),P('wall_shelf',10,2),P('plain_table',7,7),P('crate',1,7),P('crate',2,7),P('crate',2,9),P('wooden_stool',10,7),P('oak_bookshelf',13,6)],cellar:[],upstairs:[]}});
const $h=(h)=>{const t=document.createElement('template');t.innerHTML=h.trim();return t.content.firstChild};
const im=(k,c='')=>k=='red_rug'?`<img src="${ART.rug_flat}" class="${c}" style="object-fit:contain" alt="">`:`<img src="${ART[k]}" class="${c}" alt="">`;
const KIND={floor:'Floor',wall:'Wall',rug:'Rug',door:'Door'};

function Home(host,opt={}){
 const S=demo();let room='hall',sel=null,held=null,open=false,tab='furn',filt='All',page=0,cam={x:0,y:0,z:3},auto=true,ptr=null,build=null,hot=-1,drag=null;
 const el=$h(`<div class="home"><div class="card hs"></div><div class="st"><canvas class="view" tabindex="-1"></canvas>
  <div class="pl capt"></div><div class="pl zm"><button data-z="1" aria-label="Zoom in">${im('icon_plus')}</button><button data-z="-1" aria-label="Zoom out">${im('icon_minus')}</button><button data-z="0" aria-label="Whole room">${im('home','hm')}</button></div>
  <div class="pl plan"><canvas width="142" height="162"></canvas></div><div class="dr"></div></div></div>`);
 host.appendChild(el);
 const q=s=>el.querySelector(s),st=q('.st'),cv=q('.view'),g=cv.getContext('2d'),dr=q('.dr'),hs=q('.hs'),capt=q('.capt'),plan=q('.plan canvas');
 const port=()=>el.classList.contains('port');
 const isOpen=r=>r=='hall'||ORDER.some(o=>S.rooms[o].some(p=>p.id==ROOM[r].door));
 const count=id=>S.bank[id]||0, placed=id=>ORDER.reduce((n,r)=>n+S.rooms[r].filter(p=>p.id==id).length,0);
 // ---- camera
 const vw=()=>st.clientWidth-(open&&!port()?340:0),vh=()=>st.clientHeight-(open&&port()?Math.round(st.clientHeight*.57):0);
 function clamp(){const z=cam.z,w=vw()/z,h=vh()/z;cam.x=w>WW?WW/2:Math.max(w/2,Math.min(WW-w/2,cam.x));cam.y=h>WH?WH/2:Math.max(h/2,Math.min(WH-h/2,cam.y))}
 const levels=()=>port()?[.68,1,+(vw()/(RW+4)).toFixed(3),2,3]:[1,2,3,4];
 function fit(){const R=ROOM[room];if(port())cam.z=Math.min(vw()/(RW+4),vh()/RH);else cam.z=Math.max(1,Math.min(5,Math.floor((vw()+14)/RW),Math.floor(vh()/RH)));cam.x=R.px+RW/2;cam.y=R.py+RH/2;auto=true;clamp()}
 function zoom(d,mx,my){const L=levels().sort((a,b)=>a-b);let i=L.findIndex(v=>v>=cam.z-.01);i=Math.max(0,Math.min(L.length-1,i+d));const z=L[i];if(mx==null){mx=vw()/2;my=vh()/2}const wx=cam.x+(mx-vw()/2)/cam.z,wy=cam.y+(my-vh()/2)/cam.z;cam.z=z;cam.x=wx-(mx-vw()/2)/z;cam.y=wy-(my-vh()/2)/z;auto=false;clamp()}
 const toW=(x,y)=>({x:cam.x+(x-vw()/2)/cam.z,y:cam.y+(y-vh()/2)/cam.z});
 const roomAt=(x,y)=>ORDER.find(r=>x>=ROOM[r].px&&x<ROOM[r].px+RW&&y>=ROOM[r].py&&y<ROOM[r].py+RH);
 function go(r){room=r;held=null;if(!isOpen(r)){sel={t:'room',r};openDr()}else if(sel&&(sel.t=='room'||sel.t=='piece'))sel=null;enter();fit();ui()}
 // ---- rules
 const big=d=>Math.max(2,d.w)*16,hRows=d=>d.kind=='wall'?(d.w>2?3:2):d.kind=='rug'?2:d.kind=='door'?2:1;
 function box(d,p){const s=big(d),x=p.c*16+d.w*8-s/2;if(d.kind=='wall')return{x,y:p.r*16,s};if(d.kind=='door')return{x,y:d.id=='trapdoor'?(p.r+1)*16-s+6:WALL-s+3,s};return{x,y:(p.r+1)*16-3-s,s}}
 const cells=(d,p)=>d.kind=='wall'||d.kind=='rug'?[p.c,p.r,d.w,hRows(d)]:d.kind=='door'?(d.id=='trapdoor'?[p.c,p.r-1,d.w,2]:[p.c,4,d.w,2]):[p.c,p.r,d.w,1];
 function spot(d,wx,wy){const R=ROOM[room],cx=(wx-R.px)/16,cy=(wy-R.py)/16;let c=Math.round(cx-d.w/2),r;c=Math.max(0,Math.min(COLS-d.w,c));
  if(d.kind=='wall')r=Math.max(0,Math.min(WR-hRows(d),Math.round(cy-hRows(d)/2)));else if(d.kind=='rug')r=Math.max(WR,Math.min(ROWS-2,Math.round(cy-1)));else if(d.id=='trapdoor')r=Math.max(WR+1,Math.min(ROWS-1,Math.round(cy)));else if(d.kind=='door')r=5;else r=Math.max(WR,Math.min(ROWS-1,Math.floor(cy+.6)));return{c,r}}
 function why(d,p,skip){if(!isOpen(room))return'This room isn\'t open yet';
  if(d.opens){if(d.opens==room)return'A door can\'t lead to its own room';if(ORDER.indexOf(d.opens)<=ORDER.indexOf(room))return'This door goes in an earlier room';if(!skip&&isOpen(d.opens))return'The '+ROOM[d.opens].n+' already has its door'}
  const a=cells(d,p),lay=k=>k=='rug'?2:k=='wall'?1:0;
  for(const o of S.rooms[room]){if(o===skip)continue;const e=DEF[o.id],b=cells(e,o);const same=lay(e.kind)==lay(d.kind)||(e.kind=='door'&&d.kind=='wall')||(e.kind=='wall'&&d.kind=='door');
   if(same&&a[0]<b[0]+b[2]&&b[0]<a[0]+a[2]&&a[1]<b[1]+b[3]&&b[1]<a[1]+a[3])return'Something is in the way'}return null}
 function firstFree(d,skip){const rs=d.kind=='wall'?[1,2,0,3]:d.kind=='door'&&d.id!='trapdoor'?[5]:[8,7,9,10,6,11,12];for(const r of rs)for(let k=0;k<COLS;k++){const c=8+(k%2?-1:1)*Math.ceil(k/2);if(c<0||c+d.w>COLS)continue;const p={c,r};if((d.kind!='wall'||r<=WR-hRows(d))&&(d.kind!='rug'||r<=ROWS-2)&&(d.id!='trapdoor'||r>WR)&&!why(d,p,skip))return p}return null}
 function hold(id,from){const d=DEF[id];note=null;
  if(!from){const ok=r=>isOpen(r)&&(!d.opens||ORDER.indexOf(r)<ORDER.indexOf(d.opens));if(!ok(room)){room=[...ORDER].reverse().find(ok);enter();fit()}}  // a door goes in an earlier room
  held={id,from,flip:from?from.flip:0,at:from?{c:from.c,r:from.r}:firstFree(d)||{c:8,r:d.kind=='wall'?1:8}};ui()}
 function drop(){if(!held)return;const d=DEF[held.id],w=why(d,held.at,held.from);if(w){ui();return}
  if(held.from){Object.assign(held.from,held.at,{flip:held.flip});sel={t:'piece',p:held.from};held=null}
  else{const p={id:held.id,...held.at,flip:held.flip};if(d.pegs)p.rib=Array(d.pegs).fill(null);S.rooms[room].push(p);S.bank[held.id]--;if(count(held.id)>0)held.at=firstFree(d)||held.at;else{held=null;sel={t:'piece',p}}}ui()}
 function takeDown(p){const d=DEF[p.id];if(d.opens&&S.rooms[d.opens].length){flash('Empty the '+ROOM[d.opens].n+' first');return}
  const r=ORDER.find(o=>S.rooms[o].includes(p));S.rooms[r].splice(S.rooms[r].indexOf(p),1);S.bank[p.id]=count(p.id)+1;(p.rib||[]).forEach(x=>x&&S.ribs.push(x));held=null;sel={t:'item',id:p.id};ui()}
 let note=null,noteT=0;function flash(t){note=t;noteT=performance.now()+2200}
 function openDr(){if(!open){open=true;st.classList.add('open');st.style.setProperty('--dw',port()?'0px':'340px');fit()}}
 function shut(){open=false;held=null;sel=null;st.classList.remove('open');st.style.setProperty('--dw','0px');fit();ui()}
 function start(id){const d=DEF[id];if(build||d.lv>S.lv||d.ins.some(([m,n])=>(S.mats[m]||0)<n))return;build={id,t0:performance.now(),ms:Math.min(2500,d.sec*1000/3)};ui()}
 // ---- hero: walks the floor in depth, and steps away from a held piece
 const hero={x:60,y:150,tx:120,ty:150,wait:0,f:1,walk:true};
 function enter(){Object.assign(hero,{x:8,y:150,tx:40+Math.random()*150,ty:130+Math.random()*60,wait:0})}
 function tick(dt){const dx=hero.tx-hero.x,dy=hero.ty-hero.y,L=Math.hypot(dx,dy);let sp=24;
  if(held){const b=box(DEF[held.id],held.at),cx=b.x+b.s/2;if(DEF[held.id].kind!='wall'&&Math.abs(cx-hero.x)<b.s/2+12&&Math.abs((held.at.r+1)*16-hero.y)<26){hero.tx=hero.x<cx?Math.max(10,cx-b.s-14):Math.min(262,cx+b.s+14);if(Math.abs(hero.tx-cx)<b.s/2+10)hero.tx=cx>136?cx-b.s-14:cx+b.s+14;hero.wait=0;sp=70}}
  if(L<1.5){hero.walk=false;hero.wait-=dt;if(hero.wait<-3-2*Math.random()){hero.wait=0;hero.tx=14+Math.random()*244;hero.ty=122+Math.random()*82}}else{hero.walk=true;hero.x+=dx/L*Math.min(L,sp*dt);hero.y+=dy/L*Math.min(L,sp*dt)*.7;if(Math.abs(dx)>1)hero.f=dx>0?1:-1}}
 // ---- drawing
 const spr=(k,x,y,s,flip)=>{const i=pic[k];if(flip){g.save();g.translate(x+s,y);g.scale(-1,1);g.drawImage(i,0,0,s,s*i.height/i.width);g.restore()}else g.drawImage(i,x,y,s,s*i.height/i.width)};
 function piece(p,R,a=1){const d=DEF[p.id],b=box(d,p);g.globalAlpha=a;
  if(d.kind=='rug')g.drawImage(pic.rug_flat,R.px+p.c*16,R.py+p.r*16,48,32);
  else{if(d.kind=='floor'){g.fillStyle='rgba(0,0,0,.3)';const w=d.w*16-2;g.fillRect(R.px+p.c*16+1,R.py+b.y+b.s-3,w,4);g.fillRect(R.px+p.c*16+3,R.py+b.y+b.s+1,w-4,1)}else if(d.kind=='wall'&&p.id!='chandelier'){g.fillStyle='rgba(0,0,0,.22)';const q=BB[p.id];g.fillRect(R.px+b.x+q[0]*b.s+2,R.py+b.y+q[1]*b.s+4,(q[2]-q[0])*b.s-1,(q[3]-q[1])*b.s)}
   spr(p.id,R.px+b.x,R.py+b.y,b.s,p.flip)}
  if(p.rib){const pg=d.pegs>3?[[9,5],[16,5],[23,5],[9,14],[16,14],[23,14]]:[[9,6],[16,6],[23,6]],k=b.s/32;p.rib.forEach((r,i)=>r&&g.drawImage(pic['ribbon_'+r],R.px+b.x+(pg[i][0]-4.5)*k,R.py+b.y+(pg[i][1]-2)*k,10*k,10*k))}g.globalAlpha=1}
 function drawRoom(r,now){const R=ROOM[r],on=isOpen(r);g.drawImage(pic[S.wall[r]||'wall_'+r],R.px,R.py);g.drawImage(pic[S.floor[r]||'floor_'+r],R.px,R.py+WALL);
  const gr=(x0,y0,x1,y1,a)=>{const l=g.createLinearGradient(x0,y0,x1,y1);l.addColorStop(0,`rgba(8,5,3,${a})`);l.addColorStop(1,'rgba(8,5,3,0)');g.fillStyle=l;g.fillRect(R.px,R.py,RW,RH)};
  gr(R.px,0,R.px+26,0,.45);gr(R.px+RW,0,R.px+RW-26,0,.45);gr(0,R.py,0,R.py+22,.4);
  const L=S.rooms[r].filter(p=>!(held&&held.from===p)),lay=p=>DEF[p.id].kind;
  L.filter(p=>lay(p)=='rug').forEach(p=>piece(p,R));L.filter(p=>p.id=='trapdoor').forEach(p=>piece(p,R));
  L.filter(p=>lay(p)=='wall'||(lay(p)=='door'&&p.id!='trapdoor')).forEach(p=>piece(p,R));
  const gridNow=held&&r==room;if(gridNow)grid(R);
  const up=L.filter(p=>lay(p)=='floor').map(p=>[(p.r+1)*16,()=>piece(p,R)]);
  if(on&&r==room)up.push([hero.y,()=>{const n=hero.walk?Math.floor(now/140)%4:Math.floor(now/600)%2,k=hero.walk?'player_walk':'player_look_none';g.save();g.translate(Math.round(R.px+hero.x),Math.round(R.py+hero.y-48));g.scale(hero.f,1);g.drawImage(pic[k],n*48,0,48,48,-15,0,48,48);g.restore()}]);
  if(gridNow&&DEF[held.id].kind=='floor')up.push([(held.at.r+1)*16-.5,()=>ghost(R)]);
  up.sort((a,b)=>a[0]-b[0]).forEach(u=>u[1]());
  if(gridNow&&DEF[held.id].kind!='floor')ghost(R);
  g.save();g.beginPath();g.rect(R.px,R.py,RW,RH);g.clip();g.globalCompositeOperation='lighter';   // fire and candle light
  for(const p of L){const f=/hearth/.test(p.id),c=p.id=='chandelier';if(!f&&!c)continue;const d=DEF[p.id],b=box(d,p),x=R.px+b.x+b.s/2,y=R.py+b.y+(f?b.s*.75:b.s*.4),q=78+Math.sin(now/170)*2+Math.sin(now/71);const l=g.createRadialGradient(x,y,4,x,y,q);l.addColorStop(0,'rgba(255,140,50,.30)');l.addColorStop(.5,'rgba(255,120,40,.10)');l.addColorStop(1,'rgba(255,110,30,0)');g.fillStyle=l;g.fillRect(x-q,y-q,q*2,q*2)}g.restore();
  if(!on){g.fillStyle='rgba(14,11,9,.74)';g.fillRect(R.px,R.py,RW,RH);const s=Math.max(20,32/cam.z);g.drawImage(pic.lock,R.px+RW/2-s/2,R.py+RH/2-s*.9,s,s)}
  if(open&&!held&&sel&&sel.t=='piece'&&S.rooms[r].includes(sel.p))mark(sel.p,R,'#f3cd75');else if(!held&&hot&&S.rooms[r].includes(hot))mark(hot,R,'rgba(239,227,204,.75)')}
 function mark(p,R,c){const d=DEF[p.id],z=1/cam.z;let b=box(d,p);if(d.kind=='rug')b={x:p.c*16,y:p.r*16,s:48,h:32};else{let[x0,y0,x1,y1]=BB[p.id];if(p.flip)[x0,x1]=[1-x1,1-x0];b={x:b.x+x0*b.s,y:b.y+y0*b.s,s:(x1-x0)*b.s,h:(y1-y0)*b.s}}g.strokeStyle='#000';g.lineWidth=4*z;const a=[R.px+b.x-1,R.py+b.y-1,b.s+2,(b.h||b.s)+2];g.strokeRect(...a);g.strokeStyle=c;g.lineWidth=2*z;g.strokeRect(...a)}
 function grid(R){const d=DEF[held.id],z=1/cam.z;const [r0,r1]=d.kind=='wall'?[0,WR]:d.kind=='door'&&d.id!='trapdoor'?[4,6]:[WR,ROWS];g.fillStyle='rgba(243,205,117,.05)';g.fillRect(R.px,R.py+r0*16,RW,(r1-r0)*16);g.fillStyle='rgba(243,205,117,.3)';for(let c=0;c<=COLS;c++)g.fillRect(R.px+c*16,R.py+r0*16,z,(r1-r0)*16);for(let r=r0;r<=r1;r++)g.fillRect(R.px,R.py+r*16,RW,z)}
 function ghost(R){const d=DEF[held.id],bad=why(d,held.at,held.from),c=cells(d,held.at),z=1/cam.z;g.fillStyle=bad?'rgba(194,72,63,.45)':'rgba(121,168,90,.45)';g.fillRect(R.px+c[0]*16,R.py+c[1]*16,c[2]*16,c[3]*16);g.strokeStyle=bad?'#e0736a':'#a8d884';g.lineWidth=2*z;g.strokeRect(R.px+c[0]*16,R.py+c[1]*16,c[2]*16,c[3]*16);piece({id:held.id,...held.at,flip:held.flip},R,.85)}
 function label(){for(const r of ORDER){if(cam.z>=2&&!port()&&isOpen(r))continue;const R=ROOM[r],x=(R.px+RW/2-cam.x)*cam.z+vw()/2,y=(R.py+(isOpen(r)?14:RH/2+16)-cam.y)*cam.z+vh()/2;if(cam.z>1.2&&isOpen(r))continue;const t=isOpen(r)?R.n.toUpperCase():R.n.toUpperCase()+' · NEEDS '+DEF[R.door].name.toUpperCase();g.font='700 11px Inter,sans-serif';const w=g.measureText(t).width+18;g.fillStyle='rgba(13,11,9,.9)';g.fillRect(x-w/2,y-10,w,20);g.strokeStyle=isOpen(r)?'#d9ad55':'#8a6a2c';g.lineWidth=1;g.strokeRect(Math.round(x-w/2)+.5,Math.round(y-10)+.5,Math.round(w),20);g.fillStyle=isOpen(r)?'#f3cd75':'#a8977e';g.textAlign='center';g.textBaseline='middle';g.fillText(t,x,y+1)}}
 function drawPlan(){const c=plan.getContext('2d');c.clearRect(0,0,142,162);c.imageSmoothingEnabled=false;const k=.25;for(const r of ORDER){const R=ROOM[r],x=R.x*71+.5,y=R.y*55+.5;c.fillStyle=isOpen(r)?(r==room?'#5a4326':'#33281d'):'#15120f';c.fillRect(x,y,70,51);c.strokeStyle=r==room?'#f3cd75':isOpen(r)?'#8a6a2c':'#3e342b';c.lineWidth=r==room?2:1;c.strokeRect(x,y,70,51);
   for(const p of S.rooms[r]){const d=DEF[p.id],a=cells(d,p);c.fillStyle=d.kind=='door'?'#f3cd75':d.kind=='rug'?'#8a2f28':d.kind=='wall'?'#6a86a0':'#b98a52';c.fillRect(x+1+a[0]*4,y+1+a[1]*3.8,a[2]*4-1,Math.max(3,a[3]*3.8-1))}
   if(!isOpen(r))c.drawImage(pic.lock,x+27,y+17,16,16)}}
 function frame(now){const dt=Math.min(.1,(now-(frame.t||now))/1000);frame.t=now;tick(dt);
  const dpr=window.devicePixelRatio||1,W=st.clientWidth,H=st.clientHeight;if(cv.width!=Math.round(W*dpr)||cv.height!=Math.round(H*dpr)){cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr);cv.style.width=W+'px';cv.style.height=H+'px';plan0=0}
  const z=cam.z*dpr,ox=Math.round((vw()/2-cam.x*cam.z)*dpr),oy=Math.round((vh()/2-cam.y*cam.z)*dpr);g.setTransform(1,0,0,1,0,0);g.fillStyle='#1e1a16';g.fillRect(0,0,cv.width,cv.height);g.imageSmoothingEnabled=false;g.setTransform(z,0,0,z,ox,oy);g.drawImage(pic.outside,0,0);ORDER.forEach(r=>drawRoom(r,now));g.setTransform(dpr,0,0,dpr,0,0);label();
  if(build){const f=(now-build.t0)/build.ms;const i=dr.querySelector('.tm i');if(i)i.style.width=Math.min(100,f*100)+'%';if(f>=1){const d=DEF[build.id];d.ins.forEach(([m,n])=>S.mats[m]-=n);S.bank[d.id]=count(d.id)+1;const id=build.id;build=null;flash(d.name+' built');sel={t:'item',id};ui()}}
  cap(now);if(!opt.still||!frame.stop)requestAnimationFrame(frame)}
 let plan0=0,last='';
 function cap(now){let t,b=false;if(note&&now<noteT)t=note;else if(held){const d=DEF[held.id],w=why(d,held.at,held.from);b=!!w;t=w||(port()?'Tap a spot':'Click to place')+' · '+d.name}else if(open)t=isOpen(room)?'Drag furniture to move it · drag the room to look around':'The '+ROOM[room].n+' is locked';else t='Click any piece to change it · drag to look around, scroll to zoom';
  if(port()&&!held&&!note)t=open?'Drag a piece to move it':'Tap a piece to change it';const h=(b?1:0)+t;if(h!=last){last=h;capt.className='pl capt'+(b?' bad':'');capt.innerHTML='<i class="dia"></i>'+t+'<i class="dia"></i>'}}
 // ---- header and side window
 function ui(){const n=ORDER.reduce((a,r)=>a+S.rooms[r].length,0);
  hs.innerHTML=`<div class="face">${im('home')}</div><div class="who"><b>HOME</b><small>${n} pieces · ${ORDER.reduce((a,r)=>a+S.rooms[r].reduce((k,p)=>k+(p.rib||[]).filter(x=>x).length,0),0)} ribbons</small></div><div class="rooms">${ORDER.map(r=>`<button class="rm ${r==room?'sel':''} ${isOpen(r)?'':'off'}" data-r="${r}">${isOpen(r)?'':im('lock')}${ROOM[r].n}</button>`).join('')}</div><button class="go">${open?'DONE':'FURNISH'}</button>`;
  hs.querySelectorAll('.rm').forEach(b=>b.onclick=()=>go(b.dataset.r));hs.querySelector('.go').onclick=()=>{if(open)shut();else{openDr();ui()}};
  cv.classList.toggle('held',!!held);drawPlan();if(open)drawer()}
 const rb=(t,off,act)=>`<div class="rb ${off?'off':''}">${im('tail_l','l')}${im('tail_r','r')}<button data-a="${act}" ${off?'disabled':''}><i class="dia"></i>${t}<i class="dia"></i></button></div>`;
 function making(d){return `<div class="tm"><i></i><span>${im('icon_time')}${d.sec.toFixed(1)}s</span><span>${im('icon_xp')}${d.xp} xp</span></div><div class="mt">${d.ins.map(([m,n])=>{const h=S.mats[m]||0;return `<div class="${h<n?'low':''}" title="${NAMES[m]}">${im(m)}<b>${n}</b><small>/ ${h}</small></div>`}).join('')}</div>`}
 function buildRb(d){const poor=d.ins.some(([m,n])=>(S.mats[m]||0)<n);return build?rb('BUILDING',1,''):d.lv>S.lv?rb('CONSTRUCTION LV '+d.lv,1,''):rb(poor?'NEED MATERIALS':'BUILD ONE',poor,'build')}
 function drawer(){let top;const wd=d=>`${KIND[d.kind].toUpperCase()} · ${d.w} WIDE`;
  const hero=(tag,cls,co,img,lv,name,kd,tx)=>`<div class="hd"><span class="tag ${cls}">${tag}</span>${co}</div><div class="hero"><div class="pt">${lv?`<span class="tag">LV ${lv}</span>`:''}${img}</div><div><h1>${name}</h1><div class="kd">${kd}</div><p class="tx">${tx}</p></div></div>`;
  if(!sel){const id=pool()[0];sel={t:'item',id}}
  if(sel.t=='item'){const d=DEF[sel.id],n=count(d.id),pl=placed(d.id);top=hero(n?'IN THE BANK':d.lv>S.lv?'LOCKED':'NOT BUILT',n?'good':d.lv>S.lv?'off':'',(n?n+' TO PLACE':'')+(pl?(n?' · ':'')+pl+' PLACED':''),im(d.id,'s'),d.lv,d.name,wd(d),d.text+(d.opens?` Opens the ${ROOM[d.opens].n}.`:''))+(n?'<div class="act">'+(held?rb('PUT IT HERE',why(d,held.at,held.from),'drop'):rb('PLACE IT',0,'place'))+(held?`<div class="sm"><button data-a="flip">Flip</button><button data-a="cancel">Cancel</button></div>`:'')+'</div>':making(d)+buildRb(d))}
  else if(sel.t=='piece'){const d=DEF[sel.p.id],r=ORDER.find(o=>S.rooms[o].includes(sel.p))||room;top=hero('PLACED','good','IN THE '+ROOM[r].n.toUpperCase(),im(d.id,'s'),d.lv,d.name,wd(d),d.pegs?`Each ribbon hung here gives +5% damage against its monster.`:d.text)+
    (d.pegs&&!held?`<div class="pg">${sel.p.rib.map((x,i)=>`<button data-peg="${i}" title="${x?RIB[x]+' Ribbon: click to take off':'Empty peg: click to hang a ribbon'}">${x?im('ribbon_'+x):'<i class="dia"></i>'}</button>`).join('')}<p>${sel.p.rib.filter(x=>x).map(x=>RIB[x]).join(', ')||'Empty'} · ${S.ribs.length} more in the bank</p></div>`:'')+
    '<div class="act">'+(held?rb('PUT IT HERE',why(d,held.at,held.from),'drop'):rb('MOVE IT',0,'move'))+`<div class="sm"><button data-a="flip">Flip</button>${held?'<button data-a="cancel">Cancel</button>':'<button data-a="down">Take down</button>'}</div></div>`}
  else if(sel.t=='room'){const R=ROOM[sel.r],d=DEF[R.door],n=count(d.id),on=ORDER.slice(0,ORDER.indexOf(sel.r));top=hero('LOCKED','off','ROOM '+(ORDER.indexOf(sel.r)+1)+' OF 4',im(d.id,'s'),d.lv,'The '+R.n,'OPENS WITH: '+d.name.toUpperCase(),`Put ${/^[AEIOU]/.test(d.name)?'an':'a'} ${d.name} in ${on.length>1?'an earlier room':'the Hall'} to open it.`)+(n?rb('PLACE THE '+d.name.toUpperCase(),0,'placedoor'):making(d)+buildRb(d))}
  else{const D=DECOR.find(x=>x[0]==sel.id),w=D[0].startsWith('wall'),slot=w?S.wall:S.floor,own=S.own[D[0]],on=slot[room]==D[0];top=hero(on?'IN USE':own?'YOURS':'FOR SALE',on||own?'good':'',own?'ANY ROOM, FREE':'',`<div class="sw" style="background-image:url(${ART[D[0]]})"></div>`,0,D[1],w?'WALLPAPER':'FLOOR','Bought once, then free to use in every room.')+
    (on?rb('PUT BACK THE OLD',0,'undecor'):own?rb('USE IN THE '+ROOM[room].n.toUpperCase(),0,'decor'):rb((S.coins<D[2]?'NEED ':'BUY · ')+D[2].toLocaleString('en'),S.coins<D[2],'buy'))}
  const tabs=[['furn','FURNITURE'],['wall','WALLPAPER'],['floor','FLOORS']];
  dr.innerHTML=`<button class="x" aria-label="Close">${im('icon_close')}</button>${top}<div class="tabs">${tabs.map(t=>`<button data-t="${t[0]}" class="${tab==t[0]?'sel':''}">${t[1]}</button>`).join('')}</div>${tab=='furn'?`<div class="ch">${['All','Floor','Wall','Rugs','Doors','Displays'].map(f=>`<button data-f="${f}" class="${filt==f?'sel':''}">${f}</button>`).join('')}</div>`:''}<div class="gr ${tab=='furn'?'':'dc'}"></div><div class="pgr"></div>`;
  const gr=dr.querySelector('.gr'),pgr=dr.querySelector('.pgr');pgr.style.height='32px';
  const all=tab=='furn'?pool():DECOR.filter(d=>d[0].startsWith(tab)).map(d=>d[0]),cols=tab=='furn'?(port()?6:5):3,rh=tab=='furn'?(port()?58:64):98,per=Math.max(cols,cols*Math.floor((gr.clientHeight+6)/rh)),pages=Math.ceil(all.length/per);page=Math.min(page,pages-1);
  gr.innerHTML=all.slice(page*per,page*per+per).map(id=>{if(tab!='furn'){const D=DECOR.find(x=>x[0]==id);return `<button class="tl ${sel.id==id?'sel':''}" data-i="${id}"><div class="sw" style="background-image:url(${ART[id]})"></div>${D[1]}<small>${(tab=='wall'?S.wall:S.floor)[room]==id?'In use':S.own[id]?'Yours':im('coins')+D[2].toLocaleString('en')}</small></button>`}
   const d=DEF[id],n=count(id),s=(sel.t=='item'&&sel.id==id)||(sel.t=='piece'&&sel.p.id==id)||(sel.t=='room'&&ROOM[sel.r].door==id);return `<button class="tl ${s?'sel':''} ${n?'':'none'} ${d.lv>S.lv?'lock':''}" data-i="${id}" title="${d.name}">${im(id,'s')}<u>${n||(d.lv>S.lv?'LV '+d.lv:'BUILD')}</u></button>`}).join('');
  pgr.innerHTML=pages>1?`<button data-p="-1" ${page?'':'disabled'} aria-label="Back">${im('chevron_left')}</button>${page+1} of ${pages}<button data-p="1" ${page<pages-1?'':'disabled'} aria-label="Next">${im('chevron_right')}</button>`:'';
  dr.querySelector('.x').onclick=shut;dr.querySelectorAll('[data-t]').forEach(b=>b.onclick=()=>{tab=b.dataset.t;page=0;held=null;sel=tab=='furn'?null:{t:'decor',id:DECOR.find(d=>d[0].startsWith(tab))[0]};ui()});
  dr.querySelectorAll('[data-f]').forEach(b=>b.onclick=()=>{filt=b.dataset.f;page=0;ui()});dr.querySelectorAll('[data-p]').forEach(b=>b.onclick=()=>{page+=+b.dataset.p;ui()});
  dr.querySelectorAll('[data-peg]').forEach(b=>b.onclick=()=>{const i=+b.dataset.peg,x=sel.p.rib[i];if(x){S.ribs.push(x);sel.p.rib[i]=null}else if(S.ribs.length)sel.p.rib[i]=S.ribs.shift();else flash('No more ribbons in the bank');ui()});
  dr.querySelectorAll('.tl').forEach(b=>{if(tab!='furn'){b.onclick=()=>{sel={t:'decor',id:b.dataset.i};ui()};return}
   b.onpointerdown=e=>{drag={id:b.dataset.i,x:e.clientX,y:e.clientY,tile:1};b.releasePointerCapture&&b.hasPointerCapture&&b.hasPointerCapture(e.pointerId)&&b.releasePointerCapture(e.pointerId)};
   b.onclick=()=>{drag=null;const id=b.dataset.i;held=null;sel={t:'item',id};if(count(id))hold(id);else ui()}});
  dr.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>({place:()=>hold(sel.id),drop,cancel:()=>{held=null;ui()},move:()=>hold(sel.p.id,sel.p),down:()=>takeDown(sel.p),flip:()=>{if(held)held.flip=!held.flip;else sel.p.flip=!sel.p.flip;ui()},build:()=>start(sel.t=='room'?ROOM[sel.r].door:sel.id),
   placedoor:()=>{const id=ROOM[sel.r].door;sel={t:'item',id};hold(id)},decor:()=>{(tab=='wall'?S.wall:S.floor)[room]=sel.id;ui()},undecor:()=>{delete(tab=='wall'?S.wall:S.floor)[room];ui()},buy:()=>{const D=DECOR.find(x=>x[0]==sel.id);S.coins-=D[2];S.own[D[0]]=1;(tab=='wall'?S.wall:S.floor)[room]=D[0];ui()}})[b.dataset.a]?.())}
 function pool(){const f={All:()=>1,Floor:d=>d.kind=='floor',Wall:d=>d.kind=='wall'&&!d.pegs,Rugs:d=>d.kind=='rug',Doors:d=>d.kind=='door',Displays:d=>d.pegs}[filt];const k=d=>count(d.id)?0:d.lv<=S.lv?1:2;return ITEMS.filter(f).sort((a,b)=>k(a)-k(b)||a.lv-b.lv).map(d=>d.id)}
 // ---- pointer: drag the room to look around, a piece to move it, a tile to place it
 function pieceAt(w){const r=roomAt(w.x,w.y);if(!r||!isOpen(r))return null;const x=w.x-ROOM[r].px,y=w.y-ROOM[r].py,o={floor:3,door:2,wall:1,rug:0};
  return S.rooms[r].filter(p=>{const d=DEF[p.id];if(d.kind=='rug')return x>=p.c*16&&x<p.c*16+48&&y>=p.r*16&&y<p.r*16+32;const b=box(d,p),q=BB[p.id];return x>=b.x+q[0]*b.s&&x<b.x+q[2]*b.s&&y>=b.y+q[1]*b.s&&y<b.y+q[3]*b.s}).sort((a,b)=>o[DEF[b.id].kind]-o[DEF[a.id].kind]||b.r-a.r)[0]||null}
 const loc=e=>{const b=st.getBoundingClientRect();return{x:e.clientX-b.left,y:e.clientY-b.top}};
 const pts=new Map();let pinch=0;
 cv.onpointerdown=e=>{pts.set(e.pointerId,loc(e));cv.setPointerCapture(e.pointerId);if(pts.size==2){drag=null;const [a,b]=[...pts.values()];pinch=Math.hypot(a.x-b.x,a.y-b.y);return}const l=loc(e),w=toW(l.x,l.y);drag={sx:l.x,sy:l.y,cx:cam.x,cy:cam.y,p:open&&!held?pieceAt(w):null,w,moved:false};ptr=e.pointerType=='mouse'?l:null;if(held)aim(l)};
 function aim(l){const d=DEF[held.id],w=toW(l.x,l.y),r=roomAt(w.x,w.y);if(r&&r!=room&&isOpen(r)&&!held.from){room=r;enter()}held.at=spot(d,w.x,w.y+(d.kind=='floor'?4:0));if(open){const bad=why(d,held.at,held.from),b=dr.querySelector('.rb');if(b&&b.classList.contains('off')!=!!bad)drawer()}}
 cv.onpointermove=e=>{const l=loc(e);if(pts.has(e.pointerId))pts.set(e.pointerId,l);if(pts.size==2){const [a,b]=[...pts.values()],n=Math.hypot(a.x-b.x,a.y-b.y);if(Math.abs(n-pinch)>50){zoom(n>pinch?1:-1);pinch=n}return}
  if(e.pointerType=='mouse')ptr=l;if(drag&&!drag.tile){if(!drag.moved&&Math.hypot(l.x-drag.sx,l.y-drag.sy)>5){drag.moved=true;if(drag.p){sel={t:'piece',p:drag.p};hold(drag.p.id,drag.p)}}
   if(drag.moved){if(held){aim(l)}else{cam.x=drag.cx-(l.x-drag.sx)/cam.z;cam.y=drag.cy-(l.y-drag.sy)/cam.z;auto=false;clamp();cv.classList.add('pan')}}return}
  if(held){aim(l);return}const w=toW(l.x,l.y);hot=pieceAt(w);const r=roomAt(w.x,w.y);cv.classList.toggle('on',!!hot||(r&&!isOpen(r)))};
 cv.onpointerup=e=>{pts.delete(e.pointerId);cv.classList.remove('pan');if(!drag||drag.tile)return;const D=drag;drag=null;if(D.moved){if(held)drop();return}if(held){drop();return}
  const w=D.w,r=roomAt(w.x,w.y),p=pieceAt(w);if(p){room=ORDER.find(o=>S.rooms[o].includes(p));tab='furn';sel={t:'piece',p};openDr();ui()}else if(r&&r!=room)go(r);else if(r&&!isOpen(r)){sel={t:'room',r};openDr();ui()}else if(sel&&sel.t=='piece'){sel=null;ui()}};
 cv.onpointercancel=e=>{pts.delete(e.pointerId);drag=null};cv.onpointerleave=()=>{hot=null};
 const mv=e=>{if(!drag||!drag.tile)return;const l=loc(e);if(!drag.moved&&Math.hypot(e.clientX-drag.x,e.clientY-drag.y)>7){if(!count(drag.id)){drag=null;return}drag.moved=true;sel={t:'item',id:drag.id};const id=drag.id;hold(id);drag={id,tile:1,moved:true}}if(drag&&drag.moved&&held&&l.x>0&&l.x<vw()&&l.y>0&&l.y<vh()){aim(l);drag.in=true}};
 const upw=e=>{if(!drag||!drag.tile)return;const D=drag;if(!D.moved)return;drag=null;if(D.in&&held)drop();else{held=null;ui()}};
 window.addEventListener('pointermove',mv);window.addEventListener('pointerup',upw);
 cv.addEventListener('wheel',e=>{e.preventDefault();const n=performance.now();if(n-(zoom.t||0)<140)return;zoom.t=n;const l=loc(e);zoom(e.deltaY<0?1:-1,l.x,l.y)},{passive:false});
 cv.oncontextmenu=e=>{if(held){e.preventDefault();held=null;ui()}};
 window.addEventListener('keydown',e=>{if(e.key=='Escape'){if(held){held=null;ui()}else if(open)shut()}else if(held&&(e.key=='f'||e.key=='F')){held.flip=!held.flip}});
 el.querySelectorAll('.zm button').forEach(b=>b.onclick=()=>+b.dataset.z?zoom(+b.dataset.z):fit());
 q('.plan').onclick=e=>{const b=plan.getBoundingClientRect(),x=Math.floor((e.clientX-b.left)/71),y=Math.floor((e.clientY-b.top)/55),r=ORDER.find(o=>ROOM[o].x==x&&ROOM[o].y==y);if(r)go(r)};
 let lastW=0;const ro=new ResizeObserver(()=>{el.classList.toggle('port',el.clientWidth<860);st.style.setProperty('--dw',open&&!port()?'340px':'0px');if(auto||lastW!=el.clientWidth)fit();lastW=el.clientWidth;ui()});ro.observe(el);
 fit();ui();requestAnimationFrame(frame);
 // for the screenshots
 return{S,go,open(){openDr();ui()},pick(id,at,flip){sel={t:'item',id};held=null;hold(id);if(at)held.at=at;held.flip=flip;ui()},select(id,r='hall'){room=r;sel={t:'piece',p:S.rooms[r].find(p=>p.id==id)};openDr();ui()},decor(id){tab=id.split('_')[0];sel={t:'decor',id};ui()},zoom(z,x,y){cam.z=z;if(x!=null){cam.x=x;cam.y=y}auto=false;clamp()},hero(x,y,f){Object.assign(hero,{x,y,tx:x,ty:y,f,wait:1e6,walk:false})},why:()=>held&&why(DEF[held.id],held.at,held.from)};
}
