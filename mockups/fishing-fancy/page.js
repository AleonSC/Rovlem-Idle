// The Fishing page on a spot (chrome and styles from ../ui-tour), its water behind the cards with the catch swimming in it.
// page.html#picture (a path from this folder)|opacity|hide the list|spot
const [ART,O,HIDE,SPOT]=decodeURIComponent(location.hash.slice(1)||'coast.gif|0.45||spot_mackerel').split('|');
const A='../../Assets/Resources/Art/',src='../fishing-fancy/'+ART;
const G=[['Coast','raw_shrimp',[['spot_shrimp','Shrimp Spot',1,3.95,10,'raw_shrimp'],['spot_mackerel','Mackerel Shoal',30,8.65,40,'raw_mackerel'],['spot_sea_bass','Sea Bass Rocks',50,10.45,61,'raw_sea_bass'],['spot_moonray','Moonray Shallows',80,11.9,89,'raw_moonray'],['spot_anglerfish','Abyssal Trench',90,11.9,98,'raw_anglerfish']]],
['River','raw_trout',[['spot_trout','Trout Stream',20,7.95,32,'raw_trout'],['spot_salmon','Salmon Run',40,9.4,51,'raw_salmon'],['spot_catfish','Catfish Hole',55,10.85,65,'raw_catfish'],['spot_sturgeon','Sturgeon Deeps',70,11.55,84,'raw_sturgeon'],['spot_sturgeon_falls','Sturgeon Falls',85,11.55,92,'raw_sturgeon']]],
['Lake','raw_perch',[['spot_perch','Perch Pond',10,6.15,20,'raw_perch'],['spot_pike','Pike Reeds',45,10.1,56,'raw_pike'],['spot_glimmerfin','Glimmerfin Pool',60,10.85,69,'raw_glimmerfin'],['spot_leviathan_pool',"Leviathan's Pool",99,13.7,115,'raw_anglerfish']]]];
gather[2][2]=99;gather[2][3]=48;const C='#4f97bd',P=(p,w)=>`<img src="${A}${p}.png" style="width:${w}px;height:${w}px">`;
const me=G.flatMap(g=>g[2]).find(n=>n[0]==SPOT);
const row=['spot_shrimp','spot_perch','spot_trout','spot_mackerel','spot_salmon','spot_pike','','spot_sea_bass','spot_catfish','spot_glimmerfin','','spot_sturgeon','spot_moonray','spot_sturgeon_falls','spot_anglerfish','spot_leviathan_pool'].indexOf(SPOT);
const hd=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0"><div class="frame" style="width:88px;height:88px;border-color:${C};margin:8px 0">${I('fishing',70)}<span class="ft">${tag('LV 99')}</span></div>
<div style="flex:1"><div style="font-size:12px"><b style="color:#f3cd75">FISHING</b></div><div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:48%;background:${C}"></i></div></div></div>`;
const bar=`<div style="height:143px;flex-shrink:0;background:url(../fishing-strip/8-closer.png) -11px -${(12+166*Math.max(0,row))*.92}px/1184px auto;"></div>`;
const grp=g=>`<div class="glass bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;height:50px">${I('chevron_down',10)}<div class="frame" style="width:34px;height:34px;border-width:1px">${P('Items/'+g[1],28)}</div><span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75">◆ ${g[0].toUpperCase()} ◆</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const card=n=>`<div class="glass bc ${n[0]==SPOT?'':'dim'} card"><div class="art"><i style="background-image:url(${A}Ui/node_scene.png)"></i><b style="background-image:url(${A}Ui/node_soil.png)"></b>${P('Nodes/'+n[0],72)}<span style="position:absolute;top:6px;left:6px">${tag('LV '+n[2],'d')}</span></div>
<div style="padding:7px 10px 10px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:14px">${n[1]}</b>${timer(n[3].toFixed(1)+'s',n[4],n[0]==SPOT?62:0)}<div class="lt">Loot</div></div></div>`;
const page=hd+bar+`<div id="area"><div id="bd"></div><div id="list" style="${HIDE?'visibility:hidden':''}">${G.map(g=>grp(g)+`<div class="cards">${g[2].map(card).join('')}</div>`).join('')}</div><div class="eye"><img src="${A}Ui/icon_eye${HIDE?'_closed':''}.png"></div></div>`;
document.getElementById('out').innerHTML=chrome('fishing',page,'',me?[A+'Nodes/'+SPOT,'Fishing · '+me[1],C,62]:undefined);
const a=document.getElementById('area').getBoundingClientRect(),h=a.height-14,s=Math.max(a.width/432,h/150);
const X0=(a.width-432*s)/2,Y0=h-150*s;
const put=(e,r,bw)=>{e.style.cssText+=`;position:absolute;background-image:url(${src});background-size:${432*s}px ${150*s}px;background-repeat:no-repeat;opacity:${O};background-position:${a.left+X0-r.left-bw}px ${a.top+Y0-r.top-bw}px`;};
const bd=document.getElementById('bd');put(bd,a,0);bd.style.inset='0 0 14px 0';bd.style.overflow='hidden';
// the catch, as Scenes/UnderwaterFish.cs: two far (16 px, darker), two near (32 px); the sprites face left
if(me)[[150,62,16,1],[262,84,16,0],[88,58,32,1],[300,70,32,0]].forEach(([x,y,w,right])=>{bd.insertAdjacentHTML('beforeend',`<img src="${A}Items/${me[5]}.png" style="position:absolute;left:${X0+x*s}px;top:${Y0+y*s}px;width:${w*s}px;height:${w*s}px;${right?'transform:scaleX(-1);':''}${w<20?'filter:brightness(.68)':''}">`);});
document.querySelectorAll('.glass').forEach(g=>{const w=document.createElement('div');w.className='gw';g.prepend(w);const d=document.createElement('div');w.append(d);put(d,g.getBoundingClientRect(),1);d.style.opacity=Math.min(O,.2);d.style.inset='0';d.style.filter='blur(7px)';});
