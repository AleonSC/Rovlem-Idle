/* Bank · Skilling tab: every skilling outfit, skill gloves and skilling jewellery, owned or not. */
const G='#d9ad55',GB='#f3cd75',GD='#8a6a2c',DIM='#a8977e';
const ACT=['log_oak','Woodcutting · Oak Tree','#79a85a',62];
const GEM={amethyst:['woodcutting','fletching','devotion'],sapphire:['fishing','cooking','sailing','cartography'],emerald:['foraging','farming','herblore','husbandry'],ruby:['mining','smithing'],diamond:['crafting','inscription','thieving']};
const LV_GEM={amethyst:[20,45],sapphire:[35,60],emerald:[50,70],ruby:[65,80],diamond:[80,90]};
const gemOf=s=>Object.keys(GEM).find(g=>GEM[g].includes(s));
const up=s=>s[0].toUpperCase()+s.slice(1);
const OUT={woodcutting:'Lumberjack',mining:'Prospector',fishing:'Angler',foraging:'Forager',thieving:'Rogue',sailing:'Sailor',smithing:'Blacksmith',cooking:'Chef',crafting:'Artisan',fletching:'Fletcher',inscription:'Scribe',farming:'Farmer',cartography:'Explorer',devotion:'Acolyte',herblore:'Herbalist',husbandry:'Herdsman'};
const GATH=[['woodcutting',99],['mining',72],['fishing',99],['foraging',45],['farming',40],['husbandry',25],['sailing',30],['thieving',38],['cartography',22]];
const PROC=[['smithing',64],['cooking',58],['crafting',71],['fletching',33],['inscription',28],['herblore',19],['devotion',15]];
const OWN=new Set(['outfit_woodcutting','outfit_mining','outfit_fishing','outfit_foraging','outfit_smithing','outfit_cooking','outfit_crafting','gloves_woodcutting','gloves_fishing',
 'gold_amethyst_band','silver_amethyst_pendant','silver_sapphire_band','silver_sapphire_pendant','silver_emerald_band','silver_ruby_band','silver_ruby_pendant']);
const WORN={outfit_woodcutting:'woodcutting',gloves_woodcutting:'woodcutting',gold_amethyst_band:'woodcutting',outfit_fishing:'fishing',gloves_fishing:'fishing',silver_sapphire_band:'fishing'};
const crafting=71;

/* status icon top-right of a tile, as on bank tiles (the set's icon for worn/held gear) */
const stat=ic=>`<span style="position:absolute;top:2px;right:2px;width:16px;height:16px;background:#0d0b09;border:1px solid ${GD};display:flex;align-items:center;justify-content:center"><img src="${ic}.png" style="width:11px;height:11px"></span>`;
/* one slot: owned = the item; missing = a dashed ghost of the slot with what it takes */
function slot(id,ghost,need,w,sel){
 const own=OWN.has(id);
 if(own) return `<div class="well" style="width:${w}px;height:${w}px;border-color:${sel?GB:'#3e342b'};background:${sel?'#312922':'#191511'};${sel?'box-shadow:0 0 10px rgba(243,205,117,.35)':''}">${I(id,w*.7)}${WORN[id]?stat(WORN[id]):''}</div>`;
 return `<div class="well" style="width:${w}px;height:${w}px;border:1px dashed ${sel?GB:'#5a4b3c'};background:#120f0c">${I(ghost,w*.55,'opacity:.22')}<span style="position:absolute;left:0;right:0;bottom:1px;text-align:center;font-size:9px;font-weight:700;color:${need[1]?'#a8977e':GB};display:flex;align-items:center;justify-content:center;gap:2px">${need[1]?'<img src="lock.png" style="width:8px;height:8px">':''}${need[0]}</span></div>`;
}
const bestJ=(g,kind)=>['gold','silver'].map(m=>`${m}_${g}_${kind}`).find(id=>OWN.has(id))||`silver_${g}_${kind}`;
function jNeed(g){const l=LV_GEM[g][0];return [crafting>=l?'Craft':'Craft '+l,crafting<l];}
function row(s,lv,selId){
 const g=gemOf(s),band=bestJ(g,'band'),pend=bestJ(g,'pendant');
 const done=[`outfit_${s}`,`gloves_${s}`,band,pend].filter(x=>OWN.has(x)).length;
 return `<div style="display:flex;align-items:center;gap:6px;padding:5px 8px;border-top:1px solid #3e342b;${WORN['outfit_'+s]?'background:#211b16':''}">
  <div class="tile" style="width:30px;height:30px;border:1px solid #3e342b;background:#26201b;display:flex;align-items:center;justify-content:center">${I(s,24)}</div>
  <div style="width:96px"><div style="font-size:12px;font-weight:700">${up(s)}</div><div style="font-size:10px;color:${DIM}">LV <b style="color:${G}">${lv}</b> · ${done}/4</div></div>
  ${slot('outfit_'+s,'slot_body',['25K',false],46,selId=='outfit_'+s)}
  ${slot('gloves_'+s,'slot_gloves',[lv>=99?'2M':'99',lv<99],46,selId=='gloves_'+s)}
  ${slot(band,'slot_ring',jNeed(g),46,selId==band)}
  ${slot(pend,'slot_amulet',jNeed(g),46,selId==pend)}</div>`;
}
const colHead=(t,n)=>`<div style="display:flex;align-items:center;gap:6px;padding:0 8px 6px"><span class="dia" style="width:6px;height:6px"></span><span style="font-size:11px;font-weight:800;letter-spacing:2px;color:${G};width:124px">${t}</span>${['OUTFIT','GLOVES','BAND','PENDANT'].map(h=>`<span style="width:46px;text-align:center;font-size:9px;font-weight:700;letter-spacing:1px;color:${DIM}">${h}</span>`).join('')}</div>`;

