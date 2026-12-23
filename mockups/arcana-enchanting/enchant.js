// Slot enchants mockup: Arcana's third group, Enchanting, fed by Divination's energies (../divination) and Inscription's scrolls. You enchant the gear SLOT, so whatever you wear there has it.
const AC='#a98be8',GB='#f3cd75';
Object.assign(COL,{smithing:'#a0a0a8',cooking:'#d07a4a',crafting:'#c2a05a',inscription:'#7a8fd0',herblore:'#7fbf6a',arcana:AC});
gather.length=0;gather.push(['smithing','Smithing',71,40],['cooking','Cooking',74,70],['crafting','Crafting',68,25],['inscription','Inscription',79,35],['herblore','Herblore',63,45],['arcana','Arcana',78,44]);
// which energy enchants which slot; rank III also takes Astral
const EN={Weapon:'ember',Shield:'ember',Gloves:'ember',Body:'vital',Legs:'vital',Amulet:'vital',Head:'shade',Cape:'shade',Boots:'shade',Ring:'shade'},cap=s=>s[0].toUpperCase()+s.slice(1);
const R=['','I','II','III'];
/* Where a sprite lives: this folder's placeholders, else the game's own art, else the old Arcana mockup's chrome icons. */
const ART={Items:/^(glyph_|staff_|archmage_|starsteel_|gloves_|diamond_ring|parchment|bow_|bark_)/,Ui:/^slot_/,Skills:/^(arcana|magic|inscription|melee|ranged)$/,Monsters:/^troll$/};
const src=n=>{if(/^(scroll_|living_ink)/.test(n))return n+'.png';if(/^(energy_|wisp_|divination$)/.test(n))return '../divination/art/'+(n=='divination'?'skill':n)+'.png';for(const k in ART)if(ART[k].test(n))return '../../Assets/Resources/Art/'+k+'/'+n+'.png';return '../arcana/'+n+'.png'};
const fix=h=>h.replace(/src="([a-z0-9_]+)\.png"/g,(m,n)=>`src="${src(n)}"`);

