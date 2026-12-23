// Ideas for more hidden nodes. tile = world column, row (60x45); the game's own checks are repeated at the bottom.
const ART='../../Assets/Resources/Art/', MINE='../hidden-nodes/';
const IDEAS=[
 {id:'wild_hive',n:'Wild Hive',sk:'foraging',c:'#c97aa0',lv:22,s:'6.5',xp:33,out:[['?','Honeycomb (new food)']],
  t:'The bees calm down: 5% faster every minute you stay, up to 25%. Leave and it starts over.',tile:[38,20],at:'Grassland by the river'},
 {id:'cold_forge',n:'The Cold Forge',sk:'smithing',c:'#d0663c',lv:55,s:'12.0',xp:95,out:[['Items/ore_duskite','1'],['>'],['Items/bar_duskite','1']],small:1,pick:1,
  t:'A dwarven fire that never went out. Smelts Duskite with no coal, a little slower.',tile:[31,19],up:1,at:'Troll Hills'},
 {id:'smugglers_stash',n:"Smuggler's Stash",sk:'thieving',c:'#9a72c4',lv:45,s:'4.5',xp:26,out:[['Items/coins','8–20'],['Items/cloth'],['Items/sapphire']],small:1,
  t:"Nobody guards it: you can't be caught. Pays about half what a marked chest does.",tile:[21,27],at:'Sunken Coast'},
 {id:'driftwood_cove',n:'Driftwood Cove',sk:'woodcutting',c:'#79a85a',lv:62,s:'6.5',xp:47,out:[['Items/log_normal'],['Items/log_oak'],['Items/log_willow'],['Items/log_maple'],['Items/log_yew']],small:1,pick:1,
  t:'Every tide is different: one or two logs of any kind, up to Yew.',tile:[25,39],at:'Southern isle, by ship'},
 {id:'crystal_geode',n:'Crystal Geode',sk:'mining',c:'#b9824e',lv:62,s:'8.0',xp:44,out:[['Items/amethyst'],['Items/sapphire'],['Items/emerald'],['Items/ruby'],['Items/diamond']],small:1,pick:1,
  t:'The only rock that can give all five gems. You never know which.',tile:[9,23],at:'Western hills, past the marsh'},
 {id:'wild_herd',n:'Wild Herd',sk:'husbandry',c:'#d39a5c',lv:50,s:'12.0',xp:70,out:[['Items/yak'],['Items/goat'],['Items/cow'],['Items/white_bison']],small:1,pick:1,
  t:'Now and then one follows you home: a free animal for your pens, very rarely a rare breed.',tile:[42,23],at:'Eastern plains'},
 {id:'forgotten_garden',n:'The Forgotten Garden',sk:'farming',c:'#8fb04e',lv:55,plot:1,out:[['Items/pumpkin'],['Items/moonmelon'],['Items/emberpepper']],
  t:'One extra plot of your own, for any vegetable. Takes twice as long and grows giants: triple the harvest.',tile:[48,22],at:'Eastern farmland'},
 {id:'ghost_ship',n:'The Ghost Ship',sk:'sailing',c:'#4e8fb0',lv:70,plot:2,out:[['Items/coins'],['Items/treasure_map'],['?','odd cargo']],
  t:'Needs no captain: it sails by itself while you do anything else, and leaves a chest every hour.',tile:[23,33],at:'Open sea, found by sailing'},
 {id:'ice_hole',n:'The Ice Hole',sk:'fishing',c:'#4f97bd',lv:72,s:'11.0',xp:80,out:[['Items/raw_sturgeon','1'],['or'],['Items/raw_sturgeon','×15']],small:1,
  t:'Slow going, but one cast in 30 the ice cracks and a whole shoal comes up at once.',tile:[33,9],at:'Northern Whitepeaks'},
 {id:'dragons_hoard',n:"The Dragon's Hoard",sk:'thieving',c:'#9a72c4',lv:88,s:'50.0',xp:640,out:[['Items/coins','1.5–2.8K'],['Items/ruby'],['Items/diamond']],small:1,pick:1,
  t:'A heist while the Elder Drake sleeps. Wake it and you are out cold for a full minute.',tile:[43,4],at:"Behind Drake's Spire"},
];
const SKILL=s=>s[0].toUpperCase()+s.slice(1), A=p=>`<img src="${ART}${p}.png">`;
const loot=o=>o.map(x=>x[0]=='?'?`<span>${x[1]}</span>`:x[0]=='>'?'<span>→</span>':x[0]=='or'?'<span>or</span>':A(x[0])+(x[1]?`<span>${x[1]}</span>`:'')).join('');
const timer=d=>d.plot==1?`<div class="timer"><span>grows by itself</span></div>`:d.plot==2?`<div class="timer"><span><img src="icon_time.png">1 chest an hour</span></div>`
 :`<div class="timer"><span><img src="icon_time.png">${d.s}s</span><span><img src="icon_xp.png">+${d.xp} xp</span></div>`;
