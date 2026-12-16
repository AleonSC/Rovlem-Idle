// Sailing "grunt work" mockup: a Dock work group of chores under the voyages, one tier per rank.
gather[5][2]=46;gather[5][3]=35;
const LV=46;
// [icon, name, lvl, rank, sec, xp, gives (icon, text)[], blurb]
const CH=[
 ['chore_swab','Swabbing the Deck',1,0,2.5,6,[['coins','1-2'],['raw_shrimp','3%']],'Mop the ferry\'s deck between crossings.'],
 ['chore_coil','Coiling Rope',5,0,3.0,9,[['coins','1-3'],['flax','6%']],'Coil the mooring lines; frayed ends are yours.'],
 ['chore_bail','Bailing the Bilge',12,0,3.5,14,[['coins','2-4'],['raw_perch','8%']],'Bucket out the bilge. Sometimes something wriggles.'],
 ['chore_nets','Mending Nets',18,0,3.5,17,[['coins','2-4'],['feather','10%']],'Knot the fishing boat\'s torn nets; gulls leave feathers.'],
 ['chore_barnacles','Scraping Barnacles',24,0,4.0,21,[['coins','2-5'],['sapphire','0.5%']],'Scrape a hull at low tide. Old wrecks shed odd things.'],
 ['chore_cargo','Hauling Cargo',32,0,4.5,27,[['coins','3-7'],['ore_copper','crate 6%']],'Load the merchant ship; a crate always "falls off".'],
 ['chore_tar','Tarring the Hull',40,1,5.0,33,[['coins','3-8'],['coal','8%']],'Your skiff now. Pitch the seams so she stays dry.'],
 ['chore_sails','Patching Sails',46,1,5.0,38,[['coins','4-9'],['cotton','10%']],'Sew canvas over the tears from last run.'],
 ['chore_splice','Splicing Rigging',54,1,5.5,45,[['coins','5-10'],['flax','2-3']],'Re-lay worn lines strand by strand.'],
 ['chore_careen','Careening the Ship',62,2,6.0,52,[['coins','8-16'],['gold_ring','0.4%']],'Beach your ship and scrape her keel clean.'],
 ['chore_holystone','Holystoning the Deck',72,2,6.5,61,[['coins','10-22'],['sapphire','1%']],'Scrub the deck white with sandstone. Every captain did, once.'],
 ['chore_watch','Standing Night Watch',85,2,8.0,74,[['coins','14-30'],['gold_ring','1%']],'Keep the lamp lit till dawn. Quiet, slow, steady xp.'],
];
const vxp={1:8/3,10:13/3.5,25:18/4,40:24/4.5,45:30/5,50:37/5.5,60:45/6,70:58/7,85:72/8};
const vAt=l=>{let b=0;for(const k in vxp)if(+k<=l)b=vxp[k];return b};
CH.forEach(c=>c[5]=Math.round(0.88*vAt(c[2])*c[4]));
const RK=['DECKHAND','SKIPPER','CAPTAIN'];
const give=g=>`<span style="display:inline-flex;align-items:center;gap:3px;padding:1px 5px;background:#0d0b09;border:1px solid #3e342b;font-size:10px;font-weight:700;white-space:nowrap">${I(g[0],14)}${g[1]}</span>`;
const lockTag=l=>`<span class="tag d" style="font-size:10px">${I('lock',10)} LV ${l}</span>`;
const ccard=(n,act)=>{const open=LV>=n[2];return `<div class="bc ${act?'':'dim'}" style="width:184px;padding:0;display:flex;flex-direction:column;${open?'':'opacity:.55;'}${act?'box-shadow:0 0 18px rgba(243,205,117,.25)':''}">
 <div style="height:76px;background:#0d0b09;border-bottom:2px solid #4e8fb0;display:flex;align-items:center;justify-content:center;position:relative">${I(n[0],60)}<span style="position:absolute;top:5px;left:5px">${open?tag('LV '+n[2],'d'):lockTag(n[2])}</span>${act?'<span style="position:absolute;bottom:4px;right:6px;font-size:9px;font-weight:800;letter-spacing:1.5px;color:#f3cd75"><span class="dia" style="width:5px;height:5px;margin-right:4px"></span>WORKING</span>':''}</div>
 <div style="padding:6px 7px;display:flex;flex-direction:column;gap:5px"><b style="text-align:center;font-size:13px;white-space:nowrap">${n[1]}</b>${timer(n[4].toFixed(1)+'s',n[5],act?55:0)}
 <div style="display:flex;gap:4px;justify-content:center">${n[6].map(give).join('')}</div></div></div>`};
const tierRow=(r)=>`<div style="display:flex;align-items:center;gap:8px;margin:2px 0 -2px"><span style="font-size:10px;font-weight:800;letter-spacing:2px;color:${r<=1?'#d9ad55':'#8a6a2c'}">${RK[r]} CHORES</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#5a4b3c,transparent)"></i></div>
 <div style="display:flex;gap:8px">${CH.filter(c=>c[3]==r).map(c=>ccard(c,c[1]=='Patching Sails')).join('')}</div>`;
