// The Inscription page at level 47 (chrome and styles from ../ui-tour), the library behind its cards at dusk.
// page.html#today or new or moving|opacity|hide
const [ART,O,HIDE]=decodeURIComponent(location.hash.slice(1)||'moving|0.45|').split('|');
const A='../../Assets/Resources/Art/',src='../inscription-fancy/'+(ART=='today'?'today.png':ART=='new'?'new.png':'dusk.gif');
const G=[['Basic glyphs','glyph_fire',[['glyph_air','Air Glyph',1,2.5,6],['glyph_water','Water Glyph',5,2.5,8],['glyph_earth','Earth Glyph',10,2.5,10],['glyph_fire','Fire Glyph',15,2.5,12]]],
['Combination glyphs','glyph_storm',[['glyph_dust','Dust Glyph',30,3.5,30],['glyph_mud','Mud Glyph',35,3.5,34],['glyph_storm','Storm Glyph',40,3.5,38],['glyph_smoke','Smoke Glyph',45,3.5,42]]],
['Staves','staff_oak',[['staff_normal','Air Staff',5,3,10],['staff_oak','Earth Staff',15,3,20]]]];
const S=A+'Skills/';gather.splice(0,9,...['construction','fletching','crafting','smithing','herblore','cooking'].map((s,i)=>['../'+S+s,s[0].toUpperCase()+s.slice(1),[65,38,52,60,33,41][i],[20,70,45,10,82,48][i]]),['../'+S+'inscription','Inscription',47,37]);
gather.forEach(g=>{g[0]=g[0].slice(3);COL[g[0]]='#6f86d6';});
const C='#6f86d6',P=(p,w)=>`<img src="${A}${p}.png" style="width:${w}px;height:${w}px">`;
const hd=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0"><div class="frame" style="width:88px;height:88px;border-color:${C};margin:8px 0">${P('Skills/inscription',70)}<span class="ft">${tag('LV 47')}</span></div>
<div style="flex:1"><div style="font-size:12px"><b style="color:#f3cd75">INSCRIPTION</b></div><div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:37%;background:${C}"></i></div></div></div>`;
const bar=`<div style="height:143px;flex-shrink:0;background:url(../inscription-strip/7-built.png) -11px -${510*.92}px/1184px auto;"></div>`;
const grp=g=>`<div class="glass bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;height:50px">${I('chevron_down',10)}<div class="frame" style="width:34px;height:34px;border-width:1px">${P('Items/'+g[1],28)}</div><span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75">◆ ${g[0].toUpperCase()} ◆</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const card=n=>`<div class="glass bc dim card"><div class="art"><i style="background-image:url(${A}Ui/node_scene.png)"></i><b style="background-image:url(${A}Ui/node_soil.png)"></b>${P('Items/'+n[0],72)}<span style="position:absolute;top:6px;left:6px">${tag('LV '+n[2],'d')}</span></div>
<div style="padding:7px 10px 10px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:14px">${n[1]}</b>${timer(n[3].toFixed(1)+'s',n[4],0)}<div class="lt">Needs</div></div></div>`;
const page=hd+bar+`<div id="area"><div id="bd"></div><div id="list" style="${HIDE?'visibility:hidden':''}">${G.map(g=>grp(g)+`<div class="cards">${g[2].map(card).join('')}</div>`).join('')}</div><div class="eye"><img src="${A}Ui/icon_eye${HIDE?'_closed':''}.png"></div></div>`;
document.getElementById('out').innerHTML=chrome(S+'inscription',page,'',[A+'Items/parchment','Inscription · Parchment',C,62]).replace('GATHERING','@').replace('PROCESSING','GATHERING').replace('@','PROCESSING');
const a=document.getElementById('area').getBoundingClientRect(),h=a.height-14,s=Math.max(a.width/432,h/150);
const put=(e,r,bw)=>{e.style.cssText+=`;position:absolute;background-image:url(${src});background-size:${432*s}px ${150*s}px;background-repeat:no-repeat;opacity:${O};background-position:${a.left+(a.width-432*s)/2-r.left-bw}px ${a.top+h-150*s-r.top-bw}px`;};
const bd=document.getElementById('bd');put(bd,a,0);bd.style.inset='0 0 14px 0';
document.querySelectorAll('.glass').forEach(g=>{const w=document.createElement('div');w.className='gw';g.prepend(w);const d=document.createElement('div');w.append(d);put(d,g.getBoundingClientRect(),1);d.style.opacity=Math.min(O,.2);d.style.inset='0';d.style.filter='blur(7px)';});
