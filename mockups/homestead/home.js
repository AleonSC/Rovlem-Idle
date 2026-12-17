// Homestead mockup: a Home button opens your house in a side-on room strip; Construction builds the furniture.
const P=(n,x,y,st='',cls='')=>`<img class="pc ${cls}" src="${n}.png" style="left:${x}px;top:${y}px;${st}">`;
const R=(n,x,y)=>`<img class="rib" src="${n}.png" style="left:${x}px;top:${y}px">`;
const FL=56;   // top of a 128px floor piece standing on the floorboards
const BX=704;  // ribbon board x
const hall=(extra='',player=true)=>`<div class="room">
 <div class="glow" style="left:60px;top:20px;width:260px;height:200px"></div>
 ${P('f_window',32,0)}${P('f_fireplace',128,FL)}${P('f_painting',384,-8)}
 ${P('f_rug',300,FL+6,'width:192px')}${P('f_chair',330,FL)}${P('f_table',384,FL)}${P('f_chair',440,FL,'transform:scaleX(-1)')}
 ${P('f_bookshelf',576,FL)}${P('f_ribbon_board',BX,4)}${R('ribbon_goblin',BX+12,30)}${R('ribbon_bandit',BX+44,30)}${R('ribbon_skeleton',BX+76,30)}
 ${P('f_plant',812,FL)}${P('f_chest',880,FL)}${P('f_door',960,FL-8,'height:136px')}
 <div class="dtag" style="left:1024px;top:40px">WORKSHOP ${I('chevron_right',10)}</div>
 ${player?P('player',230,FL):''}${extra}</div>`;
const hhead=(right)=>`<div style="display:flex;align-items:center;gap:14px">
 <div class="frame" style="width:52px;height:52px">${I('home',44)}</div>
 <div><div style="font-size:26px;font-weight:800;line-height:1.1">Home</div><div class="dim" style="font-size:12px;margin-top:2px">2 rooms · 14 pieces placed · Construction Lv 27</div></div>
 <div style="margin-left:auto;display:flex;gap:8px;align-items:center">${right}</div></div>`;
const roomTabs=`<div class="tabs"><span class="tab sel">${I('f_fireplace',18)}Hall</span><span class="tab">${I('construction',18)}Workshop</span><span class="tab lock">${I('lock',14)}Cellar · Lv 30</span><span class="tab lock">${I('lock',14)}Upstairs · Lv 50</span></div>`;
const eff=(ic,t,v)=>`<div class="eff">${I(ic,28)}<span>${t}</span><b class="g">${v}</b></div>`;
const rmap=`<div class="rmap">
 <div class="rlink" style="left:180px;top:68px;width:60px"></div><div class="rlink v" style="left:124px;top:93px;height:20px"></div><div class="rlink v" style="left:124px;top:22px;height:24px;opacity:.4"></div>
 <div class="rbox new" style="left:70px;top:0">Upstairs<small>Lv 50 · Stairs</small></div>
 <div class="rbox sel" style="left:70px;top:46px">Hall<small>you are here</small></div>
 <div class="rbox" style="left:240px;top:46px">Workshop<small>6 pieces</small></div>
 <div class="rbox new" style="left:70px;top:113px;height:36px">Cellar<small>Lv 30 · Trapdoor</small></div></div>`;

// 1: view mode, opened from the top-bar Home button while Mining keeps running
const hov=`<div class="bc hov" style="left:${BX-130}px;top:240px">${kick('◆ RIBBON BOARD ◆')}
 <div style="font-size:12px;margin-top:8px;line-height:1.5">Display · 3 pegs<br>
 ${I('ribbon_goblin',16,'vertical-align:-3px')} Goblin Ribbon <b style="color:var(--good)">+5% damage to Goblins</b><br>
 ${I('ribbon_bandit',16,'vertical-align:-3px')} Bandit Ribbon <b style="color:var(--good)">+5% damage to Bandits</b><br>
 ${I('ribbon_skeleton',16,'vertical-align:-3px')} Skeleton Ribbon <b style="color:var(--good)">+5% damage to Skeletons</b></div>
 <div class="small" style="margin-top:6px">Click to change ribbons.</div></div>`;