const card=(d,i)=>`<div class="bc nc ${d.pick?'pick':''}" style="--c:${d.c}"><div class="art"><img src="${MINE}${d.id}.png"><span class="n">${i+1}</span><span class="tag size ${d.small?'s':''}">${d.small?'QUICK':'BIGGER'}</span></div>
 <div class="in"><h2>${d.n}</h2><div class="sk">${A('Skills/'+d.sk)}${SKILL(d.sk)} ${d.lv}</div>${timer(d)}<div class="loot">${loot(d.out)}</div><p>${d.t}</p><div class="at">${d.at}</div></div></div>`;
const W=1208/60, H=906/45;
const NOW=[[26,22],[33,23],[22,23],[29,21],[24,18],[27,17]]; // the six already in the game
const pin=(d,i)=>{const x=(d.tile[0]+.5)*W,y=(d.tile[1]+.5)*H;return `<div class="pin ${d.up?'up':''}" style="left:${x}px;top:${y}px"><b>${i+1}</b><img src="${MINE}${d.id}.png"><span>${d.n}</span></div>`;};
document.getElementById('out').innerHTML=
 `<div class="shot" id="s0"><div class="lead"><b>MORE HIDDEN PLACES</b><span>One map tile each, no hint but 25% more surveys. Times, XP and loot are first guesses.</span></div>
  <div class="grid">${IDEAS.map(card).join('')}</div>
  <div class="key"><span><i></i>My five picks</span><span><span class="tag size s">QUICK</span>uses items and rules the game already has</span><span><span class="tag size m">BIGGER</span>needs a new rule or item</span></div></div>
  <div class="shot" id="s1"><div class="lead"><b>WHERE THEY'D BE</b><span>For your eyes only: players never see this.</span></div>
  <div class="mapw">${NOW.map(([c,r])=>`<div class="old" style="left:${(c+.5)*W}px;top:${(r+.5)*H}px"></div>`).join('')}${IDEAS.map(pin).join('')}</div>
  <div class="key"><span><span class="old"></span>The six hidden places now in the game</span></div></div>`;
// Each spot is on the terrain its card says, and clear of points of interest, combat areas, the six and each other.
const TERR={wild_hive:'G',cold_forge:'H',smugglers_stash:'U',driftwood_cove:'F',crystal_geode:'H',wild_herd:'G',forgotten_garden:'A',ghost_ship:'W',ice_hole:'S',dragons_hoard:'S'};
const home=[[4,12],[7,10],[12,11],[12,10],[15,6],[14,7],[7,8],[17,9],[4,7],[10,5],[3,3],[0,12],[10,7],[8,2],[12,2],[18,2]].map(([c,r])=>[c+20,r+15]);
const AREA=[[31,27],[26,25],[33,24],[38,23],[29,19],[34,17],[8,26],[4,20],[23,8],[41,5],[41,2]];
const taken=new Set([...home,...AREA,...NOW].map(String));
IDEAS.forEach(d=>{const t=WORLD.rows[d.tile[1]][d.tile[0]]; if(t!=TERR[d.id])console.log('WRONG TERRAIN',d.id,t); if(taken.has(String(d.tile)))console.log('TAKEN',d.id); taken.add(String(d.tile));});
console.log('spots checked: '+IDEAS.length);
