/* D022-specific projection requirement: visible pre blocks must not
 * hide code horizontally inside an otherwise fitting slide. */
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require(path.resolve(__dirname, '../../../../tools/deck/node_modules/playwright'));
const output = process.argv[2];
if (!output) throw new Error('usage: node check_code_visibility.cjs <report.json>');
async function main() {
  const browser = await chromium.launch({headless:true});
  const checks = [];
  try {
    for (const [width,height] of [[1280,720],[1440,900]]) {
      const page = await browser.newPage({viewport:{width,height}});
      try {
        await page.route(/^https?:/, route => route.abort());
        await page.goto(pathToFileURL(path.resolve(__dirname,'../index.html')).href);
        await page.evaluate(() => document.fonts.ready);
        const total = await page.locator('.slide').count();
        if (total !== 46) throw new Error('unexpected slide count '+total);
        for (let i=0;i<total;i++) {
          await page.locator('#slide-select').selectOption(String(i));
          const slide = page.locator('.slide.active');
          const pageId = await slide.getAttribute('data-page-id');
          const check = async state => {
            const values = await slide.locator('pre:visible').evaluateAll(nodes => nodes.map(n => ({
              overflowX:n.scrollWidth-n.clientWidth, firstLine:n.textContent.trim().split('\n')[0]
            })));
            for (const value of values) checks.push({viewport:width+'x'+height,pageId,state,
              ...value,status:value.overflowX<=1?'pass':'fail'});
          };
          await check('initial');
          for (const details of await slide.locator('details[data-task-answer]').all()) {
            await details.locator('summary').click();
            await check('expanded');
            await details.locator('summary').click();
          }
        }
      } finally { await page.close(); }
    }
  } finally { await browser.close(); }
  const fail=checks.filter(c=>c.status==='fail');
  const status=checks.length>0&&fail.length===0?'pass':'fail';
  fs.mkdirSync(path.dirname(output),{recursive:true});
  fs.writeFileSync(output,JSON.stringify({status,checks},null,2)+'\n');
  console.log('D022 code visibility: '+(checks.length-fail.length)+'/'+checks.length+'; '+status);
  if (status==='fail') {console.error(fail);process.exitCode=1;}
}
main().catch(error=>{console.error(error);process.exitCode=2;});
