// The tip boxes as built (TipPopup.cs), laid out with the game's own USS, art and words (Tips.cs). Pictures: node built-shot.js.
// The tools that turn USS into CSS and paint sliced art are the quests' (../quest-parchment/built.js, all but its last part).
window.ready=(async()=>{const get=async u=>(await fetch(u)).text(),kit=(await get('../quest-parchment/built.js')).split('window.ready=')[0];
const cs=await get('/Assets/Scripts/Core/Tutorial/Tips.cs'),TIPS=cs.split('new TipDef {').slice(1).map(t=>{t=t.split(' },')[0];const id=/Id = (\w+)/.exec(t)[1],lit=x=>[...x.matchAll(/"((?:[^"\\]|\\.)*)"/g)].map(m=>m[1]).join('').replace(/\\"/g,'"');
 return{id:new RegExp(`\\b${id} = "(\\w+)"`).exec(cs)[1],title:lit(/Title = "[^"]*"/.exec(t)[0]),body:lit(/Body = ([\s\S]*)/.exec(t)[1].split('WikiKind')[0]),wiki:/WikiKind =/.test(t)}});
return new Function('TIPS',kit+'return ('+main+')(TIPS)')(TIPS)})();
async function main(TIPS){
 const[w,h,cols,ids,theme]=location.hash.slice(1).split('|'),W=+w,tall=W<600,st=document.createElement('style');
 st.textContent=BASE+css(await uss())+'.popup{position:relative!important}b{color:var(--book-red)}.cell{align-items:center;justify-content:center}';document.head.append(st);
 const MARK={death:'0 HP',click_speed:'+15%',proficiency:'5 / 99',pets:'+3% XP'};
 const box=t=>{const text=tx('','tip-text');text.innerHTML=t.body;const p=pic('Tips/'+t.id,'tip-picture');if(MARK[t.id])p.append(tx(MARK[t.id],'tip-mark tip-mark-'+t.id));
  const got=ribbon('GOT IT',1);got.className='ribbon small tip-ribbon';got.lastChild.className='lb btn btn-primary';
  const s=sheet(0,'modal popup tip-sheet',tx('NEW TO YOU','tip-kicker'),tx(t.title,'tip-title'),el('carousel modal-scroll fit',el('tip-view',p),el('banner-rule tip-rule',el('banner-rule-line left'),el('banner-rule-diamond'),el('banner-rule-line right')),text),
   el('row tip-foot',t.wiki&&tx('Read more','btn btn-ghost tip-more'),got),close());
  s.style.maxHeight=h-20+'px';return s};
 const list=ids?TIPS.filter(t=>ids.split(',').includes(t.id)):TIPS,app=el('app '+(tall?'portrait ':'')+(theme||'').replace(/\+/g,' '));
 app.style.cssText=`flex-direction:row;flex-wrap:wrap;width:${W*cols}px;background:#12151d`;
 list.forEach(t=>{const c=el('cell',box(t));c.style.cssText=`width:${W}px;height:${h}px`;app.append(c)});document.body.append(app);
 await document.fonts.ready;await paint(app);await new Promise(r=>setTimeout(r,60));
 const out=[];if(TIPS.length!=6||TIPS.some(t=>!t.id||!/<b>/.test(t.body)))out.push('words not read from Tips.cs');
 app.querySelectorAll('.lb').forEach(e=>{if(e.scrollWidth>e.clientWidth+1)out.push('cut: '+e.textContent)});
 app.querySelectorAll('.tip-sheet').forEach(p=>{const a=p.getBoundingClientRect();out.push(`size ${Math.round(a.width)}x${Math.round(a.height)}`);p.querySelectorAll('.lb').forEach(e=>{const b=e.getBoundingClientRect();if(b.right>a.right-6||b.bottom>a.bottom-5||b.left<a.left)out.push('past the paper: '+e.textContent)})});return out}
