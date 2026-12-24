// agree.cjs forms.json engine [url]   the page's "same word" answers against HarfBuzz's, in chromium or webkit
const pw=require('playwright-core'),J=JSON.parse(require('fs').readFileSync(process.argv[2]));
(async()=>{{const e=process.argv[3],b=await pw[e].launch();try{const p=await b.newPage({viewport:{width:1440,height:900},reducedMotion:'reduce'});await p.goto(process.argv[4]||'http://127.0.0.1:4173/');await p.waitForSelector('#tree.ready',{timeout:8000});
const got=await p.evaluate(({W,D})=>{const t=performance.now(),o={};for(const w of W){setWord(w);o[w]=D.map(d=>langs.map((_,i)=>langs.map((_,j)=>apart[[i,j]].some(([a,b])=>d>=a&&d<=b))))}return{o,ms:(performance.now()-t)/W.length}},J);
let n=0,bad=[];for(const w of J.W)J.D.forEach((d,k)=>{for(let i=0;i<5;i++)for(let j=0;j<i;j++){n++;if(got.o[w][k][i][j]!==(J.out[w][k][i]!==J.out[w][k][j]))bad.push([w,d,J.out[w][k][i],J.out[w][k][j]])}});
console.log(e,n,'pairs,',bad.length,'wrong,',got.ms.toFixed(1),'ms a word',JSON.stringify(bad.slice(0,6)));
await p.evaluate(()=>{setWord('aquam vīnum');slider.value=year=1;draw()});await p.waitForTimeout(100);await p.screenshot({path:`proofs/${e}-1.png`});await p.evaluate(()=>{setWord('noctem');slider.value=year=1700;draw()});await p.waitForTimeout(100);await p.screenshot({path:`proofs/${e}-2.png`});}catch(x){console.log(e,x.message.split('\n')[0])}finally{await b.close()}}})();
