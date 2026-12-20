const I=(n,w,st='')=>`<img src="${n}.png" style="width:${w}px;height:${w}px;${st}">`;
const ribbon=(t,w=220)=>`<div class="ribbon" style="width:${w}px"><img class="tl" src="tail_l.png"><img class="tr" src="tail_r.png"><button>${t}</button></div>`;
const ribS=(t,w=130)=>`<div class="rib-s" style="width:${w}px"><img class="tl" src="tail_l.png"><img class="tr" src="tail_r.png"><button>${t}</button></div>`;
const tag=(t,c='')=>`<span class="tag ${c}">${t}</span>`;
const plank=(t,big)=>`<span class="plank ${big?'big':''}"><span>${t}</span></span>`;
const sec=(t,n='')=>`<div class="sec">${t}${n?`<small>${n}</small>`:''}<i></i></div>`;
const kick=t=>`<div class="kick"><i></i>${t}<i></i></div>`;
const rule=`<div class="rule"><i></i><b></b><i></i></div>`;
const chip=(t,s)=>`<span class="btn" style="height:24px;padding:0 10px;font-size:11px;${s?'border-color:#d9ad55;background:#312922;color:#f3cd75':''}">${t}</span>`;
const fold=(t,open,n='')=>`<div class="fold"><img src="chevron_${open?'down':'right'}.png">${t}${n?`<small style="color:#a8977e;letter-spacing:0;font-weight:400">${n}</small>`:''}<i></i></div>`;
const fl=(t,open)=>`<div class="fl"><img src="chevron_${open?'down':'right'}.png">${t}</div>`;
const timer=(t,xp,p)=>`<div class="timer">${p?`<i style="width:${p}%"></i>`:''}<span><img src="icon_time.png">${t}</span><span><img src="icon_xp.png">+${xp} xp</span></div>`;
const head=(ic,title,sub,right='')=>`<div style="display:flex;align-items:center;gap:14px;flex-shrink:0"><div class="frame" style="width:52px;height:52px">${I(ic,40)}</div><div><div style="font-size:26px;font-weight:800;line-height:1.1">${title}</div>${sub?`<div class="dim" style="font-size:12px;margin-top:2px">${sub}</div>`:''}</div><div style="margin-left:auto;display:flex;gap:8px;align-items:center">${right}</div></div>`;
const coinBox=v=>`<div class="bc" style="display:flex;align-items:center;gap:8px;padding:8px 14px">${I('coins',22)}<span style="font-size:18px;font-weight:800;color:#f3cd75">${v}</span></div>`;
const PROC=[['smithing','Smithing',40,30],['cooking','Cooking',41,50],['crafting','Crafting',36,70],['fletching','Fletching',22,40],['construction','Construction',27,45]];
const COL={construction:'#c2804a',smithing:'#9a9aa8',cooking:'#d99a3f',crafting:'#b0906a',fletching:'#8ab06a',mining:'#b9824e',woodcutting:'#79a85a',fishing:'#5a9ec2',foraging:'#9fbf4e',thieving:'#8a6fb0',sailing:'#4e8fb0',cartography:'#c2a05a',farming:'#8fb04e'};
const gather=[['woodcutting','Woodcutting',57,70],['mining','Mining',42,30],['fishing','Fishing',38,55],['foraging','Foraging',30,20],['thieving','Thieving',21,80],['sailing','Sailing',12,40],['cartography','Cartography',9,10],['farming','Farming',18,60]];
function chrome(sel,act,body,cap){
 act=act||['rock_copper','Mining · Copper Rock','#b9824e',62];
 const ent=(ic,n,c,s)=>`<div class="ent ${s?'sel':''}"><div class="tile">${I(ic,20)}</div><span>${n}</span><span class="chipx">${c}</span></div>`;
 const sk=s=>(window.LOCKED||[]).includes(s[0])?`<div class="ent sk lockd ${sel==s[0]?'sel':''}"><div class="tile">${I(s[0],20,'filter:grayscale(1) brightness(.55)')}<img class="lk" src="lock.png"></div><div class="col"><div class="ln"><span>${s[1]}</span><span class="lkt">LOCKED</span></div><div class="lkh">Found on the map</div></div></div>`:`<div class="ent sk ${sel==s[0]?'sel':''}"><div class="tile" style="border-color:${COL[s[0]]}">${I(s[0],20)}</div><div class="col"><div class="ln"><span>${s[1]}</span><span style="display:flex;align-items:baseline;gap:3px"><span style="font-size:9px;letter-spacing:1px;color:#a8977e;font-weight:700">LV</span><b style="font-size:14px;color:${sel==s[0]?'#f3cd75':'#d9ad55'}">${s[2]}</b></span></div><div class="xb"><i style="width:${s[3]}%;background:${COL[s[0]]}"></i></div></div>${s[0]=='woodcutting'?'<span class="dia" style="width:6px;height:6px;margin-left:2px"></span>':''}</div>`;
 return `<div class="screen"><div class="top">
  <div class="brand"><img src="title_wordmark.png"></div>
  <div class="ib"><img src="food.png"></div><div class="ib"><img src="gear.png"></div><div class="ib"><img src="appearance.png"></div><div class="ib ${sel=='home'?'on':''} ${window.NOHOME?'lockd':''}"><img src="home.png">${window.NOHOME?'<img class="lk" src="lock.png">':''}</div>
  <div class="action bc"><div class="well">${I(act[0],32)}</div><div style="flex:1;min-width:0"><div class="nm">${act[1]}<span class="hint">click to work faster</span></div><div class="bar" style="margin-top:4px;height:6px"><i style="width:${act[3]}%;background:${act[2]}"></i></div></div><span class="sbtn">Stop</span></div>
  <div class="ib"><img src="daily.png"><span class="badge">2</span></div><div class="ib"><img src="settings.png"></div>
  <div class="search" style="width:260px"><img src="wiki.png" style="width:18px;height:18px">Search the wiki…</div></div>
 <div class="mainrow"><div class="side" style="gap:1px;padding:10px 10px">
  <div style="display:flex;align-items:center;gap:6px;margin-bottom:4px"><div class="bc" style="flex:1;display:flex;align-items:center;gap:8px;padding:8px 8px"><div class="frame" style="width:40px;height:40px;border-width:1px">${I('player_none',36)}</div><div style="flex:1"><div style="font-weight:800;font-size:14px;color:#f3cd75">GOD</div><div class="dim" style="font-size:10px">Total level 217</div><div class="bar" style="height:4px;margin-top:3px"><i style="width:44%;background:#d9ad55"></i></div></div>${I('chevron_down',10)}</div><div class="chev" style="align-self:stretch;height:auto;width:22px">${I('chevron_left',12)}</div></div>
  ${fold('TOWN',1)}${ent('bank','Bank','214',sel=='bank')}${ent('shop','Shop','3 new',sel=='shop')}
  ${fold('ACTIVITY',1)}${ent('queue','Queue','running',sel=='queue')}${ent('combat','Combat',sel=='combat'?'fighting':'',sel=='combat')}
  ${sel=='construction'?fold('GATHERING',0):fold('GATHERING',1)+gather.map(sk).join('')}
  ${sel=='construction'?fold('PROCESSING',1)+PROC.map(sk).join(''):fold('PROCESSING',0)}${fold('COMBAT SKILLS',0)}${fold('QUESTS',0)}${fold('COLLECTION',sel=='statistics')}${sel=='statistics'?ent('pets','Pets','4/31')+ent('completion','Completion log','38%')+ent('achievements','Achievements','27/140')+ent('statistics','Statistics','',1)+ent('wiki','Wiki',''):''}
  ${sel=='statistics'?'':`<div class="bc dim" style="margin-top:auto;padding:8px 10px"><div style="display:flex;align-items:center;justify-content:space-between"><span class="lbl" style="color:#d9ad55">GAINS</span><span style="display:flex;gap:6px">${I('chevron_down',10)}${I('lock',10)}</span></div>${(window.GAINS||[['log_oak','+38','Oak logs'],['log_normal','+12','Logs']]).map(g=>`<div style="display:flex;align-items:center;gap:6px;margin-top:5px;font-size:12px">${I(g[0],18)}<span>${g[2]}</span><b style="margin-left:auto;color:#79a85a">${g[1]}</b></div>`).join('')}</div>`}
 </div><div class="content">${body}</div></div>${cap?`<div class="cap">${cap}</div>`:''}</div>`;
}
const S=[];
const lootBox=(st='')=>`<div style="background:#26201b;border:1px solid #3e342b;display:flex;align-items:center;justify-content:center;gap:5px;padding:4px 6px;font-size:12px;font-weight:700;${st}">Loot<span style="color:#d9ad55">▸</span></div>`;
