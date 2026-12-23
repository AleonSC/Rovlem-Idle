// The Questing page (chrome and styles from ../ui-tour), the guild hall behind its quest log.
// page.html#today or new or moving|opacity|quest (1: The Hen Thief is picked)
const [ART,O,OPEN]=decodeURIComponent(location.hash.slice(1)||'moving|0.45|').split('|');
const A='../../Assets/Resources/Art/',src='../questing-fancy/'+(ART=='today'?'today.png':ART=='new'?'new.png':'hall.gif'),C='#c9a040';
gather.splice(0,99,['../'+A+'Skills/cartography','Cartography',22,40],['../'+A+'Skills/questing','Questing',1,0]);
gather.forEach(g=>{g[0]=g[0].slice(3);COL[g[0]]=C;});
const P=(p,w)=>`<img src="${A}${p}.png" style="width:${w}px;height:${w}px">`;
const hd=`<div style="display:flex;align-items:center;gap:18px;flex-shrink:0"><div class="frame" style="width:104px;height:104px;border-color:${C};margin:8px 0 10px">${P('Skills/questing',80)}<span class="ft">${tag('LV 1')}</span><span class="ft" style="top:auto;bottom:-11px">${tag('QUESTING')}</span></div>
<div style="flex:1;display:flex;flex-direction:column;gap:9px"><div style="font-size:13px;display:flex;gap:6px;align-items:center">${P('Ui/icon_xp',14)}<b>0 / 83</b> XP &nbsp;·&nbsp; 83 to LV 2</div>
<div style="display:flex;gap:14px;align-items:center"><div style="flex:1"><div class="bar" style="height:10px;border-color:#8a6a2c"><i style="width:0;background:${C}"></i></div><div class="bar" style="height:10px;margin-top:4px;border-color:#8a6a2c"><i style="width:0;background:#5f86b8"></i></div></div>${['about','proficiency'].map(i=>`<div class="ib">${P('Ui/icon_'+i,26)}</div>`).join('')}</div>
<div style="font-size:14px;color:#7fa3cf;font-weight:700;display:flex;gap:6px;align-items:center">${P('Ui/icon_proficiency',14)}Questing proficiency 0%</div></div></div>`;
const Q=[['hen_thief','The Hen Thief','READY'],['the_hollow_star','The Hollow Star','LOCKED'],['beyond_the_tear','Beyond the Tear','LOCKED'],['lantern_in_the_reeds','The Lantern in the Reeds','LOCKED']];
const row=(q,i)=>`<div class="bc ${OPEN&&!i?'':'dim'} qr" style="${OPEN&&!i?'background:#26201b':''}"><div class="well" style="width:44px;height:44px">${P('Quests/'+q[0],36)}</div><div><b style="font-size:16px;color:${q[2]=='LOCKED'?'#a8977e':'#efe3cc'}">${q[1]}</b><br>${tag(q[2],q[2]=='LOCKED'?'d':'')}</div></div>`;
const card=`<div class="bc" style="padding:18px 22px 22px"><div style="position:absolute;top:10px;right:10px;width:30px;height:30px;background:#26201b;border:1px solid #5a4b3c;display:flex;align-items:center;justify-content:center">${P('Ui/icon_close',14)}</div>
${kick('QUEST')}<div style="text-align:center;margin:8px 0 4px">${plank('THE HEN THIEF',1)}</div><div class="dim" style="text-align:center;font-size:12px">Odda Brisk, Farmer &nbsp;<i class="dia"></i>&nbsp; Lemrov Outskirts</div>
<div style="margin:12px 0">${rule}</div><div style="font-size:15px">Something keeps stealing Farmer Odda's hens. Six gone this week, and nobody's seen a thing.</div>
<div style="margin-top:16px">${sec('REQUIREMENTS')}</div>${['Lemrov Outskirts opened','Foraging 5'].map(r=>`<div style="display:flex;gap:6px;align-items:center;font-size:15px;margin-bottom:3px">${P('Ui/icon_success',16)}${r}</div>`).join('')}
<div style="margin-top:16px">${sec('REWARDS')}</div><div style="color:#f3cd75;font-size:15px;line-height:1.4">1,500 Questing XP<br><span style="color:#7fa3cf">+2% Questing proficiency</span><br>300 coins<br>New Foraging node: Henhouse</div><div class="dim" style="font-size:12px">+ more, depending on a choice you make</div><div style="margin-top:14px">${ribS('START QUEST',150)}</div></div>`;
const page=hd+`<div id="area"><div id="bd"></div><div id="cols"><div style="width:280px;flex-shrink:0">${fold('QUEST LOG',1,'0 / 4 done')}<div style="height:6px"></div>${Q.map(row).join('')}</div><div style="flex:1;padding-top:27px">${OPEN?card:''}</div></div></div>`;
document.getElementById('out').innerHTML=chrome(A+'Skills/questing',page,'').replace('GATHERING','EXPLORATION').replace(/(<div class="fold">(?:(?!<div class="fold">).)*?)QUESTS/,'$1PROCESSING').replace('>PROCESSING','>GATHERING');
const a=document.getElementById('area').getBoundingClientRect(),h=a.height-14,s=Math.max(a.width/480,h/270);
document.getElementById('bd').style.cssText=`position:absolute;inset:0 0 14px 0;background:url(${src}) 50% 100%/${480*s}px ${270*s}px no-repeat;opacity:${O}`;
