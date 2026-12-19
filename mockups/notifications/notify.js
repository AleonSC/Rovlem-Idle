// Notifications mockup: the first-launch question (NotifyPopup), over the game as a tip would sit.
S.length=0;
const kinds=['Queue finished','Defeated in combat','Offline limit reached','Crops ripe'];
const gem='<i style="display:inline-block;width:8px;height:8px;background:#d9ad55;transform:rotate(45deg);margin:0 12px 0 4px"></i>';
S.push(chrome(panel(10,12,{active:1,p:30}),['tree_normal','Woodcutting · Normal Tree',30],gains,['woodcutting','mining']));
S[0]=S[0].replace(/<\/div>$/,`${dim}<div class="bc" style="position:absolute;z-index:5;left:50%;top:50%;transform:translate(-50%,-50%);width:520px;padding:18px 22px 20px;display:flex;flex-direction:column;gap:12px;box-shadow:0 10px 40px rgba(0,0,0,.7)">
 <div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:52px;height:52px">${I('icon_bell',36)}</div>
  <div style="flex:1"><div style="font-size:10px;font-weight:800;letter-spacing:3px;color:#d9ad55">◆ WHILE YOU'RE AWAY ◆</div><div style="font-size:24px;font-weight:800;line-height:1.15">Notifications</div></div>
  <div class="chev" style="width:30px;height:30px;align-self:flex-start">${I('icon_close',16)}</div></div>
 ${rule}
 <div style="font-size:14px;line-height:1.55">Want your phone to tell you when something needs you, while the game is closed?</div>
 <div style="display:flex;flex-direction:column;gap:6px;margin:0 0 4px 8px">${kinds.map(k=>`<div style="display:flex;align-items:center;font-size:14px">${gem}${k}</div>`).join('')}</div>
 <div style="display:flex;align-items:center;justify-content:space-between;margin-top:2px">
  <span class="btn" style="color:#a8977e;border-color:#3e342b;background:transparent">No thanks</span>
  ${ribbon('YES, NOTIFY ME',210)}</div>
 <div class="dim" style="font-size:11px;text-align:center">For this profile only. Change them any time in Settings → Notifications.</div>
</div></div>`);
