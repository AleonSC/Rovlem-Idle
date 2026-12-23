// The Husbandry page (chrome and styles from ../ui-tour), the barn behind its cards.
// page.html#today or new or moving|opacity|hide
const [ART,O,HIDE]=decodeURIComponent(location.hash.slice(1)||'moving|0.45|').split('|');
const A='../../Assets/Resources/Art/',M='../husbandry-fancy/',src=M+(ART=='today'?'today-day.png':ART=='new'?'day.png':'day.gif');
const C='#c08a5a',S=A+'Skills/',P=(p,w)=>`<img src="${A}${p}.png" style="width:${w}px;height:${w}px">`;
const PENS=[['Goat','goat',74,82,66,74],['Pig','pig',68,91,72,28],['Golden Ram','golden_ram',63,58,70,61]];
const CHORES=[['muck_out','Mucking Out',1,2.5,6],['carry_hay','Carrying Hay',8,3,10],['collect_eggs','Collecting Eggs',15,3.5,15],['brush_horses','Brushing Horses',25,4,22],['shear_sheep','Shearing Sheep',35,4.5,30]];
gather.splice(5,3,['../'+S+'cartography','Cartography',21,40],['../'+S+'farming','Farming',38,12],['../'+S+'husbandry','Husbandry',42,57]);
gather.forEach(g=>{g[0]=g[0].replace('../','');COL[g[0]]=COL[g[0].split('/').pop()]||C;});
const hd=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0"><div class="frame" style="width:88px;height:88px;border-color:${C};margin:8px 0">${P('Skills/husbandry',70)}<span class="ft">${tag('LV 42')}</span></div>
<div style="flex:1"><div style="font-size:12px"><b style="color:#f3cd75">HUSBANDRY</b></div><div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:57%;background:${C}"></i></div></div></div>`;
const bar=`<div style="height:143px;flex-shrink:0;background:url(../pen-strip/6-built.png) -22px -205px/1207px auto;"></div>`;
const grp=(n,ic)=>`<div class="glass bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;height:50px">${I('chevron_down',10)}<div class="frame" style="width:34px;height:34px;border-width:1px">${P(ic,28)}</div><span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75">◆ ${n} ◆</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const scene=(p,l)=>`<div class="art"><i style="background-image:url(${A}Ui/node_scene.png)"></i><b style="background-image:url(${A}Ui/node_soil.png)"></b>${p}${l}</div>`;
const need=(n,v,c)=>`<div class="need"><span>${n}</span><div class="bar"><i style="width:${v}%;background:${c}"></i></div>${v}</div>`;
const pen=(n,i)=>`<div class="glass bc dim pen"><div class="hd"><span class="dia"></span>SLOT ${i+1}<small>${n[0]}</small></div>${scene(P('Items/'+n[1],72),`<span style="position:absolute;right:8px;bottom:5px;font-size:10px;font-weight:700;letter-spacing:1px;color:#d9ad55">${n[2]}% HAPPY</span>`)}${need('Fed',n[3],'#d9ad55')}${need('Fun',n[4],'#c779b8')}${need('Clean',n[5],'#5a9ec9')}</div>`;
const empty=`<div class="glass bc dim pen"><div class="hd"><span class="dia"></span>SLOT 4<small>Empty</small></div>${scene('','')}<div style="margin-top:8px;height:52px;border:1px dashed #8a6a2c;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;letter-spacing:2px;color:#d9ad55">CHOOSE AN ANIMAL</div></div>`;
const card=n=>`<div class="glass bc dim card" style="width:202px">${scene(P('Nodes/'+n[0],72),`<span style="position:absolute;top:6px;left:6px">${tag('LV '+n[2],'d')}</span>`)}
<div style="padding:7px 10px 10px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:14px">${n[1]}</b>${timer(n[3].toFixed(1)+'s',n[4],0)}<div class="lt">Loot</div></div></div>`;
const page=hd+bar+`<div id="area"><div id="bd"></div><div id="list" style="${HIDE?'visibility:hidden':''}">${grp('MEDIUM PEN','Items/goat')}<div class="pens">${PENS.map(pen).join('')}${empty}</div>${grp('BARN CHORES','Nodes/carry_hay')}<div class="cards">${CHORES.map(card).join('')}</div></div><div class="eye"><img src="${A}Ui/icon_eye${HIDE?'_closed':''}.png"></div></div>`;
document.getElementById('out').innerHTML=chrome(S+'husbandry',page,'',['../'+A.slice(3)+'Items/goat','Husbandry · Medium Pen',C,62]);
const a=document.getElementById('area').getBoundingClientRect(),h=a.height-14,s=Math.max(a.width/432,h/150);
const put=(e,r,bw)=>{e.style.cssText+=`;position:absolute;background-image:url(${src});background-size:${432*s}px ${150*s}px;background-repeat:no-repeat;opacity:${O};background-position:${a.left+(a.width-432*s)/2-r.left-bw}px ${a.top+h-150*s-r.top-bw}px`;};
const bd=document.getElementById('bd');put(bd,a,0);bd.style.inset='0 0 14px 0';
document.querySelectorAll('.glass').forEach(g=>{const w=document.createElement('div');w.className='gw';g.prepend(w);const d=document.createElement('div');w.append(d);put(d,g.getBoundingClientRect(),1);d.style.opacity=Math.min(O,.2);d.style.inset='0';d.style.filter='blur(7px)';});
