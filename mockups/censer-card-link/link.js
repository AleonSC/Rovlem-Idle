// Censer card link mockup: builds on devotion.js + incense.js (loaded first), then replaces their screens.
S.length=0;
// The censer icon, top right of the scene. ready = nothing lit + incense in bank: gold edge, glow, "!" tag.
const cIcon=o=>`<div style="position:absolute;top:8px;right:8px;width:36px;height:36px;box-sizing:border-box;background:#0d0b09;border:1px solid ${o.ready?'#f3cd75':'#d9ad55'};display:flex;align-items:center;justify-content:center;${o.ready?'box-shadow:0 0 12px rgba(243,205,117,.55)':''}${o.flash?';box-shadow:0 0 0 3px rgba(243,205,117,.5),0 0 18px rgba(243,205,117,.8)':''}">
 <img src="censer.png" style="width:28px;height:28px">
 ${o.ready?'<span style="position:absolute;right:-6px;top:-6px;width:14px;height:14px;background:#f3cd75;border:1px solid #8a6a2c;color:#1c1408;font-size:11px;font-weight:900;display:flex;align-items:center;justify-content:center">!</span>':''}
 ${o.burns?`<span style="position:absolute;left:3px;right:3px;bottom:3px;height:3px;background:#2a231d"><i style="display:block;height:100%;width:56%;background:#d9ad55"></i></span><span style="position:absolute;right:-7px;bottom:-8px;background:#0d0b09;border:1px solid #d9ad55;color:#f3cd75;font-size:10px;font-weight:800;padding:0 3px;line-height:13px">${o.burns}</span>`:''}</div>`;
// The new part: a censer line at the foot of each incense card.
// light = has some and it isn't lit (primary Light); lit = in the censer now; none = none in bank (disabled).
const foot=o=>{
 const ic='<img src="censer.png" style="width:14px;height:14px;margin-right:4px">';
 if(o.lit) return `<div style="display:flex;align-items:center;gap:6px;border-top:1px solid #3e342b;padding-top:7px"><span style="font-size:10px;font-weight:700;color:#f3cd75;white-space:nowrap">14 / 25 burns left</span><span class="sbtn" style="margin-left:auto;height:22px">${ic}Open</span></div>`;
 return `<div style="display:flex;align-items:center;gap:6px;border-top:1px solid #3e342b;padding-top:7px"><span class="dim" style="font-size:10px">${o.n?o.n+' in bank':'none in bank'}</span><span class="sbtn ${o.n?'pri':''}" style="margin-left:auto;height:22px;${o.n?'':'opacity:.45'}">${ic}Light</span></div>`;
};
const card=(r,o={})=>incCard(r,o).replace(/(<span class="dim">\d+ burns a stick<\/span><\/div>)/,'$1'+(o.locked?'':foot(o)));
const ring=(tx,ty,t)=>`<div style="position:absolute;left:${tx}px;top:${ty}px;z-index:6;background:#0a2230;border:1px solid #5fd0ff;color:#cfefff;font-size:12px;padding:5px 9px;max-width:200px;line-height:1.35">${t}</div>`;
function screen(st){
 let p=fix(panel).replace('height:118px','height:96px')
  .replace('<img src="player_none.png" style="width:96px', cIcon(st.icon)+'<img src="player_none.png" style="width:96px');
 const cut=p.indexOf(PH), end=p.lastIndexOf('</div></div></div>');
 return p.slice(0,cut)+groupHead('log_oak','Pyres','burn a log + an offering for favor','3 / 7',0)
  +groupHead('inc_ash','Incense','herbs and Ash make sticks for the censer','3 / 7',1)
  +`<div style="display:flex;gap:8px;margin-top:-4px;justify-content:center;padding:0 12px;flex-wrap:wrap">${st.cards.map((c,i)=>card(INC[i],c)).join('')}</div>`
  +p.slice(end).replace(/<\/div>$/,st.notes+'</div>');
}
// 1: nothing lit, sticks in bank. Icon is "ready"; cards you hold say Light.
S.push(screen({icon:{ready:1},cards:[{n:212},{n:38},{n:0},{locked:1},{locked:1}],
 notes:ring(1120,410,'↑ Ready: nothing burning and you hold incense. Glow + "!" (already built).')
  +ring(14,640,'↘ New: each incense card ends in a censer line. <b>Light</b> lights that stick from the card; none in bank = greyed out.')}));
// 2: Sage lit. Its card says IN CENSER with Open (opens the censer window); clicking it flashes the icon.
S.push(screen({icon:{burns:14,flash:1},cards:[{n:212},{lit:1},{n:0},{locked:1},{locked:1}],
 notes:ring(14,640,'↘ Sage lit: its card shows burns left and <b>Open</b> (the censer window). <b>Light</b> on another card swaps sticks.')}));
