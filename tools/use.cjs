// use.cjs [url]   use the page as a person would: the opening run, typing, the button, the keyboard, copying
const {chromium}=require('/Users/kevinliu/repos/Prototemplate/node_modules/playwright-core');
(async()=>{const b=await chromium.launch();try{await Promise.all([[1440,900],[390,844]].map(async([w,h])=>{const p=await b.newPage({viewport:{width:w,height:h}}),url=process.argv[2]||'http://127.0.0.1:4173/',say=(...a)=>console.log(w,...a);p.on('pageerror',e=>say('ERROR',e.message));
await p.addInitScript(()=>{window.__cls=0;new PerformanceObserver(l=>{for(const e of l.getEntries())if(!e.hadRecentInput)window.__cls+=e.value}).observe({type:'layout-shift',buffered:true});window.__f=[];let q=0;requestAnimationFrame(function f(t){if(q)window.__f.push(t-q);q=t;requestAnimationFrame(f)})});
await p.goto(url);await p.waitForSelector('#tree.ready');say('starts at',await p.inputValue('#year'));await p.waitForTimeout(4000);say('after 4 s',await p.inputValue('#year'));await p.waitForTimeout(5600);say('ends at',await p.inputValue('#year'));
const f=await p.evaluate(()=>window.__f.sort((a,b)=>a-b));say('frames: median',f[f.length>>1].toFixed(1),'ms, slowest 1%',f[Math.floor(f.length*.99)].toFixed(1),'ms');say('shift',await p.evaluate(()=>window.__cls));
const words=()=>p.evaluate(()=>[...document.querySelectorAll('.word')].map(x=>x.textContent).join('|'));
await p.fill('#text','');await p.locator('#text').pressSequentially('lu-nam');say('typed lu-nam ->',await p.inputValue('#text'),await words());
await p.click('#latin button');say('button ->',await p.inputValue('#text'));await p.fill('#text','');say('empty ok',await p.evaluate(()=>document.querySelectorAll('#ticks i').length));await p.click('#latin button');
await p.focus('#year');await p.keyboard.press('Home');await p.keyboard.press('PageUp');say('keyboard year',await p.inputValue('#year'));
const box=await p.locator('#line').boundingBox();for(const q of [0,.25,.5,1]){await p.mouse.click(box.x+box.width*q,box.y);say('click at',q,'->',await p.inputValue('#year'),'marker off by',await p.evaluate(x=>Math.abs(document.querySelector('#now').getBoundingClientRect().left-x).toFixed(1),box.x+box.width*q),'px')}
}))}finally{await b.close()}})();
