// The Mining page while you do something else (chrome and styles from ../ui-tour), the cavern behind its cards.
// page.html#today or new or moving|opacity|hide
const [ART,O,HIDE]=decodeURIComponent(location.hash.slice(1)||'moving|0.45|').split('|');
const A='../../Assets/Resources/Art/',M='../mining-cavern/',src=M+(ART=='today'?'today.png':ART=='new'?'cavern.png':'cavern.gif');
const G=[['Core Ores','ore_copper',[['rock_copper','Copper Rock',1,2.9,6],['rock_tin','Tin Rock',1,2.9,6],['rock_clay','Clay Rock',1,2.9,6],['rock_iron','Iron Rock',10,5.8,20],['rock_sand','Sand Pit',10,4.4,13],['rock_silver','Silver Rock',20,5.8,22],['rock_coal','Coal Rock',30,2.9,7],['rock_titanium','Titanium Rock',40,9.4,42],['rock_gold','Gold Rock',45,5.8,28],['rock_duskite','Duskite Rock',50,7.2,36]]],
['Gem Rocks','ruby',[['rock_amethyst','Amethyst Rock',20,4.4,16],['rock_sapphire','Sapphire Rock',40,5.1,24],['rock_emerald','Emerald Rock',55,5.8,32],['rock_ruby','Ruby Rock',70,6.5,40],['rock_diamond','Diamond Rock',85,7.2,52]]]];
gather[1][2]=92;const C='#b9824e',P=(p,w)=>`<img src="${A}${p}.png" style="width:${w}px;height:${w}px">`;
const hd=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0"><div class="frame" style="width:88px;height:88px;border-color:${C};margin:8px 0">${I('mining',70)}<span class="ft">${tag('LV 92')}</span></div>
<div style="flex:1"><div style="font-size:12px"><b style="color:#f3cd75">MINING</b></div><div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:77%;background:${C}"></i></div></div></div>`;
const bar=`<div style="height:143px;flex-shrink:0;background:url(../mining-strip/6-closer.png) -11px -11px/1200px auto"></div>`;
const grp=g=>`<div class="glass bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;height:50px">${I('chevron_down',10)}<div class="frame" style="width:34px;height:34px;border-width:1px">${P('Items/'+g[1],28)}</div><span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75">◆ ${g[0].toUpperCase()} ◆</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const card=n=>`<div class="glass bc dim card"><div class="art"><i style="background-image:url(${A}Ui/node_scene.png)"></i><b style="background-image:url(${A}Ui/node_soil.png)"></b>${P('Nodes/'+n[0],72)}<span style="position:absolute;top:6px;left:6px">${tag('LV '+n[2],'d')}</span></div>
<div style="padding:7px 10px 10px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:14px">${n[1]}</b>${timer(n[3].toFixed(1)+'s',n[4],0)}<div class="lt">Loot</div></div></div>`;
const page=hd+bar+`<div id="area"><div id="bd"></div><div id="list" style="${HIDE?'visibility:hidden':''}">${G.map(g=>grp(g)+`<div class="cards">${g[2].map(card).join('')}</div>`).join('')}</div><div class="eye"><img src="${A}Ui/icon_eye${HIDE?'_closed':''}.png"></div></div>`;
document.getElementById('out').innerHTML=chrome('mining',page,'',['woodcutting','Woodcutting · Oak Tree','#79a85a',62]);
const a=document.getElementById('area').getBoundingClientRect(),h=a.height-14,s=Math.max(a.width/432,h/150);
const put=(e,r,bw)=>{e.style.cssText+=`;position:absolute;background-image:url(${src});background-size:${432*s}px ${150*s}px;background-repeat:no-repeat;opacity:${O};background-position:${a.left+(a.width-432*s)/2-r.left-bw}px ${a.top+h-150*s-r.top-bw}px`;};
const bd=document.getElementById('bd');put(bd,a,0);bd.style.inset='0 0 14px 0';
document.querySelectorAll('.glass').forEach(g=>{const w=document.createElement('div');w.className='gw';g.prepend(w);const d=document.createElement('div');w.append(d);put(d,g.getBoundingClientRect(),1);d.style.opacity=Math.min(O,.2);d.style.inset='0';d.style.filter='blur(7px)';});
