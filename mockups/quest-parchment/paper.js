// Parchment, scroll rods, rolled scrolls and seals, drawn on canvases at the scene's pixel size (3 px), so they sit in the hall.
const PX=3,hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const TONE=['#f6eacb','#efdfb9','#e8d5aa','#dec797','#cfb381','#b99a68','#96764a','#6d5136'].map(hex);
const BAY=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5];
const rnd=s=>()=>(s=(s*16807)%2147483647)/2147483647;
function noise(seed){const h=(x,y)=>{let n=Math.imul(x,374761393)+Math.imul(y,668265263)+Math.imul(seed,1274126177);n=Math.imul(n^(n>>>13),1274126177);return((n^(n>>>16))>>>0)/4294967295},f=t=>t*t*(3-2*t);
 return(x,y)=>{const X=Math.floor(x),Y=Math.floor(y),u=f(x-X),v=f(y-Y);return(h(X,Y)*(1-u)+h(X+1,Y)*u)*(1-v)+(h(X,Y+1)*(1-u)+h(X+1,Y+1)*u)*v}}
function walk(n,r,max){const o=[];let v=0,run=0;for(let i=0;i<n;i++){if(run--<=0){const nick=r()<.3;v=nick?r()<.2?max:Math.min(max,1):0;run=nick?r()*3:9+r()*26}o.push(max?v:0)}return o}
function canvas(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;c.className='px';return c}
// opts: tear [top,right,bottom,left] depth of the worn edge; dark: base tone added; curlY: paper darkens towards a rod top/bottom; corner: curled
function sheet(w,h,seed,o={}){const sh=o.shadow??2,c=canvas(w+sh,h+sh),g=c.getContext('2d'),r=rnd(seed*97+13),t=o.tear||[1,2,1,2],big=noise(seed),sm=noise(seed+7);
 const T=walk(w,r,t[0]),R=walk(h,r,t[1]),B=walk(w,r,t[2]),L=walk(h,r,t[3]),im=g.createImageData(w+sh,h+sh);
 const inside=(x,y)=>x>=0&&y>=0&&x<w&&y<h&&y>=T[x]&&y<h-B[x]&&x>=L[y]&&x<w-R[y]&&!(o.corner&&(w-x)+(h-y)<=o.corner);
 const set=(x,y,c,a=255)=>{const i=(y*(w+sh)+x)*4;im.data[i]=c[0];im.data[i+1]=c[1];im.data[i+2]=c[2];im.data[i+3]=a};
 for(let y=0;y<h+sh;y++)for(let x=0;x<w+sh;x++){
  if(!inside(x,y)){if(sh&&(inside(x-sh,y-sh)||inside(x-1,y-2)))set(x,y,[18,9,4],150);continue}
  const dx=Math.min(x-L[y],w-1-R[y]-x),dy=Math.min(y-T[x],h-1-B[x]-y);let d=Math.min(o.curlY?99:dy,dx);
  let v=.95+(o.dark||0)+(big(x/34,y/26)-.5)*1.5+(sm(x/7,y/6)-.5)*.55+Math.max(0,(9-d)/9)*1.15;
  if(o.curlY){const k=Math.min(y,h-1-y);v+=Math.max(0,(9-k)/9)*2.6}
  if(o.folds&&(o.folds.some(f=>Math.round(w*f)==x)))v+=.45;
  let i=Math.floor(v+(BAY[(y&3)*4+(x&3)]+.5)/16*.9);
  if(dx==0&&x<w/2||dy==0&&y<h/2&&!o.curlY)i=0;if(dx==0&&x>w/2||dy==0&&y>h/2&&!o.curlY)i=5;
  set(x,y,TONE[Math.max(0,Math.min(7,i))])}
 g.putImageData(im,0,0);
 for(let i=0;i<w*h/260;i++){g.fillStyle='rgba(140,100,50,.22)';g.fillRect(4+r()*(w-9)|0,4+r()*(h-9)|0,1+r()*2|0,1)}
 if(o.corner){const f=o.corner-1;for(let i=0;i<f;i++){g.fillStyle=i?'#cfb381':'#96764a';g.fillRect(w-f,h-f+i,f-i,1)}}
 return c}
