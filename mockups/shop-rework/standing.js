// Art.Standing in the built pages (Shop, Trading Post, Reaper's Hall): moves each .standing box so its picture's drawing stands
// where one with one blank row under it does. Call it once the page is laid out: await standAll(root).
window.standAll=async root=>{const rows={},blank=async u=>{const i=new Image();i.src=u;await i.decode();const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);
 const d=x.getImageData(0,0,i.width,i.height).data;let p=d.length/4-1;while(p>=0&&d[p*4+3]<40)p--;return p<0?0:(i.height-2-Math.floor(p/i.width))/i.height};
 for(const e of root.querySelectorAll('.standing')){const u=/url\("([^"]+)"\)/.exec(getComputedStyle(e.lastChild).backgroundImage);if(u)e.style.translate='0 '+100*await(rows[u[1]]=rows[u[1]]||blank(u[1]).catch(()=>0))+'%'}};
