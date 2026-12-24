// The Shop's Skills tab from the game's own styles (../shop-rework/built.js), with a set of art/ in place of the game's icons. node shot.js [name]: 3-phone (now, first), 4-wide (first), 6-simple-phone (A, B), 7-built (the game's own icons now, three skills).
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'../..'),REWORK='/mockups/shop-rework/';let look=null;
const EARLY={lvl:26,tools:1,workers:0,Efficiency:0,Thrift:0,Surplus:0,bars:50,outfit:0},LATE={lvl:99,tools:3,workers:2,Efficiency:20,Thrift:4,Surplus:10,bars:200,outfit:0},OPEN={lvl:99,tools:1,workers:0,Efficiency:20,Thrift:4,Surplus:10,bars:200,outfit:0};
const SHOTS={'3-phone':[{tab:'skills',skill:'smithing',state:EARLY,portrait:1},460,1010,[[null,'NOW'],['first','NEW']]],'4-wide':[{tab:'skills',skill:'smithing',state:LATE,look:'day'},1322,816,[['first']]],
 '6-simple-phone':[{tab:'skills',skill:'smithing',state:OPEN,portrait:1},460,1100,[['a','A'],['b','B']]],
 '7-built':[{tab:'skills',state:OPEN,portrait:1},460,1100,[[null,'Woodcutting','woodcutting'],[null,'Cooking','cooking'],[null,'Thieving','thieving']]]};
(async()=>{const srv=http.createServer((q,r)=>{let f=path.join(root,decodeURIComponent(q.url.split('?')[0]));const own=path.join(__dirname,'art',look||'',path.basename(f));if(look&&/Art\/(Upgrades|Items)\//.test(f)&&fs.existsSync(own))f=own;
 fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'Cache-Control':'no-store','Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(f)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));const b=await chromium.launch(),url=`http://127.0.0.1:${srv.address().port}`;
for(const name in SHOTS){if(process.argv[2]&&!name.startsWith(process.argv[2]))continue;const[o,w,h,looks]=SHOTS[name],parts=[];for(const[k,,skill]of looks){look=k;if(skill)o.skill=skill;const p=await b.newPage({viewport:{width:1600,height:1180},deviceScaleFactor:2});p.on('pageerror',e=>console.log(e.stack));
  await p.goto(url+REWORK+'index.html');for(const f of['built-data.js','built.js'])await p.addScriptTag({path:path.join(root,REWORK,f)});
  await p.evaluate(async([o,w,h])=>{document.getElementById('out').innerHTML=`<div id="shot" style="background:#0b0a0d;padding:12px 10px;width:${w+20}px;height:${h+24}px;box-sizing:border-box"><div id="at"></div></div>`;if(o.look)await rooms([o.look]);const at=await mount(document.getElementById('at'));built(at,o,w,h);await paint(at)},[o,w,h]);
  await p.waitForTimeout(400);parts.push((await p.locator('#shot').screenshot()).toString('base64'));await p.close()}
 if(parts.length==1){fs.writeFileSync(path.join(__dirname,name+'.png'),Buffer.from(parts[0],'base64'));continue}
 const p=await b.newPage({viewport:{width:520*looks.length,height:1100},deviceScaleFactor:2});await p.setContent(`<body style="margin:0"><div id="s" style="display:inline-flex;gap:14px;background:#0b0a0d;padding:10px;font:700 18px sans-serif;color:#ecc468;text-align:center">${parts.map((x,i)=>`<div>${looks[i][1]}<br><img style="width:${w+20}px;margin-top:6px" src="data:image/png;base64,${x}"></div>`).join('')}</div>`);
 await p.waitForTimeout(200);await p.locator('#s').screenshot({path:path.join(__dirname,name+'.png')})}
await b.close();srv.close()})();
