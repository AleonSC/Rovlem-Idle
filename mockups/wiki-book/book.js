const ART='../../Assets/Resources/Art/';
const ROCKS=[['copper','Copper',1],['tin','Tin',1],['clay','Clay',1],['iron','Iron',10],['silver','Silver',20],['coal','Coal',30],['titanium','Titanium',40],['gold','Gold',45],['duskite','Duskite',50],['starsteel','Starsteel',60],['skyshard','Skyshard',70],['aurorite','Aurorite',80],['amethyst','Amethyst',20],['sapphire','Sapphire',40]];
const a=(p,c='')=>`<img class="${c}" src="${ART+p}.png">`;
const TABS=[['Skills/wiki','All','#5b3a22'],['Skills/bank','Items','#7a5a24'],['Skills/statistics','Skills','#41602f'],['Nodes/rock_copper','Nodes','#855'],['Skills/combat','Monsters','#7a2f27'],['Pets/pet_arcana','Pets','#5b4279'],['Skills/gear','Upgrades','#2f5670'],['Skills/questing','Quests','#80602a'],['Skills/achievements','Topics','#4a4a46']];
const tabs=short=>`<div class="tabs">${TABS.map(t=>`<div class="tb ${t[1]=='Nodes'?'on':''}" style="background:${t[2]}">${a(t[0])}${short&&t[1]!='Nodes'?'':t[1]}</div>`).join('')}</div>`;
const find=`<div class="find">${a('Skills/wiki')}<u>rock</u><span>Clear</span></div>`;
const list=n=>`${find}<div class="hd">NODES<small>17 found</small><i></i></div><div class="rows">${ROCKS.slice(0,n).map((r,i)=>`<div class="rw ${i?'':'on'}">${a('Nodes/rock_'+r[0])}<b>${r[1]} Rock</b><i></i><s>Mining Lv ${r[2]}</s></div>`).join('')}</div>
<div class="turn"><div class="off">${a('Ui/chevron_left')}Back</div>Page 1 of 2<div>Next${a('Ui/chevron_right')}</div></div>`;
const entry=`<div class="pic" style="background-image:linear-gradient(#16110d,#16110d)"><div style="position:absolute;inset:-22px 0;background:url(${ART}Backdrops/mining.png) 50% 78%/cover"></div>${a('Nodes/rock_copper')}</div>
<h1>Copper Rock</h1>
<div class="by"><span class="it lk2">${a('Skills/mining')}Mining</span><span class="it">Lv 1</span><span class="it">${a('Ui/icon_xp')}6 xp</span><span class="it">${a('Ui/icon_proficiency')}6 xp</span></div>
<p class="fl2">A lump of rock streaked with green-orange copper. Everyone starts here.</p>
<div class="hd">OVERVIEW<i></i></div>
<div class="nm3"><div><small>ACTION TIME</small><b>2.6s</b><em class="up">base 2.9s</em></div><div><small>EXTRA ORE</small><b>3.6%</b><em class="up">base 0%</em></div><div><small>TIMES DONE</small><b>66</b><em>by you</em></div></div>
<div class="hd">GIVES<i></i></div>
<div class="gv">${a('Items/ore_copper')}<div>1 × <b>Copper Ore</b></div><span>100%</span>${a('Ui/chevron_right','c')}</div>`;

// The book, drawn in 3 px pixels. Pages: [x,y,w,h] in book pixels; spine 'l'/'r' = the side of the page that dips.
function book(cv,W,H,cover,pages){
 const P=3,w=Math.ceil(W/P),h=Math.ceil(H/P);cv.width=w;cv.height=h;cv.style.width=w*P+'px';cv.style.height=h*P+'px';
 const g=cv.getContext('2d');let s=7;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;
 const R=(c,x,y,ww,hh)=>{g.fillStyle=c;g.fillRect(x,y,ww,hh)};
 const [cx,cy,cw,ch]=cover;
 R('rgba(0,0,0,.35)',cx+3,cy+4,cw,ch+2);
 R('#1a0f08',cx,cy+1,cw,ch-2);R('#1a0f08',cx+1,cy,cw-2,ch);
 R('#5a2f1c',cx+1,cy+1,cw-2,ch-2);R('#7a4427',cx+1,cy+1,cw-2,1);R('#3d1e11',cx+1,cy+ch-3,cw-2,2);
 for(let i=0;i<cw*ch/22;i++)R(rnd()<.5?'#512917':'#643621',cx+2+rnd()*(cw-4)|0,cy+2+rnd()*(ch-5)|0,1,1);
 // brass corners
 for(const [x,y,dx,dy] of [[cx,cy,1,1],[cx+cw-1,cy,-1,1],[cx,cy+ch-1,1,-1],[cx+cw-1,cy+ch-1,-1,-1]])
  for(let i=0;i<13;i++)for(let j=0;j<13-i;j++)R(i==0||j==0||i+j==12?'#8a6a2c':i+j<5?'#f3cd75':'#d9ad55',x+dx*i,y+dy*j,1,1);
 for(const [x,y,pw,phh,sp] of pages){
  // stacked sheets under the leaf, on the outer edge and the bottom
  for(let k=4;k>0;k--){const o=sp=='l'?k:-k;R(k%2?'#b99a68':'#d9c294',x+(sp=='l'?0:-k),y+1,pw+k,phh+k-1);}
  R('#8a6a42',x,y+phh+4,pw,1);
  R('#e6d2a6',x,y,pw,phh);
  for(let i=0;i<pw*phh/30;i++)R(rnd()<.5?'#e0ca9b':'#ebdab2',x+rnd()*pw|0,y+rnd()*phh|0,1+rnd()*3|0,1);
  // worn, darker outer edges
  for(let i=0;i<pw;i++){if(rnd()<.6)R('#d3b982',x+i,y,1,1+rnd()*2|0);if(rnd()<.7)R('#d3b982',x+i,y+phh-1-(rnd()*2|0),1,3);}
  for(let j=0;j<phh;j++)R('#d3b982',sp=='l'?x+pw-1-(rnd()*2|0):x,y+j,1+rnd()*2|0,1);
  // the dip into the spine, in steps
  [[1,.4],[1,.31],[2,.23],[2,.17],[3,.12],[3,.08],[4,.05],[5,.025]].reduce((o,[n,al])=>{R(`rgba(70,40,15,${al})`,sp=='l'?x+o:x+pw-o-n,y,n,phh);return o+n},0);
 }
}
function put(cv,...r){book(document.getElementById(cv),...r)}
let html=chrome('wiki',null,'@@').replace('class="content"','class="content wk"').replace('@@',`<div class="stage"><canvas id="c0"></canvas>${tabs()}
 <div class="title"><span class="plank big" style="height:44px"><span style="font-size:20px">WIKI</span></span></div>
 <div class="leaf" style="left:152px;top:78px;width:462px;height:704px;gap:12px">${list(14)}</div>
 <div class="leaf" style="left:680px;top:78px;width:462px;height:704px;gap:13px">${entry}</div></div>`);
desk.innerHTML=html;
phone.innerHTML=[0,1].map(i=>`<div class="ph"><canvas id="p${i}"></canvas>${tabs(1)}<div class="title"><span class="plank"><span>WIKI</span></span></div>
 <div class="leaf">${i?`<div class="back">${a('Ui/chevron_left')}Back to the list</div>`+entry:list(11)}</div></div>`).join('');
put('c0',1209,836,[36,11,358,262],[[43,17,172,247,'r'],[215,17,172,247,'l']]);
for(const i of [0,1])put('p'+i,390,780,[2,29,126,229],[[6,32,118,220,'l']]);
