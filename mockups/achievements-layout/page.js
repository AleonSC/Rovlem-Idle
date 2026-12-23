// Both layouts, from the game's real skills and achievements (data.js). NOW is the owner's save as his screenshot shows it
// (13 unlocked, 18.8K coins); LATE is made up.
const A='../../Assets/Resources/Art/',M='../achievements-layout/art/',im=(p,w,c='',st='')=>`<img class="${c}" src="${A+p}.png" style="width:${w}px;height:${w}px;${st}">`;
const fmt=n=>n<10000?Math.floor(n).toLocaleString('en-US'):n<1e6?+(n/1e3).toFixed(n<1e5?1:0)+'K':+(n/1e6).toFixed(1)+'M';
const LVN=['Apprentice','Adept','Expert','Master','Legend'],LV=[10,25,50,75,99],ACT=[100,1000,10000];
const NOW={lv:{woodcutting:23,mining:38,sailing:24,cartography:6,husbandry:10,smithing:3,cooking:3,fishing:2},act:{woodcutting:829,mining:2140,sailing:931,cartography:80,husbandry:99,smithing:21,cooking:24,fishing:9},
 v:{total:124,proficiency:27,kills:0,pets:1,items:4,completion:3,sales:8400,spent:3100}};
const LATE={lv:{woodcutting:99,mining:92,fishing:81,foraging:77,thieving:99,sailing:68,cartography:75,farming:99,husbandry:54,smithing:88,cooking:99,crafting:63,fletching:51,inscription:42,devotion:77,herblore:58,arcana:36,construction:28,melee:86,ranged:55,magic:47,questing:26,hitpoints:84},act:{},
 v:{total:1571,proficiency:99,kills:4141,kill_straw_dummy:1200,kill_wooden_dummy:640,kill_armoured_dummy:310,kill_chicken:820,kill_goblin:640,kill_bandit:412,kill_skeleton:88,kill_troll:31,deaths:1,caught:64,pets:9,items:61,completion:58,sales:6e6,spent:8e5,quest_hen_thief:1,quest_the_hollow_star:1,edge_of_world:1}};
for(const s of SK)LATE.act[s[0]]=Math.round(Math.pow(LATE.lv[s[0]]/60,3)*4200);
let S0=NOW;
const val=a=>{const id=a[0],m=id.match(/^(lvl|act)_(.+)_(\d+)$/);if(m)return m[1]=='lvl'?S0.lv[m[2]]||1:S0.act[m[2]]||0;const k=id.replace(/_\d+$/,'').replace(/_all$/,'');return S0.v[id]??S0.v[k]??0};
const by=id=>ACH.find(a=>a[0]==id),got=a=>val(a)>=a[6],pc=a=>Math.min(1,val(a)/a[6]);
const count=l=>`${l.filter(got).length} / ${l.length}`;
const skillOf=id=>SK.find(s=>s[0]==id);
/** Every row or banner: its steps in order. Skills have five levels and three action counts; the rest what the game has. */
const ladder=id=>{const s=skillOf(id);if(s)return {id,n:s[1],c:s[2],art:'Skills/'+id,lv:S0.lv[id]||1,steps:LV.map(l=>by(`lvl_${id}_${l}`)),acts:ACT.map(n=>by(`act_${id}_${n}`)).filter(Boolean)};
 const f=(n,art,ids,marks)=>({id,n,c:'#d9ad55',art,steps:ids.map(by),acts:[],marks});
 return {total:()=>f('Total level','Skills/statistics',[50,100,250,500,1000].map(n=>'total_'+n),[50,100,250,500,'1K']),proficiency:()=>f('Proficiency','Ui/icon_proficiency',['proficiency_50','proficiency_99'],[50,99]),
  quests:()=>f('Quests','Skills/questing',ACH.filter(a=>a[0].startsWith('quest_')).map(a=>a[0])),edge:()=>f("World's edge",'Skills/cartography',['edge_of_world','solid_rude']),
  kills:()=>({...f('Kills','Skills/combat',[10,100,1000,10000].map(n=>'kills_'+n),[10,100,'1K','10K']),c:'#c2483f'})}[id]()};