/* slot: [worn sprite or null, item name, enchant, rank held, effect at I / II / III] */
const E={
 Weapon:['staff_ironwood','Ironwood Staff','Echo',1,['5%','10%','15%'],'chance an attack uses no glyphs'],
 Head:['archmage_hat','Archmage Hat','Insight',1,['+2%','+4%','+6%'],'combat XP'],
 Cape:[null,'','Haste',0,['10%','20%','30%'],'sooner next monster'],
 Amulet:['starsteel_amulet','Starsteel Amulet','Vigour',0,['+3%','+6%','+9%'],'max HP'],
 Body:['archmage_robe_top','Archmage Robe Top','Warding',2,['10th','8th','6th'],'hit you take is absorbed'],
 Shield:['starsteel_shield','Starsteel Shield','Thorns',1,['5%','10%','15%'],'of a hit goes back at the enemy'],
 Legs:['archmage_robe_bottom','Archmage Robe Bottom','Endurance',1,['+4%','+8%','+12%'],'healing from food'],
 Gloves:['gloves_arcana',"Arcanist's Gloves",'Deft Hands',2,['+2%','+4%','+6%'],'skilling speed'],
 Boots:[null,'','Wayfarer',0,['+3%','+6%','+9%'],'Sailing and Cartography speed'],
 Ring:['diamond_ring','Diamond Ring','Fortune',1,['+3%','+6%','+9%'],'rare drops'],
};
const line=k=>{const e=E[k],v=e[4][e[3]-1];return (k=='Body'?'Every ':'')+v+' '+e[5]};
const LAY=[[0,'Head',0],['Cape','Amulet','Ammo'],['Weapon','Body','Shield'],['Pocket','Legs','Pocket'],['Gloves','Boots','Ring']];
const HL=[[0,0],[1,1],[1,1],[0,0],[0,0]],VL=[[0,1,0],[0,1,0],[1,1,1],[1,1,1]];
function doll(sel,c,g,casting){
 const cell=k=>{if(!k)return '<div class="gap"></div>';const e=E[k],w=e&&e[0],plain=!e;
  const pips=plain?'':`<span class="pips">${[3,2,1].map(r=>`<i class="pip ${r<=e[3]?'on':casting&&k==sel&&r==e[3]+1?'now':''}"></i>`).join('')}</span>`;
  return `<div class="slot ${e&&e[3]?'en':''} ${k==sel?'sel':''} ${plain?'off':''}">${['tl','tr','bl','br'].map(b=>`<b class="k ${b}"></b>`).join('')}<div class="w">${w?`<img src="${w}.png">`:`<img class="sil" src="slot_${k.toLowerCase()}.png">`}</div>${pips}${plain?'':`<img class="en-sign" src="energy_${EN[k]}.png">`}<span class="n">${k.toUpperCase()}</span></div>`};
 return `<div class="doll" style="--c:${c}px;--g:${g}px">${LAY.map((r,i)=>(i?`<div class="lvr">${VL[i-1].map(o=>`<div class="lv"><i class="${o?'on':''}"></i></div>`).join('')}</div>`:'')+`<div class="drow">${r.map((k,j)=>(j?`<div class="lh ${HL[i][j-1]?'on':''}"></div>`:'')+cell(k)).join('')}</div>`).join('')}</div>`;
}
const need=(ic,n,have,ok=1)=>`<span class="need" style="${ok?'':'border-color:#5a201c'}">${I(ic,18)}<span style="${ok?'':'color:#e0796f'}">${n}</span><small>/ ${have}</small></span>`;
const grp=(ic,t,prog,open,p,note='')=>`<div class="bc dim" style="display:flex;align-items:center;gap:12px;padding:7px 14px;flex-shrink:0">${I(open?'chevron_down':'chevron_right',10)}
 <div class="frame" style="width:32px;height:32px;border-width:1px">${I(ic,28)}</div><span style="font-size:15px;font-weight:800;letter-spacing:3px;color:${GB};text-shadow:0 1px 0 #000">◆ ${t} ◆</span>
 <div style="display:flex;align-items:center;gap:8px;border:1px solid #5a4b3c;background:#0d0b09;padding:3px 10px"><div class="bar" style="width:46px;height:4px;border:0"><i style="width:${p}%;background:#d9ad55"></i></div><b style="font-size:12px">${prog[0]}</b><span class="lbl">${prog[1]}</span></div>
 ${note?`<span class="dim" style="font-size:12px;font-style:italic">${note}</span>`:''}<i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const skillHead=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0"><div class="frame" style="width:92px;height:92px;border-color:${AC};margin:10px 0">${I('arcana',74)}<span class="ft">${tag('LV 78')}</span><span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%)"><span class="tag" style="font-size:12px;padding:1px 10px;letter-spacing:2px">ARCANA</span></span></div>
 <div style="flex:1"><div style="display:flex;gap:10px;font-size:12px"><span>${I('icon_xp',12,'vertical-align:-2px')} <b style="color:${GB}">44%</b> to LV 79</span><span class="dim">Practitioner</span></div>
 <div style="margin-top:5px;display:flex;align-items:center;gap:10px"><div style="flex:1;display:flex;flex-direction:column;gap:3px"><div class="bar" style="height:9px;border-color:#8a6a2c"><i style="width:44%;background:${AC}"></i></div><div class="bar" style="height:9px;border-color:#3e5a80"><i style="width:31%;background:rgba(90,130,190,.75)"></i></div></div>
 <div style="display:flex;gap:6px"><div class="ib sm">${I('icon_about',20)}</div><div class="ib sm">${I('arcana',20)}</div><div class="ib sm">${I('icon_proficiency',26)}</div></div></div>
 <div style="margin-top:5px;font-size:12px">${I('icon_proficiency',12,'vertical-align:-2px')} <b style="color:#9fc0ea">Arcana proficiency 31%</b></div></div></div>`;
const stage=(h,s)=>`<div class="stage" style="height:${h}px;flex-shrink:0"><div class="ring" style="width:${h-22}px;height:${h-22}px;border:2px solid ${AC}"></div><div class="ring" style="width:${h-50}px;height:${h-50}px;border:1px dashed #cdb6ff;opacity:.7"></div>
 ${[0,1,2,3,4].map(i=>{const a=-Math.PI/2+i*Math.PI*.4,r=(h-22)/2;return `<img src="energy_ember.png" style="position:absolute;width:32px;height:32px;left:calc(50% + ${(Math.cos(a)*r-16).toFixed(0)}px);top:calc(50% + ${(Math.sin(a)*r-16).toFixed(0)}px)">`}).join('')}
 ${I('staff_ironwood',s,'position:relative;filter:drop-shadow(0 0 6px #cdb6ff) drop-shadow(0 0 14px #a98be8)')}
 <span style="position:absolute;top:8px;left:8px">${tag('WEAPON SLOT')}</span><span style="position:absolute;bottom:7px;right:10px;font-size:10px;font-weight:800;letter-spacing:1.5px;color:${GB}">◆ ENCHANTING</span></div>`;
