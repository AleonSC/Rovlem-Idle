const grpHead=(ic,t,prog,open,p)=>`<div class="bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;flex-shrink:0">${I(open?'chevron_down':'chevron_right',10)}
 <div class="frame" style="width:34px;height:34px;border-width:1px">${I(ic,28)}</div>
 <span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75;text-transform:uppercase;text-shadow:0 1px 0 #000">◆ ${t} ◆</span>
 <div style="display:flex;align-items:center;gap:8px;border:1px solid #5a4b3c;background:#0d0b09;padding:3px 10px">${p?`<div class="bar" style="width:46px;height:4px;border:0"><i style="width:${p}%;background:#d9ad55"></i></div>`:''}${prog}</div>
 <i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i>
 <div class="chev" style="width:34px;height:26px;flex-direction:column;gap:1px">${I('chevron_down',9)}${I('chevron_down',9)}</div><div class="chev" style="width:34px;height:26px;flex-direction:column;gap:1px">${I('chevron_up',9)}${I('chevron_up',9)}</div></div>`;