const GRP=[['GATHERING',SK.filter(s=>s[3]=='Gathering').map(s=>s[0])],['PROCESSING',SK.filter(s=>s[3]=='Processing').map(s=>s[0])],['COMBAT, QUESTS AND MORE',['melee','ranged','magic','hitpoints','questing','total','proficiency','quests','edge']]];
/* ---- shared parts ---- */
const side=()=>{const sk=id=>{const s=skillOf(id),l=S0.lv[id]||1;return `<div class="ent sk"><div class="tile" style="border-color:${s[2]}">${im('Skills/'+id,20)}</div><div class="col"><div class="ln"><span>${s[1]}</span><span><small>LV</small><b>${l}</b></span></div><div class="xb"><i style="width:${(l*37)%90+5}%;background:${s[2]}"></i></div></div></div>`};
 const en=(ic,n,c,s)=>`<div class="ent ${s?'sel':''}"><div class="tile">${im('Skills/'+ic,20)}</div><span>${n}</span><span class="chipx">${c}</span></div>`,done=ACH.filter(got).length;
 return `${fold('TOWN',1)}${en('bank','Bank','')}${en('shop','Shop','')}${fold('ACTIVITY',0)}${fold('GATHERING',1)}${GRP[0][1].map(sk).join('')}${fold('PROCESSING',0)}${fold('COMBAT SKILLS',0)}${fold('QUESTS',0)}${fold('COLLECTION',1)}${en('pets','Pets',S0.v.pets+'/24')}${en('completion','Completion log',S0.v.completion+'%')}${en('achievements','Achievements',done+'/'+ACH.length,1)}${en('statistics','Statistics','')}${en('wiki','Wiki','')}`};
