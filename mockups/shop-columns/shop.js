/* Shop · Upgrades with the groups as open columns (desktop / landscape only; phone portrait keeps today's stacked folds). */
const ACT=['log_oak','Woodcutting · Oak Tree','#79a85a',62];
const G='#d9ad55',GB='#f3cd75',RED='#ff7a6e',OK='#79a85a';
const shopTabs=`<div style="display:flex;gap:10px;flex-shrink:0">${[['shop','Upgrades','','3 NEW',1],['coins','Sell items','Bank worth 48.2Kg','',0]].map(t=>`<div class="${t[4]?'bc':'box'}" style="flex:1;display:flex;align-items:center;gap:10px;padding:8px 14px;${t[4]?'background:#312922':''}">${I(t[0],28)}<div><b style="font-size:15px;${t[4]?'color:'+GB:''}">${t[1]}</b>${t[2]?`<div class="dim" style="font-size:11px">${t[2]}</div>`:''}</div>${t[3]?`<span style="margin-left:auto">${tag(t[3])}</span>`:''}</div>`).join('')}</div>`;
const chips=`<div style="display:flex;gap:6px;flex-shrink:0">${['woodcutting','mining','fishing','foraging','thieving','sailing','cartography','farming','smithing','cooking','crafting'].map((s,i)=>`<div class="box" style="display:flex;align-items:center;gap:6px;padding:4px 10px 4px 6px;${i==0?'border-color:'+G+';background:#312922':''}">${I(s,20)}<span style="font-size:12px;font-weight:700;${i==0?'color:'+GB:''}">${s[0].toUpperCase()+s.slice(1)}</span>${i<2?'<span class="dia" style="background:#c2483f;width:6px;height:6px"></span>':''}</div>`).join('')}</div>`;
const head0=head('shop','Shop','Sell your goods, then spend the coins on faster skills.',coinBox('48,210'));
/* column head: gold caps + dim note + fading rule, open (no caret) */
const colHead=(t,n,cnt)=>`<div style="flex-shrink:0;padding:0 2px 8px;border-bottom:1px solid #8a6a2c;margin-bottom:10px;display:flex;align-items:baseline;gap:8px"><span class="dia" style="width:6px;height:6px;align-self:center"></span><span style="font-size:13px;font-weight:800;letter-spacing:2px;color:${G};white-space:nowrap">${t}</span><span class="dim" style="font-size:11px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0">${n}</span>${cnt?`<span style="margin-left:auto">${tag(cnt)}</span>`:''}</div>`;
const btnBuy=(t,ok)=>ok?ribS(t,112):`<span class="sbtn" style="height:26px;width:94px;color:#a8977e">${t}</span>`;
/* one offer as a compact row: icon well, name, effect, material, action */
const row=(ic,n,eff,o={})=>`<div style="display:flex;align-items:center;gap:10px;padding:7px 0;border-top:1px solid #3e342b;${o.dim?'opacity:.55':''}">
 <div class="well" style="width:40px;height:40px">${I(ic,32)}${o.nw?`<span class="dia" style="position:absolute;top:-3px;right:-3px;background:#c2483f;width:7px;height:7px"></span>`:''}</div>
 <div style="flex:1;min-width:0"><b style="font-size:13px">${n}</b><div class="dim" style="font-size:11px">${eff}</div>${o.mat?`<div style="font-size:11px;display:flex;align-items:center;gap:4px;margin-top:2px">${I(o.mat[0],14)}<span style="color:${o.mat[2]?OK:RED};font-weight:700">${o.mat[1]}</span></div>`:''}</div>
 <div style="flex-shrink:0;display:flex;flex-direction:column;align-items:flex-end;gap:3px">${o.owned?tag('OWNED','d'):o.lv?`<span style="display:flex;align-items:center;gap:4px;font-size:11px;color:${RED};font-weight:700">${I('lock',12)}Lv ${o.lv}</span>`:btnBuy(o.buy,o.ok)}</div></div>`;
