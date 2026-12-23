// The Trading Post with its merchant where the Shop's and the Reaper's keepers stand. It is the built page (../trading-post-rework/built.js:
// the game's own USS and art), rearranged: the signs over the stall only, and beside them the merchant's booth with the deal card as its counter's front.
window.ready=(async()=>{const get=async u=>(await fetch(u)).text(),own='../trading-post-clerk/';let s=await get('built.js');
 const cut=(a,b)=>{if(s.split(a).length!=2)throw Error('built.js changed: '+a);s=s.replace(a,()=>b)};
 cut("into.append(a);await document.fonts.ready;","into.append(a);if(!s.today)window.arrange(a,s,o,up,slim,w,h,{el,pic,S});await document.fonts.ready;");
 cut("(up||slim?0:120)","(up||slim||!s.today?0:120)");cut("window.ready=(async()=>{","window.built=(async()=>{");
 (0,eval)(s);await window.built;const css=document.createElement('style');css.textContent=(await get(own+'page.css')).replace(/ART\/(\w+)/g,'/Assets/Resources/Art/Ui/$1.png');document.head.append(css)})();
window.arrange=(a,s,o,up,slim,w,h,{el,pic,S})=>{const q=c=>a.querySelector('.'+c),look=s.look||'day',kind=up?'phone':slim?'slim':'wide',art=n=>`url(../trading-post-clerk/art/${n}.png)`;
 const img=S(el('tc-scene'),{backgroundImage:art(`booth_${kind}_${look}`)}),stand=el('tc-stand',el('tc-stand-glow'),pic('Items/'+s.pick,'tc-stand-shadow'),pic('Items/'+s.pick,'tc-stand-item')),dye=S(el('trade-awning-dye'),{'--tint':o.col});
 a.classList.add('tc');q('trade-body').classList.toggle('bare-signs',!up&&w<1340);
 if(up){if(h>=800)q('trade-row').insertBefore(el('tc-booth',img,stand),q('trade-deal'));else a.classList.add('tc-short');return}
 const booth=el('tc-booth',img,stand,el('trade-post left'),el('trade-post right'),el('trade-beam'),el('tc-awning',dye,el('trade-awning-cloth')));
 const body=q('trade-body'),left=el('tc-left',q('trade-stall'),q('trade-signs')),right=el(`tc-right ${kind}`,booth,S(el('tc-front'),{backgroundImage:art('front_'+look)}),q('trade-deal'));q('trade-row').remove();body.append(left,right)};