const page=(body,cls='')=>{let h=chrome('achievements',['thieving','Thieving: Farmer','#9a72c4',40],body);h=h.replace(/<div class="fold">[\s\S]*?(?=<\/div><div class="content">)/,side()).replace('Total level 217','Total level '+S0.v.total);return `<div class="F X PA RB ${cls}">${h}</div>`};
const coins=()=>fmt(ACH.filter(got).reduce((t,a)=>t+a[7],0));
const hd=()=>{const n=ACH.filter(got).length;return `<div class="hd"><div class="l"><div class="frame" style="width:52px;height:52px">${im('Skills/achievements',40)}</div><i></i><b class="dia"></b></div>${plank('ACHIEVEMENTS',1)}<div class="r"><b class="dia"></b><i></i><div class="tot"><b>${n}</b> / ${ACH.length}<div class="bar"><i style="width:${n/ACH.length*100}%"></i></div></div><div class="tot">${im('Items/coins',22)}<b>${coins()}</b> earned</div></div></div>`};
const CAT=[['Skills','statistics'],['Combat','combat'],['Collection','pets'],['Wealth','shop']];
const tabs=on=>`<div class="tabs4">${CAT.map(c=>{const l=ACH.filter(a=>a[3]==c[0]);return `<div class="tb4 g3 ${c[0]==on?'on':''}">${im('Skills/'+c[1],26)}<span>${c[0]}</span><em>${count(l)}</em></div>`}).join('')}</div>`;
const next=n=>ACH.filter(a=>!got(a)).map((a,i)=>[a,i]).sort((x,y)=>pc(y[0])-pc(x[0])||x[1]-y[1]).slice(0,n).map(x=>x[0]);
const colOf=a=>(skillOf(a[4])||[0,0,'#d9ad55'])[2];
const togo=a=>{const d=fmt(a[6]-val(a)),one=d=='1',k=a[0].slice(0,3);return k=='lvl'||k=='tot'?`${d} level${one?'':'s'} to go`:k=='act'?`${d} action${one?'':'s'} to go`:k=='kil'?`${d} kills to go`:`${d} to go`};
const icon=(a,w)=>im('Skills/'+a[5],w);
const nx=a=>`<div class="nx g3"><div class="well" style="border-color:${colOf(a)}">${icon(a,40)}</div><div class="tx"><div class="nm">${a[1]}</div><div class="go"><b>${togo(a)}</b><span>${im('Items/coins',14)}${fmt(a[7])}</span></div><div class="bar"><i style="width:${pc(a)*100}%;background:${colOf(a)}"></i></div></div></div>`;
/** The picked row's card: every step with its reward; the ones in progress with a bar. */
const DL=['21 Dec','28 Dec','9 Jan','2 Feb','17 Mar'],DA=['20 Dec','30 Dec','24 Jan'];
const pick=id=>{const L=ladder(id),all=[...L.steps,...L.acts],live=new Set([L.steps.find(a=>!got(a)),L.acts.find(a=>!got(a))]);
 const st=(a,t,d,q='gem')=>{const g=got(a),on=live.has(a);return `<div class="stp ${g?'g':on?'on':''}"><i class="${q}"></i><div class="tx"><div><span>${t}</span>${g?`<em class="ok">${im('Ui/icon_success',12)}${d}</em>`:`<em>${im('Items/coins',13)}${fmt(a[7])}</em>`}</div>${on?`<div class="pb"><div class="bar"><i style="width:${pc(a)*100}%;background:${L.c}"></i></div><small>${fmt(val(a))} / ${fmt(a[6])}</small></div>`:''}</div></div>`};
 return `<div class="pk bc g2"><div class="ph"><div class="frame">${im(L.art,64)}${L.lv?`<span class="tag ft">LV ${L.lv}</span>`:''}</div><div><div class="big">${L.n}</div><div class="cnt"><b>${all.filter(got).length}</b> / ${all.length} unlocked</div></div></div>
 ${L.lv?sec('LEVELS'):sec('STEPS')}${L.steps.map((a,i)=>st(a,L.lv?`${LVN[i]} <u>level ${LV[i]}</u>`:a[1],DL[i])).join('')}${L.acts.length?sec('ACTIONS')+L.acts.map((a,i)=>st(a,ACT[i].toLocaleString('en-US')+' actions',DA[i],'sq')).join(''):''}</div>`};
/* ---- A: ladders ---- */
const marks=(L)=>{const n=L.steps.length,first=L.steps.findIndex(a=>!got(a)),k=first<0?n-1:first-1+(first?((val(L.steps[first])-L.steps[first-1][6])/(L.steps[first][6]-L.steps[first-1][6])):0),fill=Math.max(0,k)/(n-1);
 const track=L.id!='quests'&&L.id!='edge';
 return `<div class="trk n${n}">${track?`<div class="ln2" style="right:${100-(n-1)*25}%"></div><div class="ln2 f" style="width:${fill*(n-1)*25}%;background:${L.c}"></div>`:''}${L.steps.map((a,i)=>`<i class="gem ${got(a)?'g':i==first||!track?'on':''}" style="left:${i*25}%"></i>`).join('')}</div><div class="ac">${L.acts.map((a,i,l)=>`<i class="${got(a)?'g':!i||got(l[i-1])?'on':''}"></i>`).join('')}</div>`};
