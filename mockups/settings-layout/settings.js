const NEW='<span class="new">NEW</span>';
const tx=(l,h,n)=>`<div class="tx"><div class="l">${l}${n?NEW:''}</div>${h?`<div class="h">${h}</div>`:''}</div>`;
const sw=(l,h,on,o={})=>`<div class="st-row ${o.c||''}">${tx(l,h,o.n)}<div class="sw ${on?'on':''}"><b></b></div></div>`;
const sg=(l,h,opts,i,o={})=>`<div class="st-row stack ${o.c||''}">${tx(l,h,o.n)}<div class="sg">${opts.map((t,k)=>`<span class="${k==i?'on':''}">${t}</span>`).join('')}</div></div>`;
const bt=(l,h,btns,o={})=>`<div class="st-row ${o.c||''}">${tx(l,h,o.n)}${btns.map(b=>`<button class="b ${b[1]||''}">${b[0]}</button>`).join('')}</div>`;
const vol=(l,n)=>`<div class="st-row"><div class="l" style="width:72px;font-size:14px">${l}</div><div class="vol">${[...Array(10)].map((_,i)=>`<i class="${i<n?'lit':''}" style="height:${8+2*i}px"></i>`).join('')}</div><span class="pct">${n*10}%</span></div>`;
const card=(t,note,inner)=>`<div class="bc st-card">${sec(t,note)}${inner}</div>`;
const ALL=['General','Graphics','Sound','Alerts','Saves','Help'];
const page=(on,body,tabs=ALL)=>`<div class="st-page"><div class="st-head"><div class="frame">${I('settings',36)}</div><div class="rl"><i></i><b class="dia"></b></div>${plank('◆ SETTINGS ◆',1)}<div class="rl"><b class="dia"></b><i></i></div><div class="x">${I('icon_close',14)}</div></div>
<div class="st-tabs">${tabs.map(t=>`<div class="st-tab ${t==on?'on':''}">${t}</div>`).join('')}</div>${body}</div>`;

const general=ph=>card('GAME','every profile',sw('Full numbers','12,345,678 instead of 12.3M',0)+sg('Text size','',['Small','Normal','Large'],1,{n:1})+(ph?sw('Portrait mode','Turns upright when you rotate your phone',1):'')
 +sw('Confirm "Sell all"','Asks once before selling everything unlocked',1));
const graphics=ph=>card('QUALITY','',sg('Preset','Sets this whole page. Change anything after',['Low','Normal','Full'],2,{n:1})+(ph?sw('Battery saver','30 frames a second instead of 60',0,{n:1}):''))
 +card('SCENES','',sw('Backdrops','A scene behind each page',1)+sw('Living light','Scenes move and glow. Uses more memory',1,{c:'sub'})
  +sg('Day and night','Real clock, or a day every 24 minutes',['Real clock','Game cycle','Off'],0)+sw('Particles','Wood chips, sparks and dust',1)+sw('Level tiers','Skill pages turn bronze at 40, gold at 80',1))
 +card('MOTION','',sw('Reduce motion','Turns off shake, slides and moving scenes',0,{n:1})+sw('Screen shake','On critical hits',1)+sw('Rare-find moments','Full-screen fanfare for pets and wish orbs',1));
const sound=card('VOLUME','',sw('Mute','',0)+vol('Master',8)+vol('Music',5)+vol('Effects',8));
const corner=`<div class="st-row sub">${tx('Corner in portrait','Bottom right')}<div class="corner"><i style="left:3px;top:3px"></i><i style="right:3px;top:3px"></i><i style="left:3px;bottom:3px"></i><i class="on" style="right:3px;bottom:3px"></i></div></div>`;
const alerts1=card('WHILE YOU PLAY','every profile',sw('Level-ups','',1)+sw('Proficiency','',1,{n:1})+sw('Daily tasks','',1,{n:1})+sw('New areas','',1,{n:1})+sw('Queue steps','',0)
 +sw('Items gained','+N in the Gains tray',1)+corner+sw('Xp gained','+7 xp over the scene',1)+sw('See-through','Faded, and clicks pass through',0));
const alerts2=card('WHILE YOU\'RE AWAY','this profile · phones and tablets',sw('Queue finished','',1)+sw('Defeated in combat','',1)+sw('Offline limit reached','After 24 hours',1)+sw('Crops ripe','',0));
const saves=ph=>card('BACK UP','this profile',bt(ph?'Share save file':'Save to a file','Last copy: 3 days ago',[[ph?'Share':'Save','p']])+bt('Copy save code','Paste it somewhere safe',[['Copy']]))
 +card('RESTORE','this profile · automatic copies',bt('Today, 09:12','Total level 262 · 41h played',[['Restore','s']])+bt('Yesterday, 21:40 · before an update','Total level 259 · 40h played',[['Sure?','d']])+bt('Dec 20, 18:02','Total level 251 · 37h played',[['Restore','s']])+`<div class="st-row"><div class="tx h" style="margin:0">Show 3 older</div>${I('chevron_down',12)}</div>`)
 +card('IMPORT','adds a new profile, never overwrites',`<div class="st-row">${tx('From a file','',1)}<button class="b s">Choose file</button></div>`+bt('From a save code','',[['Paste','s']]));
const help=card('LEARN','',sw('Tips','Shown once, when something new turns up',1)+bt('UI tour','Three quick stops',[['Start']])+bt('Changelog','What changed in each update',[['Open']],{n:1}))
 +card('SOMETHING WRONG?','',sw('Feedback button','Next to Settings. Sends a note and a screenshot',1)+bt('Error log','2 errors',[['View'],['Copy']]))
 +card('RESET','',bt('Reset settings','Back to defaults. Your saves are not touched',[['Reset','d']]))
 +`<div class="ver">Lemrov v0.0 (your version here)</div>`;

const phone=(on,b)=>`<div class="ph2"><div class="bar1">${I('log_oak',24)}Woodcutting · Oak Tree</div><div class="in">${page(on,b)}</div><div class="nav2"><span>Skills</span><span>Combat</span><span>Bank</span><span>Shop</span><span>More</span></div></div>`;
const title=`<div class="title"><img class="bgi" src="../../Assets/Resources/Art/Backdrops/woodcutting.png"><div class="veil"></div><img class="wm" src="title_wordmark.png">
<div class="tr"><div class="gearb">${I('settings',22)}</div><button class="b">Changelog</button></div><div class="win bc">${page('Sound',sound,['General','Graphics','Sound','Saves','Help'])}</div></div>`;
document.getElementById('out').innerHTML=
 `<div id="s0">${chrome('',['log_oak','Woodcutting · Oak Tree','#79a85a',62],page('Graphics',graphics(0)))}</div>`
+`<div id="s1"><div class="board"><div>${page('General',general(0))}<div style="height:34px"></div>${page('Sound',sound)}</div>${page('Help',help)}${page('Alerts',alerts1+alerts2)}${page('Saves',saves(0))}</div></div>`
+`<div id="s2"><div class="phones">${phone('Graphics',graphics(1))}${phone('Alerts',alerts1+alerts2)}${phone('Saves',saves(1))}</div></div>`
+`<div id="s3">${title}</div>`;
