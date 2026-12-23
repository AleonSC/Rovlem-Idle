// The Devotion page at level 71 (chrome and styles from ../ui-tour), the patron's temple behind its cards.
// page.html#today or new or moving|opacity|hide|god
const [ART,O,HIDE,GOD]=decodeURIComponent(location.hash.slice(1)||'moving|0.45||solenne').split('|');
const GODS=[['solenne','Solenne','Dawn Mother',640],['aurel','Aurel','Gilded Scale',90],['meridane','Meridane','Drowned Queen',180],['varkhul','Varkhul','Anvil-Father',410],['pellwick','Pellwick','Grinning Thief',300],['korrath','Korrath','Red Banner',55],['morvaine','Morvaine','Ash Widow',520]];
const gi=GODS.findIndex(g=>g[0]==GOD),A='../../Assets/Resources/Art/',S=A+'Skills/',C='#b8475e';
const src='../devotion-fancy/'+(ART=='moving'?GOD+'.gif':ART+'-'+GOD+'.png');
gather.splice(0,9,...['cooking','fletching','smithing','herblore','inscription','construction'].map((s,i)=>['../'+S+s,s[0].toUpperCase()+s.slice(1),[41,38,60,33,29,65][i],[20,70,10,82,37,48][i]]));
gather.splice(4,0,['../'+S+'devotion','Devotion',71,58]);
gather.forEach(g=>{g[0]=g[0].slice(3);COL[g[0]]=C;});
const P=(p,w,st='')=>`<img src="${A}${p}.png" style="width:${w}px;height:${w}px;${st}">`;
const hd=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0"><div class="frame" style="width:88px;height:88px;border-color:${C};margin:8px 0">${P('Skills/devotion',70)}<span class="ft">${tag('LV 71')}</span></div>
<div style="flex:1"><div style="font-size:12px"><b style="color:#f3cd75">DEVOTION</b></div><div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:58%;background:${C}"></i></div></div></div>`;
const bar=`<div style="height:143px;flex-shrink:0;background:url(../devotion-strip/7-built.png) -11px -${(12+166*gi)*.92}px/1184px auto;"></div>`;
const grp=(n,ic)=>`<div class="glass bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;height:50px;margin-bottom:10px">${I('chevron_down',10)}<div class="frame" style="width:34px;height:34px;border-width:1px">${ic}</div><span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75">◆ ${n} ◆</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const god=g=>`<div class="glass bc ${g[0]==GOD?'':'dim'} gt"><div class="well">${P('Gods/god_'+g[0],44)}</div><b style="${g[0]==GOD?'color:#f3cd75':''}">${g[1]}</b><div class="bar"><i style="width:${g[3]/10}%;background:${C}"></i></div><small>${g[0]==GOD?'◆ PATRON ◆':g[3]+' FAVOR'}</small></div>`;
const PY=[['normal','Kindling Pyre',1,3,8],['oak','Oak Pyre',15,3.5,14],['willow','Willow Pyre',30,4,22],['maple','Maple Pyre',45,4.5,33],['yew','Yew Pyre',60,5,47]];
const card=n=>`<div class="glass bc dim card"><div class="art"><i style="background-image:url(${A}Ui/node_scene.png)"></i><b style="background-image:url(${A}Ui/node_soil.png)"></b><img src="pyre_${n[0]}.png" style="width:78px;height:78px"><span style="position:absolute;top:6px;left:6px">${tag('LV '+n[2],'d')}</span></div>
<div style="padding:7px 10px 10px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:14px">${n[1]}</b>${timer(n[3].toFixed(1)+'s',n[4],0)}<div class="lt">Needs</div></div></div>`;
const page=hd+bar+`<div id="area"><div id="bd"></div><div id="list" style="${HIDE?'visibility:hidden':''}">${grp('GODS',P('Gods/god_'+GOD,28))}<div style="display:flex;justify-content:center;margin-bottom:12px">${GODS.map(god).join('')}</div>${grp('PYRES','<img src="pyre_oak.png" style="width:28px;height:28px">')}<div class="cards">${PY.map(card).join('')}</div></div><div class="eye"><img src="${A}Ui/icon_eye${HIDE?'_closed':''}.png"></div></div>`;
document.getElementById('out').innerHTML=chrome(S+'devotion',page,'',['pyre_oak','Devotion · Oak Pyre',C,62]).replace('GATHERING','@').replace('PROCESSING','GATHERING').replace('@','PROCESSING');
const a=document.getElementById('area').getBoundingClientRect(),h=a.height-14,s=Math.max(a.width/432,h/150);
const put=(e,r,bw)=>{e.style.cssText+=`;position:absolute;background-image:url(${src});background-size:${432*s}px ${150*s}px;background-repeat:no-repeat;opacity:${O};background-position:${a.left+(a.width-432*s)/2-r.left-bw}px ${a.top+h-150*s-r.top-bw}px`;};
const bd=document.getElementById('bd');put(bd,a,0);bd.style.inset='0 0 14px 0';
document.querySelectorAll('.glass').forEach(g=>{const w=document.createElement('div');w.className='gw';g.prepend(w);const d=document.createElement('div');w.append(d);put(d,g.getBoundingClientRect(),1);d.style.opacity=Math.min(O,.2);d.style.inset='0';d.style.filter='blur(7px)';});
