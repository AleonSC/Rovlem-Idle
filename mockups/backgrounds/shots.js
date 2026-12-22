// Puts each background behind real-looking pages (the Mining page and the shop's Cosmetics tab) and shoots them.
// Page parts and icons come from mockups/ui-tour. Run: node shots.js
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const tour=path.join(__dirname,'../ui-tour'),src='file://'+__dirname+'/src/';
const all=[['bg_cobble','Cobblestone'],['bg_parchment','Parchment Grain'],['bg_planks','Oak Planks'],['bg_scales','Dragon Scales'],['bg_keep_wall','Keep Wall'],['bg_leather','Tooled Leather'],['bg_runes','Rune Stone'],['bg_embers','Rising Embers'],['bg_night_sky','Night Sky'],['bg_synthwave','Synthwave Grid'],['bg_hex','Hex Mesh'],['bg_neon_rain','Neon Rain']];
const oldTile='file://'+path.join(__dirname,'before/');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:900},deviceScaleFactor:1});
await p.goto('file://'+tour+'/index.html');await p.waitForTimeout(300);
const page=await p.evaluate(()=>chrome('mining',skillPage));
const html=(bg)=>`<style>.content{background:url(${bg}) center/cover;image-rendering:pixelated}.content .dim{text-shadow:0 1px 2px #000}</style>`+page;
const pages=process.argv.slice(2).length?all.filter(a=>process.argv.includes(a[0])):all;
fs.mkdirSync(__dirname+'/pages',{recursive:true});
for(const [id] of pages){await p.evaluate(h=>{document.getElementById('out').innerHTML=h},html(src+id+'.png'));await p.waitForTimeout(150);
 await p.locator('.screen').screenshot({path:__dirname+'/pages/'+id+'.png'});}
// sheet: today / new, 3 across, at 2x
await p.setViewportSize({width:1560,height:1000});
const g=all.map(([id,n])=>`<div class="c"><div class="h">${n}</div><div class="r"><div class="o" style="background:url(${oldTile+id}.png) 0 0/${id=='bg_hex'?'32px 56px':id=='bg_keep_wall'?'32px 16px':'32px'}"></div><div class="n" style="background:url(${src+id}.png) center/cover"></div></div></div>`).join('');
await p.evaluate(h=>{document.body.innerHTML=h},`<style>body{background:#12100e;padding:22px}.g{display:grid;grid-template-columns:repeat(3,1fr);gap:20px 22px}.h{font-size:15px;font-weight:800;color:#f3cd75;letter-spacing:1px;margin-bottom:6px}.r{display:flex;gap:6px}.r div{image-rendering:pixelated;border:1px solid #8a6a2c;height:272px}.o{width:76px}.n{flex:1}.t{font-size:20px;font-weight:800;color:#d9ad55;letter-spacing:2px;margin-bottom:16px}.t span{font-size:13px;color:#a8977e;letter-spacing:0;font-weight:400;margin-left:10px}</style><div id="sh"><div class="t">BACKGROUNDS<span>thin strip = today's tile, large = the new one</span></div><div class="g">${g}</div></div>`);
await p.waitForTimeout(400);
const s2=await b.newPage({viewport:{width:1560,height:1000},deviceScaleFactor:2});await s2.goto('file://'+tour+'/index.html');
await s2.evaluate(h=>{document.body.innerHTML=h},await p.evaluate(()=>document.body.innerHTML));await s2.waitForTimeout(500);
await s2.locator('body').screenshot({path:__dirname+'/1-all-twelve.png'});
// 2: the Mining page over six of them
const six=['bg_keep_wall','bg_night_sky','bg_embers','bg_planks','bg_scales','bg_neon_rain'];
await s2.setViewportSize({width:1480,height:1000});
await s2.evaluate(h=>{document.body.innerHTML=h},`<style>body{background:#12100e;padding:12px}.p{display:grid;grid-template-columns:1fr 1fr;gap:12px}.p img{width:100%;display:block;border:1px solid #8a6a2c;image-rendering:auto}</style><div class="p">${six.map(i=>`<img src="file://${__dirname}/pages/${i}.png">`).join('')}</div>`);
await s2.waitForTimeout(600);await s2.locator('body').screenshot({path:__dirname+'/2-in-game.png'});
await b.close();})();