const CYL=['#7a5c36','#dcc595','#f3e4c0','#f8edd0','#efdfb9','#e2cd9f','#cfb381','#b5955f','#8d6d42'].map(hex);
// a rolled parchment lying across: a cylinder of paper with rods sticking out of both ends
function roll(w,h,seed,o={}){const k=o.knob??5,c=canvas(w+2,h+3),g=c.getContext('2d'),r=rnd(seed*31+5),n=noise(seed+3),x0=k,x1=w-k;
 const R=(x,y,a,b,f)=>{g.fillStyle=f;g.fillRect(x,y,a,b)};
 R(k+1,h,w-k*2,2,'rgba(18,9,4,.5)');
 // rods
 const G=o.gold?['#5c3d0e','#fff0c4','#f3cd75','#d9ad55','#8a6a2c']:['#1f1008','#c08a52','#8f5a2c','#6b3f1c','#42240f'],m=h>>1,q=Math.max(3,Math.round(h*.27));
 for(const s of[0,1]){const X=s?x1-1:0,a=k+1;R(X,m-q+1,a,q*2-1,G[0]);for(let y=0;y<q*2-3;y++){const f=y/(q*2-4);R(X+(s?0:1),m-q+2+y,a-1,1,f<.2?G[2]:f<.4?G[1]:f<.65?G[2]:f<.85?G[3]:G[4])}
  const e=s?w-2:0;R(e,m-q-0,2,q*2+1,G[0]);R(e+(s?0:1),m-q+1,1,q*2-1,G[2]);R(e+(s?0:1),m-q+1,1,2,G[1])}
 for(let y=0;y<h;y++)for(let x=x0;x<x1;x++){const f=(y+.5)/h;let v=f<.05?0:f<.12?1:f<.2?2:f<.34?3:f<.72?3.6+(f-.34)*2:4.4+(f-.72)/.28*3.8;v+=(n(x/16,y/7)-.5)*.9+(o.dark||0);
  if((x==x0||x==x1-1)&&(y<1||y>h-2))continue;let i=Math.floor(v+(BAY[(y&3)*4+(x&3)]+.5)/16*.95);if(y==0||y==h-1)i=y?8:0;else if(i<1)i=1;if(y==0||y==h-1);else if(x==x0||x==x1-1)i=7;const t=CYL[Math.max(0,Math.min(8,i))];g.fillStyle=`rgb(${t})`;g.fillRect(x,y,1,1)}
 if(!o.plain){const y=Math.round(h*.8);let v=0;for(let x=x0+1;x<x1-1;x++){if(r()<.12)v=r()<.5?0:1;R(x,y+v,1,1,'#8d6d42');R(x,y+v+1,1,1,'rgba(90,60,28,.35)')}}
 return c}
function seal(kind,n=11){const P={red:['#6d1812','#d2483c','#a8302a'],gold:['#6b4a12','#f3cd75','#c9973c'],green:['#27441a','#7fae56','#4f7a34'],grey:['#4a3f33','#a4937a','#7d6d58']}[kind],c=canvas(n,n),g=c.getContext('2d'),m=(n-1)/2;
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const a=Math.atan2(y-m,x-m),d=Math.hypot(x-m,y-m),R=m+.35+Math.sin(a*7)*.3;if(d<R){g.fillStyle=d>m-1?P[0]:x+y<n*.75?P[1]:P[2];g.fillRect(x,y,1,1)}}
 const dot=(l,f)=>{g.fillStyle=f;l.forEach(p=>g.fillRect(p[0]+(n-11>>1),p[1]+(n-11>>1),1,1))};
 const tick=[[3,5],[3,6],[4,6],[4,7],[5,7],[5,8],[6,6],[6,7],[7,5],[7,6],[8,4],[8,5]].map(p=>[p[0],p[1]-1]),star=[[5,2],[5,3],[5,4],[5,5],[5,6],[5,7],[5,8],[2,5],[3,5],[4,5],[6,5],[7,5],[8,5],[4,4],[6,4],[4,6],[6,6]],lock=[[4,3],[5,2],[6,3],[4,4],[6,4],[3,5],[4,5],[5,5],[6,5],[7,5],[3,6],[4,6],[6,6],[7,6],[3,7],[4,7],[5,7],[6,7],[7,7]];
 dot(kind=='green'?tick:kind=='grey'?lock:star,kind=='grey'?'#3c3226':kind=='gold'?'#6b4a12':'#f6d8b8');return c}
