const P=(t,big)=>plank(t,big);
const states=[['ready',''],['hover','hov'],['pressed','press'],["can't yet",'off']];
const st=(n,h)=>`<div class="state">${h}<small>${n}</small></div>`;
const rowP=(k,n)=>`<div class="opt ${k=='now'?'now':'X P'+k}"><h2>${k=='now'?'Now':k}<small>${n}</small></h2><div class="line">${P('SHOP',1)}${P('COMPLETION LOG',1)}<div style="display:flex;flex-direction:column;gap:8px;align-items:flex-start">${P('Hen')}${P('Gold Ruby Pendant')}</div></div></div>`;
const rowR=(k,n)=>`<div class="opt ${k=='now'?'now':'X R'+k}"><h2>${k=='now'?'Now':k}<small>${n}</small></h2><div class="line">${states.map(s=>st(s[0],`<div class="${s[1]}">${ribbon('COLLECT',200)}</div>`)).join('')}${st('small',ribS('Buy - 150g',130))}${st("can't yet",`<div class="off">${ribS('Claim',110)}</div>`)}</div></div>`;
const popup=(k,p,r)=>`<div class="X P${p} R${r}"><div class="lbl2">${k}</div><div class="bc pop"><div class="pophd"><div class="frame" style="width:44px;height:44px">${I('daily',34)}</div><div style="flex:1;display:flex;justify-content:center">${P('DAILY TASKS',1)}</div><div class="ib" style="width:32px;height:32px">${`<img src="../../Assets/Resources/Art/Ui/icon_close.png" style="width:18px">`}</div></div>
${[['ore_copper','Mine 200 Copper ore',100,1],['log_oak','Chop 150 Oak logs',64,0]].map(t=>`<div class="bc dim" style="display:flex;gap:12px;align-items:center;padding:12px;align-self:stretch"><div class="well" style="width:44px;height:44px">${it(t[0],34)}</div><div style="flex:1"><b style="font-size:13px">${t[1]}</b><div class="bar" style="margin-top:6px"><i style="width:${t[2]}%;background:#d9ad55"></i></div></div><div class="${t[3]?'':'off'}" style="margin:0 6px">${ribS(t[3]?'CLAIM':'Claim',100)}</div></div>`).join('')}
${ribbon('CLAIM BONUS',260)}</div></div>`;
const shopOf=(p,r)=>`<div class="X P${p} R${r}">${wide('shop','day')}</div>`;
const phone=(p,r)=>`<div class="X P${p} R${r}">${phS('day')}</div>`;
document.getElementById('out').innerHTML=[
 ['1-planks',`<div class="sheet"><h1>Title plank</h1>${rowP('now','')}${rowP('A','Hewn oak')}${rowP('B','Iron-bound')}${rowP('C','Guild sign')}</div>`],
 ['2-ribbons',`<div class="sheet"><h1>Ribbon button</h1>${rowR('now','')}${rowR('A','Folded satin')}${rowR('B','Rolled banner')}${rowR('C','Pennant')}</div>`],
 ['3-shop-a',shopOf('A','A')],['4-shop-b',shopOf('B','B')],['5-shop-c',shopOf('C','C')],
 ['6-popups',`<div class="pops">${['A','B','C'].map(k=>popup('Plank '+k+' + ribbon '+k,k,k)).join('')}${popup('Plank C + ribbon A','C','A')}</div>`],
 ['7-phones',`<div class="pair">${phone('A','A')}${phone('B','B')}${phone('C','C')}</div>`],
].map(s=>`<div id="s${s[0]}" style="width:max-content">${s[1]}</div>`).join('');
