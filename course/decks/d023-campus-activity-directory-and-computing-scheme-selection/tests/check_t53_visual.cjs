/* D023 visual-family and supplemental support regression; complement, not replace, check.py. */
const fs=require('node:fs'),path=require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium}=require(path.resolve(__dirname,'../../../../tools/deck/node_modules/playwright'));
const output=process.argv[2];
if (!output) throw Error('usage: node check_t53_visual.cjs <evidence-directory>');
const decks=path.resolve(__dirname,'../..');
const D23='d023-campus-activity-directory-and-computing-scheme-selection';
const keys={avl:'avl-time-index',cost:'workload-cost-model',o3:'operation-comparison',o4:'operation-comparison',o56:'operation-comparison',definitions:'complexity-conditions'};
const refs=[['d021-campus-computing-practice','d21'],['d022-verifiable-computing','d22']];
const properties={
  lead:['fontSize','fontWeight','lineHeight','color'],
  sequence:['fontSize','fontWeight','lineHeight','color'],
  line:['borderLeftWidth','borderLeftColor','backgroundColor','borderRadius'],
  cover:['display','rowGap','maxWidth']
};
const answerProps=['color','fontSize','fontWeight','lineHeight'];
const answerIds=['record-key-position','task-information','hash-mapping','heap-priority',
  'sequential-search-trace','binary-search-trace','time-range-query','insertion-sort','c11-insertion-validation',
  'ordered-array-update','avl-insert-e07','hash-delete-tombstone','dual-index-update',
  'transfer-literature-catalog'];