const bankHead=`<div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:52px;height:52px">${I('bank',40)}</div><span style="font-size:28px;font-weight:800">Bank</span></div>`;
const tabs=`<div style="display:flex;gap:6px;align-items:flex-end;border-bottom:2px solid ${GD}">${[['','All','2,410'],['outfit_woodcutting','Skilling','16/52',1],['log_oak','Logs','2'],['coins','Loot','11']].map(t=>`<div style="display:flex;align-items:center;gap:6px;padding:6px 14px;font-size:12px;font-weight:700;letter-spacing:1.5px;${t[3]?'background:#312922;border:1px solid '+G+';border-bottom:0;color:'+GB:'border:1px solid #3e342b;border-bottom:0;color:'+DIM}">${t[0]?I(t[0],18):''}${t[1].toUpperCase()} ${tag(t[2],t[3]?'':'d')}</div>`).join('')}<div style="padding:6px 12px;border:1px solid #3e342b;border-bottom:0;color:${G};font-weight:800">+</div><span style="margin-left:auto;margin-bottom:6px;font-size:11px;color:${DIM}">Built-in tab: can't be renamed or deleted</span></div>`;
const filters=(sel)=>`<div style="display:flex;align-items:center;gap:8px"><span style="font-size:11px;color:${DIM}">Show</span>${['All','Owned','Missing'].map((t,i)=>chip(t,i==sel)).join('')}<span style="width:14px"></span><span style="font-size:11px;color:${DIM}">Skills</span>${['All','Gathering','Processing'].map((t,i)=>chip(t,i==0)).join('')}</div>`;

/* detail card: the item card, as in the bank, with a foot strip of collection counts */
function detail(o){
 return `<div class="bc" style="width:330px;flex-shrink:0;align-self:stretch;padding:22px 18px 0;display:flex;flex-direction:column;align-items:center;gap:9px">
  <div class="ib" style="position:absolute;top:12px;right:12px;width:36px;height:36px">${I('wiki',22)}</div>
  <div class="frame" style="width:88px;height:88px;${o.own?'':'border-style:dashed;border-color:'+GD}">${I(o.id,72,o.own?'':'opacity:.3;filter:grayscale(1)')}<span class="ft">${o.own?tag('×1'):tag('NOT OWNED','d')}</span></div>
  ${kick(o.kind)}<div style="font-size:21px;font-weight:800">${o.name}</div>
  <div style="display:flex;gap:6px;flex-wrap:wrap;justify-content:center">${o.tags.map(t=>tag(t,'d')).join('')}</div>
  <div style="font-size:12px;color:${DIM};text-align:center;line-height:1.45">${o.desc}</div>
  <div style="align-self:stretch">${rule}</div>
  ${o.body}
  <div style="margin-top:auto"></div>
  <div style="align-self:stretch;margin-left:-18px;margin-right:-18px;display:flex;border-top:1px solid ${GD}">${[['OUTFITS','7/16'],['GLOVES','2/16'],['JEWELLERY','7/20']].map((s,i)=>`<div style="flex:1;text-align:center;padding:8px 0;${i?'border-left:1px solid #3e342b':''}"><div style="font-size:10px;letter-spacing:1.5px;color:${DIM};font-weight:700">${s[0]}</div><div style="font-size:15px;font-weight:700">${s[1]}</div></div>`).join('')}</div></div>`;
}
const ownedBody=`<div style="align-self:stretch;display:flex;align-items:center;justify-content:center;gap:6px"><span style="font-size:11px;color:${DIM};margin-right:4px">Set</span><div style="width:200px;height:28px;display:flex;align-items:center;gap:8px;padding:0 10px;background:#0d0b09;border:1px solid ${G};font-size:12px;font-weight:700;color:${GB}">${I('mining',16)}Mining<img src="chevron_down.png" style="width:10px;height:10px;margin-left:auto"></div></div>
 <div style="align-self:stretch;display:flex;align-items:center;justify-content:center;gap:6px"><span style="font-size:11px;color:${DIM};margin-right:4px">Loadout</span>${chip('1',true)}${chip('2')}${chip('3')}</div>
 <div style="margin-top:4px">${ribbon('EQUIP',220)}</div>`;
