// Tutorial intro mockup: a brand-new profile gets a quest offer from Foreman Hale before anything else.
// The veil is up from the first frame (nothing behind it is clickable) and the offer animates in.
// Accept starts "First Day" (step 1's dialog opens as today); Decline asks again and lists what is lost.
// Rewards: 850 coins is today's total over the 8 steps. The items (10 Shrimp, a Hen) are PROPOSED: the tutorial pays
// coins only today.
document.head.insertAdjacentHTML('beforeend',`<style>
.veil{position:absolute;inset:0;background:rgba(5,4,3,.74);z-index:4;cursor:not-allowed}
.pop{position:absolute;z-index:5;left:50%;top:50%;transform:translate(-50%,-50%);box-shadow:0 10px 40px rgba(0,0,0,.75),0 0 0 1px #000;padding:0 24px 22px;display:flex;flex-direction:column;gap:14px}
.pop .hd{display:flex;justify-content:center;margin-top:-26px}
.spk{display:flex;gap:12px;align-items:flex-start}
.say{flex:1;padding:9px 12px;border-color:#8a6a2c}
.say b.w{display:block;font-size:10px;font-weight:800;letter-spacing:2px;color:#d9ad55;margin-bottom:3px}
.rw{display:flex;flex-direction:column;align-items:center;gap:6px;width:96px;padding:10px 6px 8px}
.rw .well{width:52px;height:52px}
.rw b{font-size:15px;color:#f3cd75}.rw span{font-size:11px;color:#a8977e}
.rw .prop{position:absolute;top:-9px;left:50%;transform:translateX(-50%);font-size:8px;padding:0 5px}
.ghost{display:inline-flex;align-items:center;height:30px;padding:0 14px;border:1px solid #3e342b;color:#a8977e;font-size:12px;font-weight:600;letter-spacing:.5px}
.danger{display:inline-flex;align-items:center;height:32px;padding:0 16px;background:#5a201c;border:1px solid #c2483f;color:#ffd9d4;font-size:12px;font-weight:700;letter-spacing:1px}
.ribbon button{overflow:hidden}
.ribbon .shine{position:absolute;left:13px;right:13px;top:0;height:38px;overflow:hidden;pointer-events:none}
.ribbon .shine i{position:absolute;top:-10px;bottom:-10px;width:40px;left:-60px;background:linear-gradient(90deg,transparent,rgba(255,250,220,.75),transparent);transform:skewX(-20deg)}
.lost{border:1px solid #c2483f;background:#2a1714;padding:10px 12px;display:flex;flex-direction:column;gap:8px}
.lost .it{display:flex;align-items:center;gap:10px;font-size:13px}
.lost .it .well{width:30px;height:30px;border-color:#7a3a33}
.lost .it s{color:#e0a59d;text-decoration-color:#c2483f}
/* the entrance: veil fades, card rises and settles, plank unrolls, Hale and the rewards pop, the ribbon shines */
.anim .veil{animation:veilIn .3s ease-out both}
.anim .pop{animation:cardIn .5s .12s cubic-bezier(.2,.9,.3,1.25) both}
.anim .pop .hd .plank{animation:unroll .35s .45s cubic-bezier(.3,1.4,.5,1) both;transform-origin:center}
.anim .pop .hd .dia{animation:fade .2s .75s both}
.anim .spk .frame{animation:slideIn .35s .55s ease-out both}
.anim .spk .say{animation:fade .35s .65s both}
.anim .rw{animation:popIn .3s cubic-bezier(.3,1.6,.5,1) both}
.anim .rw:nth-child(1){animation-delay:.85s}.anim .rw:nth-child(2){animation-delay:.95s}.anim .rw:nth-child(3){animation-delay:1.05s}
.anim .acts{animation:fade .3s 1.15s both}
.anim .ribbon .shine i{animation:shine .7s 1.45s ease-in-out both}
@keyframes veilIn{from{opacity:0}to{opacity:1}}
@keyframes cardIn{0%{opacity:0;transform:translate(-50%,-38%) scale(.88)}100%{opacity:1;transform:translate(-50%,-50%) scale(1)}}
@keyframes unroll{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes slideIn{0%{opacity:0;transform:translateX(-24px)}100%{opacity:1;transform:none}}
@keyframes popIn{0%{opacity:0;transform:scale(.3)}100%{opacity:1;transform:scale(1)}}
@keyframes shine{0%{left:-60px}100%{left:110%}}
</style>`);

