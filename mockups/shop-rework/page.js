// The shop as one room: goods stand on a cabinet's shelves with price tags, the picked one is on the counter by the shopkeeper.
// Skills, names, texts, levels and prices are the game's own (../shop-skills-fit/data.js); what is owned is made up.
const A='../../Assets/Resources/Art/',R='../shop-rework/art/',im=(p,s,c='',st='')=>`<img class="${c}" src="${A+p}.png" style="width:${s}px;height:${s}px;${st}">`;
const coin=(s=13)=>im('Items/coins',s),lock=(s=1)=>`<img src="${A}Ui/lock.png" style="width:${9*s}px;height:${11*s}px">`,tick=(s=2)=>`<img src="${A}Ui/icon_success.png" style="width:${7*s}px;height:${7*s}px">`;
const TABS=[['Items/compost','Supplies'],['Skills/shop','Skills'],['Skills/appearance','Cosmetics'],['Items/coins','Sell items']];
const srch=w=>`<div class="search" style="width:${w}px;height:36px">${I('magnifier',16)}Search the shop…</div>`;
const hd=`<div class="hd"><div><div class="frame" style="width:52px;height:52px">${I('shop',40)}</div></div>${plank('SHOP',1)}<div style="justify-content:flex-end">${srch(220)}</div></div>`;
const tabs=on=>`<div class="htabs">${TABS.map((t,i)=>`<div class="ht g3 ${i==on?'on':''}"><i style="left:16px"></i><i style="right:16px"></i>${im(t[0],28)}<span>${t[1]}</span></div>`).join('')}</div>`;
// one thing on a shelf: {art, n, tag, st: can|off|own|'' , on, size, pic}
const good=(g,s)=>`<div class="gd ${g.st||''} ${g.on?'on':''}"><div class="it" style="height:${s}px">${g.pic?`<div class="paint"><img src="${A+g.pic}.png"></div>`:im(g.art,s)}${g.q?`<b class="q">${g.q}</b>`:''}${g.lk?`<u>${lock(1.5)}</u>`:''}</div><div class="tg"><em>${g.n}</em><span>${g.tag}</span></div></div>`;
const bay=(t,l,s,news,flex=1)=>`<div class="bay" style="flex:${flex}">${t?`<div class="bl"><i></i>${t}${news?`<b>${news} NEW</b>`:''}</div>`:''}<div class="gs">${l.map(g=>good(g,s)).join('')}</div></div>`;
const row=(...b)=>`<div class="rw">${b.join('<div class="pt"></div>')}</div>`;
const cab=(chips,rows,foot,c='')=>`<div class="cab ${c}"><div class="crown"></div><div class="in"><div class="chs">${chips}</div>${rows.join('')}<div class="pl"></div><div class="pr"></div></div><div class="base">${foot}</div></div>`;
const ch=(ic,t,on,dot)=>`<div class="ch ${on?'on':''}">${ic?im(ic,22):''}${t}${dot?'<i></i>':''}</div>`;
const kk=t=>`<div style="align-self:stretch">${kick(t)}</div>`,rl=`<div style="align-self:stretch">${rule}</div>`;
const counter=(on,card,c='')=>`<div class="onc ${c}">${on}</div><div class="cd g2">${card}</div>`;
const lots=(on,w)=>`<div class="lots">${['×1','×10','×50','×100','×500'].map((x,i)=>`<span class="${i==on?'on':''}">${x}</span>`).join('')}</div>`;