const rowA=(id,on)=>{const L=ladder(id),all=[...L.steps,...L.acts],d=all.filter(got).length;return `<div class="ra ${on?'sel':''} ${d==all.length?'full':d?'':'none'}"><div class="well" style="border-color:${L.c}">${im(L.art,L.art.startsWith('Ui')?24:30)}</div><div class="nmA"><b>${L.n}</b><small>${L.lv?'Level '+L.lv:L.id=='total'?fmt(S0.v.total):L.id=='proficiency'?'Best '+S0.v.proficiency:count(all)}</small></div>${marks(L)}</div>`};
const colA=(g,i,on)=>`<div class="ca bc dim"><div class="chd"><b class="dia"></b>${g[0]}<em>${count(g[1].flatMap(id=>{const L=ladder(id);return[...L.steps,...L.acts]}))}</em></div><div class="lg"><span class="t5">${LV.map((l,k)=>`<i style="left:${k*25}%">${l}</i>`).join('')}</span><span class="t3">${i<2?'<i>100</i><i>1K</i><i>10K</i>':''}</span></div>${g[1].map(id=>rowA(id,id==on)).join('')}</div>`;
const strip=`<div class="nxs">`;
const optA=on=>`${hd()}${sec('NEXT UP','closest first')}${strip}${next(4).map(nx).join('')}</div>${tabs('Skills')}<div class="ba">${GRP.map((g,i)=>colA(g,i,on)).join('')}${pick(on)}</div>`;
/* ---- B: the hall of banners ---- */
const Y0=103,GAP=31,TOP=v=>Y0+v*GAP; // rung i hangs at Y0 + i*GAP px
const cut=L=>{const i=L.steps.findIndex(a=>!got(a));if(i<0)return null;const lo=i?L.steps[i-1][6]:0,f=Math.min(1,(val(L.steps[i])-lo)/(L.steps[i][6]-lo));return (i?TOP(i-1)+14:Y0-24)+f*(i?GAP-6:18)};
const ban=(id,on)=>{const L=ladder(id),n=L.steps.length,full=TOP(n-1)+16,c=cut(L),mk=L.marks||LV,key=id;
 return `<div class="bn ${on?'sel':''} ${c==null?'done':''}"><div class="gh" style="height:${full}px"></div><div class="cl" style="height:${c??full}px;background-image:url(${M}cloth_${key}.png)"></div>${c==null?`<img class="tl" src="${M}tail_${key}.png" style="top:${full}px">`:`<img class="rl" src="${M}roll_${key}.png" style="top:${c-2}px">`}<img class="rod" src="${M}rod.png">
 <div class="ic">${im(L.art,40)}</div><div class="bnm">${L.n}</div>${L.acts.length?`<div class="ac">${L.acts.map((a,i,l)=>`<i class="${got(a)?'g':!i||got(l[i-1])?'on':''}"></i>`).join('')}</div>`:''}
 ${L.steps.map((a,i)=>`<div class="rg ${got(a)?'g':i==L.steps.findIndex(x=>!got(x))?'on':''}" style="top:${TOP(i)-9}px"><i class="gem"></i><span>${mk[i]}</span></div>`).join('')}</div>`};
