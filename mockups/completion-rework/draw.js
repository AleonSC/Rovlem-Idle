// Pixel parts at the game's 3 px: 9-sliced sheets from Art/Ui, and what has no art yet (album mounts, ribbon, cabinet).
const A='../../Assets/Resources/Art/',PX=3;
const load=s=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>{console.error('missing '+s);r(null)};i.src=s});
const cv=(w,h)=>{const c=document.createElement('canvas');c.width=Math.max(1,Math.round(w));c.height=Math.max(1,Math.round(h));return c};
const paintOn=(e,c)=>{e.style.backgroundImage=`url(${c.toDataURL()})`;e.style.backgroundSize='100% 100%';e.style.imageRendering='pixelated'};
const BAY=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5].map(v=>(v+.5)/16);
const rng=s=>()=>(s=(s*16807)%2147483647)/2147483647;
function slice(e,img,[l,t,r,b]){const w=Math.round(e.offsetWidth/PX),h=Math.round(e.offsetHeight/PX),c=cv(w,h),x=c.getContext('2d');
 const X=[[0,l,0,l],[l,img.width-l-r,l,w-l-r],[img.width-r,r,w-r,r]],Y=[[0,t,0,t],[t,img.height-t-b,t,h-t-b],[img.height-b,b,h-b,b]];
 for(const a of X)for(const q of Y)for(let p=0;p<a[3];p+=a[1])for(let o=0;o<q[3];o+=q[1]){const cw=Math.min(a[1],a[3]-p),ch=Math.min(q[1],q[3]-o);x.drawImage(img,a[0],q[0],cw,ch,a[2]+p,q[2]+o,cw,ch)}
 paintOn(e,c)}
// The wiki book's leather in another colour: the brown cover pixels mapped to green, so the album isn't taken for the wiki.
function dye(img){const M={'5a2f1c':'27432f','512917':'213a29','643621':'2f4f38','7a4427':'416a4b','3d1e11':'182b1f'},c=cv(img.width,img.height),g=c.getContext('2d');g.drawImage(img,0,0);const d=g.getImageData(0,0,c.width,c.height),p=d.data;
 for(let i=0;i<p.length;i+=4){const k=[0,1,2].map(j=>p[i+j].toString(16).padStart(2,'0')).join('');if(M[k])for(let j=0;j<3;j++)p[i+j]=parseInt(M[k].slice(j*2,j*2+2),16)}g.putImageData(d,0,0);return c}
// A place in the album. Found: a card with paper corners. Missing: a dashed pencil outline.
const mounts={};
function mount(w,h,found){const k=[w,h,found]+'';if(mounts[k])return mounts[k];const W=Math.round(w/2),H=Math.round(h/2),c=cv(W,H),g=c.getContext('2d'),R=(f,x,y,a,b)=>{g.fillStyle=f;g.fillRect(x,y,a,b)};
 if(found){R('rgba(70,40,15,.28)',2,2,W-2,H-2);R('#c9ab76',0,0,W-1,H-1);R('#f7ecce',1,1,W-3,H-3);R('#efe0b8',1,H-5,W-3,3);
  const n=w>90?9:6;for(let i=0;i<n;i++){const l=n-i;for(const[x,y]of[[0,i],[W-1-l,i],[0,H-2-i],[W-1-l,H-2-i]])R(i==0?'#4b3520':'#7b5c38',x,y,l,1)}
 }else{for(let x=3;x<W-3;x+=5){R('rgba(109,81,54,.4)',x,0,3,1);R('rgba(109,81,54,.4)',x,H-2,3,1)}for(let y=3;y<H-4;y+=5){R('rgba(109,81,54,.4)',0,y,1,3);R('rgba(109,81,54,.4)',W-2,y,1,3)}}
 return mounts[k]=c}
// The bookmark ribbon that carries the total.
function ribbon(e){const w=Math.round(e.offsetWidth/PX),h=Math.round(e.offsetHeight/PX),c=cv(w+1,h+1),g=c.getContext('2d'),R=(f,x,y,a,b)=>{g.fillStyle=f;g.fillRect(x,y,a,b)};
 for(let x=0;x<w;x++){const m=Math.abs(x-(w-1)/2)/((w-1)/2),y=Math.round(h-1-(1-m)*5);R('rgba(40,15,8,.35)',x+1,1,1,y);R(x==0||x==w-1?'#5f1a14':x==1||x==w-2?'#c9574a':'#a8352d',x,0,1,y);if(x>1&&x<w-2){R('#8c2a22',x,0,1,3);if(x%2)R('#b7443a',x,3,1,1)}R('#5f1a14',x,y-1,1,1)}paintOn(e,c)}
