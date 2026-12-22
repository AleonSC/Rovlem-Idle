// Every card is built from data.js: the game's real skills, names, texts, levels and prices (dumped from ContentDb).
const A='../../Assets/Resources/Art/',im=(p,c='')=>`<img class="${c}" src="${A+p}.png">`;
const BG=l=>`<img class="bg" src="../shop-skills-fit/bg_${l}.png">`;
const upA=u=>'Upgrades/'+u.art;
const srch=`<div class="search" style="width:220px;height:36px">${I('magnifier',16)}Search the shop…</div>`;
const hd=`<div class="hd"><div><div class="frame" style="width:52px;height:52px">${I('shop',40)}</div></div>${plank('SHOP',1)}<div style="justify-content:flex-end">${srch}</div></div>`;
const tabs=`<div class="stabs">${[['Items/compost','Supplies'],['Skills/shop','Skills',1],['Skills/appearance','Cosmetics'],['Items/coins','Sell items']].map(t=>`<div class="stab g3 ${t[2]?'on':''}"><i style="left:18px"></i><i style="right:18px"></i><img src="${A+t[0]}.png" style="width:28px;height:28px">${t[1]}</div>`).join('')}</div>`;
const chips=id=>`<div class="chips">${Object.keys(SHOP).map(k=>`<div class="ch ${k==id?'on':''}">${im('Skills/'+k).replace('<img','<img style="width:22px;height:22px"')}${k==id?SHOP[k].n:''}${SHOP[k].kind!='Combat'?'<i></i>':''}</div>`).join('')}</div>`;
// The state shown: skill level, how much of each line is owned, bars in the bank.
const DEF={lvl:72,tools:3,workers:2,Efficiency:12,Thrift:4,Surplus:2,Explore:1,bars:340,outfit:1};
const worker=u=>u.d.replace(/^\w+ (\w+(?: \w+)*) works alongside you: /,'').replace('. Workers give no XP',', no XP'); // one line: "3x Cooking items, no XP"
const foreman=(s,w)=>`Your ${w} gather at a node you pick while you train something else, at 25% speed, no XP`;
/** One line of the shop as a card's parts. */
function lines(id,o){
 const s=SHOP[id],st=Object.assign({},DEF,o),need=l=>`Requires level ${l}`,out={u:[],c:[],g:[]};
 const tier=(list,own,title,art,verb)=>{const all=own>=list.length,u=list[Math.min(own,list.length-1)],lock=!all&&u.lv>st.lvl;
  return {title,n:u.n,art:art(u),d:u.k=='Worker'?worker(u):u.d,count:`${own} / ${list.length}`,verb,pips:list.map((x,i)=>[art(x),i<own?'o':i==own?'x':'',x.k=='Worker'?(i+2)+'×':x.n.split(' ')[0]]),
   mat:!all&&u.mat?[u.mat[0],Math.min(st.bars,u.mat[1]),u.mat[1],u.mat[2]]:null,lv:lock?u.lv:0,why:lock?need(u.lv):null,own:all?'ALL '+verb.toUpperCase():null,cost:u.cost,can:!lock&&!all&&(!u.mat||st.bars>=u.mat[1])}};
 const line=u=>{const l=u.lv>st.lvl?0:(st[u.k]||0);let why=null;
  if(u.lv>st.lvl)why=need(u.lv);
  else if(/treatise|abundance|drill/.test(u.art))why=u.art=='treatise'?`Requires ${s.kind=='Combat'?'Training':'Encyclopedia'} level 20`:u.art=='abundance'?'Requires Surplus level 10':'Hire everyone first';
  return {n:u.n.replace(s.n+' ',''),full:u.n,art:upA(u),d:u.k=='Foreman'?foreman(s,'crew'):u.d,bar:u.max>1&&!why?[l,u.max]:null,note:u.max==0?'No level cap':'',lv:u.lv>st.lvl?u.lv:0,why,cost:Array.isArray(u.cost)?u.cost[l]:u.cost,can:!why}};
 const T=s.ups.filter(u=>u.k=='Tool'),W=s.ups.filter(u=>u.k=='Worker');
 if(T.length)out.u.push(tier(T,st.tools,'Tools',upA,'owned'));
 for(const k of['Efficiency','Explore','Thrift','Surplus'])s.ups.filter(u=>u.k==k).forEach(u=>out.u.push(line(u)));
 if(W.length)out.c.push(tier(W,st.workers,'Workers',upA,'hired'));
 for(const k of['Foreman','Drill'])s.ups.filter(u=>u.k==k).forEach(u=>out.c.push(line(u)));
 if(s.held.length)out.g.push(tier(s.held,st.tools,'Spyglass',u=>'Items/'+u.art,'bought'));
 s.gear.forEach((g,i)=>out.g.push({n:g.n,art:'Items/'+g.art,d:g.d,lv:g.lv>st.lvl?g.lv:0,why:g.lv>st.lvl?need(g.lv):null,own:i==0&&st.outfit?'WEARING':null,cost:g.cost,can:g.lv<=st.lvl}));
 return out}
