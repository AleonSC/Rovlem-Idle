const A='../../Assets/Resources/Art/',im=(p,c='')=>`<img class="${c}" src="${A+p}.png">`;
const X=c=>`<div class="${c}">${im('Ui/icon_close')}</div>`;
const T=[['Skills/wiki','All','#5b3a22'],['Skills/bank','Items','#7a5a24'],['Skills/statistics','Skills','#41602f'],['Nodes/rock_copper','Nodes','#855'],['Skills/combat','Monsters','#7a2f27'],['Pets/pet_arcana','Pets','#5b4279'],['Skills/gear','Upgrades','#2f5670'],['Skills/questing','Quests','#80602a'],['Skills/achievements','Topics','#4a4a46']];
const tb=`<div class="bt">${T.map((t,i)=>`<div class="${i==1?'on':''}" style="background:${t[2]}">${im(t[0])}${t[1]}</div>`).join('')}</div>`;
const L=[['ore_copper','Copper Ore','Resource'],['ore_tin','Tin Ore','Resource'],['ore_iron','Iron Ore','Resource'],['ore_silver','Silver Ore','Resource'],['ore_titanium','Titanium Ore','Resource'],['ore_gold','Gold Ore','Resource'],['ore_duskite','Duskite Ore','Resource'],['ore_starsteel','Starsteel Ore','Resource']];
const left=`<div class="fd">${im('Skills/wiki')}ore</div><div class="h">ITEMS<small>${L.length} found</small><i></i></div>${L.map((r,i)=>`<div class="r1 ${i?'':'on'}">${im('Items/'+r[0])}${r[1]}<i></i><s>${r[2]}</s></div>`).join('')}`;
const src=(ic,n,v,go,h)=>`<div class="bl ${h?'hov':''}">${im(ic)}<b>${n}</b><span>${v}</span>${go?'<em>GO</em>':im('Ui/chevron_right','c')}</div>`;
const right=ph=>`<div class="pc" style="background-image:url(${A}Backdrops/mining.png)">${im('Items/ore_copper')}</div><div class="nm0">Copper Ore</div><div class="kd">Resource · Mining</div><div class="fla">Heavy, orange and everywhere.</div>
<div class="h">WHERE TO GET IT<i></i></div>${src('Nodes/rock_copper','Mining: Copper Rock','Lv 1 · 100% · 2.9s',1,1)}${src('Nodes/rock_copper_seam','Mining: Copper Hills Seam','Lv 15 · 2x · 4.0s',1)}
<div class="h">USED FOR<i></i></div>${src('Items/bar_bronze','Smithing: Bronze Bar','1 each · Lv 1')}${ph?'':src('Skills/questing','Quest: First Day','hand in 5')}`;
const wiki=ph=>`<div class="fr"><div class="bk">${ph?'':`<div class="lf">${left}</div>`}<div class="lf r">${right(ph)}</div></div>${tb}<div class="tt">${plank('WIKI',1)}</div>${X('xb')}</div>`;
const setw=ph=>`<div class="setc">${page('Graphics',graphics(ph)).replace(/<div class="x">[^]*?<\/div>/,(ph?'':'<div class="srch">Search settings…</div>')+X('xs')).replace('<div class="st-tabs">',(ph?'<div class="srch">Search settings…</div>':'')+'<div class="st-tabs">')}</div>`;
const desk=b=>`<div class="desk"><div class="layer">${b}</div></div>`;
const phn=b=>`<div class="phn"><div class="tb0"></div><div class="layer">${b}</div><div class="nv"><span>SKILLS</span><span>COMBAT</span><span>BANK</span><span>SHOP</span><span>MORE</span></div></div>`;
document.getElementById('pw').innerHTML=`<div id="w0">${desk(wiki(0))}</div><div id="w1">${desk(setw(0))}</div><div id="w2"><div class="phs">${phn(wiki(1))}${phn(setw(1))}</div></div>`;
