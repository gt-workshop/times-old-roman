// page.cjs url out word year[,year] width,height   screenshots of the page, with layout shift and timing
const {chromium}=require('/Users/kevinliu/repos/Prototemplate/node_modules/playwright-core');
(async()=>{const [url,out,word,years,wh]=process.argv.slice(2),[w,h]=wh.split(',').map(Number),b=await chromium.launch(),p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1,reducedMotion:'reduce'});
p.on('console',m=>console.log('console',m.text()));p.on('pageerror',e=>console.log('error',e.message));
await p.addInitScript(()=>{window.__cls=0;new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput){window.__cls+=e.value;(window.__src??=[]).push(e.value.toFixed(3)+' '+e.sources.map(x=>(x.node?.className||x.node?.id||x.node?.nodeName||'?')).join())}}).observe({type:'layout-shift',buffered:true})});
await p.goto(url);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
console.log(wh,'ms to measure and draw',await p.evaluate(w=>{const t=performance.now();setWord(w);return Math.round(performance.now()-t)},word));
for(const y of years.split(',')){const ms=await p.evaluate(y=>{const t=performance.now();for(let i=0;i<40;i++){year=Math.max(1,y-i);draw();document.body.offsetHeight}year=+y;slider.value=y;draw();return ((performance.now()-t)/40).toFixed(1)},y);await p.waitForTimeout(60);await p.screenshot({path:`${out}-${w}-${y}.png`});console.log(y,'ms per frame',ms)}
await p.evaluate(()=>scrollTo(0,1e6));await p.waitForTimeout(300);console.log('shift',await p.evaluate(()=>[window.__cls.toFixed(4),...(window.__src||[]).slice(0,5)].join(' | ')),'overflow',await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth));await p.screenshot({path:`${out}-${w}-full.png`,fullPage:true});await b.close()})();