const rib=(c,w)=>`<div class="${c.can?'':'off'}">${ribS('BUY '+c.cost+'g',w)}</div>`;
const mat=m=>`<div class="mt">${im('Items/'+m[0])}<b class="${m[1]>=m[2]?'ok':'no'}">${m[1]} / ${m[2]}</b><span>${m[3]}</span></div>`;
const pips=c=>`<div class="pips">${c.pips.map(p=>`<div class="pp ${p[1]}">${im(p[0])}</div>`).join('')}</div>`;
const lvb=b=>`<div class="lvb"><div class="bar"><i style="width:${b[0]/b[1]*100}%"></i></div>${b[0]} / ${b[1]}</div>`;
const card=c=>`<div class="k g3 ${c.own?'own':c.why?'lock':c.can?'can':''}"><div class="t1"><div class="well">${im(c.art)}${c.lv?`<span class="lv">LV ${c.lv}</span>`:''}</div><div class="tx"><div class="nm3"><b>${c.n}</b>${c.count?`<em>${c.count}</em>`:''}</div><div class="ds">${c.d}</div>${c.mat?mat(c.mat):''}</div></div>
 <div class="t2"><div class="lf">${c.pips?pips(c):c.bar?lvb(c.bar):''}</div>${c.own?tag(c.own,'d'):c.why?`<div class="why ${c.pips||c.bar?'':'far'}">${c.why}</div>`:rib(c,112)}</div>${c.can&&!c.own&&c.nw?tag('NEW').replace('tag ','tag newt '):''}</div>`;
const buyT=t=>`<div class="buy g3">${plank(t[1])}<div class="art"><p>${I('coins',12)}${t[2]}</p><div class="well">${im('Items/'+t[0]).replace('<img','<img style="width:40px;height:40px"')}</div><p>${I('bank',12)}0</p></div><div class="lots">${['×1','×10','×50','×100','×500'].map((x,i)=>`<span class="${i?'':'on'}">${x}</span>`).join('')}</div><div class="cus">Custom</div>${ribS('Buy - '+t[2]+'g',152)}</div>`;
const news=l=>{const n=l.filter(c=>c.can&&!c.own).length;return n?tag(n+' NEW','d'):''};
/** A: three columns of up to three cards; Upgrades takes two lanes when it has more. */
function optA(id,o){const s=SHOP[id],L=lines(id,o),two=L.u.length>3;
 const col=(t,l,flex,body)=>`<div class="col3 g2" style="flex:${flex} 1 0">
  <div class="chd"><span class="dia"></span>${t}${news(l)}</div>${body||`<div class="cg">${l.map(card).join('')}</div>`}</div>`;
 return `<div class="area"><div class="cols ${two?'':'wide'}">${col('UPGRADES',L.u,two?2.04:1)}${L.c.length?col('CREW',L.c,1):''}${col('GEAR',L.g,s.train.length?2.03:1,s.train.length?`<div class="bcs">${s.train.map(buyT).join('')}</div>`:'')}</div></div>`}
/** B: a tile per box, one shelf per group; the picked one's card at the right. */
function optB(id,o,pick=0){const L=lines(id,o),c=L.u[pick];
 const q=(c,on)=>`<div class="q g3 ${on?'on':''} ${c.why?'lock':c.can&&!c.own?'can':''}">${im(c.art,'i')}<span>${c.title||c.n}</span><small>${c.own?c.own[0]+c.own.slice(1).toLowerCase():c.why?(c.lv?'Level '+c.lv:'Locked'):c.count?c.count+' '+c.verb:c.bar?c.bar[0]+' / '+c.bar[1]:c.cost+'g'}</small></div>`;
 const sh=(t,l,a)=>`<div class="sh3 g2"><div class="chd"><span class="dia"></span>${t}${news(l)}</div><div class="tr">${l.map((c,i)=>q(c,a&&i==pick)).join('')}</div></div>`;
 return `<div class="area"><div class="split2"><div class="lft">${sh('UPGRADES',L.u,1)}${L.c.length?sh('CREW',L.c):''}${sh('GEAR',L.g)}</div>
 <div class="pk g2"><div class="frame" style="width:92px;height:92px">${im(c.art).replace('<img','<img style="width:80px;height:80px"')}</div>${kick('NEXT')}<div style="font-size:21px;font-weight:800;margin-top:-4px">${c.n}</div><div class="dim" style="font-size:12px;text-align:center">${c.d}</div><div style="align-self:stretch">${rule}</div>
 <div class="big">${c.pips.map(p=>`<div class="pt"><div class="pp ${p[1]}">${im(p[0])}</div>${p[2]}</div>`).join('')}</div><div style="align-self:stretch">${rule}</div><div style="zoom:1.15">${mat(c.mat)}</div><div style="margin-top:auto" class="${c.can?'':'off'}">${ribbon('BUY '+c.cost+'g',240)}</div></div></div></div>`}
const page=(id,body,l='day')=>`<div class="F X PA RB">${chrome('shop',['log_oak','Woodcutting · Oak Tree','#79a85a',62],BG(l)+hd+tabs+chips(id)+body).replace('class="content"','class="content lit"')}</div>`;
const early={lvl:62,tools:0,workers:0,Efficiency:0,bars:0,outfit:0};
if(location.hash=='#fit')document.getElementById('out').innerHTML=Object.keys(SHOP).map(k=>[DEF,early,{lvl:99,tools:4,workers:3,bars:400,outfit:0},{lvl:1,tools:0,workers:0,bars:0,outfit:0}].map((o,i)=>`<div class="fit" data-k="${k} state ${i}">${page(k,optA(k,o))}</div>`).join('')).join('');
else document.getElementById('out').innerHTML=[['a-1-cooking',page('cooking',optA('cooking'))],['a-2-farming',page('farming',optA('farming',early))],['a-3-cartography',page('cartography',optA('cartography',{lvl:86}),'dusk')],['a-4-melee',page('melee',optA('melee',{Efficiency:7}))],['b-cooking',page('cooking',optB('cooking'))]].map(s=>`<div id="${s[0]}" style="width:max-content">${s[1]}</div>`).join('');
