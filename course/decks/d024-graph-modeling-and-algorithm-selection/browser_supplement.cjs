/* D024 T5 targeted real-Chromium checks, including hidden answer player,
   teaching inputs/answer/print and homework jump/download links.
   Optional second argument: portable self-contained HTML path. */
const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const {chromium}=require(process.env.DECK_PLAYWRIGHT_MODULE||'playwright');
const out=process.argv[2];if(!out||fs.existsSync(out))throw Error('Specify a new output directory');
fs.mkdirSync(out,{recursive:true});
const source=path.resolve(process.argv[3]||path.join(__dirname,'index.html')), sourceBytes=fs.readFileSync(path.join(__dirname,'code/graph_demo.c'));
const result={source,browserVersion:null,checks:[],errors:[],limits:'Browser viewport evidence, not physical projection or learning outcomes.'};
const expected={
 'goal-diagnosis':'独立作答','bfs-layer':'处理队首 A','dijkstra-update':'预测 C',
 'closure-predict':'独立作答','compare-key-update':'独立作答','kruskal-reject':'现在检查 B–C',
 'c11-predict-run':'先预测','transfer':'独立作答'
};
const stateExpect={
 'compare-traces':['初始状态','第 1 轮','第 2 轮','第 3 轮','第 4 轮','第 5 轮'],
 'kruskal-components':['接受 S–B','接受 B–C','接受 C–T','接受 A–C'],
 'kruskal-reject':['拒绝 B–C','接受 C–T']
};
function note(size,id,state,check,pass,detail){result.checks.push({size,id,state,check,pass:!!pass,detail});}
(async()=>{
let browser;
try {
 browser=await chromium.launch({headless:true,executablePath:process.env.DECK_BROWSER_EXECUTABLE||undefined});result.browserVersion=browser.version();
 for(const [width,height] of [[1280,720],[1440,900]]){
  const size=width+'x'+height,page=await browser.newPage({viewport:{width,height},acceptDownloads:true});
  page.on('pageerror',e=>result.errors.push({size,error:String(e)}));
  page.on('requestfailed',req=>{if(req.failure()?.errorText!=='net::ERR_ABORTED')result.errors.push({size,url:req.url(),error:req.failure()?.errorText})});
  await page.goto(pathToFileURL(source).href);await page.evaluate(()=>document.fonts.ready);
  const nav=page.locator('#slide-select');const count=await nav.locator('option').count();
  note(size,'all','default','30-pages',count===30,count);
  async function snap(id,state){await page.screenshot({path:path.join(out,size+'-'+id+'-'+state+'.png')});}
  async function geometry(id,state,allowY){
    const q=await page.evaluate(()=>{
      const m=document.querySelector('main'),s=document.querySelector('.slide.active');
      const text=[...s.querySelectorAll('svg text')].filter(n=>n.getBoundingClientRect().width>0&&!n.closest('.tree-step-panel[hidden],details:not([open])')).map(n=>({t:n.textContent,px:+(parseFloat(getComputedStyle(n).fontSize)*n.getScreenCTM().a).toFixed(1)}));
      return {x:Math.max(m.scrollWidth-m.clientWidth,s.scrollWidth-s.clientWidth),y:m.scrollHeight-m.clientHeight,
      mathErrors:s.querySelectorAll('.katex-error').length,rawMath:/\\\(|\\\[/.test(s.innerText),
      input:[...s.querySelectorAll('[data-required-context]')].map(e=>({name:e.getAttribute('data-required-context'),visible:e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0})),text};
    });
    note(size,id,state,'geometry',q.x<=2&&(allowY||q.y<=2)&&!q.mathErrors&&!q.rawMath&&q.input.every(x=>x.visible),q);
    note(size,id,state,'graph-labels',q.text.every(n=>n.px>=16),q.text);
  }
  async function playerCheck(s,id,allowY){
    const player=s.locator('[data-tree-player]');
    if(!await player.count())return;
    const prev=player.locator('[data-step=prev]'),next=player.locator('[data-step=next]'),reset=player.locator('[data-step=reset]'),panels=player.locator('.tree-step-panel');
    const n=await panels.count(),expect=stateExpect[id];note(size,id,'player','step-count',expect&&n===expect.length,n);
    async function step(i,state){
      const visible=await Promise.all(Array.from({length:n},(_,j)=>panels.nth(j).isVisible()));
      const panel=panels.nth(i),t=await panel.innerText();
      let ok=visible.filter(Boolean).length===1&&visible[i]&&await prev.isDisabled()===(i===0)&&await next.isDisabled()===(i===n-1)&&t.includes(expect[i]);
      if(id==='kruskal-reject')ok=ok&&t.includes(i===0?'已选总成本 4':'已选总成本 6')&&t.includes(i===0?'{S、A、B、C}，{T}':'{S、A、B、C、T}');
      note(size,id,state,'player-state',ok,{visible,text:t});if(allowY)await panel.scrollIntoViewIfNeeded();
      await geometry(id,state,allowY);await snap(id,state);
    }
    await step(0,'step-1');for(let i=1;i<n;i++){await next.click();await step(i,'step-'+(i+1));}
    await prev.click();await step(n-2,'back');await next.click();await reset.click();await step(0,'reset');
  }
  for(let i=0;i<count;i++){
    await nav.selectOption(String(i));let s=page.locator('.slide.active'),id=await s.getAttribute('data-page-id');
    await geometry(id,'default',false);await snap(id,'default');
    const answer=s.locator('[data-task-answer]');
    if(await answer.count()){
      const prompt=s.locator('[data-task-prompt]'),input=s.locator('[data-task-input]'),before=[await prompt.innerText(),await input.innerText()];
      note(size,id,'default','answer-closed-and-task',!await answer.evaluate(e=>e.open)&&before[0].includes(expected[id]),before[0]);
      await answer.locator('summary').click();
      note(size,id,'open','preserved-input-question',JSON.stringify(before)===JSON.stringify([await prompt.innerText(),await input.innerText()]),'same input/question text');
      await geometry(id,'open',true);await snap(id,'open');
      await answer.locator('.course-solution').scrollIntoViewIfNeeded();await snap(id,'open-answer');
      if(id==='kruskal-reject')await playerCheck(s,id,true);
      await page.emulateMedia({media:'print'});
      note(size,id,'print','answer-hidden-input-visible',!await answer.locator('.course-solution').isVisible()&&await prompt.isVisible()&&await input.isVisible(),'print CSS');
      await page.emulateMedia({media:'screen'});await answer.locator('summary').click();
      note(size,id,'reclose','answer-closed',!await answer.evaluate(e=>e.open),'native disclosure');await geometry(id,'reclose',false);
    } else await playerCheck(s,id,false);
    if(id==='complexity-conditions'||id==='why-safe'){
      const detail=s.locator('[data-knowledge-support]');await detail.locator('summary').click();await geometry(id,'support',true);await detail.scrollIntoViewIfNeeded();await snap(id,'support');
      await page.emulateMedia({media:'print'});note(size,id,'print','support-hidden',!(await detail.locator('p').first().isVisible()),'print CSS');
      await page.emulateMedia({media:'screen'});await detail.locator('summary').click();await geometry(id,'support-reclose',false);
    }
  }
  // Test navigation from closing page, real source downloads from both pages.
  await nav.selectOption('29');
  for(const id of ['road-model','network-cost','c11-predict-run']){
    await page.locator('.slide.active [data-d24-jump="'+id+'"]').click();
    note(size,'summary-and-homework','link-'+id,'real-jump',(await page.locator('.slide.active').getAttribute('data-page-id'))===id,id);
    await nav.selectOption('29');
  }
  for(const [i,id] of [[26,'c11-predict-run'],[29,'summary-and-homework']]){
    await nav.selectOption(String(i));
    const downloadPromise=page.waitForEvent('download',{timeout:8000});
    await page.locator('.slide.active a[download="graph_demo.c"]').click();
    const download=await downloadPromise;const data=fs.readFileSync(await download.path());
    note(size,id,'download','exact-student-C11',data.equals(sourceBytes)&&download.suggestedFilename()==='graph_demo.c',data.length);
  }
  await page.close();
 }
}catch(e){result.errors.push(String(e));}
finally{if(browser)await browser.close();result.status=result.errors.length||result.checks.some(x=>!x.pass)?'fail-or-incomplete':'pass';fs.writeFileSync(path.join(out,'supplement.json'),JSON.stringify(result,null,2));console.log(result.status);process.exitCode=result.status==='pass'?0:1;}
})();