/** The Skills tab's things for a skill in a state, in the order the game lists them. */
const DEF={lvl:72,tools:3,workers:2,Efficiency:12,Thrift:4,Surplus:2,Explore:1,bars:340,outfit:1};
function wares(id,o){const s=SHOP[id],st=Object.assign({},DEF,o),U=[],C=[],G=[],up=u=>'Upgrades/'+u.art;
 const price=c=>coin()+c,lv=l=>`${lock()}Level ${l}`,own=t=>tick(1.5)+t;
 const tier=(l,n,t,art,w)=>{const u=l[Math.min(n,l.length-1)],all=n>=l.length,lk=!all&&u.lv>st.lvl;return{n:t,art:art(u),st:all?'own':lk?'off':'can',lk,tag:all?own('All '+w):(lk?lv(u.lv):price(u.cost))+`<small>${n} / ${l.length}</small>`,u,l,own:n}};
 const line=u=>{const l=st[u.k]||0,after=/treatise|abundance|drill/.test(u.art),lk=after||u.lv>st.lvl;return{n:u.n.replace(s.n+' ',''),art:up(u),st:lk?'off':'can',lk,tag:lk?(after?lock()+'Locked':lv(u.lv)):price(Array.isArray(u.cost)?u.cost[l]:u.cost)+(u.max?`<small>${l} / ${u.max}</small>`:''),u}};
 const by=k=>s.ups.filter(u=>u.k==k);
 if(by('Tool').length)U.push(tier(by('Tool'),st.tools,'Tools',up,'owned'));for(const k of['Efficiency','Explore','Thrift','Surplus'])by(k).forEach(u=>U.push(line(u)));
 if(by('Worker').length)C.push(tier(by('Worker'),st.workers,'Workers',up,'hired'));for(const k of['Foreman','Drill'])by(k).forEach(u=>C.push(line(u)));
 if(s.held.length)G.push(tier(s.held,st.tools,'Spyglass',u=>'Items/'+u.art,'bought'));
 s.gear.forEach((g,i)=>{const o=i==0&&st.outfit,lk=g.lv>st.lvl;G.push({n:i?'Gloves':'Outfit',art:'Items/'+g.art,st:o?'own':lk?'off':'can',lk,tag:o?own('Owned'):lk?lv(g.lv):price(g.cost)})});
 (s.train||[]).forEach(t=>G.push({n:t[1],art:'Items/'+t[0],st:'can',tag:price(t[2])}));
 return{U,C,G}}
const skillChips=id=>Object.keys(SHOP).map(k=>ch('Skills/'+k,k==id?SHOP[k].n:'',k==id,['mining','fishing','smithing','herblore'].includes(k))).join('');
const speed=`<div class="stats"><div><small>COOKING SPEED</small><b>×1.9</b></div><s></s><div><small>CREW</small><b>3× items</b></div><s></s><div><small>MATERIALS KEPT</small><b>8%</b></div><s></s><div><small>DOUBLE OUTPUT</small><b>5%</b></div></div>`;
const toolCard=(t)=>{const u=t.u;return `${kk('NEXT TOOL')}<h2>${u.n}</h2><p>${u.d}</p>${rl}
 <div class="tiers">${t.l.map((x,i)=>`<div class="${i<t.own?'o':i==t.own?'x':''}"><div class="well">${im('Upgrades/'+x.art,48)}${i<t.own?`<u>${tick(2)}</u>`:''}</div><small>${x.n.split(' ')[0]}</small></div>`).join('')}</div>${rl}
 <div class="mts">${im('Items/'+u.mat[0],28)}<b>340 / ${u.mat[1]}</b>${u.mat[2]}</div><div class="two"><div><small>SPEED NOW</small><b>×1.9</b></div><div><small>WITH IT</small><b class="gold">×2.0</b></div></div><div class="go">${ribbon('BUY '+u.cost+'g',300)}</div>`};
function skills(id='cooking'){const w=wares(id);w.U[0].on=1;const n=l=>l.filter(g=>g.st=='can').length;
 return tabs(1)+cab(skillChips(id),[row(bay('UPGRADES',w.U,96,1)),row(bay('CREW',w.C,96,0),bay('GEAR',w.G,96,0))],speed)+counter(im(w.U[0].art,96),toolCard(w.U[0]))}

