// The queue page with a living strip on the running step's card. All art is the game's own; `node shot.js` serves and films it.
{
const ART=window.ART_ROOT||'../../Assets/Resources/Art/',$=s=>document.querySelector(s),still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const pics={},pic=p=>pics[p]||(pics[p]=Object.assign(new Image(),{src:ART+p+'.png'})),ok=i=>i.complete&&i.naturalWidth;
const url=p=>ART+p+'.png',px=p=>`<img class="px" src="${url(p)}" alt="">`,dia='<span class="dia"></span>';

// loop: [sheet, x, y, fps, frames, columns], as in Art/BackdropFx/*.txt.
const land=(id,parts)=>[['sky'],...parts.map(p=>['BackdropFx/farmstrip_'+id+'_day'+p[0],...p.slice(1)])];
const LAMPS=[106,230,358,478,600,726,850];
const mine=[['MineStrip/rock_iron',0,0,1,1,1],...LAMPS.map(x=>['lamp',x,22]),
 ...[[0,62],[1,313],[2,559],[3,808]].map(([i,x])=>[`BackdropFx/minestrip_tunnel_${i}`,x,16,12,24,24]),
 ...[[0,433],[1,685],[2,879]].flatMap(([i,x])=>[[`BackdropFx/minestrip_puddle_${i}`,x,62,12,24,24],[`BackdropFx/minestrip_drip_${i}`,x+13,10,12,24,24]]),
 ...[99,223,351,471,593,719,843].map((x,i)=>[`BackdropFx/minestrip_lantern_${i%2}`,x,0,12,24,24]),
 ...[54,178,306,426,548,674,798].map((x,i)=>[`BackdropFx/minestrip_dust_${i%2}`,x,12,12,24,19])];
const back=n=>[[`BackdropFx/${n}`,0,0,12,48,4]];
// off: the strip's first row shown; floor: the row a 48 px frame's foot stands on. n actions of `every` seconds are left of `goal`.
const STEPS=[
 {id:'oak',name:'Woodcutting: Oak Tree',icon:'Nodes/tree_oak',item:'Items/log_oak',unit:'Oak Log',goal:500,cap:1.5,est:1,col:'#6fa34a',n:5,every:1.5,w:960,off:5,floor:59,land:land('tree_oak',[['',0,0,6,1,1],['_gust',0,5,2,8,2],['_0',126,42,6,24,24],['_1',430,42,6,24,24],['_2',550,42,6,24,24],['_3',586,42,6,24,24],['_4',726,42,6,24,24]]),bw:432,back:back('living_tree_oak')},
 {id:'iron',name:'Mining: Iron Rock',icon:'Nodes/rock_iron',item:'Items/ore_iron',unit:'Iron Ore',goal:500,cap:3,est:2.2,col:'#8c8f9a',n:5,every:1.5,w:960,off:5,floor:59,land:mine,bw:432,back:back('living_mining')},
 {id:'bar',name:'Smithing: Iron Bar',icon:'Items/bar_iron',item:'Items/bar_iron',unit:'Iron Bar',goal:200,cap:2,est:1.4,col:'#d0823c',n:2,every:5,w:960,off:5,floor:59,at:4,land:[['BackdropFx/farmstrip_smithy_day',0,0,6,24,2]],bw:864,back:[...back('living_smithing_0'),['BackdropFx/living_smithing_1',432,0,12,48,4]]},
 {id:'bandit',name:'Fight Bandit',icon:'Monsters/bandit',item:null,unit:'kill',goal:50,cap:4,est:2.8,col:'#c2483f',n:2,every:5,w:576,off:8,floor:71,land:[['BackdropFx/living_combat_bar_forest_road',0,0,12,48,3]],bw:432,back:back('living_combat_forest_road')},
 {id:'trout',name:'Fishing: Trout Stream',icon:'Nodes/spot_trout',item:'Items/raw_trout',unit:'Raw Trout',goal:300,cap:4,est:3,col:'#4f8fc0',n:3,every:3,w:960,off:5,floor:59,land:land('spot_trout',[['',0,0,6,1,1],['_water',0,36,6,24,2],['_0',330,34,6,24,24],['_1',600,34,6,24,24]]),bw:432,back:back('living_fishing_river')}];
// Queued first, so everything is in before it's needed.
STEPS.forEach(s=>[...s.land,...s.back].forEach(l=>l[0]!='sky'&&l[0]!='lamp'&&pic(l[0])));
['FarmStrip/sky_day','FarmStrip/clouds_light','FarmStrip/clouds_shade','MineStrip/lamp',...['walk','look_none','chop_iron','mine_iron','smelt_strip_iron','fish_strip_iron','fight_body','fight_melee_arm'].map(a=>'Anim/player_'+a),
 ...['gear_iron_sword','tree_oak_tall',...[0,1,2,3,4].map(i=>'tree_oak_shake'+i),'rock_iron_idle','rock_iron_hit','smelt_iron_work','smelt_iron_rest','smelt_iron_creel','spot_trout_work','spot_trout_creel','spot_trout_find',...['idle','attack','hit','death'].map(a=>'bandit_'+a)].map(a=>'Anim/'+a)].forEach(pic);

let queue=[...STEPS],how='slide',mode='work',t=0,x=0,cam=0,clock=0,sinceHit=9,hits=0,sc=STEPS[0],bgOn=0,black=0,walkT=0;
const cur=()=>queue[0];

// ---------------- the page round the strip ----------------
const hm=h=>{const m=Math.round(h*60);return (m>=60?Math.floor(m/60)+'h ':'')+(m%60?m%60+'m':'')};
const chip=(p,s,c='')=>`<span class="gchip ${c}">${p?px(p):dia}${s}</span>`,plural=(s,n)=>`${n} ${s.unit}${n==1||s.item&&/Ore|Trout/.test(s.unit)?'':'s'}`;
const ib=(p,l)=>`<span class="ibtn">${px(p).replace('alt=""',`alt="${l}"`)}</span>`;
$('#panel').innerHTML=`<div class="head"><div class="frame">${px('Skills/queue')}</div><div class="col"><div class="plank"><span>◆ ACTION QUEUE ◆</span></div><div class="sub">Plan up to 24 hours. Each step runs until its goal or its time cap, then the next starts.</div></div>
<div class="btns"><button class="btn" id="skip">Skip to next</button><span class="btn">Pause</span><span class="btn gh">Clear</span></div></div>
<div class="bc dim tl" id="tl"></div>
<div class="bc run"><div class="stage" id="stage"><canvas></canvas><div class="plate l" id="now"></div><div class="plate r" id="nxt"></div></div><div class="info" id="info"></div></div><div class="list" id="list"></div>`;
function build(){
 const s=cur(),cap=queue.reduce((a,q)=>a+q.cap,0),est=queue.reduce((a,q)=>a+q.est,0);
 $('#tl').innerHTML=`<div class="line"><span class="lab">PLANNED</span><span class="big">${hm(cap)}</span><span class="free">at most, of 24h · ${hm(24-cap)} free</span><span class="end">expected done in <b>about ${hm(est)}</b></span></div>
 <div class="track">${queue.map((q,i)=>`<div class="seg2 ${i?'':'run'} ${q.id=='bandit'?'combat':''}" style="width:${q.cap/24*100}%;background:linear-gradient(90deg,${q.col} ${q.est/q.cap*100}%,${q.col}55 0)">${px(q.icon)}${q.goal}</div>`).join('')}</div>
 <div class="ticks">${[3,6,9,12,15,18,21].map(h=>`<span style="left:${h/24*100}%">${h}h</span>`).join('')}</div>`;
 $('#info').innerHTML=`<div class="row"><div class="c"><div class="kick2">${dia}NOW</div><div class="nm">${s.name}</div></div>${chip(s.item||'Skills/combat','UNTIL '+plural(s,s.goal).toUpperCase())}</div>
 <div class="goal"><div class="gbox"><div class="h">${dia}GOAL</div><div class="v"><span id="done"></span> <small>/ ${plural(s,s.goal)}</small><span class="r" id="left"></span></div><div class="bar"><i id="gb" style="background:${s.col}"></i></div></div>
 <div class="gbox capx"><div class="h">${px('Ui/icon_time')}TIME CAP</div><div class="v">${hm(s.est)} <small>/ ${hm(s.cap)}</small><span class="r" style="color:var(--dim)">ends early at the goal</span></div><div class="bar"><i style="width:${s.est/s.cap*100}%;background:var(--bl)"></i></div></div></div>`;
 $('#list').innerHTML=`<div class="sec">UP NEXT<small>${queue.length-1} steps</small><i></i></div>`+queue.slice(1).map((q,i)=>`<div class="qrow"><div class="idx"><span>${i+1}</span></div><div class="well">${px(q.icon)}</div><div class="t"><div class="nm">${q.name}</div><div class="chips">${chip(q.item||'Skills/combat',plural(q,q.goal))}${chip(null,'cap '+hm(q.cap),'capx')}<span class="eta">about ${hm(q.est)}</span></div></div><div class="acts"><span class="btn sm">Edit</span>${ib('Ui/chevron_up','Up')}${ib('Ui/chevron_down','Down')}${ib('Ui/icon_close','Remove')}</div></div>`).join('');
 count()}
function count(){const s=cur(),d=Math.min(s.goal,s.goal-s.n+hits),l=Math.max(0,s.n-hits);
 $('#done').textContent=d;$('#left').textContent=l?`${l} left`:'done';$('#gb').style.width=d/s.goal*100+'%';
 $('#now').innerHTML=px(s.icon)+s.name.replace(/^.*: /,'').toUpperCase();$('#nxt').textContent='NEXT: '+queue[1].name.replace(/^.*: /,'').toUpperCase()}
function pop(ax,ay,html,cls=''){const e=document.createElement('div');e.className='pop '+cls;e.innerHTML=html;e.style.left=ax*Z+'px';e.style.top=ay*Z+'px';$('#stage').append(e);setTimeout(()=>e.remove(),1100)}

// ---------------- the strip ----------------
const cv=$('#stage canvas'),g=cv.getContext('2d');let Z=3,W=400,H=64;
function size(){const r=$('#stage').getBoundingClientRect();Z=r.width<620?2:3;W=Math.ceil(r.width/Z);H=Math.ceil(r.height/Z);cv.width=W;cv.height=H;cv.style.width=W*Z+'px';cv.style.height=H*Z+'px'}
const off=s=>s.off;
const spot=s=>s.id=='bandit'?Math.round(W/2-62):Math.round((W-(s.id=='bar'?90:70))/2)+(s.at||0); // where they work (their frame's left)
/** Frame i of a strip of w px frames (cols: a sheet). Feet on `foot`. */
function put(p,i,w,X,foot,cols){const a=pic(p);if(!ok(a))return;cols=cols||a.naturalWidth/w;const h=cols==a.naturalWidth/w?a.naturalHeight:48;g.drawImage(a,(i%cols)*w,Math.floor(i/cols)*h,w,h,Math.round(X),Math.round(foot-h),w,h)}
function loop(c,l,ox,oy){const a=pic(l[0]);if(!ok(a))return;const n=l[4],k=l[5],w=a.naturalWidth/k,h=a.naturalHeight/Math.ceil(n/k),i=Math.floor(clock*l[3])%n;c.drawImage(a,i%k*w,Math.floor(i/k)*h,w,h,Math.round(ox+l[1]),oy+l[2],w,h)}
function place(s,left){ // the scene, centred in a W px window that starts at `left`
 g.save();g.beginPath();g.rect(left,0,W,H);g.clip();
 for(let k=-1;k<=1;k++){const ox=Math.round(left+(W-s.w)/2+k*s.w),oy=-off(s);if(ox>left+W||ox+s.w<left)continue;
  for(const l of s.land){
   if(l[0]=='sky'){for(const p of['FarmStrip/sky_day'])ok(pic(p))&&g.drawImage(pic(p),ox,oy);const d=Math.floor(clock*1.6)%960;for(const q of[d-960,d])for(const p of['FarmStrip/clouds_shade','FarmStrip/clouds_light'])ok(pic(p))&&g.drawImage(pic(p),ox+q,oy+2)}
   else if(l[0]=='lamp'){const a=pic('MineStrip/lamp');ok(a)&&g.drawImage(a,ox+l[1]-78,oy+l[2]-78,156,156)}
   else loop(g,l,ox,oy)}}
 g.restore()}
const swing=(since,p)=>since<.1?5:since<.22?6:p<.2?0:p<.4?1:p<.6?2:p<.88?3:4; // WorkScene.Pose
const strip26=(since,p)=>since<.1?24:since<.22?25:since<1.38&&p<.6?26+Math.floor((since-.22)*12):Math.min(23,Math.floor(p*24));
/** What's worked, whether or not anyone is at it. on: you're working (p: the action's progress). */
function target(s,left,on,p,done){const X=left+spot(s)-(s.at||0),F=s.floor-off(s);
 if(s.id=='oak')on&&sinceHit<.34&&hits?put('Anim/tree_oak_shake'+Math.min(4,hits),Math.floor(sinceHit*14)%5,96,X+11,F):put('Anim/tree_oak_tall',done?4:on?Math.min(4,hits):0,96,X+11,F);
 if(s.id=='iron')on&&sinceHit<.28&&hits?put('Anim/rock_iron_hit',Math.floor(sinceHit*14)%4,48,X+22,F):put('Anim/rock_iron_idle',Math.floor(clock*4)%4,48,X+22,F);
 if(s.id=='bar'){on?put('Anim/smelt_iron_work',Math.min(4,Math.floor(p*5))*12+Math.floor(clock*12)%12,48,X+22,F):put('Anim/smelt_iron_rest',0,48,X+22,F);put('Anim/smelt_iron_creel',done?2:on?hits:0,24,X+70,F-1)}
 if(s.id=='trout'){if(on)put('Anim/spot_trout_work',strip26(hits?sinceHit:9,p),48,X+22,F);put('Anim/spot_trout_creel',done?3:on?hits:0,48,X+22,F);if(on&&hits&&sinceHit<.64)put('Anim/spot_trout_find',Math.floor(sinceHit*14),48,X+22,F)}
 if(s.id=='bandit'&&!done)foe(left+spot(s)+15+foeGap,F,on)}
const foeGap=94,beat=1.25; // you strike four times a kill, the bandit in between
const lunge=(since,far)=>since<.12?far*since/.12:since<.22?far:since<.42?far*(1-(since-.22)/.2):0;
function fight(){const c=(t%STEPS[3].every),dead=c>4*beat-.55+.12,you=(c+.55)%beat,his=(c+1.17)%(beat*2);return{c,you:c<beat-.55?9:you,upTo:c<beat-.55?(c+.55)/beat:you/beat,his:c<beat*2-1.17?9:his,hisUp:his/(beat*2),dead,since:c-(4*beat-.43)}}
function foe(X,F,on){F-=2;const f=on?fight():null; // monsters.txt: bandit
 if(f&&f.dead){const i=Math.floor(f.since*12);if(i<6)put('Anim/bandit_death',i,73,X-12,F+4);return}
 if(f&&f.c<.35)g.globalAlpha=t<1?1:f.c/.35;
 if(f&&f.you>.12&&f.you<.33)put('Anim/bandit_hit',Math.floor((f.you-.12)*14)%3,50,X-14,F+4);
 else if(f&&(f.his<.34||f.hisUp>.45))put('Anim/bandit_attack',f.his<.22?5:f.his<.34?6:Math.min(4,Math.floor((f.hisUp-.45)*9)),79,X-48-lunge(f.his,24),F+4);
 else put('Anim/bandit_idle',Math.floor(clock*8)%8,46,X-30,F+4);g.globalAlpha=1}
function you(s,X,F,p){
 if(mode!='work')return put('Anim/player_walk',Math.floor(walkT*9)%4,48,X,F);
 if(s.id=='oak'||s.id=='iron')put(`Anim/player_${s.id=='oak'?'chop':'mine'}_iron`,swing(hits?sinceHit:9,p),48,X,F);
 if(s.id=='bar')put('Anim/player_smelt_strip_iron',Math.min(4,Math.floor(p*5))*12+Math.floor(clock*12)%12,64,X-4,F);
 if(s.id=='trout')put('Anim/player_fish_strip_iron',strip26(hits?sinceHit:9,p),48,X,F);
 if(s.id=='bandit'){const f=fight(),hurt=f.his>.12&&f.his<.4,a=hurt?9+Math.min(2,Math.floor((f.his-.12)*11)):f.dead&&f.you>.3?7+Math.floor(clock*2)%2:swing(f.you,f.upTo),b=a<7?0:a-7,Y=X+lunge(f.you,40);put('Anim/player_fight_body',b,48,Y,F);put('Anim/gear_iron_sword',a,48,Y,F);put('Anim/player_fight_melee_arm',a,48,Y,F)}}

// ---------------- the walk ----------------
const SPEED=78,SLIDE=1.1,DARK=.35;
// As the queue pops, the card and list show the new step at once (it has started); the strip follows on foot. sc: the scene shown.
function leave(){if(mode!='work')return;queue.push(queue.shift());hits=0;sinceHit=9;t=0;build();mode='leave';walkT=0}
function swap(){sc=cur()}
function turnPage(s){bgOn^=1;pages[bgOn].s=s;$('#bg'+bgOn).style.opacity=1;$('#bg'+(1-bgOn)).style.opacity=0}
function arrive(){sc=cur();mode='work';t=0;x=spot(sc);cam=0}
function step(dt){clock+=dt;sinceHit+=dt;const s=cur();
 if(mode=='work'){const was=Math.floor(t/s.every);t+=dt;
  if(s.id=='bandit'){const f=fight(),b=(t-dt)%s.every,hit=k=>b<k&&f.c>=k;[0,1,2,3].forEach(i=>hit((i+1)*beat-.55+.12)&&pop(x+15+foeGap,4,['14','11','17','21'][i],'red'));if(hit(2*beat-1.17+.12))pop(x+8,8,'6','red')}
  if(Math.floor(t/s.every)>was){hits++;sinceHit=0;const X=spot(s);if(s.item)pop(X+44+hits%3*5,14,px(s.item)+'+1');count();if(hits>=s.n)leave0=.7}
  if(hits>=s.n&&(leave0-=dt)<=0)leave();return}
 if(still){turnPage(cur());swap();arrive();return}
 walkT+=dt;
 if(mode=='leave'){x+=SPEED*dt;if(how=='slide'&&x>=W-34){mode='slide';cam=0;x=W-34;turnPage(cur())}if(how=='fade'&&x>=W+4){mode='dark';black=0;turnPage(cur())}}
 else if(mode=='slide'){cam=Math.min(1,cam+dt/SLIDE);x=W-34+38*cam;if(cam==1){swap();x=4;cam=0;mode='enter'}}
 else if(mode=='dark'){black+=dt/DARK;if(black>=1){swap();x=-40;mode='enter'}}
 else if(mode=='enter'){black=Math.max(0,black-dt/DARK);x+=SPEED*dt;if(x>=spot(cur())){black=0;arrive()}}}
let leave0=0;
function draw(){const s=sc,p=mode=='work'?(hits>=s.n?0:t%s.every/s.every):0,e=cam*cam*(3-2*cam),L=-Math.round(e*W);
 g.fillStyle='#000';g.fillRect(0,0,W,H);place(s,L);target(s,L,mode=='work'&&hits<s.n,p,s!=cur()||hits>=s.n);
 let F=s.floor-off(s);
 if(mode=='slide'){const N=cur(),R=L+W;place(N,R);target(N,R,false,0,false);g.fillStyle='#1c1408';g.fillRect(R-2,0,4,H);g.fillStyle='#d9ad55';g.fillRect(R-1,0,1,H);F+=(N.floor-off(N)-F)*e}
 const working=mode=='work'&&hits<s.n;
 if(working)you(s,x,F,p);else if(mode=='work')put('Anim/player_look_none',Math.floor(clock*2)%2,48,x,F);else you(s,x+(mode=='slide'?L:0),F,0);
 if(black>0){g.fillStyle=`rgba(0,0,0,${Math.min(1,black)})`;g.fillRect(0,0,W,H)}}
// The page's own backdrop: 150 rows, as wide as the page, cropped at the sides (.node-backdrop).
const pages=[0,1].map(i=>({c:$('#bg'+i),s:STEPS[0]}));pages[1].c.style.opacity=0;let lastBg=-1;
function backs(){const f=Math.floor(clock*12);if(f==lastBg)return;lastBg=f;const r=$('.page').getBoundingClientRect(),h=innerHeight-r.top>300?Math.max(r.height,1):r.height;
 for(const q of pages){if(getComputedStyle(q.c).opacity==0)continue;const k=Math.max(h/150,r.width/q.s.bw),w=Math.round(r.width/k),hh=Math.round(h/k);if(q.c.width!=w||q.c.height!=hh){q.c.width=w;q.c.height=hh}const c=q.c.getContext('2d');c.clearRect(0,0,w,hh);for(const l of q.s.back)loop(c,l,Math.round((w-q.s.bw)/2),hh-150)}}
$('#skip').onclick=()=>{if(mode=='work')leave()};
$('#how').onclick=e=>{const b=e.target.closest('button');if(!b)return;how=b.dataset.v;document.querySelectorAll('#how button').forEach(q=>q.classList.toggle('sel',q==b))};
addEventListener('resize',()=>{size();if(mode=='work')x=spot(cur())});
size();build();arrive();
let last=0;const run=n=>{step(Math.min(.05,(n-last)/1000));last=n;draw();backs();requestAnimationFrame(run)};
window.film={step:d=>{step(d);draw();backs()},get state(){return{mode,id:cur().id,x,hits,cam}},how:v=>how=v,ready:()=>Object.values(pics).every(ok)}; // shot.js drives it frame by frame
if(!/film/.test(location.search))requestAnimationFrame(n=>{last=n;run(n)});
}
