// A skill page at work on a quest step (chrome and styles from ../ui-tour), its place behind the cards.
// page.html#quest node|today or new or moving|opacity|hide
const [Q,ART,O,HIDE]=decodeURIComponent(location.hash.slice(1)||'quest_wade_reeds|moving|0.45|').split('|');
const A='../../Assets/Resources/Art/',M='../quest-backdrops/';
// node: skill, name, level, seconds, xp, the skill's level
const QN={quest_wade_reeds:['foraging','Wade the Hollow Reeds',60,6,46,64],quest_follow_feathers:['foraging','Follow the Feathers',1,3,10,3],
quest_slip_past:['thieving','Slip past the Lightkeepers',50,5,40,57],quest_stake_out:['thieving','Stake out the Coop',1,3,10,2],
quest_mine_starstone:['mining','Dig up Fallen Starstone',85,8,64,88]};
// skill: colour, its groups, its work bar's picture (y, width)
const S={foraging:['#9fbf4e',[['Fibres','Items/flax',[['flax_patch','Flax Patch',1,4.7,13],['cotton_bush','Cotton Bush',15,5.4,24],['flax_field','Flax Field',50,7.9,60]]],
['Fruit & Fungi','Items/mushroom',[['berry_bush','Berry Bush',10,6.8,27],['mushroom_ring','Mushroom Ring',35,10.1,60],['sunfruit_bush','Sunfruit Bush',60,11.2,86],['glowcap_hollow','Glowcap Hollow',80,11.9,102]]]],'forage-strip/7-built.png',12],
thieving:['#8a6fb0',[['Pickpockets','Nodes/npc_merchant',[['npc_farmer','Farmer',1,2.5,6],['npc_guard','Guard',20,3,15],['npc_merchant','Merchant',35,3.5,22],['npc_noble','Noble',50,4,32]]],
['Chests','Nodes/chest_strongbox',[['chest_farmhouse','Farmhouse Chest',5,3,9],['chest_tackle_box','Tackle Box',15,3,13],['chest_guardhouse','Guardhouse Chest',28,3.5,20],['chest_strongbox',"Merchant's Strongbox",45,4,31]]]],'thieving-strip/7-built.png',12],
mining:['#b9824e',[['Core Ores','Items/ore_copper',[['rock_copper','Copper Rock',1,2.9,6],['rock_tin','Tin Rock',1,2.9,6],['rock_clay','Clay Rock',1,2.9,6],['rock_iron','Iron Rock',10,5.8,20],['rock_silver','Silver Rock',20,5.8,22]]],
['Gem Rocks','Items/ruby',[['rock_amethyst','Amethyst Rock',20,4.4,16],['rock_sapphire','Sapphire Rock',40,5.1,24],['rock_emerald','Emerald Rock',55,5.8,32],['rock_ruby','Ruby Rock',70,6.5,40]]]],'mining-strip/6-closer.png',12]};
const q=QN[Q],SK=q[0],[C,G,STRIP,SY]=S[SK],src=M+(ART=='today'?'today_'+SK+'.png':Q+(ART=='new'?'.png':'.gif'));
gather.find(g=>g[0]==SK)[2]=q[5];gather.find(g=>g[0]==SK)[3]=48;
const P=(p,w)=>`<img src="${A}${p}.png" style="width:${w}px;height:${w}px">`,T=SK[0].toUpperCase()+SK.slice(1);
const hd=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0"><div class="frame" style="width:88px;height:88px;border-color:${C};margin:8px 0">${I(SK,70)}<span class="ft">${tag('LV '+q[5])}</span></div>
<div style="flex:1"><div style="font-size:12px"><b style="color:#f3cd75">${SK.toUpperCase()}</b></div><div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:48%;background:${C}"></i></div></div></div>`;
const bar=`<div style="height:143px;flex-shrink:0;background:url(../${STRIP}) -11px -${SY*.92}px/1184px auto;"></div>`;
const row='display:flex;align-items:center;gap:12px;padding:8px 14px;height:50px',ttl='font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75';
const grp=g=>`<div class="glass bc dim" style="${row}">${I('chevron_down',10)}<div class="frame" style="width:34px;height:34px;border-width:1px">${P(g[1],28)}</div><span style="${ttl}">◆ ${g[0].toUpperCase()} ◆</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const qhead=`<div class="glass bc" style="${row}">${P('Skills/questing',28)}<span style="${ttl}">Quest</span><span style="margin-left:auto;font-size:12px;color:#a8977e">open Quests for the story</span></div>`;
const card=(n,on)=>`<div class="glass bc ${on?'':'dim'} card"><div class="art" style="border-color:${C}"><i style="background-image:url(${A}Ui/node_scene.png)"></i><b style="background-image:url(${A}Ui/node_soil.png)"></b>${P('Nodes/'+n[0],72)}<span style="position:absolute;top:6px;left:6px">${tag('LV '+n[2],'d')}</span>${on?'<span class="wk"><span class="dia" style="width:5px;height:5px;margin-right:4px"></span>WORKING</span>':''}</div>
<div style="padding:7px 10px 10px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:14px;white-space:nowrap">${n[1]}</b>${timer(n[3].toFixed(1)+'s',n[4],on?62:0)}<div class="lt">Loot</div></div></div>`;
const page=hd+bar+`<div id="area"><div id="bd"></div><div id="list" style="${HIDE?'visibility:hidden':''}">${qhead}<div class="cards">${card([Q,...q.slice(1,5)],1)}</div>${G.map(g=>grp(g)+`<div class="cards">${g[2].map(n=>card(n)).join('')}</div>`).join('')}</div><div class="eye"><img src="${A}Ui/icon_eye${HIDE?'_closed':''}.png"></div></div>`;
document.getElementById('out').innerHTML=chrome(SK,page,'',[A+'Nodes/'+Q,T+' · '+q[1],C,62]);
const a=document.getElementById('area').getBoundingClientRect(),h=a.height-14,s=Math.max(a.width/432,h/150);
const put=(e,r,bw)=>{e.style.cssText+=`;position:absolute;background-image:url(${src});background-size:${432*s}px ${150*s}px;background-repeat:no-repeat;opacity:${O};background-position:${a.left+(a.width-432*s)/2-r.left-bw}px ${a.top+h-150*s-r.top-bw}px`;};
const bd=document.getElementById('bd');put(bd,a,0);bd.style.inset='0 0 14px 0';
document.querySelectorAll('.glass').forEach(g=>{const w=document.createElement('div');w.className='gw';g.prepend(w);const d=document.createElement('div');w.append(d);put(d,g.getBoundingClientRect(),1);d.style.opacity=Math.min(O,.2);d.style.inset='0';d.style.filter='blur(7px)';});
