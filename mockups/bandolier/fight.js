// The fight, live: one canvas at the scene's own pixel size (drawn 2x), timed as CombatScene.cs times it, with the bombs added.
// fight(root, imgs, o) binds to the laid-out page (page.js) or to its saved copy (preview.html). step(dt) moves it; run() plays it.
(()=>{
const BOMBS={acid:{n:'Acid Bomb',lasts:15,tag:'ARMOUR MELTED',pop:'splat-dealt'},fire:{n:'Fire Pot',lasts:10,tag:'BURNING'},flash:{n:'Flash Bomb',lasts:0,tag:'DAZZLED  ·  SKIPS 1 ATTACK'}};
const FLAMES=[[-.95,.3,.02,1],[-.45,.4,.0,1.1],[.15,.4,.0,1],[.7,.35,.02,1.15],[-.7,.3,.5,.8],[-.2,.35,.62,1],[.3,.4,.78,1.1],[.75,.3,.6,.95]]; // from its middle, how wide, how high up it, how big
const COOL=20,WIND=.18,FLY=.44,DASH=.09,HOLD=.06,BACK=.22,YOU_SWING=2.4,FOE_SWING=3.4,MAXHIT=58;
const HANDS=[[21.5,29.5],[22.5,23.5],[21.5,17.5],[19.5,13.5],[24.5,23.5],[25.5,30.5],[24.5,32.5]]; // the glove in each attack frame of the 48px figure
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),smooth=x=>(x=clamp(x),x*x*(3-2*x)),mod=(a,b)=>((a%b)+b)%b;
const lunge=(t,r)=>t<DASH?r*smooth(t/DASH):t<DASH+HOLD?r:t<DASH+HOLD+BACK?r*(1-smooth((t-DASH-HOLD)/BACK)):0,knock=(t,d)=>t<.16?d*(1-t/.16):0;
const atkFrame=(since,sw)=>since<DASH?4:since<DASH+.12?5:since<DASH+.26?6:sw<.2?0:sw<.4?1:sw<.6?2:sw<.88?3:4;
function fight(root,imgs,o={}){
 const q=s=>root.querySelector(s),cv=q('.fight-canvas'),W=cv.width,H=72,x=cv.getContext('2d'),off=document.createElement('canvas'),ox=off.getContext('2d');off.width=off.height=220;
 let seed=o.seed||7;const rnd=()=>{seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 const up=!!root.querySelector('.portrait')||root.matches&&root.matches('.portrait'),box=o.box; // Anim/monsters.txt: half, then left top width height frames for idle, attack, hit, death
 const half=box[0],part=i=>box.slice(1+i*5,6+i*5),idle=part(0),right=idle[0]+idle[2],px=Math.round(W*.2),mx=Math.round(Math.max(Math.min(W*.8,up?W-right*.55:W-116.5-right),px+half+17)),chest=-idle[1]*.5;
 const S={t:0,you:o.you||412,youMax:570,foe:o.foe||1420,foeMax:2000,food:412,eat:0,ys:.35,ms:.2,pAtk:99,mAtk:99,pKnock:99,mKnock:99,pHurt:99,hitT:99,death:-1,cool:0,thrown:null,throwT:99,act:null,left:0,daze:false,flashT:99,burn:0,count:{acid:24,fire:16,flash:9,...o.count}};
 let P=[],pops=[],later=[];
 const after=(s,f)=>later.push([S.t+s,f]);
 const pop=(who,text,cls,dy=0)=>{const e=document.createElement('div');e.className='lb splat fight-pop '+cls;e.style.cssText='transition:none!important;position:absolute;top:0';e.textContent=text;q('.scene-popups').append(e);pops.push({e,t:0,x:(who?mx:px)*2-14+rnd()*28,y:(who?Math.max(22,144-chest*3.1):62)+dy})};
 const spark=(n,f)=>{for(let i=0;i<n;i++)P.push(f(i))};
 const ground=69;
 // ---- the three bombs landing ----
 const LAND={
  acid(){spark(46,()=>{const a=-Math.PI*(.05+rnd()*.9),v=26+rnd()*62;return{k:'acid',x:mx-6+rnd()*8,y:ground-chest,vx:Math.cos(a)*v,vy:Math.sin(a)*v,g:190,l:.5+rnd()*.7,s:rnd()<.35?2:1}});S.act='acid';S.left=15},
  fire(){spark(110,()=>{const a=-Math.PI*rnd(),v=10+rnd()*70;return{k:'fire',x:mx-5+rnd()*10,y:ground-chest*.8,vx:Math.cos(a)*v,vy:Math.sin(a)*v-8,g:-24,l:.25+rnd()*.5,s:3}});S.act='fire';S.left=10;S.burn=1},
  flash(){S.flashT=0;S.act='flash';S.left=99;S.daze=true;spark(26,i=>{const a=i/26*6.283,v=50+rnd()*50;return{k:'star',x:mx,y:ground-chest,vx:Math.cos(a)*v,vy:Math.sin(a)*v*.7,g:0,l:.25+rnd()*.25,s:1}})}};
 const alive=()=>S.foe>0;
 function toss(id){if(S.cool>0||!alive()||S.throwT<1||!S.count[id])return false;S.thrown=id;S.throwT=0;S.count[id]--;S.cool=o.free&&o.free()?1:COOL;after(WIND+FLY,()=>{if(alive()){LAND[id]();S.mKnock=0;S.hitT=0}});return true}
 function hurtFoe(d,cls){S.foe=Math.max(0,S.foe-d);pop(1,d+(cls=='splat-crit'?'!':''),cls);if(!S.foe){S.death=0;S.act=null;S.left=0;S.daze=false}}
 function youHit(){S.pAtk=0;after(DASH,()=>{if(!alive())return;const hit=rnd()<(S.act=='acid'?.87:.74),crit=hit&&rnd()<.08;if(!hit)return pop(1,'miss','splat-miss');S.mKnock=0;if(S.ms<.55)S.hitT=0;hurtFoe(crit?Math.round(MAXHIT*1.5):4+Math.floor(rnd()*(MAXHIT-3)),crit?'splat-crit':'splat-dealt')})}
 function foeHit(){if(S.daze){S.daze=false;S.act=null;S.left=0;pop(1,'dazzled','splat-miss');return}S.mAtk=0;after(DASH,()=>{if(rnd()<.52){S.pKnock=0;S.pHurt=0;const d=20+Math.floor(rnd()*64);S.you=Math.max(1,S.you-d);pop(0,d,'splat-taken')}else pop(0,'miss','splat-miss')})}
 function bite(){if(S.eat>0||S.food<1||S.you>=S.youMax)return;S.you=Math.min(S.youMax,S.you+90);S.food--;S.eat=4}
 function step(dt){S.t+=dt;for(const k of ['pAtk','mAtk','pKnock','mKnock','pHurt','hitT','throwT','flashT'])S[k]+=dt;S.eat-=dt;S.cool=Math.max(0,S.cool-dt);
  later=later.filter(([t,f])=>t>S.t||(f(),false));
  if(alive()){S.ys+=dt/YOU_SWING;if(S.ys>=1){S.ys-=1;youHit()}S.ms+=dt/FOE_SWING;if(S.ms>=1){S.ms-=1;foeHit()}
   if(S.act=='fire'){S.burn-=dt;if(S.burn<=0){S.burn+=1;hurtFoe(3+Math.round(rnd()),'splat-burn')}}
   if(S.act&&S.act!='flash'){S.left-=dt;if(S.left<=0){S.act=null;S.left=0}}}
  else{S.death+=dt;if(S.death>2.6){S.foe=S.foeMax;S.death=-1;S.ms=0}}
  if(S.you<S.youMax*.5)bite();
  if(S.act=='acid'&&rnd()<dt*16)P.push({k:'drip',on:1,x:mx-half+rnd()*half*2,y:ground+idle[1]*(.35+rnd()*.5),vx:0,vy:4,g:70,l:.5+rnd()*.4,s:1});
  if(S.act=='acid'&&rnd()<dt*7)P.push({k:'acid',on:1,x:mx-half+rnd()*half*2,y:ground+idle[1]*(.3+rnd()*.5),vx:0,vy:-9,g:0,l:.45,s:2});
  if(S.act=='fire')for(const[at,wide,high,big]of FLAMES)for(let i=0;i<2;i++)if(rnd()<dt*26)P.push({k:'fire',on:1,x:mx+(at+(rnd()-.5)*wide)*half,y:ground+1+idle[1]*high,vx:-2+rnd()*4,vy:-(16+rnd()*20)*big,g:-10,l:(.2+rnd()*.36)*big,s:rnd()<.4?3:2}); // tongues of flame along its back, arms and feet
  if(S.thrown=='fire'&&S.throwT>WIND&&S.throwT<WIND+FLY){const b=bombAt();P.push({k:'fire',x:b[0],y:b[1],vx:-8,vy:-6,g:0,l:.22,s:2})}
  P=P.filter(p=>{p.l-=dt;p.a=(p.a||0)+dt;p.vy+=p.g*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;if(p.y>ground+1&&p.k!='fire'){p.y=ground+1;p.vx*=.3;p.vy=0}return p.l>0});
  pops=pops.filter(p=>{p.t+=dt;const k=1-Math.pow(1-clamp(p.t/.85),2);p.e.style.transform=`translate(${p.x}px,${p.y-46*k}px)`;p.e.style.opacity=1-k*k;if(p.t>.9){p.e.remove();return false}return true})}
 const bombAt=()=>{const k=clamp((S.throwT-WIND)/FLY),a=[px-15+HANDS[4][0]+3,72-1-48+HANDS[4][1]-4],b=[mx-half*.35,ground-chest];return[a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k-Math.sin(k*Math.PI)*7,k]};
 const FIRE=['#ffe88a','#ffc23a','#ff9426','#f0641e','#b2341a','#5a2a24'],ACID=['#e4ff9a','#b6ec4a','#8fd02c','#5c8c1c'];
 function sheet(im,f,w,h,dx,dy,tint,glow){x.save();if(!tint)x.drawImage(im,f*w,0,w,h,dx,dy,w,h);else{ox.clearRect(0,0,220,220);ox.globalCompositeOperation='source-over';ox.drawImage(im,f*w,0,w,h,0,0,w,h);ox.globalCompositeOperation='source-atop';for(const[c,m]of tint){ox.globalCompositeOperation=m||'source-atop';ox.fillStyle=c;ox.fillRect(0,0,w,h)}ox.globalCompositeOperation='destination-in';ox.drawImage(im,f*w,0,w,h,0,0,w,h);x.drawImage(off,0,0,w,h,dx,dy,w,h)}x.restore()}
 function draw(){x.imageSmoothingEnabled=false;const f=Math.floor(S.t*12)%48,bg=imgs.bg,l=Math.round(W/2-288);for(let i=-1;i<2;i++)x.drawImage(bg,(f%3)*576,Math.floor(f/3)*72,576,72,l+i*576,0,576,72);
  const light=o.light||['#ffffff','#ffffff'],reach=Math.max(0,mx-px-half-17),itsReach=Math.max(0,mx-px-Math.max(20,-part(1)[0]*.85));
  // the puddle under it
  if(S.act=='acid'){const g=clamp((15-S.left)*3)*clamp(S.left);x.fillStyle='rgba(92,140,28,.75)';x.fillRect(mx-half*g*1.1|0,69,half*2.2*g|0,2);x.fillStyle='rgba(182,236,74,.8)';x.fillRect(mx-half*g*.8|0,69,half*1.3*g|0,1)}
  // you: your stance; throwing, a second hand comes up with the bomb while the sword waits
  const arm=S.pHurt<.26?9+Math.min(2,S.pHurt/.26*3|0):atkFrame(S.pAtk,alive()?S.ys:0),still=arm<7?0:arm-7,yx=Math.round(px-15+lunge(S.pAtk,reach)-knock(S.pKnock,5)),yy=72-1-48,mul=c=>c=='#ffffff'?null:[[c,'multiply']];
  for(const g of imgs.you)sheet(g[0],g[1]?arm:still,48,48,yx,yy,mul(light[0]));
  const th=S.throwT;if(th<WIND+.24){const fr=th<WIND?1+Math.min(2,th/WIND*3|0):th<WIND+.05?4:th<WIND+.12?5:6;sheet(imgs.hand,fr,48,48,yx-3,yy,mul(light[0]));if(th<WIND){const h=HANDS[fr];x.drawImage(imgs[S.thrown],Math.round(yx-3+h[0]-4),Math.round(yy+h[1]-10))}}
  // it
  let pt=0,fr=Math.floor(S.t*8)%8;if(!alive()){pt=3;fr=Math.min(6,S.death*11|0)}else if(S.mAtk<DASH+.26||S.ms>.55&&!S.daze&&S.hitT>.19){pt=1;fr=atkFrame(S.mAtk,S.ms)}else if(S.hitT<.19||S.daze&&S.flashT<.5){pt=2;fr=S.daze?1:Math.min(2,S.hitT*16|0)}
  const b=part(pt),fx=Math.round(mx-lunge(S.mAtk,itsReach)+knock(S.mKnock,6)),tint=[];if(light[1]!='#ffffff')tint.push([light[1],'multiply']);
  if(S.act=='acid')tint.push(['#c4f58a','multiply'],[`rgba(160,240,50,${.1+.06*Math.sin(S.t*5)})`]);if(S.act=='fire')tint.push([`rgba(255,120,30,${.14+.09*Math.sin(S.t*17)})`]);if(S.flashT<.5)tint.push([`rgba(255,255,240,${.85*(1-S.flashT/.5)})`]);
  if(S.death<0||S.death<.7)sheet(imgs.foe[pt],fr,b[2],b[3],fx+b[0],ground+b[1],tint.length?tint:null);
  // the flash: a burst round the monster only, never the whole screen
  if(S.flashT<.4){const k=S.flashT/.4,cy=ground-chest;x.save();x.globalAlpha=(1-k)*.8;for(const[r,c]of[[44,'rgba(255,246,200,.35)'],[30,'rgba(255,250,224,.55)'],[17,'#ffffff']]){x.fillStyle=c;const R=r*(.55+k*.6);for(let yy=-R|0;yy<=R;yy+=2){const h=Math.sqrt(R*R-yy*yy);x.fillRect(fx-h|0,cy+yy|0,h*2|0,2)}}x.fillStyle='#fffbe0';const L=34+k*44;x.fillRect(fx-L|0,cy-1|0,L*2|0,2);x.fillRect(fx-1,cy-L*.6|0,2,L*1.2|0);x.restore()}
  for(const p of P){const X=p.on?p.x+fx-mx:p.x; // on it: goes where it goes
   if(p.k=='fire'){const i=clamp(p.a/(p.a+p.l))*6|0;x.fillStyle=FIRE[Math.min(5,i)];x.globalAlpha=i>4?.6:1;const s=Math.max(1,Math.round(p.s*(1-clamp(p.a/(p.a+p.l))*.75)));x.fillRect(X-s/2|0,p.y-s/2|0,s,s+(i<3?1:0));x.globalAlpha=1;continue}else if(p.k=='star'){x.fillStyle=rnd()<.5?'#ffffff':'#ffe27a'}else x.fillStyle=ACID[p.k=='drip'?1+(p.a*6|0)%2:Math.min(3,p.a*5|0)];x.fillRect(X|0,p.y|0,p.s,p.k=='drip'?2:p.s);x.globalAlpha=1}
  // dazzled: stars go round its head until it has missed its turn
  if(S.daze)for(let i=0;i<4;i++){const a=S.t*4+i*1.571,sx=fx-half*.45+Math.cos(a)*half*.62,sy=ground+idle[1]+5+Math.sin(a)*4,big=Math.sin(a)>0;x.fillStyle='#4a3412';x.fillRect(sx-2|0,sy-1|0,5,3);x.fillRect(sx-1|0,sy-2|0,3,5);x.fillStyle=big?'#fff6c8':'#e0b040';x.fillRect(sx-1|0,sy|0,3,1);x.fillRect(sx|0,sy-1|0,1,3)}
  if(S.thrown&&th>=WIND&&th<WIND+FLY){const[bx,by,k]=bombAt(),im=imgs[S.thrown];x.save();x.translate(Math.round(bx),Math.round(by));x.rotate(Math.round(k*7)*Math.PI/4*1);x.drawImage(im,-4,-5);x.restore()}
  hud()}
 const fmt=n=>Math.round(n).toLocaleString('en-US'),set=(s,t)=>{const e=q(s);if(e&&e.textContent!=t)e.textContent=t},wide=(s,v)=>{const e=q(s);if(e)e.style.width=clamp(v)*100+'%'};
 function hud(){set('.combat-you-plate .combat-plate-hp',fmt(S.you)+' / '+S.youMax);wide('.combat-you-bar > .bar-fill',S.you/S.youMax);wide('.combat-you-plate .combat-plate-swing > .bar-fill',alive()?S.ys:0);set('.combat-you-food-text','Cooked Trout ×'+S.food);
  set('.combat-plate-right .combat-plate-hp',alive()?fmt(S.foe)+' / 2,000':'respawning');wide('.combat-plate-right .combat-plate-bar > .bar-fill',S.foe/S.foeMax);wide('.combat-plate-right .combat-plate-swing > .bar-fill',alive()?S.ms:0);
  const tag=q('.combat-stun-tag'),a=S.act&&BOMBS[S.act];if(tag){tag.style.display=a?'':'none';if(a){tag.className='lb gold-tag combat-stun-tag '+S.act;tag.textContent=a.tag+(a.lasts?'  ·  '+Math.ceil(S.left)+'s':'')}}
  const band=q('.scene-card .bandolier');if(!band)return;band.classList.toggle('cooling',S.cool>0);const c=q('.band-cool-fill');if(c)c.style.width=(1-S.cool/COOL)*100+'%';
  band.querySelectorAll('.band-slot').forEach(e=>{const id=e.dataset.bomb,on=S.act==id,d=BOMBS[id],n=S.count[id];e.classList.toggle('acting',on);e.classList.toggle('thrown',S.cool>0&&S.thrown==id);e.classList.toggle('gone',!n);const s=(k,t)=>{const l=e.querySelector(k);if(l&&l.textContent!=t)l.textContent=t};
   s('.band-count','×'+n);s('.band-time',Math.ceil(S.cool)+'');s('.band-effect',on?(id=='acid'?'Armour melted, ':id=='fire'?'Burning, ':'It misses its next turn')+(d.lasts?Math.ceil(S.left)+'s':''):e.dataset.says)})}
 function bind(){const band=q('.scene-card .bandolier'),pp=q('.band-popup-dim');band.querySelectorAll('.band-slot').forEach(e=>e.onclick=v=>{v.stopPropagation();toss(e.dataset.bomb)});
  q('.combat-scene').onclick=()=>{if(alive())S.ys=Math.min(.999,S.ys+.15)};const eat=q('.combat-eat-btn');if(eat)eat.onclick=v=>{v.stopPropagation();bite()};
  if(pp){const open=on=>pp.style.display=on?'flex':'none';q('.band-buckle').onclick=v=>{v.stopPropagation();open(1)};pp.onclick=v=>{if(v.target==pp||v.target.closest('.modal-close,.band-close'))open(0)}}
  addEventListener('keydown',e=>{if(!band.getClientRects().length)return;const s=band.querySelectorAll('.band-slot')[+e.key-1];if(s)toss(s.dataset.bomb)})}
 function run(){let last=0;const go=t=>{const dt=Math.min(.05,(t-last)/1000||0);last=t;step(dt);draw();requestAnimationFrame(go)};requestAnimationFrame(go)}
 return{S,step,draw,toss,bind,run,play(sec){for(let i=0;i<sec*60;i++)step(1/60);draw()}}}
Object.assign(window,{fight})})();