const answerLabel='核对答案与理由';
const checks=[];
const add=(viewport,check,ok,detail)=>{checks.push({viewport,check,status:ok?'pass':'fail',detail});if(!ok)console.error(viewport,check,detail)};
async function load(page,deck){
  await page.goto(pathToFileURL(path.join(decks,deck,'index.html')).href);
  await page.evaluate(()=>document.fonts.ready);
  await page.waitForFunction(()=>document.querySelector('.slide.active'));
}
async function style(page,selector,keys){
  return await page.locator(selector).evaluate((node,keys)=>Object.fromEntries(keys.map(k=>[k,getComputedStyle(node)[k]])),keys);
}
async function coverStyles(page,prefix){
  const result={};
  for (const [key,props] of Object.entries(properties)){
    result[key]=await style(page,'.slide.active .'+prefix+'-cover'+(key==='cover'?'':'-'+key),props);
  }
  return result;
}
async function select(page,id){
  const index=await page.locator('.slide').evaluateAll((nodes,id)=>nodes.findIndex(n=>n.dataset.pageId===id),id);
  if(index<0) throw Error('missing slide '+id);
  await page.locator('#slide-select').selectOption(String(index));
  await page.locator('.slide.active[data-page-id="'+id+'"]').waitFor();
}
async function answerPages(page){
  return await page.locator('.slide details>summary').evaluateAll((nodes,label)=>
    nodes.filter(n=>n.textContent.trim()===label).map(n=>n.closest('.slide').dataset.pageId),answerLabel);
}
async function answerStyle(locator){
  return await locator.evaluate((node,props)=>Object.fromEntries(props.map(k=>[k,getComputedStyle(node)[k]])),answerProps);
}
function sameStyle(a,b){return answerProps.every(k=>a[k]===b[k]);}
async function referenceAnswerStyle(page,vp){
  await load(page,'d022-verifiable-computing');
  const ids=await answerPages(page);
  add(vp,'d22-answer-reference-count',ids.length===10,ids);
  await select(page,'observation-insufficient');
  const reference=await answerStyle(page.locator('.slide.active .course-answer>summary'));
  await page.screenshot({path:path.join(output,vp+'-D022-answer.png')});
  for(const id of ids){
    await select(page,id);
    const actual=await answerStyle(page.locator('.slide.active .course-answer>summary'));
    add(vp,'d22-answer-reference-'+id,sameStyle(reference,actual),{reference,actual});
  }
  await select(page,'direct-profile');
  const knowledge=await style(page,'.slide.active .d22-support>summary',['color']);
  add(vp,'d22-answer-knowledge-distinction',reference.color!==knowledge.color,{reference,knowledge});
  return {reference,knowledge};
}
async function checkAnswerStyles(page,vp,reference,knowledge){
  const ids=await answerPages(page);
  add(vp,'d23-answer-coverage',JSON.stringify(ids)===JSON.stringify(answerIds),{expected:answerIds,actual:ids});
  for(const id of ids){
    await select(page,id);
    const trigger=page.locator('.slide.active details>summary').filter({hasText:/^核对答案与理由$/});
    const actual=await answerStyle(trigger);
    add(vp,'answer-closed-'+id,sameStyle(reference,actual),{reference,actual});
    if(id==='task-information')await page.screenshot({path:path.join(output,vp+'-D023-answer.png')});
    if(id==='c11-insertion-validation'){
      const detail=trigger.locator('..');
      const result=detail.locator('.d23-c11-results');
      add(vp,'c11-default-hidden',!(await result.isVisible())&&await page.locator('.slide.active [popover]').count()===0,{});
      await page.screenshot({path:path.join(output,vp+'-D023-c11-closed.png')});
      await trigger.focus();await page.keyboard.press('Enter');
    }else await trigger.click();
    const open=await trigger.evaluate(n=>n.parentElement.open);
    const expanded=await answerStyle(trigger);
    add(vp,'answer-open-'+id,open&&sameStyle(reference,expanded),{open,reference,actual:expanded});
    if(id==='c11-insertion-validation'){
      const result=trigger.locator('..').locator('.solution');
      add(vp,'c11-inline-result-visible',await result.isVisible(),{});
      await page.screenshot({path:path.join(output,vp+'-D023-c11-open.png')});
      await page.emulateMedia({media:'print'});
      add(vp,'c11-print-answer-hidden',!(await result.isVisible()),{});
      await page.emulateMedia({media:'screen'});
      await trigger.focus();await page.keyboard.press('Enter');
      add(vp,'c11-keyboard-close',!(await result.isVisible()),{});
    }else await trigger.click();
  }
  await select(page,'sorting-cost-counts');
  const p17=page.locator('.slide.active'), panel=p17.locator('.tree-step-panel:visible');
  const expected=[
    ['E15',1,'08 15 03 09 05 12'], ['E03',0,'03 08 15 09 05 12'],
    ['E09',2,'03 08 09 15 05 12'], ['E05',1,'03 05 08 09 15 12'],
    ['E12',4,'03 05 08 09 12 15']
  ];
  for(const [i,[key,pos,order]] of expected.entries()){
    if(i)await p17.locator('[data-step="next"]').click();
    const actual=await panel.evaluate(el=>({
      arrays:[...el.querySelectorAll('.seq')].map(arr=>[...arr.querySelectorAll('b')].map(e=>e.textContent.slice(1)).join(' ')),
      position:Number(el.querySelector('.written small').textContent),
      record:el.querySelector('.written b').textContent,
      row:el.querySelector('tbody td b').textContent,
      prefix:el.querySelectorAll('.sorted,.written').length
    }));
    add(vp,'p17-round-'+(i+1),actual.arrays.join('|')===['08 15 03 09 05 12',order,'03 05 08 09 12 15'].join('|')&&
      actual.record===key&&actual.row==='▶ '+key&&actual.position===pos&&actual.prefix===i+2,actual);
  }
  await p17.locator('[data-step="reset"]').click();
  add(vp,'p17-reset',await panel.locator('.written b').innerText()==='E15',{});
  await select(page,'asl-and-break-even');
  const actual=await style(page,'.slide.active details>summary',['color']);
  add(vp,'threshold-knowledge-color',actual.color===knowledge.color&&actual.color!==reference.color,{reference:knowledge,actual});
  const p20=page.locator('.slide.active'),threshold=p20.locator('details>summary');
  const model=p20.locator('.tree-step-panel:visible .d23-cost-grid');
  const derivation=p20.locator('details .solution');
  add(vp,'p20-default-model',await model.isVisible()&&!(await derivation.isVisible())&&
    await p20.locator('.d23-plot').count()===2&&await model.locator('.line-A line, .line-B line').count()===2,{});
  await page.screenshot({path:path.join(output,vp+'-D023-p20-default.png')});
  for (const [i,first] of [10,20].entries()){
    if(i)await p20.locator('[data-step="next"]').press('Enter');
    const graph=await model.evaluate(el=>{
      const svg=el.querySelector('svg');
      const box=svg.getBoundingClientRect();
      const labelsFit=[...svg.querySelectorAll('text')].every(t=>{
        const r=t.getBoundingClientRect();
        return r.left>=box.left&&r.right<=box.right&&r.top>=box.top&&r.bottom<=box.bottom;
      });
      return {label:svg.getAttribute('aria-label'),labelsFit,axis:svg.querySelector('text').getBoundingClientRect().height,
        dashed:getComputedStyle(svg.querySelector('.line-B line')).strokeDasharray,
        formula:el.querySelector('.callout annotation').textContent};
    });
    add(vp,'p20-threshold-'+first,graph.label.includes('至少为 '+first+' 时')&&graph.labelsFit&&graph.axis>=15&&
      graph.dashed!=='none'&&graph.formula==='q\\ge '+first,graph);
    await threshold.press('Enter');
    const fits=await page.locator('main').evaluate(el=>el.scrollHeight<=el.clientHeight+1&&el.scrollWidth<=el.clientWidth+1);
    add(vp,'p20-derivation-inline-'+first,await model.isVisible()&&await derivation.isVisible()&&fits&&await p20.locator('[popover]').count()===0,{fits});
    await page.screenshot({path:path.join(output,vp+'-D023-p20-expanded-'+first+'.png')});
    // A transparent strut of a KaTeX fraction must not block pointer access to the summary.
    await threshold.click();
    add(vp,'p20-derivation-close-'+first,!(await derivation.isVisible()),{});
  }
  await p20.locator('[data-step="reset"]').click();
  add(vp,'p20-reset',await model.locator('.d23-policy').innerText()==='只计关键字比较',{});
}
// Check the actual slide viewport, including the two sides of the compact layout boundary.
async function checkProjectionSizes(page){
  const slide=page.locator('.slide.active');
  for(const [width,height] of [[1024,768],[1366,768],[1536,860],[1536,861],[1536,864],
                               [1600,900],[1600,901],[1920,1080]]){
    const vp=width+'x'+height;
    await page.setViewportSize({width,height});
    async function fits(label,selector){
      const box=await slide.locator(selector).evaluate(el=>{
        const main=document.querySelector('main'), view=main.getBoundingClientRect();
        const r=el.getBoundingClientRect();
        return {x:main.scrollWidth-main.clientWidth,y:main.scrollHeight-main.clientHeight,
          visible:r.width>0&&r.height>0&&r.top>=view.top-1&&r.bottom<=view.bottom+1};
      });
      add(vp,label,box.x<=1&&box.y<=1&&box.visible,box);
    }
    for(const id of ['task-information','c11-insertion-validation','asl-and-break-even']){
      await select(page,id);
      const summary=slide.locator('details>summary');
      await summary.click();
      await fits(id+'-open','.solution > :last-child');
      if(id==='asl-and-break-even'){
        await slide.locator('[data-step="next"]').click();
        await fits(id+'-writes-open','.solution > :last-child');
        await slide.locator('[data-step="reset"]').click();
      }
      await summary.click();
    }
    await select(page,'sorting-cost-counts');
    for(let round=1;round<=5;round++){
      if(round>1)await slide.locator('[data-step="next"]').click();
      await fits('p17-fit-'+round,'.d23-lesson > .meta');
    }
    await slide.locator('[data-step="reset"]').click();
    await select(page,'operation-comparison');
    await fits('p33-controls','.d23-support-row');
  }
}
async function main(){
  fs.mkdirSync(output,{recursive:true});
  const browser=await chromium.launch({headless:true});
  try{
    for (const [width,height] of [[1280,720],[1440,900]]){
      const vp=width+'x'+height,page=await browser.newPage({viewport:{width,height}});
      try{
        await page.route(/^https?:/,r=>r.abort());
        await load(page,D23);
        const d23style=await coverStyles(page,'d23');
        await page.screenshot({path:path.join(output,vp+'-D023-cover.png')});
        for (const [deck,prefix] of refs){
          await load(page,deck);
          const other=await coverStyles(page,prefix);
          for (const key of Object.keys(properties)){
            add(vp,'cover-family-'+prefix+'-'+key,JSON.stringify(other[key])===JSON.stringify(d23style[key]),{reference:other[key],actual:d23style[key]});
          }
          await page.screenshot({path:path.join(output,vp+'-'+prefix+'-cover.png')});
        }
        const {reference,knowledge}=await referenceAnswerStyle(page,vp);
        await load(page,D23);
        await checkAnswerStyles(page,vp,reference,knowledge);
        const count=await page.locator('[data-knowledge-popup]').count();
        add(vp,'support-count',count===Object.keys(keys).length,count);
        for (const [key,id] of Object.entries(keys)){
          await select(page,id);
          const slide=page.locator('.slide.active');
          const trigger=slide.locator('.d23-support-trigger[popovertarget="d23-support-'+key+'"]');
          const panel=slide.locator('[data-knowledge-popup="'+key+'"]');
          const actual=await answerStyle(trigger);
          add(vp,key+'-knowledge-color',actual.color===knowledge.color&&actual.color!==reference.color,{reference:knowledge,actual});
          const initial=await panel.evaluate(n=>!n.matches(':popover-open')&&getComputedStyle(n).display==='none');
          add(vp,key+'-default-hidden',initial,{});
          const rect=await trigger.boundingBox();
          const inView=rect&&rect.x>=0&&rect.y>=0&&rect.x+rect.width<=width+1&&rect.y+rect.height<=height+1;
          add(vp,key+'-trigger-visible',!!inView,rect);
          await trigger.focus();await page.keyboard.press('Enter');
          await panel.waitFor({state:'visible'});
          const geom=await panel.evaluate(n=>{
            const r=n.getBoundingClientRect(),heading=n.querySelector('.d23-support-heading'),button=heading.querySelector('button');
            const last=n.querySelector('.d23-support-body').lastElementChild;
            const before={x:r.x,y:r.y,right:r.right,bottom:r.bottom,overflowX:n.scrollWidth-n.clientWidth,
              scroll:n.scrollHeight-n.clientHeight,mathErrors:n.querySelectorAll('.katex-error').length};
            n.scrollTop=n.scrollHeight;
            const br=button.getBoundingClientRect(),lr=last.getBoundingClientRect(),pr=n.getBoundingClientRect();
            const tailReachable=lr.bottom<=pr.bottom+1&&lr.bottom>=pr.top;
            const closeReachable=br.top>=pr.top&&br.bottom<=pr.bottom;
            n.scrollTop=0;
            return {...before,tailReachable,closeReachable};
          });
          add(vp,key+'-panel-layout',geom.x>=0&&geom.y>=0&&geom.right<=width+1&&geom.bottom<=height+1&&geom.overflowX<=1&&geom.scroll<=1&&geom.mathErrors===0&&geom.tailReachable&&geom.closeReachable,geom);
          if(['cost','o3','o4','o56','definitions'].includes(key)){
            const formulas=await panel.locator('.katex').count();
            add(vp,key+'-math-rendered',formulas>0,formulas);
          }
          await page.screenshot({path:path.join(output,vp+'-'+key+'-open.png')});
          await panel.evaluate(n=>n.scrollTop=n.scrollHeight);
          await page.screenshot({path:path.join(output,vp+'-'+key+'-end.png')});
          await page.keyboard.press('Escape');
          await panel.waitFor({state:'hidden'});
          add(vp,key+'-escape-close',await trigger.evaluate(n=>document.activeElement===n),{});
          await trigger.click();await panel.locator('button[popovertargetaction="hide"]').click();
          await panel.waitFor({state:'hidden'});
          add(vp,key+'-button-close',true,{});
          await trigger.click();await page.keyboard.press('ArrowRight');
          await panel.waitFor({state:'hidden'});
          add(vp,key+'-navigation-close',await page.locator('.slide.active').getAttribute('data-page-id')!==id,{});
          await select(page,id);await trigger.click();
          await page.emulateMedia({media:'print'});
          add(vp,key+'-print-hidden',await panel.evaluate(n=>getComputedStyle(n).display==='none'),{});
          await page.emulateMedia({media:'screen'});
          await panel.evaluate(n=>{if(n.matches(':popover-open'))n.hidePopover()});
        }
        await select(page,'task-information');
        add(vp,'p7-answer-wording',await page.locator('.slide.active summary').innerText()==='核对答案与理由',{});
        await select(page,'activity-records');
        const panels=await page.locator('.slide.active .cols>.card').evaluateAll(nodes=>nodes.map(n=>{
          const c=getComputedStyle(n);return {height:n.getBoundingClientRect().height,borderTopWidth:c.borderTopWidth,borderTopColor:c.borderTopColor,backgroundColor:c.backgroundColor};
        }));
        add(vp,'equal-panels',panels.length===2&&panels[0].height===panels[1].height&&panels.every(n=>n.borderTopWidth==='4px'&&n.borderTopColor==='rgb(36, 108, 157)'&&n.backgroundColor==='rgb(247, 250, 252)'),panels);
      }finally{await page.close()}
    }
    const projection=await browser.newPage();
    try{
      await load(projection,D23);
      await checkProjectionSizes(projection);
    }finally{await projection.close()}
  }finally{await browser.close()}
  const fail=checks.filter(c=>c.status==='fail');
  fs.writeFileSync(path.join(output,'report.json'),JSON.stringify({status:fail.length?'fail':'pass',checks},null,2)+'\n');
  console.log('D023 T5.3 visual/support: '+(checks.length-fail.length)+'/'+checks.length+'; '+(fail.length?'fail':'pass'));
  if(fail.length)process.exitCode=1;
}
main().catch(error=>{console.error(error);fs.writeFileSync(path.join(output,'report.json'),JSON.stringify({status:'incomplete',error:String(error),checks},null,2)+'\n');process.exitCode=2});
