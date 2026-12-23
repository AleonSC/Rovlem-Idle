// The same Cartography screen as detailed-map (its map.js draws it); this swaps in the picture with combat's areas on it.
// Name plates sit outside the scaled map so they stay readable at any zoom. dy: px under the tile's centre, in map tiles.
const DY={training_yard:.55,town_outskirts:.75,forest_road:.75,old_barrow:.7,troll_hills:.75,wyvern_crags:.65,deep_quarry:.85,hollow_marsh:.8,frostreach:.9,drakes_spire:.75,astral_rift:-1.75};
const WHO={training_yard:'Straw, Wooden, Armoured Dummy',town_outskirts:'Chicken, Goblin',forest_road:'Bandit',old_barrow:'Skeleton',troll_hills:'Troll',wyvern_crags:'Wyvern',
 deep_quarry:'Stone Golem',hollow_marsh:'Wraith',frostreach:'Frost Giant',drakes_spire:"Elder Drake"};
const plates=(vw,n,nudge={})=>AREAS.slice(0,n).map(a=>{const [nx,ny]=nudge[a.id]||[0,0];
 return `<div class="plate" style="left:${vw.x+(a.tile[0]+.5)*TP*vw.s+nx}px;top:${vw.y+(a.tile[1]+.5+DY[a.id])*TP*vw.s+ny}px">${a.name}</div>`;}).join('');
// n areas open: the trail has a leg to each of them (the Rift hangs over the Spire: no leg of its own).
const dots=n=>LEGS.slice(0,n-1).map(l=>l.map(([x,y,sea])=>`<i class="dot ${sea?'sea':''}" style="left:${x*TP/32}px;top:${y*TP/32}px"></i>`).join('')).join('');
const swap=(h,n)=>h.replace('<div class="img "></div>',`<div class="img plain"></div>${dots(n)}`);
const world=view(.46,26.5,14.7), home=OPENING();
const pic=(n,s,c,r,w,h)=>`<div class="world" style="transform:translate(${w/2-c*TP*s}px,${h/2-r*TP*s}px) scale(${s})"><div class="img plain"></div>${dots(n)}</div>`;
const PAGE=[
 ['1 · THE WHOLE JOURNEY: late game, all 11 areas open. Gold dots on land, white dots by sea',()=>strip(HEAD99)+swap(stage(late({}),'Combat areas on the map',world,null,plates(world,11,{training_yard:[36,0],town_outskirts:[-62,-14],forest_road:[4,0],old_barrow:[34,0],troll_hills:[-54,-16],wyvern_crags:[24,0]})),11)],
 ['2 · AS THE MAP OPENS: mid game, areas up to the Wyvern Crags open',()=>strip(HEAD)+swap(stage(mid({signs:SIGNS_NEW}),'Drag to move · scroll to zoom',home,null,plates(home,6)),6)],
 ['3 · EACH AREA UP CLOSE',()=>`<div class="closeups">${AREAS.slice(0,10).map(a=>{const tall=a.id=='drakes_spire',w=tall?585:188;
   return `<figure class="${tall?'tall':''}">${pic(1,tall?1.05:1.4,a.tile[0]+.5,a.tile[1]+(tall?-1.05:.45),w,200)}<figcaption>${a.name}${tall?' and the Astral Rift above it':''}<small>${WHO[a.id]}${tall?' · Rift Stalker, Astral Titan':''}</small></figcaption></figure>`;}).join('')}</div>`],
 ['4 · WITH OR WITHOUT THE TRAIL',()=>`<div class="two"><figure>${pic(6,.8,32.5,21.8,583,360)}<figcaption>A · Trail</figcaption></figure><figure>${pic(1,.8,32.5,21.8,583,360)}<figcaption>B · Places only</figcaption></figure></div>`],
];
document.getElementById('out').innerHTML=PAGE.map((s,i)=>`<div class="shot" id="s${i}"><div class="lead"><b>${s[0]}</b></div>${s[1]()}</div>`).join('');
