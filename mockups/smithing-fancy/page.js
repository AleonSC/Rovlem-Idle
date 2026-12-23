// The Smithing page while you smelt copper (chrome and styles from ../ui-tour), the lava works behind its cards.
// page.html#today or new or moving|opacity|hide
const [ART,O,HIDE]=decodeURIComponent(location.hash.slice(1)||'moving|0.45|').split('|');
const A='../../Assets/Resources/Art/',src='../smithing-fancy/'+(ART=='today'?'today.png':ART=='new'?'works.png':'works.gif');
const G=[['Copper','bar_copper',[['bar_copper','Copper Bar',1,2.9,7],['copper_sword','Copper Sword',1,4.3,12],['copper_helmet','Copper Helmet',3,4.3,14],['copper_shield','Copper Shield',5,5.8,22],['copper_platelegs','Copper Platelegs',7,6.5,31],['copper_platebody','Copper Platebody',9,8,46]]],
['Bronze','bar_bronze',[['bar_bronze','Bronze Bar',10,5.8,23],['bronze_sword','Bronze Sword',12,4.3,26],['bronze_helmet','Bronze Helmet',14,4.3,28],['bronze_shield','Bronze Shield',16,5.8,41],['bronze_platelegs','Bronze Platelegs',18,6.5,55]]]];
const S=A+'Skills/';gather.splice(0,9,...['cooking','fletching','crafting','smithing','herblore','inscription','construction'].map((s,i)=>['../'+S+s,s[0].toUpperCase()+s.slice(1),[41,38,52,65,33,29,20][i],[20,70,45,58,82,37,12][i]]));
gather.forEach(g=>{g[0]=g[0].slice(3);COL[g[0]]=g[1]=='Smithing'?'#d0663c':'#8a6a2c';});
const C='#d0663c',P=(p,w)=>`<img src="${A}${p}.png" style="width:${w}px;height:${w}px">`;
const hd=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0"><div class="frame" style="width:88px;height:88px;border-color:${C};margin:8px 0">${P('Skills/smithing',70)}<span class="ft">${tag('LV 65')}</span></div>
<div style="flex:1"><div style="font-size:12px"><b style="color:#f3cd75">SMITHING</b></div><div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:58%;background:${C}"></i></div></div></div>`;
const Z=.92,bar=`<div style="height:143px;flex-shrink:0;background:url(../smith-strip/7-built.png) -11px -${11*Z}px/1184px auto;"></div>`;
const grp=g=>`<div class="glass bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;height:50px">${I('chevron_down',10)}<div class="frame" style="width:34px;height:34px;border-width:1px">${P('Items/'+g[1],28)}</div><span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75">◆ ${g[0].toUpperCase()} ◆</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const card=n=>`<div class="glass bc dim card"><div class="art"><i style="background-image:url(${A}Ui/node_scene.png)"></i><b style="background-image:url(${A}Ui/node_soil.png)"></b>${P('Items/'+n[0],72)}<span style="position:absolute;top:6px;left:6px">${tag('LV '+n[2],'d')}</span></div>
<div style="padding:7px 10px 10px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:14px">${n[1]}</b>${timer(n[3].toFixed(1)+'s',n[4],0)}<div class="lt">Needs</div></div></div>`;
const page=hd+bar+`<div id="area"><div id="bd"></div><div id="list" style="${HIDE?'visibility:hidden':''}">${G.map(g=>grp(g)+`<div class="cards">${g[2].map(card).join('')}</div>`).join('')}</div><div class="eye"><img src="${A}Ui/icon_eye${HIDE?'_closed':''}.png"></div></div>`;
document.getElementById('out').innerHTML=chrome(S+'smithing',page,'',[A+'Items/bar_copper','Smithing · Copper Bar',C,62]).replace('GATHERING','@').replace('PROCESSING','GATHERING').replace('@','PROCESSING');
// SkillPanel.AlignLavaShaft: the art covers the list and slides so its shaft (x 432.5) is under your furnace.
const FURNACE=697*Z-11,LX=432.5;
const a=document.getElementById('area').getBoundingClientRect(),h=a.height-14,s=Math.max(a.width/864,h/150,FURNACE/LX,(a.width-FURNACE)/(864-LX)),x0=a.left+FURNACE-LX*s;
const put=(e,r,bw)=>{e.style.cssText+=`;position:absolute;background-image:url(${src});background-size:${864*s}px ${150*s}px;background-repeat:no-repeat;opacity:${O};background-position:${x0-r.left-bw}px ${a.top+h-150*s-r.top-bw}px`;};
const bd=document.getElementById('bd');put(bd,a,0);bd.style.inset='0 0 14px 0';
document.querySelectorAll('.glass').forEach(g=>{const w=document.createElement('div');w.className='gw';g.prepend(w);const d=document.createElement('div');w.append(d);put(d,g.getBoundingClientRect(),1);d.style.opacity=Math.min(O,.2);d.style.inset='0';d.style.filter='blur(7px)';});
