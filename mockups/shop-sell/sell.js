/* Shop · Sell items, two layouts. A: item grid + sell card. B: slim grouped rows. */
const ACT=['rock_copper','Mining: Copper Rock','#b9824e',22];
const G='#d9ad55',GB='#f3cd75',RED='#ff7a6e',OK='#79a85a',DIM='#a8977e';
/* [sprite, name, category, count, price, locked] */
const ITEMS=[
 ['log_normal','Logs','Logs',29555,1],['bark_basic','Basic Bark','Bark',1518,4],['bird_nest','Bird Nest','Nests',154,30],
 ['ore_copper','Copper Ore','Ores',284,2],['hen','Hen','Animals',1,30,1],['bark_birch','Birch Bark','Bark',212,9],
 ['egg','Egg','Animals',38,6],['feather','Feather','Animals',920,1],['raw_shrimp','Raw Shrimp','Fish',66,5],['bones','Bones','Other',41,3]];
const fmt=n=>n.toLocaleString('en-US');
const cpt=n=>n>=1e4?(n/1e3).toFixed(n>=1e5?0:1).replace('.0','')+'K':fmt(n);
const total=ITEMS.filter(i=>!i[5]).reduce((s,i)=>s+i[3]*i[4],0);

/* header as built today: icon + coins, gold rule to the SHOP plank, tabs under it */
const shopHead=`<div style="display:flex;align-items:center;gap:14px;flex-shrink:0"><div class="frame" style="width:50px;height:50px">${I('shop',40)}</div>${coinBox('32,250')}<div class="rule" style="flex:1"><i></i><b></b></div>${plank('SHOP',1)}<div class="rule" style="flex:1"><b></b><i></i></div></div>
<div style="display:flex;gap:10px;justify-content:center;flex-shrink:0">${[['hen','Supplies'],['shop','Buy items'],['coins','Sell items',1]].map(t=>`<div class="${t[2]?'bc':'box'}" style="width:200px;display:flex;align-items:center;gap:10px;padding:8px 14px;${t[2]?'background:#312922':''}">${I(t[0],26)}<b style="font-size:15px;${t[2]?'color:'+GB:''}">${t[1]}</b></div>`).join('')}</div>`;

const seg=(opts,sel)=>`<div style="display:flex">${opts.map((o,i)=>`<span class="btn" style="height:26px;padding:0 10px;font-size:11px;${i?'margin-left:-1px;':''}${o==sel?'border-color:'+G+';background:#312922;color:'+GB+';position:relative':''}">${o}</span>`).join('')}</div>`;
const search=w=>`<div class="search" style="width:${w}px;height:30px;font-size:12px">${I('magnifier',14)}Filter items…</div>`;
const sellAll=`<div style="display:flex;align-items:center;gap:8px;height:34px;padding:0 14px;background:#5a201c;border:1px solid #c2483f;color:#ffd9d4;font-size:13px;font-weight:700;letter-spacing:.5px;white-space:nowrap"><span class="dia" style="background:#ff9a8e;width:6px;height:6px"></span>Sell all unlocked · ${fmt(total)}g</div>`;
const footer=`<div class="bc dim" style="flex-shrink:0;display:flex;align-items:center;gap:18px;padding:8px 10px 8px 16px">
 <div><span class="lbl">BANK WORTH</span><div style="font-size:18px;font-weight:800;color:${GB};display:flex;align-items:center;gap:6px">${I('coins',18)}${fmt(total)}g</div></div>
 <div class="dim" style="font-size:12px">${ITEMS.length} kinds · ${ITEMS.filter(i=>i[5]).length} locked (kept)</div><div style="margin-left:auto">${sellAll}</div></div>`;