// The cabinet: crown, lit back wall, shelves, drawers, plinth. s: {top, shelf (heights in px 3), rows, foot}
function cabinet(e,s){const w=Math.round(e.offsetWidth/PX),h=Math.round(e.offsetHeight/PX),c=cv(w,h),g=c.getContext('2d'),r=rng(77),R=(f,x,y,a,b)=>{g.fillStyle=f;g.fillRect(x,y,a,b)};
 const wood=(x,y,a,b,t)=>{const P=[['#7a4a28','#8a5630','#683d20'],['#5f3a20','#6c4326','#51301a'],['#93602f','#a56e3a','#7d4f26']][t];R(P[0],x,y,a,b);for(let i=0;i<a*b/26;i++){const l=3+r()*12|0,X=x+r()*Math.max(1,a-l)|0;R(r()<.5?P[1]:P[2],X,y+r()*b|0,Math.min(l,a),1)}};
 const side=7,in0=side,in1=w-side,top=s.top,bot=top+s.rows*s.shelf;
 R('#150b05',0,2,w,h-2);wood(1,3,w-2,h-4,0);
 // crown: three steps
 R('#150b05',0,0,w,top);wood(0,1,w,5,2);R('#d0905a',0,1,w,1);R('#3a2010',0,6,w,1);wood(2,7,w-4,top-10,0);R('#a56e3a',2,7,w-4,1);R('#3a2010',2,top-3,w-4,1);wood(1,top-2,w-2,2,2);
 // back wall: boards, lit from a lamp in the middle of each shelf, dithered
 const L=[[31,18,10],[46,27,15],[63,38,21],[82,51,28],[104,67,37]];const im=g.getImageData(0,0,w,h),D=im.data;
 for(let k=0;k<s.rows;k++)for(let y=0;y<s.shelf;y++)for(let x=in0;x<in1;x++){const u=(x-w/2)/(w/2),v=y/s.shelf;let q=3.6-Math.abs(u)**1.8*2-(v<.16?(.16-v)*10:0)-v*.7+Math.sin(x*.7+k)*.12;if((x-in0)%23==0)q-=1.3;if((x-in0)%23==1)q+=.45;
  const Y=top+k*s.shelf+y,i=(Y*w+x)*4,t=L[Math.max(0,Math.min(4,Math.floor(q+BAY[(Y&3)*4+(x&3)])))];D[i]=t[0];D[i+1]=t[1];D[i+2]=t[2];D[i+3]=255}
 g.putImageData(im,0,0);
 // side posts, then the shelves with a lit front edge and shade below
 for(const x of[1,in1]){wood(x,top,side-1,bot-top,0);R('#a56e3a',x,top,1,bot-top);R('#2a160a',x==1?in0-1:in1,top,1,bot-top)}
 for(let k=1;k<=s.rows;k++){const y=top+k*s.shelf-4;wood(in0,y,in1-in0,4,2);R('#e0a56c',in0,y,in1-in0,1);R('#4a2a14',in0,y+3,in1-in0,1);if(k<s.rows){R('rgba(12,6,2,.5)',in0,y+4,in1-in0,2);R('rgba(12,6,2,.25)',in0,y+6,in1-in0,2)}}
 wood(1,bot,w-2,h-bot-1,1);R('#150b05',1,bot,w-2,1);
 // plinth
 wood(0,h-5,w,4,2);R('#d0905a',0,h-5,w,1);R('#150b05',0,h-1,w,1);
 for(const x of[0,w-1])R('#150b05',x,1,1,h-1);paintOn(e,c)}
function drawer(e,on){const w=Math.round(e.offsetWidth/PX),h=Math.round(e.offsetHeight/PX),c=cv(w,h),g=c.getContext('2d'),r=rng(w*31+e.offsetLeft),R=(f,x,y,a,b)=>{g.fillStyle=f;g.fillRect(x,y,a,b)};
 const P=on?['#b57a42','#c98e52','#9c6634','#f0c084']:['#7d4c29','#8c5931','#6b3f21','#a56e3a'];R('#150b05',0,0,w,h);R(P[0],1,1,w-2,h-2);for(let i=0;i<w*h/22;i++){const l=2+r()*9|0;R(r()<.5?P[1]:P[2],1+r()*(w-2-l)|0,1+r()*(h-2)|0,l,1)}
 R(P[3],1,1,w-2,1);R(P[3],1,1,1,h-2);R('#3a2010',1,h-2,w-2,1);R('#3a2010',w-2,1,1,h-2);
 if(on){R('#f3cd75',0,0,w,1);R('#f3cd75',0,h-1,w,1);R('#f3cd75',0,0,1,h);R('#f3cd75',w-1,0,1,h)}paintOn(e,c)}
