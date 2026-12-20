// Construction unlock mockup: the skill is locked until you explore the Abandoned Shack on the Cartography map.
window.LOCKED=['construction'];window.NOHOME=true;
const PROC_L=[['smithing','Smithing',14,30],['cooking','Cooking',12,50],['crafting','Crafting',9,70],['fletching','Fletching',6,40],['construction','Construction',1,0]];
PROC.splice(0,PROC.length,...PROC_L);
gather.forEach(g=>{g[2]=Math.max(2,Math.round(g[2]/4));});gather.find(g=>g[0]=='cartography')[2]=4;
const steps=(list)=>list.map((s,i)=>`<div class="step ${s[2]}"><span class="n">${s[2]=='done'?'✓':i+1}</span><div><div>${s[0]}</div><div class="sub">${s[1]}</div></div>${s[3]!=null?`<div class="bar"><i style="width:${s[3]}%;background:#c2a05a"></i></div>`:''}</div>`).join('');
const gv=(ic,t,d)=>`<div class="gives">${I(ic,28)}<div><div>${t}</div><div class="dim">${d}</div></div></div>`;

// 1: Construction locked: its page says where to find it
window.GAINS=[['log_normal','+24','Logs']];
S.push(chrome('construction',['log_normal','Woodcutting · Tree','#79a85a',40],`
 <div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:64px;height:64px">${I('construction',52,'filter:grayscale(1) brightness(.5)')}<img class="lk" src="lock.png" style="position:absolute;right:-6px;bottom:-6px;width:20px;height:20px"></div>
  <div style="flex:1"><div style="display:flex;align-items:baseline;gap:10px"><span style="font-size:26px;font-weight:800">Construction</span><span class="tag d">NOT LEARNED</span></div>
  <div class="dim" style="font-size:13px;margin-top:4px">Build furniture and fix up a home of your own. First you need somewhere to build.</div></div></div>
 <div class="roomwrap"><div class="room"><div class="room shack" style="position:absolute;inset:0;filter:grayscale(.6) brightness(.7)"></div><div class="veil">${kick('◆ SOMEWHERE OUT THERE ◆')}<div style="font-size:18px;font-weight:800;color:#f3cd75">An empty shack is waiting to be found</div><div class="dim" style="font-size:12px">Hale: "Folk say there's an old shack in the fields north-west of camp. Nobody's lived there in years."</div></div></div></div>
 <div style="display:flex;gap:14px">
  <div class="bc" style="flex:1;padding:12px 14px">${sec('HOW TO LEARN IT','with Cartography')}
   ${steps([['Reach Cartography level 5','you are level 4','now',80],['Chart the fields north-west of camp','the shack is on tile 7,10','',null],['Explore the Abandoned Shack','claim it and learn Construction','',null]])}
   <div style="display:flex;justify-content:center;margin-top:12px">${ribbon('OPEN THE MAP',240)}</div></div>
  <div class="bc" style="width:380px;padding:12px 14px">${sec('WHAT IT OPENS')}
   ${gv('construction','The Construction skill','planks, nails, then furniture')}
   ${gv('home','Your Home','the shack, then four rooms as you build')}
   ${gv('plank','Repairs first','your first builds fix the shack up')}
   ${gv('ribbon_goblin','Ribbon Boards','hang monster ribbons for bonus damage')}</div></div>`,
 '1 · Before it is found, Construction shows LOCKED in the skill list (and the Home button is locked). Its page says where to find it.'));