const P=(art,n,c)=>({art:'Items/'+art,n,tag:coin()+c,st:''});
const FOOD=[['hardtack','Hardtack','2'],['trail_biscuit','Trail Biscuit','4'],['trail_ration','Trail Ration','6'],['field_ration','Field Ration','8'],['soldiers_ration',"Soldier's Ration",'10']].map(a=>P(...a));
const BITS=[['compost','Compost','15'],['vial','Vial','5'],['arrow_training','Training Arrow','2'],['glyph_training','Training Glyph','2']].map(a=>P(...a));
const PEN=[['hen','Hen','150'],['duck','Duck','600'],['rabbit','Rabbit','1.5K'],['goat','Goat','8K'],['sheep','Sheep','14K'],['pig','Pig','25K'],['cow','Cow','50K',60],['yak','Yak','90K',72],['bison','Bison','200K',85]].map(a=>{const g=P(...a);if(a[3]>40)Object.assign(g,{st:'off',lk:1,tag:lock()+'Level '+a[3]});return g});
function supplies(){const pen=PEN.map(g=>({...g}));pen[0].on=1;
 return tabs(0)+cab([ch('','All',1),ch('Skills/hitpoints','Food'),ch('Skills/farming','Farming'),ch('Skills/husbandry','Husbandry'),ch('Skills/herblore','Herblore'),ch('Skills/ranged','Archery'),ch('Skills/magic','Sorcery')].join(''),[row(bay('FOOD',FOOD,96,0,5),bay('CRAFT AND TRAINING',BITS,96,0,4)),row(bay('ANIMALS',pen,96))],`<div class="note">Bought here, sent to your bank</div>`,'sup')
 +counter(im('Items/hen',96),`${kk('HUSBANDRY')}<h2>Hen</h2><p>Lives in your small pen and eats potatoes. Gives 20 feathers and 4 eggs at each harvest.</p><q>A speckled hen with opinions. Lays when she feels appreciated.</q>${rl}
 <div class="two"><div><small>EACH</small><b>${coin(16)}150</b></div><div><small>YOU HAVE</small><b>${I('bank',16)}2</b></div></div>${lots(1)}<div class="cus">Custom amount</div><div class="go">${ribbon('BUY 10 - 1,500g',300)}</div>`)}

const BGS=[['cobble','Cobblestone','75K'],['parchment','Parchment','75K',1],['planks','Oak Planks','75K',1],['keep_wall','Keep Wall','75K',2],['leather','Leather','100K'],['scales','Dragon Scales','150K'],['runes','Rune Stone','150K'],['hex','Hex Mesh','200K'],['embers','Rising Embers','250K'],['night_sky','Night Sky','250K'],['neon_rain','Neon Rain','250K'],['synthwave','Synthwave','300K']]
 .map(b=>({pic:'Backgrounds/Thumbs/bg_'+b[0],n:b[1],st:b[3]?'own':'can',tag:b[3]==2?tick(1.5)+'Equipped':b[3]?tick(1.5)+'Owned':coin()+b[2],on:b[0]=='night_sky'}));
const sc=(ic,t,c,on)=>`<div class="ch ${on?'on':''}">${im(ic,22)}${t}<small>${c}</small></div>`;
function cosmetics(){return tabs(2)+cab([sc('Upgrades/thrift','Frames','2 / 14'),sc('Items/hill_painting','Backgrounds','3 / 12',1),sc('Ui/icon_eye','Cursors','1 / 12'),sc('Skills/appearance','Outfits','2 / 9'),sc('Items/training_sword','Weapons','1 / 5')].join(''),[row(bay('',BGS.slice(0,6),90)),row(bay('',BGS.slice(6),90))],`<div class="note">The backdrop behind every page</div>`,'cos')
 +counter(`<div class="paint"><img src="${A}Backgrounds/Thumbs/bg_night_sky.png"></div>`,`${kk('BACKGROUND')}<h2>Night Sky</h2><div class="pv"><img src="${A}Backgrounds/Thumbs/bg_night_sky.png"></div><p>Twinkling stars and the moon over snowy mountains.</p><div class="go">${ribbon('BUY 250Kg',300)}</div>`,'art')}

const BANK=[['log_oak','Oak Logs',1240,5],['log_yew','Yew Logs',212,40],['bar_steel','Steel Bar',340,40,1],['bar_gold','Gold Bar',36,90],['ruby','Ruby',14,120],['gold_ring','Gold Ring',22,115],['salmon','Salmon',180,25,1],['mackerel','Mackerel',96,18],['pumpkin_pie','Pumpkin Pie',41,102],
 ['cheese','Cheese',64,54],['apple','Apple',118,30],['cherry','Cherry',27,70],['mint','Mint',75,12],['sage','Sage',48,20],['lavender','Lavender',19,45],['cloth','Cloth',150,8],['wool','Wool',88,8],['milk','Milk',60,6],
 ['feather','Feather',910,1,1],['ore_silver','Silver Ore',130,6],['molten_glass','Molten Glass',72,4],['bird_nest','Bird Nest',9,30],['treasure_map','Treasure Map',4,15,1],['troll_club','Troll Club',1,400],['golem_helm','Golem Helm',1,1200],['wyvern_shield','Wyvern Shield',2,600],['truffle','Truffle',12,90]];
