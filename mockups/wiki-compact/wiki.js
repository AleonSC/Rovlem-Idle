const ITEMS=[['log_normal','Logs','Resource'],['log_oak','Oak Logs','Resource'],['log_willow','Willow Logs','Resource'],['log_maple','Maple Logs','Resource'],['log_yew','Yew Logs','Resource'],['log_ironwood','Ironwood Logs','Resource'],['log_elderwood','Elderwood Logs','Resource'],['bird_nest','Bird Nest','Misc'],['wish_orb_1','1-Star Pocket Lint Orb','Misc'],['wish_orb_2','2-Star Mild Wish Orb','Misc'],['ore_copper','Copper Ore','Resource'],['ore_tin','Tin Ore','Resource'],['rock_copper','Copper Rock','Mining node','NODE',1],['rock_tin','Tin Rock','Mining node','NODE'],['rock_iron','Iron Rock','Mining node','NODE'],['lockpick_copper','Copper Lockpick','Tool'],['bar_bronze','Bronze Bar','Bar'],['bar_iron','Iron Bar','Bar'],['mining','Mining','Skill','SKILL'],['woodcutting','Woodcutting','Skill','SKILL'],['plank_wood','Plank','Resource'],];
const res=r=>`<div class="res ${r[4]?'sel':''}"><div class="well">${I(r[0],26)}</div><div class="t"><div>${r[1]}</div><div>${r[2]}</div></div>${tag(r[3]||'ITEM','d')}</div>`;
const chips=`<div class="chips">${[['Everything','1464',1],['Items','812'],['Skills','24'],['Nodes','318'],['Monsters','96'],['Pets','31'],['Upgrades','183']].map(c=>`<span class="chip ${c[2]?'selected':''}">${c[0]} <small>${c[1]}</small></span>`).join('')}</div>`;
const whead=`<div class="whead"><div class="frame">${I('wiki',34)}</div><span class="plank"><span>WIKI</span></span><div class="wsearch">${I('wiki',18)}<span>Try: copper, goblin, pets…</span><span class="btn">Clear</span></div></div>`;
const st=(ic,l,v,b,up)=>`<div class="st"><div class="l">${ic?I(ic,12):''}${l}</div><div class="v">${v}</div><div class="b ${up?'up':''}">${b}</div></div>`;
const tags=`<div style="display:flex;gap:6px;flex-wrap:wrap">${tag(I('mining',12)+'Mining')}${tag('Lv 1','d')}${tag(I('icon_xp',12)+'4 xp','d')}${tag(I('icon_proficiency',12)+'6 prof','d')}</div>`;
const gives=`<div class="give"><div class="well">${I('ore_copper',24)}</div><span>1 × <span class="lk">Copper Ore</span></span><span class="p">100%</span>${I('chevron_right',10,'margin-left:2px')}</div>`;
const pghead=(w)=>`<div style="display:flex;gap:12px;align-items:center"><div class="frame" style="width:${w}px;height:${w}px">${I('rock_copper',w-12)}</div><div><h1>Copper Rock</h1><div class="sub">Mining node · level 1</div></div></div>`;

// A: results grid + compact page card
S.push(chrome('wiki',null,`${whead}${chips}
<div style="flex:1;display:flex;gap:16px;min-height:0">
 <div style="flex:1;display:flex;flex-direction:column;min-width:0">${sec('RESULTS','Everything · 1464')}
  <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px;align-content:start">${ITEMS.map(res).join('')}</div></div>
 <div class="bc pg" style="width:340px;align-self:flex-start;display:flex;flex-direction:column;gap:10px;flex-shrink:0">
  <div class="close">${I('icon_close',12)}</div>
  ${pghead(56)}${tags}
  <p>A Mining node. Every action gives XP and proficiency for this node.</p>
  ${rule}
  <div class="stats" style="grid-template-columns:1fr 1fr 1fr">${st('icon_time','TIME','2.0s','base 2.0s')}${st('','EXTRA','3.6%','base 0% ▲',1)}${st('icon_success','DONE','66','times')}</div>
  ${sec('GIVES')}${gives}
  ${sec('SEE ALSO')}<div style="display:flex;gap:6px;flex-wrap:wrap">${tag(I('rock_tin',12)+'Tin Rock','d')}${tag(I('rock_iron',12)+'Iron Rock','d')}${tag(I('bar_bronze',12)+'Bronze Bar','d')}</div>
 </div></div>`,'<b>A · Grid + card.</b> Results fill the width as a 3-column grid; the page is a slim 340px card that is only as tall as its content.'));

// B: list + short page + related tiles
const rel=(ic,n,s)=>`<div class="res"><div class="well">${I(ic,26)}</div><div class="t"><div>${n}</div><div>${s}</div></div></div>`;
S.push(chrome('wiki',null,`${whead}${chips}
<div style="flex:1;display:flex;gap:18px;min-height:0">
 <div style="width:300px;display:flex;flex-direction:column;gap:5px;flex-shrink:0">${sec('RESULTS','1464')}${ITEMS.slice(0,13).map(res).join('')}</div>
 <div style="flex:1;display:flex;flex-direction:column;gap:14px;min-width:0">
  <div class="bc pg" style="display:flex;gap:18px">
   <div class="close">${I('icon_close',12)}</div>
   <div style="width:250px;display:flex;flex-direction:column;gap:10px;flex-shrink:0">${pghead(64)}${tags}<p>A Mining node. Every action gives XP and proficiency for this node.</p></div>
   <div class="vsplit"></div>
   <div style="flex:1;display:flex;flex-direction:column;gap:8px;padding-right:24px">${sec('OVERVIEW')}
    <div class="stats" style="grid-template-columns:1fr 1fr 1fr">${st('icon_time','ACTION TIME','2.0s','base 2.0s')}${st('','EXTRA RESOURCE','3.6%','base 0% ▲',1)}${st('icon_success','TIMES DONE','66','')}</div>
    ${sec('GIVES')}${gives}</div>
  </div>
  <div>${sec('MORE MINING NODES')}<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px">${rel('rock_tin','Tin Rock','Lv 1')}${rel('rock_iron','Iron Rock','Lv 15')}${rel('rock_copper','Copper Seam','Lv 20')}${rel('mining','Mining','Skill')}</div></div>
  <div>${sec('COPPER ORE IS USED IN')}<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:6px">${rel('bar_bronze','Bronze Bar','Smithing 1')}${rel('lockpick_copper','Copper Lockpick','Smithing 4')}</div></div>
 </div></div>`,'<b>B · Short page + links.</b> The page is a short wide card (summary | numbers); the space below shows related pages to click through.'));