const feat=a=>{const g=got(a),art=a[0].startsWith('prof')?'Ui/icon_proficiency':'Skills/'+a[5];return `<div class="ft2 g3 ${g?'g':''}">${im(art,30)}<div><b>${a[1].replace('The Lantern in the Reeds','Lantern in the Reeds')}</b><small>${g?'Unlocked':a[6]==1?(a[0].startsWith('quest')?'Quest':'Not yet'):val(a)+' / '+a[6]}</small></div></div>`};
const FEATS=['proficiency_50','proficiency_99','quest_hen_thief','quest_the_hollow_star','quest_beyond_the_tear','quest_lantern_in_the_reeds','edge_of_world','solid_rude'];
const R1=[...GRP[0][1],'melee','ranged','magic'],R2=[...GRP[1][1],'hitpoints','questing','total'];
const nxL=n=>`<div class="nl bc dim g2">${sec('NEXT UP','closest first')}${next(n).map(a=>`<div class="nr"><div class="well" style="border-color:${colOf(a)}">${icon(a,24)}</div><div class="tx"><div><span>${a[1]}</span><em>${togo(a).replace(' to go','')}</em></div><div class="bar"><i style="width:${pc(a)*100}%;background:${colOf(a)}"></i></div></div></div>`).join('')}</div>`;
const hall=(cat,inner,on,n=4)=>`<img class="hall" src="${A}MenuScene/hall_day.png"><div class="shade"></div>${hd()}${tabs(cat)}<div class="bb"><div class="wl">${inner}</div><div class="rt">${on}${nxL(n)}</div></div>`;
const optB=on=>hall('Skills',`<div class="bns">${R1.map(id=>ban(id,id==on)).join('')}</div><div class="bns">${R2.map(id=>ban(id,id==on)).join('')}</div>${sec('FEATS')}<div class="shf">${FEATS.map(id=>feat(by(id))).join('')}</div>`,pick(on));
/* ---- the Combat tab, both ways: the kills ladder, the 15 monsters, two feats ---- */
const MON=ACH.filter(a=>a[0].startsWith('kill_')),mon=(a,w)=>im('Monsters/'+a[0].slice(5,-4),w,val(a)?'':'dark'),mst=a=>got(a)?'g':val(a)?'on':'no',mct=a=>got(a)?'100':val(a)+' / 100';
const FC=['deaths_1','caught_100'];
const optAC=()=>`${hd()}${sec('NEXT UP','closest first')}${strip}${next(4).map(nx).join('')}</div>${tabs('Combat')}<div class="ba"><div class="ca bc dim sm"><div class="chd"><b class="dia"></b>KILLS AND FEATS</div>${[['kills_10','kills_100','kills_1000','kills_10000'],FC].flat().map(id=>{const a=by(id),g=got(a);return `<div class="ra ${g?'':'none'}"><div class="well">${icon(a,30)}</div><div class="nmA"><b>${a[1]}</b><small>${g?'Unlocked':fmt(val(a))+' / '+fmt(a[6])}</small></div><i class="gem ${g?'g':''} end"></i></div>`}).join('')}</div>
 <div class="ca bc dim"><div class="chd"><b class="dia"></b>MONSTERS<small>100 of each</small><em>${count(MON)}</em></div><div class="mg">${MON.map(a=>`<div class="mt2 g3 ${mst(a)}">${mon(a,64)}<b>${a[1].replace(' hunter','')}</b>${mst(a)=='on'?`<div class="bar"><i style="width:${pc(a)*100}%;background:#c2483f"></i></div>`:''}<small>${got(a)?'Unlocked':mct(a)}</small></div>`).join('')}</div></div>${pick('kills')}</div>`;
const optBC=()=>hall('Combat',`<div class="cmb"><div class="kb">${ban('kills',1)}</div><div class="tro">${MON.map(a=>`<div class="tr2 ${mst(a)}"><div class="shd"><img src="${M}shield${got(a)?'_g':''}.png">${mon(a,96)}</div>${plank(a[1].replace(' hunter',''))}<small>${got(a)?im('Ui/icon_success',12)+'Unlocked':mct(a)}</small></div>`).join('')}</div></div>${sec('FEATS')}<div class="shf two">${FC.map(id=>feat(by(id))).join('')}</div>`,pick('kills'),8);
const put=(id,st,f)=>{S0=st;return `<div id="${id}" style="width:max-content">${f()}</div>`};
S0=NOW;console.log('unlocked',ACH.filter(got).length,'of',ACH.length,'coins',coins(),'| next:',next(9).map(a=>a[1]+' '+pc(a).toFixed(2)).join('; '));
document.getElementById('out').innerHTML=put('a-ladders',NOW,()=>page(optA('sailing'),'OA'))+put('a-ladders-combat',LATE,()=>page(optAC(),'OA'))+put('b-banners',NOW,()=>page(optB('sailing'),'OB'))+put('b-banners-late',LATE,()=>page(optB('woodcutting'),'OB'))+put('b-banners-combat',LATE,()=>page(optBC(),'OB'));