// 3: exploring the shack: you claim it and learn the skill
const shackRoom=(cls,extra='')=>`<div class="room ${cls}">${P('player',300,FL)}${extra}</div>`;
window.LOCKED=[];window.NOHOME=false;PROC[4][2]=1;
window.GAINS=[['construction','NEW','Construction']];
const claim=`<div class="pop newskill" style="left:300px;top:110px;width:520px;padding-bottom:18px">
 <div class="phead">${plank('◆ NEW SKILL ◆')}<span class="x">${I('icon_close',14)}</span></div>
 <div style="display:flex;align-items:center;gap:16px;padding:14px 24px 4px"><div class="frame" style="width:84px;height:84px">${I('construction',72)}</div>
  <div><div style="font-size:24px;font-weight:800;color:#f3cd75">Construction</div><div style="font-size:13px;line-height:1.45;margin-top:4px">You push the door open. Dust, cobwebs, a hole in the roof... but the walls still stand. <b style="color:var(--gb)">It's yours now.</b></div></div></div>
 <div style="padding:8px 24px 0">${rule}<div style="font-size:12px;line-height:1.6;margin-top:8px">${I('home',16,'vertical-align:-3px')} The Home button (top bar) now opens your shack.<br>${I('plank',16,'vertical-align:-3px')} Your first builds repair it. Fixed up, it becomes your Hall.<br>${I('coins',16,'vertical-align:-3px')} Found inside: <b style="color:var(--gb)">300 coins, 20 Planks</b></div></div>
 <div style="display:flex;justify-content:center;margin-top:14px">${ribbon('START REPAIRS',240)}</div></div>`;
S.push(chrome('home',['survey_grassland','Cartography · Abandoned Shack','#c2a05a',100],`${shead('Abandoned Shack','0 of 4 repairs · Construction Lv 1','<span class="btns">EDIT ROOM</span>')}<div class="roomwrap">${shackRoom('shack')}</div>${repairs(0)}<div class="shade"></div>${claim}`,
 '3 · Exploring the shack claims it: Construction is learned, the Home button unlocks and opens the shack.'));

// 4: the first builds are repairs
window.GAINS=[['plank','-6','Planks'],['nails_bronze','-10','Bronze Nails']];
S.push(chrome('home',['plank','Construction · Patch the walls','#c2804a',55],`${shead('Abandoned Shack','1 of 4 repairs · Construction Lv 3','<span class="btns">EDIT ROOM</span>')}<div class="roomwrap">${shackRoom('shack1')}</div>${repairs(1)}`,
 '4 · The first Construction builds are repairs, shown on the shack as they finish (the floor is mended). After the fourth it becomes the Hall and Edit room opens.'));
function shead(t,sub,right){return `<div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:52px;height:52px">${I('poi_shack',44)}</div><div><div style="font-size:26px;font-weight:800;line-height:1.1">${t}</div><div class="dim" style="font-size:12px;margin-top:2px">${sub}</div></div><div style="margin-left:auto;display:flex;gap:8px;align-items:center">${right}</div></div>`;}
function repairs(done){
 const R=[['plank',1,'Mend the floor',[['plank','6']],'4.0s',40],['plank',3,'Patch the walls',[['plank','10']],'5.0s',60],['nails_bronze',6,'Fix the roof',[['plank','8'],['nails_bronze','15']],'6.0s',90],['crate',9,'Hang a new door',[['plank','12'],['bar_bronze','2']],'6.0s',120]];
 return `<div class="grp">${I('chevron_down',12)}◆ REPAIR THE SHACK ◆<small style="font-size:11px;letter-spacing:0;color:var(--dim);font-weight:400">${done} / 4 · the first Construction recipes, once each</small><i></i></div>
 <div style="display:flex;gap:12px">${R.map((r,i)=>`<div class="ncard ${i<done?'done':''} ${i==done&&done>0?'on':''} ${r[1]>(done?3:1)?'lockc':''}"><div class="art">${I(r[0],80)}<span class="lv">LV ${r[1]}</span>${i<done?'<span class="ok">DONE</span>':''}</div><div class="t">${r[2]}</div><div class="in">${r[3].map(x=>`<span>${I(x[0],18)}${x[1]}</span>`).join('')}</div><div class="bt">${timer(r[4],r[5],i==done&&done>0?55:0)}</div></div>`).join('')}
 <div class="bc" style="flex:1;padding:12px 14px;font-size:12px;line-height:1.5">${sec('AFTER REPAIRS')}The shack becomes your <b style="color:var(--gb)">Hall</b>: Edit room opens and the furniture recipes follow. Planks come from the shop or Woodcutting logs; Bronze Nails from Smithing.</div></div>`;
}
