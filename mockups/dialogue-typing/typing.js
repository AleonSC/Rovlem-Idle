// Dialogue typing mockup: lines write themselves out letter by letter, a soft blip per letter, and a small wobble.
// Everything is a pure function of time (render(t)), so shot.js can step it frame by frame.
const I=(n,w)=>`<img src="${n}.png" style="width:${w}px;height:${w}px;image-rendering:pixelated">`;
const LINES=[
 {who:'FOREMAN HALE',ic:'npc_guard',seg:[['New face, eh? Good. We\'re short of hands, and those trees won\'t fell themselves.']]},
 {who:'YOU',ic:'player',you:1,seg:[['Where do I start?']]},
 {who:'FOREMAN HALE',ic:'npc_guard',seg:[['Pick a tree and swing. Once you start, you '],['keep going on your own',1],[', even while you\'re away. Bring me ten logs.']]},
];
const CPS=0.026, PAUSE={',':0.14,'.':0.30,'?':0.30,'!':0.30}, GAP=0.55, POP=0.20;

// Timing table: when each letter appears, and which letters blip (every 2nd non-space letter).
const T=[];let now=0.35;
LINES.forEach((L,li)=>{L.start=now-0.12;L.chars=[];let n=0;
 L.seg.forEach(([s,b])=>{for(const c of s){L.chars.push({c,b,at:now});if(c!==' '){if(n%2==0)T.push({at:now,li,you:!!L.you});n++;}now+=CPS+(PAUSE[c]||0);}});
 L.end=now;now+=GAP;});
const TOTAL=now+1.0;

// Letters sit in no-break word spans so lines wrap between words; the full text is laid out from the start
// (hidden), so the bubble never changes size while it types.
function words(L,i){let o='<span class="w">';L.chars.forEach((ch,j)=>{if(ch.c===' ')o+='</span> <span class="w">';
 else o+=`<span class="ch${ch.b?' hb':''}" id="c${i}_${j}">${ch.c}</span>`;});return o+'</span>';}
function html(){
 const line=(L,i)=>`<div class="ln ${L.you?'you':''}" id="l${i}"><div class="well" style="width:52px;height:52px">${I(L.ic,44)}</div>
  <div class="box bub"><div class="who">${L.who}</div><div class="txt">${words(L,i)}</div><i class="nx"></i></div></div>`;
 return `<div class="bc dlg" id="dlg">
 <div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:52px;height:52px">${I('npc_guard',44)}</div>
  <div style="flex:1"><div style="font-size:26px;font-weight:800;line-height:1.1">First Day</div><div style="font-size:12px;margin-top:2px;color:var(--dim)">Foreman Hale · Camp foreman</div></div>
  <div class="chev">${I('icon_close',16)}</div></div>
 <div style="display:flex;align-items:center;justify-content:space-between"><div class="kick"><i></i>STEP 1 OF 7<i></i></div></div>
 <div class="rule"><i></i><b></b><i></i></div>
 ${LINES.map(line).join('')}
 <div class="hint" id="hint">click to skip</div>
</div>`;
}

const ease=x=>1-Math.pow(1-x,3);
const back=x=>{const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2);};
// mode: 'hop' = letters hop in, 'shake' = the bubble jiggles, 'both'
function render(t,mode){
 LINES.forEach((L,i)=>{
  const el=document.getElementById('l'+i);const k=Math.max(0,Math.min(1,(t-L.start)/0.18));
  el.style.opacity=k;el.style.transform=`translateY(${(1-ease(k))*8}px)`;
  L.chars.forEach((ch,j)=>{if(ch.c===' ')return;const s=document.getElementById(`c${i}_${j}`);const p=(t-ch.at)/POP;
   if(p<0){s.style.opacity=0;return;}
   if(p>=1||mode==='shake'){s.style.opacity=1;s.style.transform='';return;}
   const e=back(p);s.style.opacity=Math.min(1,p*3);
   s.style.transform=`translateY(${(1-e)*-7}px) scale(${0.4+0.6*e}) rotate(${(1-e)*(j%2?-14:14)}deg)`;});
  // bubble jiggle: kicked by each blip, decays fast; settles when the line is done
  const bub=el.querySelector('.bub');
  if(mode!=='hop'&&t>=L.start&&t<L.end+0.3){
   let last=-9;for(const b of T)if(b.li===i&&b.at<=t)last=b.at;
   const d=t-last,a=Math.exp(-d*18),w=Math.sin(d*55);
   bub.style.transform=`rotate(${a*w*0.55*(L.you?-1:1)}deg) translate(${a*w*1.2}px,${-a*1.5}px)`;
  }else bub.style.transform='';
  // gold "next" diamond pulses once the line has finished
  const nx=el.querySelector('.nx');const done=t>=L.end&&(i==LINES.length-1||t<LINES[i+1].start);
  nx.style.opacity=done?0.55+0.45*Math.sin((t-L.end)*7):0;
 });
 document.getElementById('hint').style.opacity=t<LINES[LINES.length-1].end?0.7:0;
}
