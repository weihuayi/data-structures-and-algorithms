/* Browser checks for repository Decks. Does not build or install dependencies. */
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const {AREAS, OPEN, inspect, outsideSizes} = require('./review-context.cjs');

function headerKey(text) {
  return text.replace(/[\uFF01-\uFF5E]/g, c => String.fromCharCode(c.charCodeAt(0) - 0xFEE0))
    .replace(/\u3000/g, ' ').trim().replace(/\s+/g, ' ')
    .replace(/^(第[0-9零〇一二三四五六七八九十百两]+(?:部分|节|章)|补充)\s*[·:]\s*/, '$1:');
}

async function run(config) {
  const reviewOnly = config.scope === 'review-context';
  const report = {status: 'pending', scope: config.scope || 'full', node: process.version, checks: []};
  if (reviewOnly) report.limits = ['Known review workspaces and disclosures only; excludes player steps, general default-page layout and reading/navigation coverage.'];
  let browser;
  try {
    const {chromium} = require(config.playwrightModule || 'playwright');
    browser = await chromium.launch({headless: true, ...(config.executablePath ? {executablePath: config.executablePath} : {})});
    report.browserVersion = browser.version();
  } catch (error) {
    return {...report, status: 'unavailable', error: String(error)};
  }
  let serial = 0;
  try {
    for (const deck of config.decks) for (const [width, height] of config.viewports) {
      const context = await browser.newContext({viewport: {width, height}});
      const page = await context.newPage();
      page.setDefaultTimeout(5000);
      let location = {deck: deck.id, viewport: `${width}x${height}`, page: 0, state: 'load'};
      const add = (check, ok, detail) => report.checks.push({...location, check, status: ok ? 'pass' : 'fail', detail});
      const errors = [];
      let outsideBaseline = [];
      let reviewPages = 0, reviewDisclosures = 0;
      page.on('pageerror', e => errors.push(String(e)));
      page.on('requestfailed', r => errors.push(`${r.url()}: ${r.failure()?.errorText}`));
      await page.route(/^https?:/, route => route.abort());
      async function capture(failed, initial = false) {
        const mode = config.screenshots || 'failures';
        if (mode === 'none' || !(failed || mode === 'all' || (mode === 'pages' && initial))) return;
        const name = `${deck.id}-${width}x${height}-p${location.page}-${++serial}.png`.replace(/[^a-zA-Z0-9_.-]/g, '_');
        await page.screenshot({path: path.join(config.output, name)});
        report.checks[report.checks.length - 1].screenshot = name;
      }
      async function layout(allowVertical = false, initial = false) {
        const reviewOpen = await page.locator('.slide.active').locator(OPEN).count() > 0;
        const supportOpen = await page.locator('.slide.active details[data-knowledge-support][open]').count() > 0;
        const reason = allowVertical ? 'teacher-note' : supportOpen ? 'knowledge-support' : reviewOpen ? 'answer-review' : '';
        const size = await page.locator('main').evaluate(el => ({x: el.scrollWidth - el.clientWidth, y: el.scrollHeight - el.clientHeight}));
        if (reviewOpen) {
          const outside = await page.locator('.slide.active').evaluate(outsideSizes);
          const grown = outside.filter(n => {
            const before = outsideBaseline.find(b => b.id === n.id);
            return before && (n.height > before.height+3 || n.width > before.width+3);
          });
          add('review-scroll-boundary', !grown.length, JSON.stringify({unrelatedBlocksGrown:grown}));
        }
        const ok = size.x <= 3 && (Boolean(reason) || size.y <= 3);
        add('projection-layout', ok, `overflow x=${size.x}, y=${size.y}${reason ? '; '+reason+' vertical scroll allowed' : ''}`);
        await page.locator('main').evaluate(el => el.scrollTo({top:0,left:0,behavior:'instant'}));
        await capture(!ok, initial);
        const item = report.checks[report.checks.length-1];
        if (reviewOpen && size.y > 3 && item.screenshot) {
          const name = item.screenshot.replace('.png','-end.png');
          await page.locator('main').evaluate(el => el.scrollTo({top:el.scrollHeight,behavior:'instant'}));
          await page.screenshot({path:path.join(config.output,name)});
          item.scrollScreenshot = name;
          await page.locator('main').evaluate(el => el.scrollTo({top:0,behavior:'instant'}));
        }
      }
      async function codeContrast(slide) {
        // Narrow visual check: visible code blocks with uniform opaque CSS backgrounds.
        // This does not prove projected readability or detect complex compositing.
        const result = await slide.evaluate(root => {
          const parse = value => {
            const m = value.match(/^rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*([\d.]+))?\s*\)$/);
            return m ? [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : +m[4]] : null;
          };
          const luminance = rgb => {
            const c = rgb.slice(0, 3).map(x => {
              x /= 255; return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4;
            });
            return .2126 * c[0] + .7152 * c[1] + .0722 * c[2];
          };
          const failures = [], uncovered = [];
          let checked = 0;
          for (const pre of root.querySelectorAll('pre')) {
            const box = pre.getBoundingClientRect();
            if (!box.width || !box.height || getComputedStyle(pre).visibility !== 'visible') continue;
            const text = pre.querySelector('code') || pre;
            if (!text.textContent.trim()) continue;
            const color = parse(getComputedStyle(text).color);
            let background = null, unsupported = false;
            for (let n = text; n; n = n.parentElement) {
              const css = getComputedStyle(n);
              if (css.backgroundImage !== 'none' || +css.opacity < 1) { unsupported = true; break; }
              const rgba = parse(css.backgroundColor);
              if (!rgba) { unsupported = true; break; }
              if (rgba[3] === 1) { background = rgba; break; }
              if (rgba[3] !== 0) { unsupported = true; break; }
            }
            if (!background && !unsupported) background = [255, 255, 255, 1];
            // An opaque local background can still be composited with its
            // surroundings when an ancestor has opacity or a CSS filter.
            for (let n = pre.parentElement; n; n = n.parentElement) {
              const css = getComputedStyle(n);
              if (+css.opacity < 1 || css.filter !== 'none' || css.mixBlendMode !== 'normal') {
                unsupported = true; break;
              }
            }
            // Uniform text color is assumed only when visible text-bearing
            // descendants do not override color or background independently.
            const baseline = getComputedStyle(text);
            for (const n of text.querySelectorAll('*')) {
              const directText = [...n.childNodes].some(child => child.nodeType === Node.TEXT_NODE && child.textContent.trim());
              if (!directText) continue;
              const css = getComputedStyle(n);
              if (css.color !== baseline.color || css.backgroundColor !== 'rgba(0, 0, 0, 0)' ||
                  css.backgroundImage !== 'none' || +css.opacity < 1) {
                unsupported = true; break;
              }
            }
            const name = pre.className || 'pre';
            if (!color || color[3] !== 1 || unsupported || !background) {
              uncovered.push({name, reason:'Non-opaque color, opacity, image or blended background'});
              continue;
            }
            const a = luminance(color), b = luminance(background);
            const ratio = (Math.max(a,b) + .05) / (Math.min(a,b) + .05);
            checked++;
            if (ratio < 4.5) failures.push({name, ratio:+ratio.toFixed(2), text:text.textContent.trim().slice(0,60)});
          }
          return {checked, failures, uncovered};
        });
        if (result.checked) add('code-contrast', !result.failures.length, JSON.stringify({checked:result.checked, failures:result.failures}));
        if (result.uncovered.length) report.checks.push({...location, check:'code-contrast-coverage',
          status:'uncovered', detail:JSON.stringify(result.uncovered)});
      }
      async function taskInputs(slide, print = false) {
        const replacements = await slide.locator('[data-review-replaceable]').evaluateAll(ns => ns.map(n => ({
          reason:n.getAttribute('data-review-replaceable').trim(),preview:n.classList.contains('tree-preview'),
          alternative:Boolean(n.parentElement?.querySelector('details:not(.teacher-note)')),
          required:n.hasAttribute('data-required-context') || Boolean(n.querySelector('[data-required-context]'))
        })));
        if (replacements.length) add('review-replacement-declaration', replacements.every(n => n.reason && n.preview && n.alternative && !n.required),
                                      JSON.stringify(replacements));
        const tasks = slide.locator('[data-course-component="task-workspace"]');
        for (let t = 0; t < await tasks.count(); t++) {
          const task = tasks.nth(t), input = task.locator(':scope > [data-task-input]');
          add('task-input-visible', await input.count() === 1 && await input.isVisible(),
              `task ${t + 1}: required input remains visible`);
          const prompt = task.locator(':scope > .course-task > [data-task-prompt]');
          add('task-prompt-visible', await prompt.count() === 1 && await prompt.isVisible(),
              `task ${t + 1}: question remains available before, during and after review`);
        }
        const result = await slide.evaluate(inspect, {print});
        if (result.checked) {
          add('review-context-visible', !result.visibleFailures.length, JSON.stringify(result));
          if (!print) add('review-context-reachable', !result.reachFailures.length, JSON.stringify(result));
        }
      }
      try {
        await page.goto(deck.url, {waitUntil: 'load'});
        await page.evaluate(() => document.fonts.ready);
        const glyphs = await page.evaluate(() => {
          if (!/[\u4e00-\u9fff]/.test(document.body.innerText)) return null;
          const canvas = document.createElement('canvas'); canvas.width = 96; canvas.height = 64;
          const context = canvas.getContext('2d');
          const family = getComputedStyle(document.body).fontFamily;
          context.font = '32px ' + family;
          const images = [...'数据结构'].map(char => {
            context.clearRect(0, 0, 96, 64); context.fillText(char, 8, 48); return canvas.toDataURL();
          });
          return {family, distinct: new Set(images).size};
        });
        if (glyphs) add('cjk-glyphs', glyphs.distinct >= 3,
                       `Chinese glyph probe: ${glyphs.distinct} distinct glyphs; ${glyphs.family}; install a CJK font if tofu is shown`);
        const slides = page.locator('.slide');
        const count = await slides.count();
        add('slide-count', count > 0 && (!deck.slides || deck.slides === count), `${count} slides`);
        for (let i = 0; i < count; i++) {
          location = {...location, page: i + 1, state: 'initial'};
          await page.locator('#slide-select').selectOption(String(i));
          const slide = slides.nth(i);
          if (reviewOnly && await slide.locator(AREAS).count() === 0) continue;
          if (reviewOnly) reviewPages++;
          location.title = await slide.locator('h1,h2').first().innerText();
          location.pageId = await slide.getAttribute('data-page-id');
          location.role = await slide.getAttribute('data-role');
          location.pageFingerprint = crypto.createHash('sha256').update(await slide.evaluate(el => el.outerHTML)).digest('hex');
          outsideBaseline = await slide.evaluate(outsideSizes);
          if (!reviewOnly) {
          const frame = await slide.evaluate(el => {
            const inner = el.querySelector(':scope > .slide-inner');
            const text = selector => inner ? [...inner.querySelectorAll(selector)].map(n => n.textContent) : [];
            return {titles:text(':scope > h2'), kickers:text(':scope > p.kicker')};
          });
          add('heading-structure', frame.titles.length === 1 && Boolean(frame.titles[0].trim()) &&
              frame.kickers.length <= 1 && frame.kickers.every(k => k.trim()) &&
              (location.role !== 'section' || frame.kickers.length === 0),
              'One main heading; section frames have no duplicate, empty or CSS-hidden kicker node');
          add('header-redundancy', !frame.kickers.some(k => headerKey(k) && frame.titles.some(t => headerKey(k) === headerKey(t))),
              'Context and main heading have distinct information responsibilities');
          const outlines = slide.locator('[data-course-component="outline"]');
          for (let o = 0; o < await outlines.count(); o++) {
            const outline = outlines.nth(o);
            const anatomy = await outline.evaluate(el => ({tag:el.tagName, items:[...el.children].map((item, i) => {
              const texts = selector => [...item.querySelectorAll(selector)].map(n => n.textContent.trim());
              return item.tagName === 'LI' && Boolean(item.dataset.sectionId) &&
                texts('.course-outline-number').join() === String(i + 1).padStart(2, '0') &&
                texts('.course-outline-topic > strong').length === 1 && Boolean(texts('.course-outline-topic > strong')[0]) &&
                texts('.course-outline-topic > p').length === 1 && Boolean(texts('.course-outline-topic > p')[0]) &&
                texts('.course-outline-pages').length === 1 && /^(?:\d+(?:–\d+)?|—) 页$/.test(texts('.course-outline-pages')[0]);
            })}));
            add('outline-navigation', anatomy.tag === 'OL' && anatomy.items.length > 0 && anatomy.items.every(Boolean),
                'Ordered stages show one number, theme, question and page range; static checks also compare declarations');
            const fields = outline.locator('.course-outline-number,.course-outline-topic > strong,.course-outline-topic > p,.course-outline-pages');
            let visible = true;
            for (let f = 0; f < await fields.count(); f++) visible &&= await fields.nth(f).isVisible();
            add('outline-fields-visible', visible, 'Navigation fields remain visible in the final browser DOM');
          }
          const math = await slide.evaluate(el => {
            const raw = [];
            const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
            while (walker.nextNode()) {
              const n = walker.currentNode;
              if (!n.parentElement.closest('.katex,pre,code,svg,script,style,option') && /\\[([]/.test(n.textContent)) raw.push(n.textContent.trim().slice(0, 100));
            }
            return {errors: el.querySelectorAll('.katex-error').length, raw};
          });
          add('math-rendering', !math.errors && !math.raw.length, JSON.stringify(math));
          add('disclosures-initially-closed', await slide.locator('details[open]').count() === 0, 'Answers and notes start collapsed');
          await layout(false, true);
          }
          await taskInputs(slide);
          await codeContrast(slide);
          if (reviewOnly) await capture(false,true);
          if (config.scope === 'default-pages') continue;
          if (!reviewOnly) {
          const unsupported = await slide.evaluate(el => [...el.querySelectorAll('button,select,input,[data-pair],[data-map],[data-maze],[data-mem],[data-link],[data-stack],[data-queue],[data-recur],[data-hanoi],[data-match]')].filter(n => {
            if (n.closest('[data-tree-player]')) return false;
            const target = document.getElementById(n.getAttribute('popovertarget'));
            const action = n.getAttribute('popovertargetaction');
            return !(n.tagName === 'BUTTON' && target?.hasAttribute('data-knowledge-popup') &&
              el.contains(target) && ((action === 'show' && !n.closest('[data-knowledge-popup]')) ||
              (action === 'hide' && target.contains(n))));
          }).map(n => n.tagName + ':' + [...n.attributes].filter(a => a.name.startsWith('data-')).map(a => a.name).join(',')));
          if (unsupported.length) report.checks.push({...location, check: 'interaction-coverage', status: 'uncovered', detail: [...new Set(unsupported)].join(', ')});

          // Native short knowledge popups are a distinct, explicitly checked pattern.
          const knowledgePopups = slide.locator('[data-knowledge-popup]');
          for (let k = 0; k < await knowledgePopups.count(); k++) {
            const panel = knowledgePopups.nth(k);
            const id = await panel.getAttribute('id');
            location.state = 'knowledge-popup-' + (k + 1);
            if (!id || !/^[a-zA-Z][a-zA-Z0-9_-]*$/.test(id)) {
              add('knowledge-popup-contract', false, 'Popup requires a safe unique id');
              continue;
            }
            const open = slide.locator('button[popovertarget="' + id + '"][popovertargetaction="show"]');
            const close = panel.locator('button[popovertarget="' + id + '"][popovertargetaction="hide"]');
            const contract = await panel.getAttribute('popover') === 'auto' &&
              await panel.getAttribute('role') === 'dialog' &&
              await panel.evaluate(el => {
                const label = document.getElementById(el.getAttribute('aria-labelledby'));
                return document.querySelectorAll('[id="'+el.id+'"]').length === 1 &&
                  Boolean(label && el.contains(label) && label.textContent.trim()) &&
                  Boolean(el.querySelector('p')?.textContent.trim());
              }) && await open.count() === 1 && await close.count() === 1 &&
              await open.isVisible() && await open.evaluate(el => !el.closest('[data-knowledge-popup]'));
            add('knowledge-popup-contract', contract, id);
            if (!contract) continue;
            const isOpen = () => panel.evaluate(el => el.matches(':popover-open'));
            const mainGeometry = () => slide.evaluate(el => {
              const main = el.closest('main');
              return [main.scrollWidth,main.scrollHeight,main.scrollLeft,main.scrollTop,
                ...[...el.querySelectorAll('table,h2')].flatMap(n => {
                  const b=n.getBoundingClientRect();return [b.x,b.y,b.width,b.height];
                })];
            });
            const sameGeometry = (a,b) => a.length === b.length && a.every((v,j)=>Math.abs(v-b[j])<=1);
            const baseline = await mainGeometry();
            add('knowledge-popup-initial', !await isOpen() && !await panel.isVisible(), id);
            await open.click();
            add('knowledge-popup-open', await isOpen() && await panel.isVisible(), id);
            add('knowledge-popup-exclusive', await slide.locator('[data-knowledge-popup]:popover-open').count() === 1, id);
            const fit = await panel.evaluate(el => {
              const b=el.getBoundingClientRect();
              return b.width>0 && b.height>0 && b.left>=0 && b.top>=0 &&
                b.right<=innerWidth+1 && b.bottom<=innerHeight+1 &&
                el.scrollWidth<=el.clientWidth+1 && el.scrollHeight<=el.clientHeight+1 &&
                [...el.querySelectorAll('h3,p,button')].every(n=>{
                  const r=n.getBoundingClientRect(),s=getComputedStyle(n);
                  return r.width>0 && r.height>0 && s.visibility==='visible' &&
                    r.left>=b.left && r.right<=b.right+1 && r.top>=b.top && r.bottom<=b.bottom+1 &&
                    (()=>{const hit=document.elementFromPoint((r.left+r.right)/2,(r.top+r.bottom)/2);return hit && n.contains(hit)})()
                });
            });
            add('knowledge-popup-fit', fit, 'Short popup content and close control fit viewport');
            add('knowledge-popup-main-stable', sameGeometry(baseline,await mainGeometry()), 'No table or page reflow');
            await layout();
            if (!await isOpen()) { add('knowledge-popup-close',false,'Popup did not open');continue; }
            await close.click();
            const restored = () => open.evaluate(el => document.activeElement===el);
            add('knowledge-popup-close', !await isOpen() && await restored(), 'Close restores trigger focus');
            await open.press('Enter');
            add('knowledge-popup-keyboard-open', await isOpen(), 'Enter opens');
            await page.keyboard.press('Escape');
            add('knowledge-popup-escape', !await isOpen() && await restored(), 'Escape restores trigger focus');
            await open.click();
            await page.mouse.click(1,1);
            add('knowledge-popup-light-dismiss', !await isOpen(), 'Outside click dismisses');
            await open.click();
            await page.emulateMedia({media:'print'});
            add('knowledge-popup-print', !await panel.isVisible(), 'Supplement is hidden in print');
            await page.emulateMedia({media:'screen'});
            if (await isOpen()) await close.click();
            if (count > 1) {
              await open.click();
              await page.locator('#slide-select').selectOption(String(i+1<count?i+1:i-1));
              await page.locator('#slide-select').selectOption(String(i));
              add('knowledge-popup-navigation', !await isOpen(), 'Returning to slide does not revive stale popup');
              if (await isOpen()) await panel.evaluate(el=>el.hidePopover());
            }
            add('knowledge-popup-return-stable', sameGeometry(baseline,await mainGeometry()), 'Same page and table after dismissal');
            await taskInputs(slide);
            await layout();
          }
          }
          // Player coverage inside a single, initially closed task answer is
          // deferred until that very disclosure is opened through its summary.
          const players = slide.locator('[data-tree-player]');
          const deferred = new Map();
          const unvisited = new Set();
          function uncovered(p, reason) {
            report.checks.push({...location, check:'step-coverage', status:'uncovered',
              detail:`Player ${p + 1}: ${reason}`});
          }
          async function visitPlayer(p, withinAnswer = false) {
            const player = players.nth(p);
            const panels = player.locator(':scope > .tree-step-panel');
            const total = await panels.count();
            const prefix = withinAnswer ? location.state + '/' : '';
            if (!await player.isVisible()) {
              uncovered(p, 'not visible in its inspection context');
              return false;
            }
            if (!total || total > 500) {
              uncovered(p, `unsupported state count ${total}`);
              return false;
            }
            const prev = player.locator('[data-step="prev"]'), next = player.locator('[data-step="next"]'), reset = player.locator('[data-step="reset"]');
            async function state(expected) {
              const visible = await panels.evaluateAll(ns => ns.flatMap((n, k) => !n.hidden && getComputedStyle(n).display !== 'none' ? [k] : []));
              // For disclosed players also require actual rendered visibility:
              // CSS display on the panel alone cannot detect a hidden ancestor.
              const rendered = withinAnswer ? await Promise.all(Array.from({length:total}, (_, k) => panels.nth(k).isVisible())) : null;
              const reachable = !withinAnswer || (await player.isVisible() && rendered.filter(Boolean).length === 1 && rendered[expected]);
              add('step-state', reachable && visible.length === 1 && visible[0] === expected && await prev.isDisabled() === (expected === 0) && await next.isDisabled() === (expected === total - 1), `player ${p + 1}: expected ${expected}, visible ${visible}`);
              if (withinAnswer) await taskInputs(slide);
              await layout();
            }
            for (let n = 0; n < total; n++) {
              location.state = `${prefix}player-${p + 1}/step-${n + 1}`;
              await state(n);
              if (n < total - 1) await next.click();
            }
            if (total > 1) {
              location.state = `${prefix}player-${p + 1}/back-forward`;
              await prev.click(); await state(total - 2);
              await next.click(); await state(total - 1);
            }
            location.state = `${prefix}player-${p + 1}/reset`;
            await reset.click(); await state(0);
            return true;
          }
          if (!reviewOnly) for (let p = 0; p < await players.count(); p++) {
            const player = players.nth(p);
            const owner = await player.evaluate(el => {
              const answer = el.closest('details');
              if (!answer || answer.open || !answer.matches('details[data-task-answer]') ||
                  answer.parentElement.closest('details') || el.closest('summary')) return -1;
              return [...el.closest('.slide').querySelectorAll('details')].indexOf(answer);
            });
            if (owner >= 0) {
              location.state = `player-${p + 1}/default`;
              add('disclosed-player-initial-hidden', !await player.isVisible(), 'Player hidden while its task answer is closed');
              if (!deferred.has(owner)) deferred.set(owner, []);
              deferred.get(owner).push(p);
              unvisited.add(p);
            } else if (await player.isVisible()) await visitPlayer(p);
            else uncovered(p, 'hidden behind unsupported disclosure or other content');
          }
          const disclosures = reviewOnly ? slide.locator('[data-task-answer],.answer-workspace details,.tree-swap details,details[data-knowledge-support]') : slide.locator('details');
          for (let d = 0; d < await disclosures.count(); d++) {
            const detail = disclosures.nth(d), summary = detail.locator(':scope > summary');
            location.state = `disclosure-${d + 1}`;
            if (!await summary.isVisible()) {
              report.checks.push({...location, check: 'disclosure-coverage', status: 'uncovered', detail: 'Nested/hidden disclosure requires manual verification'});
              continue;
            }
            const isSupport = await detail.getAttribute('data-knowledge-support') !== null;
            if (isSupport) add('knowledge-support-default-closed', await detail.getAttribute('open') === null, 'Support starts closed');
            await summary.click();
            if (reviewOnly) reviewDisclosures++;
            add('disclosure-open', await detail.getAttribute('open') !== null, await summary.innerText());
            await taskInputs(slide);
            await codeContrast(slide);
            const teacher = await detail.evaluate(el => el.classList.contains('teacher-note'));
            const taskAnswer = await detail.getAttribute('data-task-answer') !== null;
            const knowledgeSupport = await detail.getAttribute('data-knowledge-support') !== null;
            const reviewDetail = await detail.evaluate((el,selector) => Boolean(el.closest(selector)), AREAS);
            await layout(teacher);
            const ownedPlayers = deferred.get(d) || [];
            if (await detail.getAttribute('open') !== null) for (const p of ownedPlayers) {
              location.state = `disclosure-${d + 1}`;
              if (await visitPlayer(p, true)) unvisited.delete(p);
            }
            location.state = `disclosure-${d + 1}`;
            const name = await detail.getAttribute('name');
            if (name) add('disclosure-exclusive', await slide.locator('details[open]').evaluateAll((ns, name) => ns.filter(n => n.getAttribute('name') === name).length, name) === 1, name);
            if (teacher || taskAnswer || reviewDetail) {
              await page.emulateMedia({media: 'print'});
              add(teacher ? 'teacher-note-print' : knowledgeSupport ? 'knowledge-support-print' : 'task-answer-print', await detail.evaluate(el => [...el.children].filter(n => n.tagName !== 'SUMMARY').every(n => getComputedStyle(n).display === 'none')), 'Disclosure content remains hidden in print');
              if (taskAnswer) {
                const prompt = detail.locator('..').locator(':scope > [data-task-prompt]');
                add('task-prompt-print', await prompt.isVisible(), 'Question is restored in print even if the answer was opened');
              }
              for (const p of ownedPlayers)
                add('disclosed-player-print-hidden', !await players.nth(p).isVisible(), `Player ${p + 1} hidden in print`);
              await taskInputs(slide,true);
              await page.emulateMedia({media: 'screen'});
            }
            await summary.click();
            add('disclosure-close', await detail.getAttribute('open') === null, 'Closed after inspection');
            await taskInputs(slide);
            if (ownedPlayers.length) {
              for (const p of ownedPlayers)
                add('disclosed-player-reclosed-hidden', !await players.nth(p).isVisible(), `Player ${p + 1} hidden again after closing`);
              await layout();
            }
            if (knowledgeSupport) {
              await summary.focus(); await summary.press('Enter');
              add('knowledge-support-keyboard-open', await detail.getAttribute('open') !== null, 'Keyboard opens support');
              await summary.press('Space');
              add('knowledge-support-keyboard-close', await detail.getAttribute('open') === null, 'Keyboard closes support');
            }
          }
          for (const p of unvisited) uncovered(p, 'task-answer player was not fully visited');
          const learner = slide.locator('details:not(.teacher-note)');
          const groups = await learner.evaluateAll(ns => [...new Set(ns.map(n => n.getAttribute('name')).filter(Boolean))]);
          for (const group of groups) {
            location.state = `exclusive-group/${group}`;
            const members = learner.filter({has: page.locator('summary')});
            for (let d = 0; d < await members.count(); d++) {
              const detail = members.nth(d);
              if (await detail.getAttribute('name') !== group) continue;
              const summary = detail.locator(':scope > summary');
              if (!await summary.isVisible()) continue;
              await summary.click();
              add('disclosure-exclusive-transition', await learner.evaluateAll((ns, g) => ns.filter(n => n.open && n.getAttribute('name') === g).length, group) === 1, group);
              await taskInputs(slide);
              await layout();
            }
            for (let d = 0; d < await learner.count(); d++) {
              const detail = learner.nth(d);
              if (await detail.getAttribute('open') !== null) await detail.locator(':scope > summary').click();
            }
          }
          const independent = await learner.evaluateAll(ns => ns.filter(n => !n.getAttribute('name')).length + new Set(ns.map(n => n.getAttribute('name')).filter(Boolean)).size);
          if (independent > 1 && groups.length === 0 && independent <= 6) {
            for (let mask = 1; mask < (1 << independent); mask++) {
              location.state = `disclosure-combination/${mask}`;
              let reachable = true;
              for (let d = 0; d < await learner.count(); d++) {
                const detail = learner.nth(d), summary = detail.locator(':scope > summary');
                const wanted = Boolean(mask & (1 << d));
                if ((await detail.getAttribute('open') !== null) !== wanted) {
                  if (!await summary.isVisible()) { reachable = false; break; }
                  await summary.click();
                }
              }
              if (reachable) { await taskInputs(slide); await layout(); }
              else report.checks.push({...location, check: 'disclosure-coverage', status: 'uncovered', detail: 'Combination not reachable via visible summaries'});
            }
            for (let d = 0; d < await learner.count(); d++) {
              const detail = learner.nth(d);
              if (await detail.getAttribute('open') !== null && await detail.locator(':scope > summary').isVisible()) await detail.locator(':scope > summary').click();
            }
          } else if (independent > 1) report.checks.push({...location, state: 'disclosure-combinations', check: 'disclosure-coverage', status: 'uncovered', detail: 'More than six independent disclosures or mixed named groups require manual verification'});
        }
        if (reviewOnly) {
          location = {deck:deck.id,viewport:`${width}x${height}`,page:0,state:'review-summary'};
          add('review-workspace-coverage', reviewPages > 0 && reviewDisclosures > 0,
              `${reviewPages} known review pages; ${reviewDisclosures} disclosure operations; no player-step claim`);
        }
        if (!reviewOnly && config.scope !== 'default-pages') {
        location.state = 'reading';
        await page.locator('#read').click();
        add('reading-mode', await slides.evaluateAll(ns => ns.every(n => getComputedStyle(n).display !== 'none')), 'All slides displayed');
        await page.locator('#read').click();
        await page.emulateMedia({media: 'print'});
        location.state = 'print';
        add('hidden-steps-print', await page.locator('.tree-step-panel[hidden]').evaluateAll(ns => ns.every(n => getComputedStyle(n).display === 'none')), 'Hidden snapshots remain hidden in print');
        await page.emulateMedia({media: 'screen'});
        }
        location.state = 'resources';
        add('runtime-and-resources', errors.length === 0, errors.join('\n') || 'No failed resources or JavaScript errors; external network blocked');
      } catch (error) {
        add('browser-execution', false, String(error));
        await capture(true).catch(() => {});
      } finally {
        await context.close();
      }
    }
  } finally {
    await browser.close();
  }
  report.status = report.checks.some(c => c.status === 'fail') ? 'fail' : report.checks.some(c => c.status === 'uncovered') ? 'incomplete' : 'pass';
  return report;
}
module.exports = {run, headerKey};
if (require.main === module) {
  const config = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  run(config).catch(error => ({status: 'unavailable', error: String(error)})).then(report => {
    fs.writeFileSync(path.join(config.output, 'browser-report.json'), JSON.stringify(report, null, 2) + '\n');
    console.log(report.status);
    process.exitCode = report.status === 'pass' ? 0 : report.status === 'fail' ? 1 : 2;
  });
}