const K=n=>n>=1e4?(n/1e3).toFixed(1).replace('.0','')+'K':n.toLocaleString('en');
function sell(){const g=BANK.map((b,i)=>({art:'Items/'+b[0],n:b[1],q:K(b[2]),tag:b[4]?lock()+K(b[2]*b[3]):coin()+K(b[2]*b[3]),st:b[4]?'keep':'',on:i==8})),free=BANK.filter(b=>!b[4]).reduce((a,b)=>a+b[2]*b[3],0),p=BANK[8];
 return tabs(3)+cab(`<span class="srt">Sort</span>`+['Found','Name','Worth','Count','Category'].map((t,i)=>ch('',t,i==0)).join('')+`<span class="cnt">27 kinds · 4 locked</span>`,[0,9,18].map(i=>row(bay('',g.slice(i,i+9),72))),`<div class="worth"><small>UNLOCKED WORTH</small><b>${coin(20)}${K(free)}g</b></div><div class="red"><i></i>Sell all unlocked</div>`,'sel')
 +counter(im('Items/pumpkin_pie',96),`${kk('FOOD')}<h2>Pumpkin Pie</h2><div class="two th"><div><small>YOU HAVE</small><b>41</b></div><div><small>EACH</small><b>${coin(16)}102</b></div><div><small>ALL WORTH</small><b class="gold">${coin(16)}4,182</b></div></div>
 <div class="amt"><span class="sq">${im('Ui/icon_minus',14)}</span><b>20</b><span class="sq">${im('Ui/icon_plus',14)}</span></div><div class="sl"><i style="width:48.7%"></i><b style="left:48.7%"></b></div><div class="lots">${['1','10','100','Half','Keep 1','All'].map((x,i)=>`<span class="${i==3?'on':''}">${x}</span>`).join('')}</div>
 <q>Spiced pumpkin in a golden crust. Gone before it cools.</q><div class="go sg"><div class="red big">Sell 20 for 2,040g</div><div class="gh"><img src="${A}Ui/unlock.png" style="width:18px;height:22px">Lock</div></div>`)}

const page=(l,body,c='')=>`<div class="F X PA RB">${chrome('shop',['log_oak','Woodcutting · Oak Tree','#79a85a',62],`<img class="bg" src="${R}store_${l}.png">`+hd+body).replace('class="content"',`class="content lit ${c}"`)}</div>`;
function phone(l){const w=wares('cooking');w.U[0].on=1;const u=w.U,t=w.U[0].u;
 return `<div class="X PA RB ph2"><img class="bg" src="${R}store_${l}_tall.png"><div class="hd"><div><div class="frame" style="width:40px;height:40px">${I('shop',32)}</div></div>${plank('SHOP',1)}<div style="justify-content:flex-end"><div class="frame" style="width:40px;height:40px;border-width:1px;border-color:#5a4b3c">${I('magnifier',18)}</div></div></div>
 ${tabs(1).replace('Sell items','Sell')}${cab(skillChips('cooking'),[row(bay('UPGRADES',u.slice(0,4),64,1)),row(bay('',u.slice(4),64),bay('CREW',w.C.slice(0,2),64))],'')}<div class="more">${im('Ui/chevron_down',14)}</div>
 <div class="onc">${im(w.U[0].art,80)}</div><div class="cd g2"><div class="ptop"><div>${kick('NEXT TOOL')}<h2>${t.n}</h2></div></div><p>${t.d}</p><div class="mts">${im('Items/'+t.mat[0],24)}<b>340 / ${t.mat[1]}</b>${t.mat[2]}</div><div class="go">${ribbon('BUY '+t.cost+'g',380)}</div></div></div>`}
const SHOTS={'1-skills':page('day',skills()),'2-supplies':page('dawn',supplies()),'3-cosmetics':page('dusk',cosmetics()),'4-sell':page('day',sell()),'5-night':page('night',skills()),'6-phone':phone('dusk')};
document.getElementById('out').innerHTML=Object.keys(SHOTS).map(k=>`<div id="${'s'+k}" class="shot">${SHOTS[k]}</div>`).join('');