S.push(chrome('home',null,`${hhead(`<span class="btng">${I('icon_about',14)}About</span><span class="btnp">EDIT ROOM</span>`)}${roomTabs}
 <div class="roomwrap">${hall('<div style="position:absolute;left:'+BX+'px;top:4px;width:128px;height:100px;outline:2px solid var(--gb)"></div>')}</div>${hov}
 <div style="display:flex;gap:14px">
  <div class="bc" style="flex:1;padding:12px 14px">${sec('WHAT YOUR HOME GIVES','from Displays in any room')}
   <div style="display:flex;flex-direction:column;gap:6px">${eff('ribbon_goblin','Goblin Ribbon · Hall','+5% damage to Goblins')}${eff('ribbon_bandit','Bandit Ribbon · Hall','+5% damage to Bandits')}${eff('ribbon_skeleton','Skeleton Ribbon · Hall','+5% damage to Skeletons')}</div>
   <div class="small" style="margin-top:8px">Everything else is for looks. A ribbon only works while it hangs on a board.</div></div>
  <div class="bc" style="width:420px;padding:12px 14px">${sec('ROOMS','doors join them')}${rmap}</div></div>`,
 '1 · The Home button (top bar) opens your house any time; Mining keeps going. Hover a Display to see what it gives.'));

// 2: edit mode: grid, drag a piece from the tray, green = fits, red = blocked
const grid=`<div class="grid"><div class="z" style="top:0;height:128px;background-color:rgba(217,173,85,.05)"></div><div class="z" style="top:128px;height:64px;background-color:rgba(121,168,90,.06)"></div>
 <span class="zl" style="top:6px">WALL</span><span class="zl" style="top:134px">FLOOR</span></div>`;
const drag=`${grid}<div class="cell" style="left:640px;top:64px;width:128px;height:128px"></div>${P('f_bookshelf',640,FL,'','ghost')}
 <div class="cell bad" style="left:832px;top:0;width:128px;height:64px"></div>
 <div class="note" style="left:470px;top:8px;max-width:160px;font-size:11px">Drop: 2 wide, floor</div>`;
const ft=(ic,n,k,q,s,d)=>`<div class="ftile ${s?'sel':''} ${d?'dis':''}">${q?`<span class="q">${q}</span>`:''}${I(ic,56)}<span class="n">${n}</span><span class="kind">${k}</span></div>`;
const roomEdit=hall(drag,false).replace(P('f_bookshelf',576,FL),'');
S.push(chrome('home',null,`${hhead(`<span class="btng">${I('icon_trash',14)}Clear room</span><span class="btng">Cancel</span><span class="btnp">DONE</span>`)}${roomTabs}
 <div class="roomwrap">${roomEdit}</div>
 <div style="display:flex;gap:14px;min-height:0">
  <div class="bc" style="flex:1;padding:12px 14px">${sec('YOUR FURNITURE','drag onto the room · built with Construction')}
   <div class="chips" style="margin-bottom:10px"><span class="chipb sel">All</span><span class="chipb">Floor</span><span class="chipb">Wall</span><span class="chipb">Doors</span><span class="chipb">Displays</span></div>
   <div class="tray">${ft('f_bookshelf','Oak Bookshelf','FLOOR · 2','1',1)}${ft('f_chair','Oak Chair','FLOOR · 1','2')}${ft('f_table','Oak Table','FLOOR · 2','')}${ft('f_plant','Potted Fern','FLOOR · 1','3')}${ft('f_rug','Red Rug','FLOOR · 3','1')}${ft('f_painting','Hill Painting','WALL · 2','')}${ft('f_window','Window','WALL · 2','2')}${ft('f_door','Oak Door','DOOR','1')}${ft('f_ribbon_board','Ribbon Board','DISPLAY · 2','')}${ft('f_fireplace','Stone Hearth','FLOOR · 2','')}</div></div>
  <div class="bc" style="width:300px;padding:12px 14px">${sec('PICKED')}
   <div style="display:flex;align-items:center;gap:12px"><div class="well" style="width:64px;height:64px">${I('f_bookshelf',56)}</div><div><b style="font-size:16px">Oak Bookshelf</b><div class="dim" style="font-size:11px">furniture · looks only</div></div></div>
   <div class="kv" style="margin-top:12px"><span>Goes on</span>the floor, 2 cells wide<span>Built at</span>Construction Lv 12<span>Placed</span>0 of 1</div>
   <div class="small" style="margin-top:10px;line-height:1.45">Drag to place, drag off the room to put it back. A <b style="color:var(--text)">door</b> on the side wall opens a new room; doors need a free edge.</div></div></div>`,
 '2 · Edit room: a grid of wall and floor cells. Drag furniture from the tray; it snaps, green fits, red is blocked. Nothing here costs anything: pieces go back to the tray.'));