const rows=(small)=>[1,2,3].map((q,i)=>{const r=i+1,on=r==2,lock=r==3;return `<div class="rk ${on?'on':''}" style="${lock?'opacity:.6':''}"><span class="num">${R[r]}</span><span style="font-size:${small?12:13}px"><b class="eff">${E.Weapon[4][i]}</b> ${small?'of attacks use no glyphs':'chance an attack uses no glyphs'}</span><span style="margin-left:auto">${r==1?tag('DONE','d'):on?tag('96 / 250 CASTS'):tag(I('lock',12)+'LV 90','d')}</span></div>`}).join('');
const styles=`<div style="display:flex;gap:6px">${[['magic','Staff','10% no glyphs'],['ranged','Bow','10% no arrow'],['melee','Sword','kills heal 4% HP']].map(s=>`<div class="box" style="flex:1;display:flex;align-items:center;gap:7px;padding:5px 7px">${I(s[0],22)}<div style="font-size:11px;line-height:1.3"><b>${s[1]}</b><br><span class="eff" style="font-weight:600">${s[2]}</span></div></div>`).join('')}</div>`;
const card=(phone)=>`<div class="bc fit" style="flex:1;padding:0;display:flex;flex-direction:column;min-width:0;box-shadow:0 0 18px rgba(169,139,232,.3)">${stage(phone?0:128,phone?0:72)}
 <div style="padding:10px 14px;display:flex;flex-direction:column;gap:${phone?7:8}px">
 <div style="display:flex;align-items:center;gap:10px"><b style="font-size:19px">Echo <span class="vio">I → II</span></b><span class="dim" style="font-size:11px">${phone?'weapon slot':'stays when you change weapon'}</span><span style="margin-left:auto">${tag('LV 55','d')}</span></div>
 ${rows(phone)}
 ${styles}
 ${timer('8.0s',114,55)}
 <div style="display:flex;align-items:center;gap:6px"><span class="dim" style="font-size:11px">a cast:</span>${need('scroll_2',1,'412')}${need('energy_ember',3,'1,284')}<span style="margin-left:auto;font-size:12px"><b>154 casts left</b>${phone?'':' <span class="dim">· 20m 32s</span>'}</span></div>
 ${phone?'':`<div style="display:flex;gap:8px"><span class="sbtn" style="flex:1;height:28px;font-size:12px">+ Queue</span><span class="sbtn" style="flex:1;height:28px;font-size:12px;border-color:#d9ad55;color:${GB}">Stop</span></div>`}</div></div>`;

/* 1: Arcana's page */
let page=chrome('arcana',['staff_ironwood','Arcana · Weapon: Echo II',AC,55],`${skillHead}
 ${grp('res_water','WELLS',['6 / 6','UNLOCKED'],0,100)}${grp('sp_alchemy','ALCHEMY',['7 / 7','UNLOCKED'],0,100)}
 ${grp('scroll_2','ENCHANTING',['9 / 30','RANKS'],1,30,'Enchant a slot, and whatever you wear there has it.')}
 <div style="display:flex;gap:18px;min-height:0"><div class="bc dim" style="padding:14px 22px;display:flex;align-items:center">${doll('Weapon',78,8,1)}</div>${card(0)}</div>`);
