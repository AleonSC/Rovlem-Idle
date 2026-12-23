// The Fletching page at level 62 (chrome and styles from ../ui-tour), the workshop behind its cards.
// page.html#today or new or moving|opacity|hide
const [ART,O,HIDE]=decodeURIComponent(location.hash.slice(1)||'moving|0.45|').split('|');
const A='../../Assets/Resources/Art/',M='../fletching-fancy/',src=M+(ART=='today'?'today.png':ART=='new'?'workshop.png':'workshop.gif');
const G=[['Bows','bow_yew',[['bow_oak','Oak Bow',15,2.5,19],['bow_willow','Willow Bow',30,2.5,32],['bow_maple','Maple Bow',45,2.5,48],['bow_yew','Yew Bow',60,2.5,66]]],
['Arrows','arrow_steel',[['arrow_wooden','Wooden Arrow',1,2,4],['arrow_bronze','Bronze Arrow',5,2.5,8],['arrow_iron','Iron Arrow',12,2.5,14],['arrow_steel','Steel Arrow',30,2.5,24],['arrow_duskite','Duskite Arrow',45,2.5,40],['arrow_starsteel','Starsteel Arrow',60,2.5,60]]]];
const S=A+'Skills/',C='#b98a4a';gather.splice(0,9,...['cooking','fletching','crafting','smithing','herblore','inscription','construction'].map((s,i)=>[s,s[0].toUpperCase()+s.slice(1),[41,62,52,60,33,29,38][i],[20,57,45,10,82,37,48][i]]));
gather.forEach(g=>{g[0]='../'+S+g[0];COL[g[0].slice(3)]=COL[g[0]]=C;});gather.forEach(g=>g[0]=g[0].slice(3));
const P=(p,w)=>`<img src="${A}${p}.png" style="width:${w}px;height:${w}px">`;
const hd=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0"><div class="frame" style="width:88px;height:88px;border-color:${C};margin:8px 0">${P('Skills/fletching',70)}<span class="ft">${tag('LV 62')}</span></div>
<div style="flex:1"><div style="font-size:12px"><b style="color:#f3cd75">FLETCHING</b></div><div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:57%;background:${C}"></i></div></div></div>`;
const bar=`<div style="height:158px;flex-shrink:0;background:url(../fletch-strip/built.png) -11px -20px/1184px auto"></div>`;
const grp=g=>`<div class="glass bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;height:50px">${I('chevron_down',10)}<div class="frame" style="width:34px;height:34px;border-width:1px">${P('Items/'+g[1],28)}</div><span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75">◆ ${g[0].toUpperCase()} ◆</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const card=n=>`<div class="glass bc dim card"><div class="art"><i style="background-image:url(${A}Ui/node_scene.png)"></i><b style="background-image:url(${A}Ui/node_soil.png)"></b>${P('Items/'+n[0],72)}<span style="position:absolute;top:6px;left:6px">${tag('LV '+n[2],'d')}</span></div>
<div style="padding:7px 10px 10px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:14px">${n[1]}</b>${timer(n[3].toFixed(1)+'s',n[4],0)}<div class="lt">Needs</div></div></div>`;
const page=hd+bar+`<div id="area"><div id="bd"></div><div id="list" style="${HIDE?'visibility:hidden':''}">${G.map(g=>grp(g)+`<div class="cards">${g[2].map(card).join('')}</div>`).join('')}</div><div class="eye"><img src="${A}Ui/icon_eye${HIDE?'_closed':''}.png"></div></div>`;
document.getElementById('out').innerHTML=chrome(S+'fletching',page,'',[A+'Items/bow_yew','Fletching · Yew Bow',C,62]).replace('GATHERING','@').replace('PROCESSING','GATHERING').replace('@','PROCESSING');
const a=document.getElementById('area').getBoundingClientRect(),h=a.height-14,s=Math.max(a.width/432,h/150);
const put=(e,r,bw)=>{e.style.cssText+=`;position:absolute;background-image:url(${src});background-size:${432*s}px ${150*s}px;background-repeat:no-repeat;opacity:${O};background-position:${a.left+(a.width-432*s)/2-r.left-bw}px ${a.top+h-150*s-r.top-bw}px`;};
const bd=document.getElementById('bd');put(bd,a,0);bd.style.inset='0 0 14px 0';
document.querySelectorAll('.glass').forEach(g=>{const w=document.createElement('div');w.className='gw';g.prepend(w);const d=document.createElement('div');w.append(d);put(d,g.getBoundingClientRect(),1);d.style.opacity=Math.min(O,.2);d.style.inset='0';d.style.filter='blur(7px)';});
