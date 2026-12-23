// Pictures: node shot.js [out folder] (Playwright's Chromium), then python3 sheet.py [folder]. Prints anything cut off.
const {chromium}=require('playwright'),OUT=process.argv[2]||require('os').tmpdir();
const J=[...'abc'].flatMap(l=>['wide','tall-list','tall-entry'].map(k=>[l,'going',k]));J.push(['a','new','wide']);
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});await Promise.all(J.map(async([l,s,k])=>{const p=await b.newPage({viewport:k=='wide'?{width:1440,height:810}:{width:400,height:760},deviceScaleFactor:2}),n=[l,s,k].join('-');
p.on('pageerror',e=>console.log(n,e.message));p.on('console',m=>console.log(n,m.text()));await p.goto('file://'+__dirname+'/page.html#'+encodeURIComponent([l,s,k].join('|')));const o=await p.evaluate(()=>window.ready);await p.waitForTimeout(150);console.log(n,o.length?o:'ok');await p.screenshot({path:`${OUT}/cl-${n}.png`});await p.close()}));await b.close()})();