// 3: the Ribbon Board: hang ribbons from combat; and how one drops
const rrow=(ic,n,src,kills,st,lock)=>`<div class="rrow ${lock?'lock':''}">${I(ic,34,lock?'filter:grayscale(1) brightness(.5)':'')}<div><b>${n}</b><div class="dim" style="font-size:11px">${src}</div></div><div><div class="dim" style="font-size:10px;margin-bottom:3px">${kills}</div><div class="mbar"><i style="width:${lock?Math.min(95,parseInt(kills)/5):100}%"></i></div></div><span style="color:${lock?'var(--dim)':'var(--good)'}">${lock?'not found':'+5% vs '+n.split(' ')[0]+'s'}</span>${st}</div>`;
const pop=`<div class="pop" style="left:130px;top:90px;width:720px;padding-bottom:14px">
 <div class="phead">${plank('◆ RIBBON BOARD ◆')}<span class="x">${I('icon_close',14)}</span></div>
 <div class="pegs">
  <div class="peg"><div class="w">${I('ribbon_goblin',76)}</div><b>Goblin Ribbon</b><span class="e">+5% damage to Goblins</span></div>
  <div class="peg"><div class="w">${I('ribbon_bandit',76)}</div><b>Bandit Ribbon</b><span class="e">+5% damage to Bandits</span></div>
  <div class="peg"><div class="w empty">pick a ribbon</div><b class="dim">Empty peg</b><span class="e" style="color:var(--dim)">&nbsp;</span></div></div>
 <div style="padding:6px 20px 0">${sec('YOUR RIBBONS','1 per monster · from kills')}
  ${rrow('ribbon_goblin','Goblin Ribbon','Goblin · found after 412 kills','HUNG','<span class="tag d">HUNG</span>')}
  ${rrow('ribbon_bandit','Bandit Ribbon','Bandit · found after 655 kills','HUNG','<span class="tag d">HUNG</span>')}
  ${rrow('ribbon_skeleton','Skeleton Ribbon','Skeleton · found after 201 kills','IN BANK','<span class="sbtn pri" style="height:26px;padding:0 12px">Hang</span>')}
  ${rrow('ribbon_troll','Troll Ribbon','Troll · about 1 in 500 kills','138 kills','<span></span>',1)}
  <div class="small" style="margin-top:8px">More pegs: Grand Ribbon Board (Construction 60, 6 pegs). Each monster's ribbon counts once, wherever it hangs.</div></div></div>`;
