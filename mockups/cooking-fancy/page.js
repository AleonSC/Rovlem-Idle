// The Cooking page at dusk (chrome and styles from ../ui-tour), the pantry behind its cards.
// page.html#today or new or moving|opacity|hide
const [ART,O,HIDE]=decodeURIComponent(location.hash.slice(1)||'moving|0.45|').split('|');
const A='../../Assets/Resources/Art/',src='../cooking-fancy/'+(ART=='today'?'today.png':ART=='new'?'new.png':'dusk.gif');
const G=[['Fish','trout',[['shrimp','Shrimp',1,2,12],['perch','Perch',10,2.2,18],['trout','Trout',20,2.5,26],['mackerel','Mackerel',30,2.8,33]]],
['Meals','pumpkin_pie',[['baked_potato','Baked Potato',5,2.1,15],['vegetable_soup','Vegetable Soup',15,2.4,24],['omelette','Omelette',25,2.6,30],['pumpkin_pie','Pumpkin Pie',35,2.9,38]]],
['Teas','mint_tea',[['mint_tea','Mint Tea',20,2.5,22],['sage_tea','Sage Tea',40,3,38]]]];
const S=A+'Skills/';gather.splice(0,9,...['construction','fletching','crafting','smithing','herblore','inscription'].map((s,i)=>['../'+S+s,s[0].toUpperCase()+s.slice(1),[65,38,52,60,33,29][i],[20,70,45,10,82,37][i]]),['../'+S+'cooking','Cooking',41,48]);
gather.forEach(g=>{g[0]=g[0].slice(3);COL[g[0]]='#d99a3f';});
const C='#d99a3f',P=(p,w)=>`<img src="${A}${p}.png" style="width:${w}px;height:${w}px">`;
const hd=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0"><div class="frame" style="width:88px;height:88px;border-color:${C};margin:8px 0">${P('Skills/cooking',70)}<span class="ft">${tag('LV 41')}</span></div>
<div style="flex:1"><div style="font-size:12px"><b style="color:#f3cd75">COOKING</b></div><div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:48%;background:${C}"></i></div></div></div>`;
const bar=`<div style="height:146px;flex-shrink:0;background:url(../cook-strip/8-built.png) -11px -${1008*.92}px/1184px auto;"></div>`;
const grp=g=>`<div class="glass bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;height:50px">${I('chevron_down',10)}<div class="frame" style="width:34px;height:34px;border-width:1px">${P('Items/'+g[1],28)}</div><span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75">◆ ${g[0].toUpperCase()} ◆</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const card=n=>`<div class="glass bc dim card"><div class="art"><i style="background-image:url(${A}Ui/node_scene.png)"></i><b style="background-image:url(${A}Ui/node_soil.png)"></b>${P('Items/'+n[0],72)}<span style="position:absolute;top:6px;left:6px">${tag('LV '+n[2],'d')}</span></div>
<div style="padding:7px 10px 10px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:14px">${n[1]}</b>${timer(n[3].toFixed(1)+'s',n[4],0)}<div class="lt">Needs</div></div></div>`;
const page=hd+bar+`<div id="area"><div id="bd"></div><div id="list" style="${HIDE?'visibility:hidden':''}">${G.map(g=>grp(g)+`<div class="cards">${g[2].map(card).join('')}</div>`).join('')}</div><div class="eye"><img src="${A}Ui/icon_eye${HIDE?'_closed':''}.png"></div></div>`;
document.getElementById('out').innerHTML=chrome(S+'cooking',page,'',[A+'Items/beef_steak','Cooking · Beef Steak',C,62]).replace('GATHERING','@').replace('PROCESSING','GATHERING').replace('@','PROCESSING');
const a=document.getElementById('area').getBoundingClientRect(),h=a.height-14,s=Math.max(a.width/432,h/150);
const put=(e,r,bw)=>{e.style.cssText+=`;position:absolute;background-image:url(${src});background-size:${432*s}px ${150*s}px;background-repeat:no-repeat;opacity:${O};background-position:${a.left+(a.width-432*s)/2-r.left-bw}px ${a.top+h-150*s-r.top-bw}px`;};
const bd=document.getElementById('bd');put(bd,a,0);bd.style.inset='0 0 14px 0';
document.querySelectorAll('.glass').forEach(g=>{const w=document.createElement('div');w.className='gw';g.prepend(w);const d=document.createElement('div');w.append(d);put(d,g.getBoundingClientRect(),1);d.style.opacity=Math.min(O,.2);d.style.inset='0';d.style.filter='blur(7px)';});
