/* Full-deck regression plus independent semantics of every D019 player frame. */
'use strict';
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../../../');
const dir=path.resolve(__dirname,'..');
const modulePath=process.env.DECK_PLAYWRIGHT_MODULE||path.join(root,'tools/deck/node_modules/playwright');
const {chromium}=require(modulePath);
const url=pathToFileURL(path.join(dir,'index.html')).href;
// Independent expected states: not obtained from the JS trace or its renderer.
const cases=[
 {id:'insertion-trace',prefix:'ins',frames:[[2,6,7,5,1],[2,6,7,null,1],[2,6,null,7,1],[2,null,6,7,1],[2,5,6,7,1]],
  holes:[-1,3,2,1,-1],names:['初始状态','暂存记录','记录 7 右移','记录 6 右移','插入完成'],
  held:['暂存：无','暂存 x=5','暂存 x=5','暂存 x=5','暂存：无'],
  notes:['前缀已经有序','原位置成为逻辑空位','空位左移至下标 2','空位左移至下标 1','前 4 条记录有序']},
 {id:'partition-trace',prefix:'quick',frames:[[null,7,2,8,3,6,1],[1,7,2,8,3,6,null],[1,null,2,8,3,6,7],[1,3,2,8,null,6,7],[1,3,2,null,8,6,7],[1,3,2,4,8,6,7]],
  holes:[0,6,1,4,3,-1],pointers:[[0,6],[1,6],[1,5],[2,4],[3,3],[3,3]],
  names:['暂存枢轴','从右向左搬移并推进左指针','从左向右搬移并退回右指针','从右向左搬移并推进左指针','从左向右搬移并退回右指针','枢轴归位'],
  scan:['空位在 low','空位在 high','空位在 low','空位在 high','low = high','划分完成']}
];
async function checkFrame(page,c,step,projection){
 const player=page.locator(`[data-page-id="${c.id}"] [data-tree-player]`);
 const panels=player.locator(':scope > .tree-step-panel');
 assert.equal(await panels.count(),c.frames.length,'frame count');
 const visible=await panels.evaluateAll(ns=>ns.flatMap((n,i)=>!n.hidden&&getComputedStyle(n).display!=='none'?[i]:[]));
 assert.deepEqual(visible,[step],'exactly the expected frame visible');
 const panel=panels.nth(step),field=name=>panel.locator(`[data-d19-field="${name}"]`);
 const cells=field('array').locator('.d19-cell');
 const values=await cells.locator('strong').allTextContents();
 assert.deepEqual(values,c.frames[step].map(v=>v===null?'□':String(v)),'frame values');
 assert.deepEqual(await cells.locator('.d19-index').allTextContents(),values.map((_,i)=>String(i)),'array indices');
 assert.deepEqual(await cells.evaluateAll(ns=>ns.flatMap((n,i)=>n.classList.contains('d19-hole')?[i]:[])),c.holes[step]===-1?[]:[c.holes[step]],'logical hole');
 assert.equal(await field('stage').innerText(),`状态 ${step+1}/${c.frames.length} · ${c.names[step]}`);
 assert.equal(await player.locator('.tree-step').textContent(),`步骤 ${step+1} / ${c.frames.length}`);
 if(c.pointers){
  const [low,high]=c.pointers[step];
  assert.deepEqual(await cells.evaluateAll(ns=>ns.flatMap((n,i)=>n.querySelector('.d19-pointer')?[[i,n.querySelector('.d19-pointer').textContent]]:[])),low===high?[[low,'low = high']]:[[low,'low'],[high,'high']],'low/high positions');
  assert.equal(await field('held').innerText(),step===c.frames.length-1?`枢轴已写回下标 ${low}`:`暂存枢轴 4；low=${low}，high=${high}`);
  assert((await field('next-scan').innerText()).includes(c.scan[step]),'next scan direction');
  assert((await field('note').innerText()).includes(step===0?'逻辑空位':step===c.frames.length-1?'各自仍需排序':'检查点'),'partition explanation');
 }else{
  assert.equal(await field('held').innerText(),c.held[step]);
  assert((await field('note').innerText()).includes(c.notes[step]),'insertion explanation');
 }
 assert.equal(await player.locator('[data-step="prev"]').isDisabled(),step===0);
 assert.equal(await player.locator('[data-step="next"]').isDisabled(),step===c.frames.length-1);
 assert.equal(await player.locator('[data-step="reset"]').isDisabled(),false);
 const geom=await page.evaluate(()=>{const m=document.querySelector('main');return [m.scrollWidth-m.clientWidth,m.scrollHeight-m.clientHeight]});
 assert(geom[0]<=2&&(!projection||geom[1]<=2),`frame overflow ${c.id} step ${step}: ${geom}`);
}
const viewportSet=[[1024,768],[1280,720],[1366,768],[1440,900],[2048,1107]];
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.DECK_BROWSER_EXECUTABLE||undefined});
 try{
  for(const [width,height] of viewportSet){
   const page=await browser.newPage({viewport:{width,height}});
   const errors=[];page.on('pageerror',e=>errors.push(e.message));
   await page.goto(url,{waitUntil:'load'});
   await page.evaluate(()=>document.fonts.ready);
   const total=34; assert.equal(await page.locator('.slide').count(),total);
   for(let i=0;i<total;i++){
    await page.selectOption('#slide-select',String(i));
    const o=await page.evaluate(()=>{let m=document.querySelector('main'),s=document.querySelector('.slide.active');return{id:s.dataset.pageId,w:m.scrollWidth,cw:m.clientWidth,h:m.scrollHeight,ch:m.clientHeight}});
    assert(o.w<=o.cw+2,`horizontal overflow ${o.id} ${width}x${height}`);
    if([[1280,720],[1440,900],[2048,1107]].some(([w,h])=>w===width&&h===height))
      assert(o.h<=o.ch+2,`vertical default overflow ${o.id} ${width}x${height}`);
    assert.equal(await page.locator('.slide.active').count(),1);
    // Only report true clipping of vital instructional elements, not harmless scroll whitespace.
    if(['insertion-invariant','shell-gaps','shell-stability','partition-independent'].includes(o.id)){
     const clipped=await page.evaluate(()=>{const s=document.querySelector('.slide.active');const main=document.querySelector('main');const limit=main.getBoundingClientRect().bottom-4;return [...s.querySelectorAll('h2,.d19-box,.d19-highlight,.course-task')].filter(e=>{const r=e.getBoundingClientRect();return r.height>0 && !e.closest('details:not([open])') && r.bottom>limit+2}).map(e=>({tag:e.tagName,cls:e.className,bottom:Math.round(e.getBoundingClientRect().bottom),limit:Math.round(limit)}))});
     assert.equal(clipped.length,0,`vital content clipped ${o.id} ${width}x${height}: ${JSON.stringify(clipped)}`);
    }
   }
   await page.selectOption('#slide-select',String(await page.locator('.slide').evaluateAll(nodes=>nodes.findIndex(n=>n.dataset.pageId==='shell-gaps'))));
   const gapGroups=await page.locator('.slide.active .d19-cells .d19-cell').evaluateAll(nodes=>nodes.map(n=>({i:n.querySelector('.d19-index').textContent.trim(),g:n.querySelector('.d19-group-tag')?.textContent.trim()})));
   assert.deepEqual(gapGroups,[{i:'0',g:'A组'},{i:'1',g:'B组'},{i:'2',g:'A组'},{i:'3',g:'B组'},{i:'4',g:'A组'}]);
   await page.selectOption('#slide-select',String(await page.locator('.slide').evaluateAll(nodes=>nodes.findIndex(n=>n.dataset.pageId==='cover'))));
   assert.equal(await page.locator('.slide.active .kicker').innerText(),'课程导入');
   assert.equal(await page.locator('.slide.active .d19-cover-line').count(),1);
   assert.equal(await page.locator('.slide.active .d19-columns').count(),0);
   await page.selectOption('#slide-select',String(await page.locator('.slide').evaluateAll(nodes=>nodes.findIndex(n=>n.dataset.pageId==='homework'))));
   assert.equal(await page.locator('.slide.active .kicker').count(),0);
   assert.equal(await page.locator('.slide.active h2').innerText(),'课后怎样预测、运行和核对？');
   const homeworkBackground=await page.locator('.slide.active pre.d19-code').evaluate(e=>getComputedStyle(e).backgroundColor);
   assert.equal(homeworkBackground,'rgb(240, 246, 251)');
   for(const pid of ['stability-task','insertion-independent','bubble-stop-task','partition-independent','cost-diagnosis']){
    await page.selectOption('#slide-select',String(await page.locator('.slide').evaluateAll((nodes,target)=>nodes.findIndex(n=>n.dataset.pageId===target),pid)));
    const card=page.locator(`[data-page-id="${pid}"]`);
    const a=card.locator('details.course-answer');
    assert.equal(await a.getAttribute('open'),null,`answer prematurely open ${pid}`);
    const input=card.locator('[data-task-input]');
    const prompt=card.locator('[data-task-prompt]');
    assert(await input.isVisible()&&await prompt.isVisible());
    if(pid==='partition-independent'){
      assert.equal(await card.locator('label[for="d19-student-answer"]').count(),1);
      await card.locator('#d19-student-answer').fill('我先预测，后核对');
    }
    await a.locator('summary').click();
    assert.equal(await a.getAttribute('open'),'');
    assert(await input.isVisible()&&await prompt.isVisible());
    if(pid==='partition-independent')assert.equal(await card.locator('#d19-student-answer').inputValue(),'我先预测，后核对');
    const dims=await page.evaluate(()=>{let m=document.querySelector('main');return[m.scrollWidth,m.clientWidth]});
    assert(dims[0]<=dims[1]+2,`expanded horizontal overflow ${pid}`);
    await a.locator('summary').click();
   }
   const projection=[[1280,720],[1440,900],[2048,1107]].some(([w,h])=>w===width&&h===height);
   for(const c of cases){
    await page.selectOption('#slide-select',String(await page.locator('.slide').evaluateAll((nodes,id)=>nodes.findIndex(n=>n.dataset.pageId===id),c.id)));
    const player=page.locator(`[data-page-id="${c.id}"] [data-tree-player]`);
    const controls=act=>player.locator(`[data-step="${act}"]`);
    for(let i=0;i<c.frames.length;i++){
     await checkFrame(page,c,i,projection);
     if(i+1<c.frames.length)await controls('next').click();
    }
    // Inspect each reverse transition, then exercise forward and reset.
    for(let i=c.frames.length-2;i>=0;i--){await controls('prev').click();await checkFrame(page,c,i,projection);}
    await controls('next').click();await checkFrame(page,c,1,projection);
    await controls('reset').click();await checkFrame(page,c,0,projection);
    await page.emulateMedia({media:'print'});
    assert(await player.locator('.tree-step-panel[hidden]').evaluateAll(ns=>ns.length>0&&ns.every(x=>getComputedStyle(x).display==='none')),'hidden steps in print');
    await page.emulateMedia({media:'screen'});
    // Negative fixtures: prove the independent frame checks reject a missing
    // state, corrupt visible data, and a broken disabled boundary.
    if(width===1280&&height===720){
     const last=player.locator(':scope > .tree-step-panel').last();
     await last.evaluate(e=>{e.parentNode.__removedFrame=e;e.remove()});
     await assert.rejects(()=>checkFrame(page,c,0,projection),/frame count/);
     await player.evaluate(e=>e.insertBefore(e.__removedFrame,e.querySelector('.toolbar')));
     const firstKey=player.locator('.tree-step-panel:not([hidden]) .d19-cell strong').first();
     const key=await firstKey.textContent();
     await firstKey.evaluate(e=>e.textContent='999');
     await assert.rejects(()=>checkFrame(page,c,0,projection),/frame values/);
     await firstKey.evaluate((e,value)=>e.textContent=value,key);
     await controls('prev').evaluate(e=>e.disabled=false);
     await assert.rejects(()=>checkFrame(page,c,0,projection));
     await controls('prev').evaluate(e=>e.disabled=true);
     await checkFrame(page,c,0,projection);
    }
   }
   assert.equal(await page.locator('[id]').evaluateAll(ns=>ns.length-new Set(ns.map(n=>n.id)).size),0,'duplicate DOM IDs');
   assert.deepEqual(errors,[]);
   await page.close();
   console.log(`PASS D019 browser: ${width}x${height}; 34 default pages, 5 tasks, both shared players, all forward/reverse frames and reset`);
  }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
