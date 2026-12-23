// The Thieving page on the Guard job (chrome and styles from ../ui-tour), its place behind the cards.
// page.html#picture (a path from this folder)|opacity|hide the list|job
const [ART,O,HIDE,JOB]=decodeURIComponent(location.hash.slice(1)||'guardhouse.gif|0.45||npc_guard').split('|');
const A='../../Assets/Resources/Art/',src='../thieving-places-fancy/'+ART;
const G=[['Pickpockets','npc_merchant',[['npc_farmer','Farmer',1,2.5,6],['npc_guard','Guard',20,3,15],['npc_merchant','Merchant',35,3.5,22],['npc_noble','Noble',50,4,32]]],
['Chests','chest_strongbox',[['chest_farmhouse','Farmhouse Chest',5,3,9],['chest_tackle_box','Tackle Box',15,3,13],['chest_guardhouse','Guardhouse Chest',28,3.5,20],['chest_strongbox',"Merchant's Strongbox",45,4,31]]],
['Break-ins','breakin_townhouse',[['breakin_townhouse','Townhouse',40,8,58],['breakin_warehouse','Warehouse',47,9,72],['breakin_jeweller',"Jeweller's Shop",55,10,90]]]];
gather[4][2]=65;gather[4][3]=48;const C='#8a6fb0',P=(p,w)=>`<img src="${A}${p}.png" style="width:${w}px;height:${w}px">`;
const hd=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0"><div class="frame" style="width:88px;height:88px;border-color:${C};margin:8px 0">${I('thieving',70)}<span class="ft">${tag('LV 65')}</span></div>
<div style="flex:1"><div style="font-size:12px"><b style="color:#f3cd75">THIEVING</b></div><div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:48%;background:${C}"></i></div></div></div>`;
const bar=`<div style="height:143px;flex-shrink:0;background:url(../thieving-strip/7-built.png) -11px -${510*.92}px/1184px auto;"></div>`;
const grp=g=>`<div class="glass bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;height:50px">${I('chevron_down',10)}<div class="frame" style="width:34px;height:34px;border-width:1px">${P('Nodes/'+g[1],28)}</div><span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75">◆ ${g[0].toUpperCase()} ◆</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const card=n=>`<div class="glass bc ${n[0]==JOB?'':'dim'} card"><div class="art"><i style="background-image:url(${A}Ui/node_scene.png)"></i><b style="background-image:url(${A}Ui/node_soil.png)"></b>${P('Nodes/'+n[0],72)}<span style="position:absolute;top:6px;left:6px">${tag('LV '+n[2],'d')}</span></div>
<div style="padding:7px 10px 10px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:14px">${n[1]}</b>${timer(n[3].toFixed(1)+'s',n[4],n[0]==JOB?62:0)}<div class="lt">Loot</div></div></div>`;
const page=hd+bar+`<div id="area"><div id="bd"></div><div id="list" style="${HIDE?'visibility:hidden':''}">${G.map(g=>grp(g)+`<div class="cards">${g[2].map(card).join('')}</div>`).join('')}</div><div class="eye"><img src="${A}Ui/icon_eye${HIDE?'_closed':''}.png"></div></div>`;
document.getElementById('out').innerHTML=chrome('thieving',page,'',JOB?[A+'Nodes/'+JOB,'Thieving · Guard',C,62]:undefined);
const a=document.getElementById('area').getBoundingClientRect(),h=a.height-14,s=Math.max(a.width/432,h/150);
const put=(e,r,bw)=>{e.style.cssText+=`;position:absolute;background-image:url(${src});background-size:${432*s}px ${150*s}px;background-repeat:no-repeat;opacity:${O};background-position:${a.left+(a.width-432*s)/2-r.left-bw}px ${a.top+h-150*s-r.top-bw}px`;};
const bd=document.getElementById('bd');put(bd,a,0);bd.style.inset='0 0 14px 0';
document.querySelectorAll('.glass').forEach(g=>{const w=document.createElement('div');w.className='gw';g.prepend(w);const d=document.createElement('div');w.append(d);put(d,g.getBoundingClientRect(),1);d.style.opacity=Math.min(O,.2);d.style.inset='0';d.style.filter='blur(7px)';});
