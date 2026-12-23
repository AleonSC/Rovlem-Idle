// The one-time tips (TipPopup.cs) in four new looks, over the game's own art and styles. Run by shot.js.
(()=>{
const ART='/Assets/Resources/Art/',HERE='/mockups/tip-boxes/';
const el=(c,...k)=>{const e=document.createElement('div');e.className=c;k.flat(9).forEach(x=>x&&e.append(x));return e},st=(e,s)=>{Object.assign(e.style,s);return e};
const tx=(t,c='')=>{const e=el('lb '+c);e.innerHTML=t;return e};
const pic=(p,w,h=w,c='')=>st(el('sprite '+c),{width:w+'px',height:h+'px',flexShrink:0,backgroundImage:`url("${p[0]=='/'?p:ART+p+'.png'}")`,backgroundSize:'100% 100%'});
const gem=()=>el('gem-tag-gem'),fresh=()=>el('row gold-tag gem-tag tb-new',gem(),tx('NEW TO YOU','gem-tag-text'),gem());
const plank=t=>el('tb-plank',el('wood-plank',tx(t.toUpperCase(),'wood-plank-text')));
const close=()=>el('tb-x',pic('Ui/icon_close',16));
const ribbon=()=>el('ribbon small',el('ribbon-roll left'),el('ribbon-roll right'),el('btn btn-primary',tx('GOT IT','btn-text')));
const foot=t=>el('tb-foot',t.more&&el('tb-more',tx('Read more')),ribbon());
const note=()=>tx('Each tip shows once. Turn tips off in Settings, Help.','tb-note');

// ---- the moments (2x; x from the middle, y from the scene's foot) ----
const at=(e,x,y)=>st(e,{left:x+'px',bottom:y+'px'});
/** Frame f of a strip whose frames are w x h, at 2x (or k). */
const frame=(src,f,w,h,n,k=2)=>st(pic(src,w*k,h*k),{backgroundSize:`${w*n*k}px ${h*k}px`,backgroundPosition:`-${f*w*k}px 0`});
const flip=e=>st(e,{transform:'scaleX(-1)'});
const glow=(x,y,s,c)=>at(st(el('sc-glow'),{width:s+'px',height:s+'px',backgroundImage:`radial-gradient(circle,${c},transparent 68%)`}),x,y);
const pop=(t,x,y,c)=>at(st(tx(t,'sc-pop'),c?{color:c}:{}),x,y);
const bar=(p,x,y,w,c)=>at(st(el('sc-bar',st(el(''),{width:p*100+'%',backgroundColor:c})),{width:w+'px'}),x,y);
const heart=(x,y)=>at(pic('Skills/hitpoints',32),x,y);
const TIPS=[
 {id:'death',title:'You were knocked out',more:1,icon:'Skills/hitpoints',bg:'yard',cx:140,side:50,
  body:'When your HP runs out the fight stops. <b>Bring food:</b> you eat it on your own when your HP gets low. Pick it with the <b>Food button</b> in the Combat panel.',
  scene:()=>[at(flip(pic(HERE+'art/you_down.png',80,50)),10,18),bar(0,18,78,64,'#c2483f'),pop('0 HP',29,88,'#ff7a6e'),at(frame('Anim/straw_dummy_idle',0,40,51,8),-128,18)],
  steps:[['HP runs out',()=>[el('tC-heart',pic('Skills/hitpoints',64),pic('Skills/hitpoints',64,64,'left'))]],['The fight stops',()=>[pic(HERE+'art/you_down.png',80,50)]],['Bring food',()=>[pic('Skills/food',64)]]],hint:'You eat on your own when your HP gets low.'},
 {id:'click_speed',title:'Speed it up',icon:'Ui/icon_time',bg:'forest',cx:140,side:-116,
  body:'Each click on the node or the action bar pushes your own swing <b>15% ahead</b> (workers keep their pace). Clicking is optional: it keeps going on its own.',
  scene:()=>[at(frame('Anim/player_chop',1,48,48,7),-200,16),at(frame('Anim/tree_normal_hit',1,48,48,4),-146,14),at(pic('Cursors/cursor_glove',64),-110,0),pop('+15%',-120,92)],
  steps:[['Click the node',()=>[pic('Nodes/tree_normal',64),st(pic('Cursors/cursor_glove',32),{position:'absolute',left:'56%',top:'34px'})]],['Swing jumps 15%',()=>[frame('Anim/player_chop',2,48,48,7,1.5)]],['Or let it run',()=>[pic('Skills/queue',64)]]],hint:'Clicking is optional. Workers keep their own pace.'},
 {id:'proficiency',title:'Proficiency',more:1,icon:'Ui/icon_proficiency',bg:'mine',cx:180,side:0,
  body:'Every node you work <b>gets better on its own</b>, up to 99. The higher it is, the faster that node goes and the better your chance of extra output.',
  scene:()=>[at(frame('Anim/player_mine',5,48,48,7),-112,14),at(frame('Anim/rock_copper_idle',2,48,48,4),-42,12),glow(26,34,110,'rgba(243,205,117,.5)'),at(pic('Skills/proficiency',64),50,56),pop('5 / 99',54,36)],
  steps:[['Work a node',()=>[pic('Nodes/rock_copper',64)]],['It levels, up to 99',()=>[pic('Skills/proficiency',64)]],['Faster, more extras',()=>[pic('Items/ore_copper',48),st(pic('Items/ore_copper',48),{marginLeft:'-20px'})]]],hint:'Each node has its own level.'},
 {id:'pets',title:'Your first pet',icon:'Skills/pets',bg:'pen',cx:176,side:20,
  body:'Each skill has one pet, found by chance while you train it. A pet gives <b>+3% XP</b> in its skill for good. Pets now has its own page in the skill bar.',
  scene:()=>[at(frame('Anim/player_creep_strip_idle',0,48,48,2),-84,16),at(pic('Pets/pet_woodcutting',64),0,16),pop('+3% XP',-2,86)],
  steps:[['Train any skill',()=>[pic('Skills/woodcutting',64)]],['Its pet may turn up',()=>[pic('Pets/pet_woodcutting',64)]],['+3% XP for good',()=>[pic('Skills/pets',64)]]],hint:'See yours under Pets in the skill bar.'},
 {id:'wish_orbs',title:'Wish orbs',icon:'Items/wish_orb_1',bg:'night',cx:160,side:0,
  body:'Any action or attack may turn up one of <b>seven wish orbs</b>, about one every 40 hours. You can hold one of each. Collect them all.',
  scene:()=>[glow(-62,40,124,'rgba(255,120,80,.55)'),...[2,3,5,1,4,6,7].map((n,i)=>{const d=i-3,e=at(pic('Items/wish_orb_'+n,64),d*68-32,70-Math.abs(d)*Math.abs(d)*5.5);if(d)e.classList.add('sc-dark');return e})],
  steps:[['Do anything',()=>[pic('Skills/combat',48),pic('Skills/woodcutting',48)]],['1 in about 40 hours',()=>[pic('Items/wish_orb_1',64)]],['Collect all seven',()=>[1,2,3,4,5,6,7].map(n=>st(pic('Items/wish_orb_'+n,32),{marginLeft:n>1?'-13px':0}))]],hint:'You can hold one of each.'},
 {id:'quests',title:'Quests',icon:'Skills/questing',bg:'camp',cx:150,side:104,
  body:'<b>Someone needs your help.</b> Quests tell a story in a few steps and pay Questing XP and rewards. Find them under Quests in the skill bar.',
  scene:()=>[at(frame('Anim/player_creep_strip_idle',0,48,48,2),-96,14),at(pic('Quests/npc_odda',64),72,0),glow(66,60,76,'rgba(243,205,117,.55)'),at(pic('Skills/questing',64),72,68)],
  steps:[['Help someone',()=>[pic('Quests/npc_odda',64)]],['Do a few steps',()=>[pic('Skills/questing',64)]],['Get XP and rewards',()=>[pic('Items/coins',64)]]],hint:'Find them under Quests in the skill bar.'}];
/** The moment's strip with the tip's x art px (cx) in the middle; off moves everything (the narrow corner card). */
const scene=(t,off=0)=>{const yard=t.bg=='yard',inside=st(el('sc-in',st(el('sc-land'),{left:-t.cx*2+'px',bottom:0,width:yard?'1152px':'640px',height:'144px',backgroundImage:`url("${ART}${yard?'BackdropFx/living_combat_bar_training_yard':'FirstDay/'+t.bg}.png")`,backgroundSize:yard?'3456px auto':'640px 144px'}),t.scene()),{transform:`translateX(${-off}px)`});return el('sc',inside,el('sc-edge'))};

// ---- the looks ----
const card=(c,...k)=>el('banner-card card tb '+c,el('banner-card-frame'),...k);
const LOOK={
 today:t=>{const side=(c,...k)=>el('banner-head-side '+c,...k),rule=r=>el('banner-head-rule '+(r?'right':''),r&&el('banner-head-rule-diamond'),el('banner-head-rule-line'),!r&&el('banner-head-rule-diamond'));
  return card('modal popup tip-window',el('banner-head window-plank-head popup-head',el('banner-head-row',side('left',el('banner-frame banner-head-frame',pic(t.icon,40,40,'banner-frame-sprite')),rule()),el('wood-plank banner-head-plank',tx(t.title.toUpperCase(),'wood-plank-text')),side('right',rule(1),el('banner-head-slot right',el('btn window-close',pic('Ui/icon_close',16))))),el('banner-head-col',el('row gold-tag gem-tag tip-kicker popup-subtitle',gem(),tx('NEW TO YOU','gem-tag-text'),gem()))),
   el('tip-body',tx(t.body.replace(/<\/?b>/g,''),'tip-text'),el('row tip-foot',t.more&&el('btn tip-more',tx('Read more','btn-text')),el('spacer'),el('ribbon small tip-ribbon',el('ribbon-roll left'),el('ribbon-roll right'),el('btn btn-primary tip-ok',tx('GOT IT','btn-text')))),tx('Each tip shows once. Turn tips off in Settings, Help.','dim small tip-note')))},
 A:t=>card('tA',plank(t.title),close(),scene(t),fresh(),tx(t.body,'tb-text'),foot(t),note()),
 B:t=>el('parchment tb tB',pic('Ui/note_pin_0',16,20,'tb-pin'),close(),tx('NEW TO YOU','tb-kick'),tx(t.title,'tb-title'),scene(t),el('banner-rule',el('banner-rule-line'),el('banner-rule-diamond'),el('banner-rule-line')),tx(t.body,'tb-text'),foot(t),note()),
 C:t=>card('tC',plank(t.title),close(),fresh(),el('tC-row',t.steps.map(([cap,art],i)=>[i&&el('tC-go',pic('Ui/chevron_right',12)),el('tC-step '+(i==2?'last':''),tx(i+1,'tC-num'),el('row tC-pic',art()),tx(cap,'tC-cap'))])),tx(t.hint,'tb-hint'),foot(t),note()),
 D:t=>card('tD',close(),el('tD-in',scene(t,t.side),el('tD-col',fresh(),tx(t.title,'tD-title'),tx(t.body,'tb-text'),el('tb-foot',t.more?el('tb-more',tx('Read more')):el(''),ribbon())))),
};
const app=(up,...k)=>st(el(`app theme_stone tc-background-h14s12 tc-text-h03s12 tc-accent-h00s00 ${up?'portrait':''}`,...k),{position:'relative',font:'400 15px/1.21 Inter,sans-serif',color:'var(--text)',backgroundColor:'var(--bg-deep)'});
const label=(a,b)=>el('',tx(a,'cap-l'),b&&tx(b,'cap-s'));
async function host(at){const h=await mount(at),s=document.createElement('style');s.textContent=await(await fetch(HERE+'page.css')).text();h.getRootNode().append(s);return h}
/** One look over the Combat page. */
async function inGame(at,look,id,w,h,up,s={}){const H=await host(at),a=combat(H,w,h,up,s),t=TIPS.find(x=>x.id==id);a.append(el('over '+(look=='D'?'corner':'dimmed'),LOOK[look](t)));if(up&&look=='D')a.querySelector('.over').style.padding='12px';return H}
/** Cells of [look, tip id, caption, small caption] in columns. */
async function sheet(at,cols,cells,up,gap=44){const H=await host(at),a=app(up,cells.map(([l,id,c,s])=>st(el('',c&&label(c,s),el('',LOOK[l](TIPS.find(t=>t.id==id)))),{gap:l=='B'?'12px':'34px',alignItems:'center'})));
 st(a,{display:'grid',gridTemplateColumns:`repeat(${cols},max-content)`,gap:gap+'px',padding:gap+'px',alignItems:'start',justifyItems:'center',width:'max-content'});H.replaceChildren(a);return H}
/** Text cut off, or parts sticking out of their box. */
function cut(root){const out=[],r=e=>e.getBoundingClientRect();root.querySelectorAll('.tb').forEach(b=>{const R=r(b),n=b.className.split(' ').find(c=>/^t[A-D]$/.test(c))||'today';
 b.querySelectorAll('.lb').forEach(e=>{if(e.closest('.sc'))return;if(e.scrollWidth>e.clientWidth+1)out.push(n+' cut: '+e.textContent);const q=r(e);if(q.right>R.right-5||q.left<R.left+4||q.bottom>R.bottom-4)out.push(n+' outside: '+e.textContent)});
 b.querySelectorAll('.tC-cap,.tD-title').forEach(e=>{const x=b.querySelector('.tb-x');if(x){const c=r(x),q=r(e);if(e.className.includes('tD-title')&&q.right>c.left&&q.top<c.bottom)out.push(n+' under the close box: '+e.textContent)}})});return out}
Object.assign(window,{TIPS,inGame,sheet,cut})})();