/* ---------- A: grid of item tiles + a sell card for the picked one ---------- */
const tileA=(it,sel)=>`<div style="position:relative;width:118px;height:118px;background:${sel?'#312922':'#26201b'};border:1px solid ${sel?G:'#3e342b'};${sel?'box-shadow:0 0 0 1px '+G:''};display:flex;flex-direction:column;align-items:center;padding-top:14px">
 <div class="well" style="width:56px;height:56px">${I(it[0],44)}</div>
 <span style="position:absolute;top:6px;left:8px;font-size:12px;font-weight:800;color:#efe3cc;text-shadow:0 1px 0 #000,1px 0 0 #000">${cpt(it[3])}</span>
 <div style="font-size:12px;font-weight:700;margin-top:7px;${it[5]?'color:'+DIM:''}">${it[1]}</div>
 <div style="font-size:11px;font-weight:700;color:${it[5]?DIM:G}">${cpt(it[3]*it[4])}g</div>
 ${it[5]?`<img src="lock.png" style="position:absolute;top:6px;right:6px;width:14px;height:14px">`:''}</div>`;
const quick=(t,s,ghost)=>`<span class="btn" style="flex:1;height:28px;padding:0;font-size:12px;${s?'border-color:'+G+';background:#312922;color:'+GB:''}${ghost?'background:transparent;':''}">${t}</span>`;
const pick=ITEMS[1], amt=1500;
const cardA=`<div class="bc" style="width:360px;flex-shrink:0;display:flex;flex-direction:column;align-items:center;padding:18px 20px;gap:12px">
 ${kick('<span style="font-size:11px;letter-spacing:2px;font-weight:700;color:'+G+'">SELLING</span>')}
 <div class="frame" style="width:104px;height:104px">${I(pick[0],88)}</div>
 <div style="text-align:center"><div style="font-size:20px;font-weight:800">${pick[1]}</div><div style="margin-top:4px">${tag(pick[2].toUpperCase(),'d')}</div></div>
 <div style="width:100%;display:flex;border:1px solid #3e342b;background:#0d0b09">${[['YOU HAVE','×'+fmt(pick[3])],['EACH',pick[4]+'g'],['ALL WORTH',fmt(pick[3]*pick[4])+'g']].map((c,i)=>`<div style="flex:1;padding:7px 0;text-align:center;${i?'border-left:1px solid #3e342b':''}"><div class="lbl" style="font-size:9px">${c[0]}</div><b style="font-size:14px;color:${i==2?GB:'#efe3cc'}">${c[1]}</b></div>`).join('')}</div>
 <div style="width:100%"><div class="sec" style="margin-bottom:6px">AMOUNT<i></i></div>
  <div style="display:flex;gap:6px;align-items:center"><span class="btn" style="width:30px;height:30px;padding:0;background:transparent">${I('icon_minus',14)}</span><div style="flex:1;height:30px;background:#0d0b09;border:1px solid ${G};display:flex;align-items:center;justify-content:center;font-size:15px;font-weight:800">${fmt(amt)}</div><span class="btn" style="width:30px;height:30px;padding:0;background:transparent">${I('icon_plus',14)}</span></div>
  <div style="position:relative;height:8px;margin:12px 4px 4px;background:#0d0b09;border:1px solid #3e342b"><i style="display:block;height:100%;width:${amt/pick[3]*100}%;background:${G}"></i><span class="dia" style="position:absolute;top:-4px;left:calc(${amt/pick[3]*100}% - 7px);width:12px;height:12px;background:${GB};border:1px solid #1c1408"></span></div>
  <div style="display:flex;gap:5px;margin-top:10px">${quick('1')}${quick('10')}${quick('100')}${quick('Half')}${quick('Keep 1')}${quick('All')}</div></div>
 <div style="margin-top:auto;display:flex;flex-direction:column;align-items:center;gap:8px;width:100%">
  <div style="width:100%;height:42px;display:flex;align-items:center;justify-content:center;gap:8px;background:#5a201c;border:1px solid #c2483f;color:#ffd9d4;font-size:15px;font-weight:800;letter-spacing:1.5px">SELL ${fmt(amt)} · ${I('coins',18)}${fmt(amt*pick[4])}g</div>
  <div style="display:flex;align-items:center;gap:6px;font-size:12px;color:${DIM}">${I('unlock',14)}<u>Lock</u> so Sell all keeps it</div></div></div>`;