/* a section card inside a column (Tools, Know-how...) */
const card=(ic,t,hint,prog,body,extra='')=>`<div class="bc dim" style="padding:10px 12px 4px;flex-shrink:0"><div style="display:flex;align-items:center;gap:8px;margin-bottom:6px">${I(ic,22)}<b style="font-size:14px">${t}</b><span style="margin-left:auto;font-size:12px;font-weight:700;color:${GB}">${prog}</span></div>${hint?`<div class="dim" style="font-size:11px;margin:-2px 0 6px">${hint}</div>`:''}${extra}${body}</div>`;
const speed=`<div style="display:flex;align-items:center;gap:10px;padding:8px 10px;margin-bottom:6px;background:#0d0b09;border:1px solid #3e342b"><div class="frame" style="width:34px;height:34px;border-color:#79a85a;border-width:1px">${I('woodcutting',28)}</div><div><b style="font-size:14px">Woodcutting speed <span style="color:${GB}">×1.62</span></b><div class="dim" style="font-size:11px">1 tool (+10%) · Know-how 8 (+40%) · Lumberjack +5% xp</div></div></div>`;
const colUp=`${colHead('SKILL UPGRADES','Make you better at Woodcutting','1 NEW')}
 ${card('woodcutting_tool_iron','Tools','+10% speed each, all stack','1 / 5',
   row('woodcutting_tool_bronze','Bronze Axe','+10% speed',{owned:1})+
   row('woodcutting_tool_iron','Iron Axe','+10% speed',{nw:1,mat:['bar_iron','120 / 100 Iron bars',1],buy:'BUY 2.5Kg',ok:1})+
   row('woodcutting_tool_steel','Steel Axe','+10% speed',{mat:['bar_steel','30 / 200 Steel bars',0],buy:'10Kg'})+
   row('woodcutting_tool_duskite','Duskite Axe','+10% speed',{lv:60,dim:1})+
   row('woodcutting_tool_starsteel','Starsteel Axe','+10% speed',{lv:80,dim:1}))}
 ${card('knowhow','Know-how','','Lv 8 / 20',row('knowhow','Woodcutting Know-how','Lv 8 → 9 · +5% speed',{buy:'BUY 5.5Kg',ok:1}),speed)}`;
const colCrew=`${colHead('CREW','People who work Woodcutting for you')}
 ${card('worker2','Workers','Each works as fast as you','0 / 4',
   row('worker2','Second woodcutter','2× logs · no XP',{buy:'50Kg'})+
   row('worker3','Third woodcutter','3× logs',{lv:70,dim:1})+
   row('worker4','Fourth woodcutter','4× logs',{lv:80,dim:1})+
   row('worker5','Fifth woodcutter','5× logs',{lv:90,dim:1}))}
 ${card('foreman','Foreman','Gathers while you\'re elsewhere','',row('foreman','Hire a foreman','Chops your last tree when you switch skill',{lv:75,dim:1}))}
 ${card('worker2','Overtime','Pay your workers to go faster','',row('worker2','Overtime · 1h','Workers +50% speed',{lv:0,buy:'No workers'}))}`;
const colGear=`${colHead('GEAR','Clothing worn for Woodcutting','1 NEW')}
 ${card('outfit_woodcutting','Lumberjack Outfit','+5% Woodcutting XP while worn','',row('outfit_woodcutting','Lumberjack Outfit','Fills the body, legs and feet',{nw:1,buy:'BUY 25Kg',ok:1}))}
 ${card('gloves_woodcutting','Lumberjack\'s Gloves','5% chance of a bird\'s nest','',row('gloves_woodcutting','Lumberjack\'s Gloves','Worn in the gloves slot',{lv:99,dim:1}))}`;
const cols=(w)=>`<div style="flex:1;min-height:0;display:flex;gap:16px">${[[colUp,w[0]],[colCrew,w[1]],[colGear,w[2]]].map(c=>`<div style="flex:${c[1]};min-width:0;display:flex;flex-direction:column;gap:10px;overflow:hidden">${c[0]}</div>`).join('')}</div>`;
S.push(chrome('shop',ACT,`${head0}${shopTabs}${chips}${cols([1,1,1])}`));

