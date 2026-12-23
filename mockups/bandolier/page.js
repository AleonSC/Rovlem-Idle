// The Combat page in a dungeon run, from ../slayer/built.js (the game's own USS), with the fight made live (fight.js) and the bandolier added. Run by shot.js.
(()=>{
const ART='/Assets/Resources/Art/',MY='/mockups/bandolier/art/',ANIM=ART+'Anim/';
const el=(c,...k)=>{const e=document.createElement('div');e.className=c;k.flat(9).forEach(x=>x&&e.append(x));return e},tx=(t,c='')=>{const e=el('lb '+c);e.textContent=t;return e},st=(e,s)=>{Object.assign(e.style,s);return e};
const pic=(p,c='')=>st(el('sprite '+c),{backgroundImage:`url("${p[0]=='/'?p:ART+p}.png")`}),card=(c,...k)=>el('banner-card '+c,el('banner-card-frame'),...k),bar=(p,c)=>{const f=el('bar-fill');f.style.width=p*100+'%';return el('bar '+c,f)};
const BOMBS=[['acid','Acid Bomb','Melts armour for 15s','Halves its defence for 15s, so more of your hits land'],['fire','Fire Pot','Burns for 10s','Burns it for 60% of your max hit over 10s'],['flash','Flash Bomb','It skips its next attack','It misses its next attack: save it for a big one']],HAVE={acid:24,fire:16,flash:9};
const WORN=[['player_fight_body_hbl',0],['gear_steel_platelegs',0],['gear_steel_platebody',0],['gear_steel_helmet',0],['gear_steel_shield',1],['gear_steel_sword',1],['glove_steel_platebody',1]];
const loop=(id,time=1)=>el('band-loop',el('band-back'),pic(MY+'bomb_'+id,'band-bomb'),el('band-front'),time&&tx('','band-time'));
const slot=([id,n,says],i)=>{const e=el('band-slot',loop(id),el('band-col',tx(n,'band-name'),tx(says,'band-effect')),el('band-end',tx('×'+HAVE[id],'band-count'),tx(i+1+'','band-key')));e.dataset.bomb=id;e.dataset.says=says;return e};
const seams=l=>l.flatMap((e,i)=>i?[el('band-seam'),e]:[e]);
const bandolier=c=>el('bandolier '+c,el('band-buckle'),el('band-slots',seams(BOMBS.map(slot)),el('band-cool',el('band-cool-fill'))),el('band-tail'));
const plate=(side,n,extra,hpBar)=>card('combat-plate '+side,el(side=='combat-plate-right'?'':'combat-you',el('row combat-plate-row',tx(n,'combat-plate-name'),tx('','combat-plate-hp')),hpBar,bar(0,'bar-thin combat-plate-swing tone-gold'),extra));
function popup(){const diamond=()=>el('banner-head-rule-diamond'),line=()=>el('banner-head-rule-line'),pd=()=>el('banner-head-plank-diamond');
 const close=el('btn btn-close window-close modal-close',pic('Ui/icon_close','btn-icon-img'));
 return el('band-popup-dim',card('card modal popup band-popup',el('banner-head window-plank-head popup-head',el('banner-head-row',el('banner-head-side left',el('banner-head-slot left',el('popup-head-spacer')),el('banner-head-rule',line(),diamond())),el('wood-plank banner-head-plank',tx('BANDOLIER','wood-plank-text')),el('banner-head-side right',el('banner-head-rule right',diamond(),line()),el('banner-head-slot right',close)))),
  el('bandolier',el('band-slots',seams(BOMBS.map(([id],i)=>el('band-slot '+(i?'':'picked'),loop(id,0),tx(i+1+'','band-num')))))),tx('Pick a loop, then what goes in it. An empty loop fills itself from the bank.','band-popup-hint'),
  BOMBS.map(([id,n,,long],i)=>el('band-row '+(i?'':'on'),el('banner-well band-row-well',pic(MY+'bomb_'+id,'banner-well-sprite')),el('band-row-col',tx(n,'band-row-name'),tx(long,'band-row-line')),tx('×'+HAVE[id],'band-row-count'),tx('LOOP '+(i+1),'gold-tag small')))))}
const imgs={};const load=(k,u)=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>{console.log('missing '+u);r(i)};i.src=(window._img||{})[u]||u});
async function art(){if(imgs.bg)return imgs;const[bg,hand,a,b,c,...rest]=await Promise.all([ART+'BackdropFx/living_combat_bar_troll_cave',ANIM+'glove_steel_platebody',MY+'small_acid',MY+'small_fire',MY+'small_flash',...['idle','attack','hit','death'].map(p=>ANIM+'old_mossback_'+p),...WORN.map(w=>ANIM+w[0])].map(u=>load('',u+'.png')));
 return Object.assign(imgs,{bg,hand,acid:a,fire:b,flash:c,foe:rest.slice(0,4),you:rest.slice(4).map((im,i)=>[im,WORN[i][1]])})}
/** The page in w x h. o: over (option B: the loops over the scene), popup (the buckle's popup open), today (no bandolier). Returns the live fight. */
async function page(host,w,h,up,o={}){if(!host.styled){const s=document.createElement('style');s.textContent=await(await fetch('/mockups/bandolier/bandolier.css')).text();host.getRootNode().append(s);host.styled=1}
 const a=combatB(host,w,h,up,{tab:'dungeons',run:10}),q=s=>a.querySelector(s),scene=q('.work-scene'),W=w-(up?20:48)-12,cv=document.createElement('canvas');cv.className='fight-canvas';cv.width=Math.ceil(W/2);cv.height=72;cv.style.width=cv.width*2+'px';
 q('.combat-light').remove();q('.scene-stage').replaceWith(cv,el('scene-popups'));q('.combat-caption').textContent='click to attack sooner';if(o.over)q('.combat-caption').remove();
 const hp=bar(.7,'combat-plate-bar combat-you-bar tone-danger');hp.append(st(el('food-eat-tick'),{left:'50%'}));
 q('.combat-plates').replaceChildren(plate('combat-you-plate','YOU',el('row combat-you-food',pic('Items/trout','combat-you-food-icon'),tx('','combat-you-food-text'),el('btn btn-small combat-eat-btn',tx('Eat','btn-text'))),hp),plate('combat-plate-right','Old Mossback',tx('','gold-tag combat-stun-tag'),bar(.7,'combat-plate-bar tone-danger')));
 if(!o.today)(o.over?scene:q('.combat-scene-frame')).append(bandolier((o.over?'over ':'')+(W<1000?'narrow':'')));
 // what changed on the page since that mockup
 q('.skill-badge-name').textContent='MELEE';q('.skill-prof-note').textContent='next ability at 45: Riposte';const gb=[...a.querySelectorAll('.combat-bar-btn')].pop();gb.classList.add('gear');gb.querySelector('.combat-bar-chips').classList.add('wrap');
 // the tabs as they are now: centred, the task at the right
 const row=q('.combat-tab-row'),[tabs,task]=row.children;row.replaceChildren(el('combat-tab-side'),tabs,el('combat-tab-side end',task));
 const pp=popup();pp.style.display=o.popup?'flex':'none';q('.content').append(pp);
 const box=window._beasts.split('\n').find(r=>r.startsWith('old_mossback ')).split(' ').slice(1).map(Number);
 const f=fight(a,await art(),{box,seed:o.seed,light:['#dfd6d4','#e4deda'],...o.fight});f.step(0);f.draw();return Object.assign(f,{a,box})}
Object.assign(window,{page,art})})();