const gridA=`<div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:10px">
 <div style="display:flex;align-items:center;gap:10px">${search(200)}<span class="lbl">SORT</span>${seg(['Found','Name','Worth','Count','Category'],'Found')}</div>
 <div style="display:flex;flex-wrap:wrap;gap:10px;align-content:flex-start">${ITEMS.map((it,i)=>tileA(it,i==1)).join('')}</div></div>`;
S.push(chrome('shop',ACT,`${shopHead}<div style="flex:1;min-height:0;display:flex;gap:16px">${gridA}${cardA}</div>${footer}`));

/* ---------- B: slim rows grouped by category, three sell buttons each ---------- */
const groups=[...new Set(ITEMS.map(i=>i[2]))];
const rowB=it=>`<div style="display:flex;align-items:center;gap:12px;height:46px;padding:0 10px;border-top:1px solid #3e342b;${it[5]?'opacity:.6':''}">
 <div class="well" style="width:36px;height:36px">${I(it[0],30)}</div>
 <b style="font-size:14px;width:150px">${it[1]}</b>
 <span style="width:90px;font-size:14px;font-weight:700">×${fmt(it[3])}</span>
 <span class="dim" style="width:70px;font-size:12px">${it[4]}g each</span>
 <span style="width:90px;font-size:14px;font-weight:800;color:${G};text-align:right">${fmt(it[3]*it[4])}g</span>
 <div style="margin-left:auto;display:flex;gap:6px;align-items:center">${it[5]?`<span class="dim" style="font-size:12px;width:276px;text-align:right">Locked: kept by Sell all</span>`:`<span class="sbtn" style="height:26px;width:64px">Sell 1</span><span class="sbtn" style="height:26px;width:80px">Sell…</span><span class="sbtn dan" style="height:26px;width:120px">Sell all · ${cpt(it[3]*it[4])}g</span>`}
 <span class="sbtn" style="height:26px;width:30px;padding:0;background:transparent;${it[5]?'border-color:'+G:''}"><img src="${it[5]?'lock':'unlock'}.png" style="width:14px;height:14px;${it[5]?'':'opacity:.4'}"></span></div></div>`;
const listB=`<div style="display:flex;align-items:center;gap:10px;flex-shrink:0">${search(220)}<span class="lbl">SORT</span>${seg(['Found','Name','Worth','Count'],'Worth')}</div>
<div class="bc dim" style="flex:1;min-height:0;padding:6px 14px;overflow:hidden">${groups.map(g=>{const its=ITEMS.filter(i=>i[2]==g).sort((a,b)=>b[3]*b[4]-a[3]*a[4]);return `<div class="sec" style="margin:10px 0 4px">${g.toUpperCase()}<small>${fmt(its.filter(i=>!i[5]).reduce((s,i)=>s+i[3]*i[4],0))}g</small><i></i></div>${its.map(rowB).join('')}`;}).join('')}</div>`;
/* the "Sell…" popover, open on Basic Bark */
const pop=`<div class="bc" style="position:absolute;right:250px;top:330px;width:300px;padding:12px 14px;display:flex;flex-direction:column;gap:10px;box-shadow:0 8px 24px #000">
 <div style="display:flex;align-items:center;gap:8px">${I('bark_basic',24)}<b>Sell Basic Bark</b><span class="dim" style="margin-left:auto;font-size:12px">×1,518</span></div>
 <div style="display:flex;gap:6px;align-items:center"><span class="btn" style="width:28px;height:28px;padding:0;background:transparent">${I('icon_minus',12)}</span><div style="flex:1;height:28px;background:#0d0b09;border:1px solid ${G};display:flex;align-items:center;justify-content:center;font-weight:800">1,500</div><span class="btn" style="width:28px;height:28px;padding:0;background:transparent">${I('icon_plus',12)}</span></div>
 <div style="display:flex;gap:5px">${quick('10')}${quick('100')}${quick('Half')}${quick('Keep 1')}</div>
 <div style="height:34px;display:flex;align-items:center;justify-content:center;gap:6px;background:#5a201c;border:1px solid #c2483f;color:#ffd9d4;font-weight:800;letter-spacing:1px">SELL 1,500 · 6,000g</div></div>`;
S.push(chrome('shop',ACT,`${shopHead}${listB}${footer}${pop}`));