const ribbonShine=(t,w)=>`<div class="ribbon" style="width:${w}px"><img class="tl" src="tail_l.png"><img class="tr" src="tail_r.png"><button>${t}</button><div class="shine"><i></i></div></div>`;
const hd=t=>`<div class="hd"><span style="display:flex;align-items:center;gap:12px"><span class="dia"></span>${plank(t,1)}<span class="dia"></span></span></div>`;

// A brand-new profile, as in the owner's screenshot: Bank and Woodcutting only.
function fresh(body){
 return `<div class="screen"><div class="top">
  <div class="brand"><img src="title_wordmark.png"></div>
  <div class="bc" style="display:flex;align-items:center;gap:8px;padding:6px 14px;height:42px">${I('coins',22)}<span style="font-size:18px;font-weight:800;color:#f3cd75">0</span></div>
  <div class="action bc"><div class="well"></div><div style="flex:1;min-width:0"><div class="nm dim">Idle: pick something to do</div><div class="bar" style="margin-top:4px;height:6px"><i style="width:0"></i></div></div></div>
  <div class="ib"><img src="bank.png"></div><div class="ib"><img src="appearance.png"></div><div class="ib"><img src="settings.png"></div>
  <div class="search" style="width:240px"></div></div>
 <div class="mainrow"><div class="side" style="gap:1px;padding:10px 10px">
  <div style="display:flex;align-items:center;gap:6px;margin-bottom:4px"><div class="bc" style="flex:1;display:flex;align-items:center;gap:8px;padding:8px 8px"><div class="frame" style="width:40px;height:40px;border-width:1px">${I('player_none',36)}</div><div style="flex:1"><div style="font-weight:800;font-size:14px;color:#f3cd75">Wren</div><div class="dim" style="font-size:10px">Total level 22</div><div class="bar" style="height:4px;margin-top:3px"><i style="width:2%;background:#d9ad55"></i></div></div>${I('chevron_down',10)}</div><div class="chev" style="align-self:stretch;height:auto;width:22px">${I('chevron_left',12)}</div></div>
  ${fold('TOWN',1)}<div class="ent"><div class="tile">${I('bank',20)}</div><span>Bank</span><span class="chipx">0</span></div>
  ${fold('GATHERING',1)}<div class="ent sk sel"><div class="tile" style="border-color:#79a85a">${I('woodcutting',20)}</div><div class="col"><div class="ln"><span>Woodcutting</span><span style="display:flex;align-items:baseline;gap:3px"><span style="font-size:9px;letter-spacing:1px;color:#a8977e;font-weight:700">LV</span><b style="font-size:14px;color:#f3cd75">1</b></span></div><div class="xb"><i style="width:0"></i></div></div></div>
  <div class="dim" style="font-size:11px;font-style:italic;padding:8px 6px 0">More opens as you play</div>
  <div class="bc dim" style="margin-top:auto;padding:8px 10px;height:150px"><span class="lbl" style="color:#d9ad55">GAINS</span><div class="dim" style="font-size:11px;text-align:center;margin-top:90px">Items you gain show here</div></div>
 </div><div class="content">
  <div style="display:flex;align-items:center;gap:16px;flex-shrink:0"><div class="frame" style="width:100px;height:100px;border-color:#79a85a;margin:10px 0">${I('woodcutting',80)}<span class="ft">${tag('LV 1')}</span></div>
   <div style="flex:1"><div style="font-size:12px">${I('icon_xp',12,'vertical-align:-2px')} <b style="color:#f3cd75">0 / 83</b> XP <span class="dim">· 83 to LV 2</span></div><div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:0"></i></div></div></div>
  <div class="bc" style="height:150px;padding:5px;flex-shrink:0"><div style="height:100%;background:url(node_scene.png) center/cover;image-rendering:pixelated"></div></div>
  <div class="bc dim" style="height:52px;flex-shrink:0;display:flex;align-items:center;padding:0 16px;gap:12px">${I('log_normal',28)}<span style="font-size:20px;font-weight:800;letter-spacing:3px;color:#a8977e">LOGS</span></div>
 </div></div>${body||''}</div>`;
}