page=page.replace('GATHERING<i>','@@<i>').replace('PROCESSING<i>','GATHERING<i>').replace('@@<i>','PROCESSING<i>')
 .replace(/<div style="display:flex;align-items:center;gap:6px;margin-top:5px;font-size:12px"><img src="log_oak[\s\S]*?<\/b><\/div><div[\s\S]*?<\/b><\/div>/,[['scroll_2','Scrolls II','−96'],['energy_ember','Ember Energy','−288']].map(g=>`<div style="display:flex;align-items:center;gap:6px;margin-top:5px;font-size:12px">${I(g[0],18)}<span>${g[1]}</span><b style="margin-left:auto;color:#e0796f">${g[2]}</b></div>`).join(''));
S.push(page);

/* 2: the Gear window, with the enchants on it */
const active=Object.keys(E).filter(k=>E[k][3]);
S.push(`<div class="screen" style="height:720px;align-items:center;justify-content:center"><div class="bc fit" style="width:960px;padding:18px 24px 22px">
 <div style="display:flex;align-items:center;gap:14px;margin-bottom:16px"><div class="frame" style="width:44px;height:44px">${I('gear',36)}</div><div style="flex:1;height:2px;background:#8a6a2c"></div><span class="plank" style="height:34px;min-width:170px"><span style="font-size:18px">◆ GEAR ◆</span></span><div style="flex:1;height:2px;background:#8a6a2c"></div><div class="ib">${I('icon_close',18)}</div></div>
 <div style="display:flex;gap:28px">${doll('Body',88,12,0)}
 <div style="flex:1;display:flex;flex-direction:column;gap:12px">
  <div class="bc dim" style="padding:12px 14px;display:flex;gap:12px;align-items:center"><div class="well" style="width:52px;height:52px;border-color:${AC};background:radial-gradient(#3b2d63,#120f1c 75%)">${I('archmage_robe_top',44)}</div>
   <div style="flex:1"><b style="font-size:16px;color:#efe3cc">Archmage Robe Top</b><div class="dim" style="font-size:12px;margin-top:2px">Sorcery level 70</div><div style="font-size:12px;margin-top:4px"><b class="vio">◆ Warding II</b> <span class="eff">every 8th hit you take is absorbed</span></div></div><span class="sbtn" style="height:28px;padding:0 12px;font-size:11px">Enchant slot</span></div>
  ${sec('SLOT ENCHANTS','work on whatever you wear')}
  <div style="display:flex;flex-direction:column;gap:5px;margin-top:-6px">${active.map(k=>`<div class="box" style="display:flex;align-items:center;gap:10px;height:35px;padding:0 10px;font-size:12px;${k=='Body'?'border-color:#d9ad55':''}"><span class="lbl" style="width:58px">${k.toUpperCase()}</span><b class="vio" style="width:104px">${E[k][2]} ${R[E[k][3]]}</b><span class="eff" style="font-weight:600">${line(k)}</span><span style="margin-left:auto">${I('energy_'+EN[k],22)}</span></div>`).join('')}</div>
  <div class="dim" style="font-size:11px">Not enchanted yet: Cape, Amulet, Boots. Ammo and pockets can't be.</div></div></div></div></div>`);

/* 3: where the parts come from (a sheet for the owner, not a game screen) */
const row=(ic,n,lv,ins,out,t,xp)=>`<div class="box" style="padding:9px 11px;display:flex;flex-direction:column;gap:7px"><div style="display:flex;align-items:center;gap:10px"><div class="well" style="width:40px;height:40px">${I(ic,32)}</div><b style="font-size:14px;flex:1">${n}</b>${tag('LV '+lv,'d')}</div><div style="display:flex;align-items:center;gap:6px">${ins.map(i=>`<span class="need">${I(i[0],18)}${i[1]}</span>`).join('')}<span class="vio" style="font-weight:800">→</span><span class="need" style="background:#1a2a1a;border-color:#3f6a3a;color:#a8dc8c">${out}</span><span class="dim" style="margin-left:auto;font-size:11px">${t} · +${xp} xp</span></div></div>`;
const col=(ic,c,n,sub,body,w=1)=>`<div class="bc" style="flex:${w} 1 0;padding:16px 16px 18px;display:flex;flex-direction:column;gap:10px"><div style="display:flex;align-items:center;gap:12px"><div class="frame" style="width:48px;height:48px;border-color:${c}">${I(ic,40)}</div><div><div style="font-size:19px;font-weight:800">${n}</div><div class="dim" style="font-size:12px">${sub}</div></div></div>${body}</div>`;
const join=t=>`<div style="width:46px;flex-shrink:0;display:flex;align-items:center;justify-content:center;font-size:28px;color:${GB};font-weight:800">${t}</div>`;
const FROM=[['vital','Troll, Cave Hound, Wyvern'],['ember','Stone Golem, Elder Drake'],['shade','Skeleton, Wraith'],['astral','Rift Stalker, Astral Titan']];
S.push(`<div class="sheet">${kick('WHAT AN ENCHANT IS MADE OF')}<div style="display:flex">
 ${col('divination','#4fb3ae','Divination','new skill: draws the four energies from wisps',`<div style="display:grid;grid-template-columns:44px 74px 1fr 1fr;gap:5px 10px;align-items:center;font-size:12px"><span></span><span class="lbl">ENERGY</span><span class="lbl">ENCHANTS</span><span class="lbl">MONSTERS WITH SOME</span>
 ${FROM.map(([k,m])=>`<div class="well" style="width:44px;height:44px">${I('energy_'+k,32)}</div><b style="font-size:14px">${cap(k)}</b><span>${k=='astral'?'rank III of any slot':Object.keys(EN).filter(s=>EN[s]==k).join(', ')}</span><span class="dim">${m}</span>`).join('')}</div>
 <div class="box" style="padding:10px 12px;display:flex;align-items:center;gap:12px;margin-top:auto"><div class="well" style="width:40px;height:40px">${I('magic',32)}</div><div style="font-size:13px;line-height:1.45"><b>Sorcery</b><br><span class="eff">kills with a staff drop 50% more energy</span></div></div>`,1.3)}
 ${join('+')}
 ${col('inscription',COL.inscription,'Inscription','writes the scrolls',row('scroll_1','Enchanting Scroll I',18,[['parchment',1],['glyph_fire',2]],'1 scroll','3.5s',20)+row('scroll_2','Enchanting Scroll II',52,[['parchment',1],['glyph_smoke',2]],'1 scroll','4.0s',52)+row('scroll_3','Enchanting Scroll III',92,[['parchment',1],['glyph_soul',2]],'1 scroll','5.5s',124))}
 ${join('→')}
 ${col('arcana',AC,'Arcana','enchants, and gives some back',row('scroll_2','Enchant Weapon, rank II',55,[['scroll_2',1],['energy_ember',3]],'1 of 250 casts','8.0s',114)+row('energy_shade','Turn Energy',30,[['energy_ember',3]],'1 of another energy','4.5s',38)+row('living_ink','Living Ink (well)',35,[['glyph_dust',1]],'Inscription 10% faster','4.4s',46))}</div>
 <div class="bc dim" style="padding:14px 18px"><div style="display:grid;grid-template-columns:90px 110px 150px 400px 1fr;row-gap:7px;font-size:13px;align-items:center"><span class="lbl">RANK</span><span class="lbl">ARCANA</span><span class="lbl">CASTS PER SLOT</span><span class="lbl">USES PER SLOT</span><span class="lbl">DIVINATION TIME, PER SLOT</span>
 ${[['I',20,100,'100 scrolls + 300 energy','about 30m'],['II',55,250,'250 scrolls + 750 energy','about 45m'],['III',90,500,'500 scrolls + 1,500 energy + 500 Astral','about 2h 20m']].map(r=>`<b class="vio" style="font-size:15px">${r[0]}</b><b style="color:#efe3cc">LV ${r[1]}</b><b style="color:#efe3cc">${r[2]}</b><span>${r[3]}</span><span>${r[4]}</span>`).join('')}</div></div></div>`);

/* 4: portrait */
S.push(`<div class="phone"><div style="height:52px;flex-shrink:0;display:flex;align-items:center;gap:10px;padding:0 10px;background:#1c1815;border-bottom:1px solid #d9ad55"><div class="well" style="width:34px;height:34px">${I('staff_ironwood',30)}</div><div style="flex:1"><b style="font-size:13px">Arcana · Weapon: Echo II</b><div class="bar" style="height:6px;margin-top:4px"><i style="width:55%;background:${AC}"></i></div></div><span class="sbtn">Stop</span></div>
 <div class="fit" style="flex:1;min-height:0;overflow:hidden;padding:10px;display:flex;flex-direction:column;gap:9px"><div class="bc dim" style="display:flex;align-items:center;gap:10px;padding:7px 12px;flex-shrink:0">${I('chevron_down',10)}<div class="frame" style="width:32px;height:32px;border-width:1px">${I('scroll_2',28)}</div><span style="font-size:14px;font-weight:800;letter-spacing:2px;color:${GB};white-space:nowrap">◆ ENCHANTING ◆</span><span style="margin-left:auto">${tag('9 / 30','d')}</span></div>
 <div class="bc dim" style="padding:12px 0;flex-shrink:0">${doll('Weapon',74,7,1)}</div>${card(1).replace(/<div class="stage"[\s\S]*?ENCHANTING<\/span><\/div>/,'')}</div></div>`);

document.getElementById('out').innerHTML=S.map((s,i)=>`<div id="s${i}">${fix(s)}</div>`).join('');