/* Variant B: columns of tiles (today's tiles, 2 per row) — headers as columns, cards open */
const tile=(ic,n,eff,o={})=>`<div class="box" style="flex:1 1 0;min-width:0;padding:8px;display:flex;flex-direction:column;gap:4px;align-items:center;position:relative;${o.dim?'opacity:.55':''}">${o.nw?`<span class="tag" style="position:absolute;top:-8px;right:-6px;font-size:9px;padding:0 4px">NEW</span>`:''}<div class="well" style="width:52px;height:52px">${I(ic,40)}${o.lv?`<span class="tag" style="position:absolute;top:-8px;left:-8px;border-color:#c2483f;color:${RED};font-size:9px;padding:0 4px">LV ${o.lv}</span>`:''}</div><b style="font-size:12px;text-align:center">${n}</b><div class="dim" style="font-size:10px;text-align:center">${eff}</div>${o.mat?`<div style="font-size:10px;display:flex;align-items:center;gap:3px">${I(o.mat[0],14)}<span style="color:${o.mat[2]?OK:RED};font-weight:700">${o.mat[1]}</span></div>`:''}<div style="margin-top:auto;padding-top:2px">${o.owned?tag('OWNED','d'):o.lv?`<span class="dim" style="font-size:10px">Needs Lv ${o.lv}</span>`:btnBuy(o.buy,o.ok)}</div></div>`;
const grid=(...t)=>{let r='<div style="height:6px"></div>';for(let i=0;i<t.length;i+=2)r+=`<div style="display:flex;gap:8px;margin-bottom:8px">${t[i]}${t[i+1]||'<div style="flex:1 1 0"></div>'}</div>`;return r;};
const bUp=`${colHead('SKILL UPGRADES','Make you better at Woodcutting','1 NEW')}
 ${card('woodcutting_tool_iron','Tools','','1 / 5',grid(tile('woodcutting_tool_bronze','Bronze Axe','+10% speed',{owned:1}),tile('woodcutting_tool_iron','Iron Axe','+10% speed',{nw:1,mat:['bar_iron','120/100',1],buy:'BUY 2.5Kg',ok:1}),tile('woodcutting_tool_steel','Steel Axe','+10% speed',{mat:['bar_steel','30/200',0],buy:'10Kg'}),tile('woodcutting_tool_duskite','Duskite Axe','+10% speed',{lv:60,dim:1})))}
 ${card('knowhow','Know-how','','Lv 8 / 20',grid(tile('knowhow','Know-how','Lv 8 → 9 · +5% speed',{buy:'BUY 5.5Kg',ok:1}),`<div style="flex:1 1 0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;background:#0d0b09;border:1px solid #3e342b;padding:8px;text-align:center"><span class="lbl">WOODCUTTING SPEED</span><b style="font-size:22px;color:${GB}">×1.62</b><span class="dim" style="font-size:10px">1 tool · Know-how 8</span></div>`))}`;
const bCrew=`${colHead('CREW','People who work Woodcutting for you')}
 ${card('worker2','Workers','','0 / 4',grid(tile('worker2','Second woodcutter','2× logs',{buy:'50Kg'}),tile('worker3','Third woodcutter','3× logs',{lv:70,dim:1})))}
 ${card('foreman','Foreman & overtime','','',grid(tile('foreman','Foreman','Gathers while away',{lv:75,dim:1}),tile('worker2','Overtime · 1h','Workers +50% speed',{buy:'No workers'})))}`;
const bGear=`${colHead('GEAR','Clothing worn for Woodcutting','1 NEW')}
 ${card('outfit_woodcutting','Outfit & gloves','','',grid(tile('outfit_woodcutting','Lumberjack Outfit','+5% XP while worn',{nw:1,buy:'BUY 25Kg',ok:1}),tile('gloves_woodcutting','Lumberjack\'s Gloves','5% bird\'s nest',{lv:99,dim:1})))}`;
S.push(chrome('shop',ACT,`${head0}${shopTabs}${chips}<div style="flex:1;min-height:0;display:flex;gap:16px">${[[bUp,1.15],[bCrew,1],[bGear,.85]].map(c=>`<div style="flex:${c[1]};min-width:0;display:flex;flex-direction:column;gap:10px;overflow:hidden">${c[0]}</div>`).join('')}</div>`));
