(function(){
const pm=p=>`<span class="pm ${p?'p':''}"><i></i></span>`;
const ic=n=>`<span class="ic">${I(n,12)}</span>`;
const steps=[['rock_iron','Mining · Iron Rock','2h','Stop at level 45',0,''],['bar_bronze','Smithing · Bronze Bar','1h 30m','Stop at 500 actions',0,'◆ 500 actions takes about 52m: the rest of the time is idle'],['goblin','Combat · Goblin','45m','No early stop',1,''],['log_oak','Woodcutting · Oak Tree','2h 15m','No early stop',0,'']];
const prob=['','','Needs Melee 20 (will be skipped)',''];
const row=(s,i)=>`<div class="qrow"><div class="qidx"><span>${i+1}</span></div><div class="well" style="width:40px;height:40px">${I(s[0],32)}</div>
 <div style="flex:1;min-width:0"><b style="font-size:13px">${s[1]}</b>${prob[i]?`<div style="font-size:11px;color:#ff7a6e;margin-top:2px">${prob[i]}</div>`:''}${s[5]?`<div style="font-size:11px;color:var(--gold);margin-top:2px">${s[5]}</div>`:''}</div>
 <div class="stepper">${pm(0)}<span class="tv">${s[2]}</span>${pm(1)}<span class="sbtn" style="height:24px;background:transparent">Max</span></div>
 <div class="stepper" style="margin-left:8px"><span class="sbtn" style="height:24px;min-width:140px;${s[3]!='No early stop'?'border-color:var(--gd);color:var(--gb)':''}">${s[3]}</span>${s[3]!='No early stop'?pm(0)+pm(1):'<span style="width:51px"></span>'}</div>
 <div class="stepper" style="margin-left:8px">${ic('chevron_up')}${ic('chevron_down')}${ic('icon_close')}</div></div>`;
const plan=[['#b9824e',120],['#c27a4e',90],['#c2483f',45],['#79a85a',135]];
const body=head('queue','Action queue','Plan up to 24 hours of actions; each runs for its time, then the next starts. Works offline.',`<span class="btn" style="background:var(--gold);border-color:var(--gb);color:#1c1408;font-weight:800">Skip to next</span><span class="btn">Pause</span><span class="btn" style="background:transparent">Clear</span>`)+
`<div class="bc dim" style="padding:10px 14px;display:flex;flex-direction:column;gap:6px">
 <div style="display:flex;align-items:baseline;gap:8px"><span class="lbl" style="color:var(--gold)">PLANNED</span><b style="font-size:15px;color:var(--gb)">8h 42m</b><span class="dim" style="font-size:12px">of 24h · 15h 18m free</span></div>
 <div style="height:10px;background:var(--deep);border:1px solid var(--gd);display:flex"><i style="width:${108/14.4}%;background:#5a9ec2"></i>${plan.map(p=>`<i style="width:${p[1]/14.4}%;background:${p[0]};border-left:1px solid #0d0b09"></i>`).join('')}</div></div>
<div class="bc" style="padding:14px 16px;display:flex;flex-direction:column;gap:8px;box-shadow:0 0 18px rgba(243,205,117,.18)">
 <div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:64px;height:64px">${I('fishing',48)}</div>
 <div style="flex:1"><div style="display:flex;align-items:center;gap:8px"><span class="dia"></span><span class="lbl" style="color:var(--gb);letter-spacing:3px">NOW</span></div><div style="font-size:20px;font-weight:800;margin-top:2px">Fishing · Shrimp Spot</div><div class="dim" style="font-size:12px;margin-top:2px">1h 12m / 3h · 412 / 1,000 actions</div></div>
 ${tag('STOP AT 1,000 ACTIONS','d')}</div>
 <div class="bar" style="height:10px;border-color:var(--gd)"><i style="width:41%;background:#5a9ec2"></i></div></div>
${sec('UP NEXT','4 steps')}
<div style="display:flex;flex-direction:column;gap:6px;margin-top:-6px">${steps.map(row).join('')}
 <div style="display:flex;align-items:center;gap:8px;margin:6px 0 0 6px" class="dim"><span class="dia" style="background:var(--gd)"></span><span style="font-size:12px">Then: idle.</span></div></div>`;
window.QUEUE=chrome('queue',body,'',['spot_shrimp','Fishing · Shrimp Spot','#5a9ec2',41]);
const empty=head('queue','Action queue','Plan up to 24 hours of actions; each runs for its time, then the next starts. Works offline.')+`<div class="bc dim" style="padding:10px 14px"><div style="display:flex;align-items:baseline;gap:8px"><span class="lbl" style="color:var(--gold)">PLANNED</span><b style="font-size:15px;color:var(--gb)">0m</b><span class="dim" style="font-size:12px">of 24h · 24h free</span></div><div style="height:10px;background:var(--deep);border:1px solid var(--gd);margin-top:6px"></div></div>
<div class="bc" style="padding:26px;display:flex;flex-direction:column;align-items:center;gap:10px"><div class="well" style="width:56px;height:56px">${I('queue',40)}</div><b style="font-size:15px">Nothing queued</b><div class="dim" style="font-size:12px">Use “+ Queue” on any node, recipe or monster.</div></div>`;
window.QUEUE_EMPTY=chrome('queue',empty);
})();