const sailHead=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0">
 <div class="frame" style="width:84px;height:84px;border-color:#4e8fb0;margin:8px 0">${I('sailing',68)}<span class="ft">${tag('LV '+LV)}</span><span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%)"><span class="tag" style="font-size:11px;letter-spacing:2px">SAILING</span></span></div>
 <div style="flex:1"><div style="font-size:12px">${I('icon_xp',12,'vertical-align:-2px')} <b style="color:#f3cd75">6,120 / 17,040</b> XP · Skipper <span class="dim">· Next level in 48m</span></div>
 <div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:5px"><i style="width:36%;background:#4e8fb0"></i></div></div></div>`;
const folded=(ic,t,n)=>`<div class="bc dim" style="flex:1;display:flex;align-items:center;gap:10px;padding:6px 12px">${I('chevron_right',10)}<div class="frame" style="width:30px;height:30px;border-width:1px">${I(ic,26)}</div><span style="font-size:14px;font-weight:800;letter-spacing:2.5px;color:#f3cd75">◆ ${t.toUpperCase()} ◆</span><span style="margin-left:auto;border:1px solid #5a4b3c;background:#0d0b09;padding:2px 8px;font-size:11px;font-weight:700">${n} <span class=lbl>VOYAGES</span></span></div>`;
const grpOpen=grpHead('chore_swab','Dock work','<b style="font-size:12px">8 / 12</b><span class=lbl>UNLOCKED</span>',1,67);
const newMark=(t,st)=>`<div style="position:absolute;${st};z-index:6"><span style="background:#c2483f;color:#fff;font-size:10px;font-weight:800;letter-spacing:1px;padding:2px 6px;border:1px solid #000">${t}</span></div>`;
const S1=`${sailHead}
 <div style="display:flex;gap:8px">${folded('crew_ferry','Deckhand','3 / 3')}${folded('sail_coastal_run','Skipper','2 / 3')}${folded('sail_trade_route','Captain','0 / 3')}</div>
 ${grpOpen}
 <div style="display:flex;flex-direction:column;gap:8px">${[0,1,2].map(tierRow).join('')}</div>`;
S.push(chrome('sailing',`<style>.content>div>.bc.dim{flex:1}</style>`+S1+newMark('NEW SECTION ▼','left:24px;top:168px'),'',['chore_sails','Sailing · Patching Sails','#4e8fb0',55]));

// ---- screen 2: the list, with numbers and the reward options ----
const row=n=>`<tr><td>${I(n[0],30)}</td><td><b>${n[1]}</b><div class="dim" style="font-size:11px">${n[7]}</div></td><td>${tag('LV '+n[2],'d')}</td><td>${n[4].toFixed(1)}s</td><td>${n[5]}</td><td><b style="color:#9fc0ea">${Math.round(n[5]/n[4]/vAt(n[2])*100)}%</b></td><td><div style="display:flex;gap:4px;flex-wrap:wrap">${n[6].map(give).join('')}</div></td></tr>`;
const opt=(k,t,d,pick)=>`<div class="bc ${pick?'':'dim'}" style="flex:1;padding:10px 12px;display:flex;flex-direction:column;gap:5px"><div style="display:flex;align-items:center;gap:8px">${tag(k)}<b style="font-size:14px;color:#f3cd75">${t}</b></div><div style="font-size:12px;line-height:1.45">${d}</div></div>`;
const S2=`<div style="display:flex;align-items:center;gap:12px">${plank('◆ DOCK WORK: THE IDEAS ◆')}<span class="dim" style="font-size:12px">Chores like Farming's and Husbandry's, but in every rank: the menial side of the job you hold.</span></div>
<style>table{border-collapse:collapse;width:100%;font-size:12px}td,th{padding:3px 8px;border-bottom:1px solid #3e342b;text-align:left;vertical-align:middle}th{font-size:10px;letter-spacing:1.5px;color:#d9ad55}td img{display:block}.rk td{background:#26201b;font-size:10px;font-weight:800;letter-spacing:2px;color:#d9ad55;padding:4px 8px}</style>
<table><tr><th></th><th>CHORE</th><th>LEVEL</th><th>TIME</th><th>XP</th><th title="">XP/S VS BEST VOYAGE</th><th>GIVES</th></tr>
${[0,1,2].map(r=>`<tr class="rk"><td colspan=7>◆ ${RK[r]} CHORES ${['· the harbour, for a wage','· upkeep of your own skiff','· upkeep of your own ship'][r]}</td></tr>`+CH.filter(c=>c[3]==r).map(row).join('')).join('')}</table>
${sec('WHAT MAKES THEM WORTH DOING','pick one (or mix)')}
<div style="display:flex;gap:10px;margin-top:-6px">
${opt('A','Wage + odd finds','Like Farm chores: coins and a small chance at another skill\'s material. 88% of the best voyage\'s xp/s at the same level, but <b>no boat, no risk, short actions</b>: filler while you wait on a workplace or rank.',0)}
${opt('B','Ship supplies','Each chore also makes a supply (rope, pitch, sailcloth). Voyages take one per trip for <b>+15% cargo</b>. Chores feed voyages the way gathering feeds processing.',0)}
${opt('C','Seaworthiness','Upkeep chores fill a ship bar (0-100%) that slowly wears down at sea. Above 50% voyages run <b>+10% faster</b>; skip upkeep long enough and they slow. Gives late chores a reason.',0)}</div>`;
S.push(chrome('sailing',S2,'',['chore_sails','Sailing · Patching Sails','#4e8fb0',55]));