const missingBody=`<div style="align-self:stretch;display:flex;flex-direction:column;gap:6px;font-size:12px">${[['shop','Sold in the Cartography shop'],['coins','25,000 coins · you have 48,210']].map(r=>`<div style="display:flex;align-items:center;gap:8px;padding:6px 10px;background:#26201b;border:1px solid #3e342b">${I(r[0],18)}${r[1]}</div>`).join('')}</div>
 <div style="margin-top:4px">${ribbon('OPEN SHOP',220)}</div>`;

const D_OWN={id:'outfit_mining',own:1,kind:'SKILLING OUTFIT',name:'Prospector Outfit',tags:['+5% MINING XP','HEAD · BODY · LEGS'],desc:'Hard hat, lamp and a waistcoat with nugget pockets. Rich in style.',body:ownedBody};
const D_MISS={id:'outfit_cartography',own:0,kind:'SKILLING OUTFIT',name:'Explorer Outfit',tags:['+5% CARTOGRAPHY XP','HEAD · BODY · LEGS'],desc:'A wide hat, a long coat with a pocket for every map, and boots that have seen it all.',body:missingBody};

/* A: one row per skill, its outfit, gloves, band and pendant side by side */
function viewA(selId,d,filt){
 return chrome('bank',ACT,`${bankHead}${tabs}
 <div style="display:flex;gap:18px;flex:1;min-height:0">
  <div style="flex:1;display:flex;flex-direction:column;gap:12px;min-width:0">${filters(filt)}
   <div style="display:flex;gap:14px">
    <div class="box" style="flex:1;padding:10px 0 0">${colHead('GATHERING')}${GATH.map(s=>row(s[0],s[1],selId)).join('')}</div>
    <div class="box" style="flex:1;padding:10px 0 0;align-self:flex-start">${colHead('PROCESSING')}${PROC.map(s=>row(s[0],s[1],selId)).join('')}
     <div style="padding:10px 10px 12px;border-top:1px solid #3e342b;font-size:11px;color:${DIM};line-height:1.5">${['Worn: the set icon on the tile','Missing: dashed, with its price or what it needs'].map(t=>`<div style="display:flex;align-items:center;gap:6px"><span class="dia" style="width:5px;height:5px"></span>${t}</div>`).join('')}</div></div>
   </div></div>${detail(d)}</div>`);
}

/* B: the bank grid, in three sections, with ghost tiles for what you don't have yet */
function viewB(selId,d){
 const tile=(id,ghost,need)=>slot(id,ghost,need,64,selId==id);
 const sk=[...GATH,...PROC];
 const jew=[];Object.keys(GEM).forEach(g=>['silver','gold'].forEach((m,mi)=>['band','pendant'].forEach(k=>jew.push([`${m}_${g}_${k}`,k=='band'?'slot_ring':'slot_amulet',[crafting>=LV_GEM[g][mi]?'Craft':'Craft '+LV_GEM[g][mi],crafting<LV_GEM[g][mi]]]))));
 const sect=(t,n,tiles)=>`<div><div class="sec">${t}<small>${n}</small><i></i></div><div style="display:grid;grid-template-columns:repeat(10,64px);gap:7px">${tiles}</div></div>`;
 return chrome('bank',ACT,`${bankHead}${tabs}
 <div style="display:flex;gap:18px;flex:1;min-height:0">
  <div style="flex:1;display:flex;flex-direction:column;gap:14px;min-width:0">${filters(0)}
   ${sect('OUTFITS','7 of 16 · +5% XP in their skill',sk.map(s=>tile('outfit_'+s[0],'slot_body',['25K',false])).join(''))}
   ${sect('SKILL GLOVES','2 of 16 · at 99',sk.map(s=>tile('gloves_'+s[0],'slot_gloves',[s[1]>=99?'2M':'99',s[1]<99])).join(''))}
   ${sect('JEWELLERY','7 of 20 · bands speed, pendants XP',jew.map(j=>tile(j[0],j[1],j[2])).join(''))}
  </div>${detail(d)}</div>`);
}

S.push(viewA('outfit_mining',D_OWN,0));
S.push(viewA('outfit_cartography',D_MISS,0));
S.push(viewB('outfit_mining',D_OWN));