const rewards=`<div style="display:flex;gap:10px;justify-content:center">
 <div class="box rw" style="position:relative"><div class="well">${I('coins',40)}</div><b>850</b><span>coins</span></div>
 <div class="box rw" style="position:relative"><span class="tag d prop">PROPOSED</span><div class="well">${I('shrimp',40)}</div><b>10</b><span>Shrimp</span></div>
 <div class="box rw" style="position:relative"><span class="tag d prop">PROPOSED</span><div class="well">${I('hen',40)}</div><b>1</b><span>Hen</span></div></div>`;

const offer=`<div class="pop bc" style="width:620px">
 ${hd('FIRST DAY')}
 <div style="text-align:center;margin-top:-4px">${kick('◆ A QUEST IS OFFERED ◆')}<div class="dim" style="font-size:12px;margin-top:4px">Foreman Hale · Camp foreman</div></div>
 <div class="spk"><div class="frame" style="width:64px;height:64px">${I('npc_hale',56)}</div>
  <div class="box say"><b class="w">FOREMAN HALE</b><div style="font-size:14px;line-height:1.45">New face, eh? I'm short of hands. Help me out today and I'll show you how the camp works, and <b style="color:#f3cd75">pay you for it</b>.</div></div></div>
 <div class="dim" style="font-size:12px;text-align:center">8 short steps: chop, mine, smith, fish and cook, fight, sell, keep a hen.</div>
 ${sec('REWARDS','over the whole quest')}
 <div style="margin-top:-6px">${rewards}</div>
 ${rule}
 <div class="acts" style="display:flex;align-items:center;justify-content:space-between">
  <span class="ghost">Decline tutorial</span>${ribbonShine('ACCEPT QUEST',250)}</div>
</div>`;

const S=[];
// 1: the first frame of a new profile: veil + offer (animated in). Nothing behind is clickable.
S.push(`<div class="anim">${fresh(`<div class="veil"></div>${offer}`)}</div>`);

// 2: Decline tutorial: a second, red-edged ask over the offer.
const decline=`<div class="pop bc" style="width:520px;z-index:7;border-color:#c2483f">
 ${hd('DECLINE TUTORIAL?')}
 <div class="spk" style="margin-top:2px"><div class="frame" style="width:52px;height:52px">${I('npc_hale',44)}</div>
  <div class="box say"><b class="w">FOREMAN HALE</b><div style="font-size:14px;line-height:1.45">Suit yourself. But the pay goes to whoever does the work.</div></div></div>
 ${sec('YOU WILL MISS OUT ON')}
 <div class="lost" style="margin-top:-6px">
  <div class="it"><div class="well">${I('coins',24)}</div><s><b>850</b> coins</s></div>
  <div class="it"><div class="well">${I('shrimp',24)}</div><s><b>10</b> Shrimp</s></div>
  <div class="it"><div class="well">${I('hen',24)}</div><s><b>1</b> Hen</s></div>
  <div class="it" style="color:#e0a59d;font-size:12px">◆ Hale's guide: what to click next, step by step</div></div>
 <div style="font-size:12px;line-height:1.5" class="dim">Every skill opens at once. <b style="color:#efe3cc">You can't take First Day later.</b></div>
 <div style="display:flex;align-items:center;justify-content:space-between;margin-top:2px">
  <span class="danger">Decline anyway</span>${ribbon('TAKE THE QUEST',240)}</div>
</div>`;
S.push(fresh(`<div class="veil"></div>${offer.replace('style="width:620px"','style="width:620px;filter:brightness(.45)"')}<div class="veil" style="z-index:6;background:rgba(5,4,3,.35)"></div>${decline}`));

// 3: Accepted: a "QUEST ACCEPTED" stamp, then step 1's dialog (unchanged) takes over.
S.push(fresh(`<div class="veil"></div>${offer.replace('<div class="acts" style="','<div class="acts" style="opacity:.3;')}<div style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%) rotate(-6deg);z-index:6"><span class="tag" style="font-size:28px;padding:10px 30px;letter-spacing:5px;box-shadow:0 0 0 3px #1c1815,0 0 0 4px #d9ad55,0 8px 30px rgba(0,0,0,.8)">◆ QUEST ACCEPTED ◆</span></div>`));