const find=`<div class="bc" style="position:absolute;left:870px;top:120px;width:280px;padding:14px 16px;z-index:8;box-shadow:0 0 30px rgba(243,205,117,.35)">
 ${kick('◆ RARE FIND ◆')}<div style="display:flex;align-items:center;gap:12px;margin-top:10px"><div class="well" style="width:60px;height:60px">${I('ribbon_skeleton',52)}</div><div><b style="font-size:18px;color:#f3cd75">Skeleton Ribbon</b><div class="dim" style="font-size:11px;margin-top:2px">from killing a Skeleton</div></div></div>
 <div style="font-size:12px;margin-top:10px;line-height:1.45">Hang it on a Ribbon Board at home:<br><span style="color:#79a85a">+5% damage to Skeletons</span></div>
 <div class="dim" style="font-size:11px;font-style:italic;margin-top:8px">"For services to bone-rattling."</div></div>`;
window.GAINS=[['bones','+201','Bones'],['ribbon_skeleton','+1','Skeleton Ribbon']];
S.push(chrome('home',['skeleton','Combat · Skeleton','#c2483f',40],`${hhead('<span class="btnp">EDIT ROOM</span>')}${roomTabs}<div class="roomwrap">${hall()}</div><div class="shade"></div>${pop}${find}`,
 '3 · Ribbons drop from monsters (about 1 in 500 kills, one each). Click the Ribbon Board to hang them; each gives +5% damage to its monster.'));

// 4: the Construction skill: planks and nails, then furniture
const nc=(ic,lv,n,ins,t,xp,on,p)=>`<div class="ncard ${on?'on':''}"><div class="art">${I(ic,80)}<span class="lv">LV ${lv}</span></div><div class="t">${n}</div><div class="in">${ins.map(x=>`<span>${I(x[0],18)}${x[1]}</span>`).join('')}</div><div class="bt">${timer(t,xp,p)}</div></div>`;
const shop=`<div class="room r2" style="height:120px;background-size:1088px 192px;background-position:0 -60px">
 ${P('f_table',120,-14)}${P('f_chest',320,-14)}${P('player',470,-14)}${P('f_chair',600,-14,'opacity:.55')}${P('f_window',760,-60)}${P('f_plant',900,-14)}</div>`;
window.GAINS=[['f_chair','+3','Oak Chair'],['plank_oak','-12','Oak Plank']];
S.push(chrome('construction',['f_chair','Construction · Oak Chair','#c2804a',62],`<div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:64px;height:64px">${I('construction',52)}</div><div style="flex:1"><div style="display:flex;align-items:baseline;gap:10px"><span style="font-size:26px;font-weight:800">Construction</span><span class="tag">LV 27</span><span class="tag d">APPRENTICE</span></div><div class="bar" style="margin-top:6px"><i style="width:45%;background:#c2804a"></i></div></div></div>
 <div class="roomwrap" style="padding:6px">${shop}</div>
 <div class="grp">${I('chevron_down',12)}◆ MATERIALS ◆<i></i></div>
 <div style="display:flex;gap:12px">${nc('plank_oak',1,'Oak Plank',[['log_oak','2']],'1.8s',6)}${nc('nails_iron',20,'Iron Nails',[['bar_iron','1']],'2.0s',9)}${nc('clay',15,'Brick',[['clay','2']],'2.4s',11)}${nc('molten_glass',25,'Window Pane',[['molten_glass','1']],'2.6s',13)}</div>
 <div class="grp">${I('chevron_down',12)}◆ FURNITURE ◆<i></i></div>
 <div style="display:flex;gap:12px">${nc('f_chair',5,'Oak Chair',[['plank_oak','4'],['nails_iron','2']],'3.0s',18,1,62)}${nc('f_table',10,'Oak Table',[['plank_oak','8'],['nails_iron','4']],'4.0s',30)}${nc('f_bookshelf',12,'Oak Bookshelf',[['plank_oak','10']],'4.5s',34)}${nc('f_door',15,'Oak Door',[['plank_oak','8'],['bar_iron','2']],'5.0s',40)}${nc('f_ribbon_board',25,'Ribbon Board',[['plank_oak','6'],['cloth','4']],'6.0s',55)}</div>`,
 '4 · Construction (processing): logs, bars, clay and glass become parts, then furniture. It trains like any recipe; what you build lands in your Home tray.'));
