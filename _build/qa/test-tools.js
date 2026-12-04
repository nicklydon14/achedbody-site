// Acceptance tests from TOOLS_HANDOFF.md section 5.4 (2026-12-03 update), plus widths/themes/console/no-JS checks.
// Run by _build/qa/site_check.py, or on its own: node _build/qa/test-tools.js http://127.0.0.1:8787
const { chromium } = require('playwright');
const BASE = process.argv[2] || 'http://127.0.0.1:8787';
const SHOTS = process.argv[3];
const results = [];
const ok = (name, pass, info = '') => { results.push({ name, pass, info }); console.log(`${pass ? 'PASS' : 'FAIL'}  ${name}${info ? '  — ' + info : ''}`); };

(async () => {
  const browser = await chromium.launch();
  const fresh = async (opts = {}) => { const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, ...opts }); const page = await ctx.newPage();
    page.errors = []; page.on('console', m => { if (m.type() === 'error') page.errors.push(m.text()); }); page.on('pageerror', e => page.errors.push(String(e))); return { ctx, page }; };
  const txt = (p, s) => p.locator(s).first().innerText();

  // ---------- Pace calculator ----------
  {
    const { ctx, page: p } = await fresh();
    await p.goto(BASE + '/tools/pace-calculator/');
    await p.click('#presets [data-km="42.195"]'); await p.fill('#time', '3:00:00'); await p.click('[data-solve="pace"]');
    const big = await txt(p, '#rbig'), eq = await txt(p, '#eq');
    ok('Pace: marathon 3:00:00 → 6:52/mi · 4:16/km', big.startsWith('6:52') && eq.includes('4:16'), `${big.replace(/\n/g, '')} | ${eq.replace(/\n/g, ' ')}`);

    await p.click('[data-solve="time"]'); await p.click('[data-u="mi"]'); await p.click('#presets [data-km="42.195"]');
    await p.fill('#pace', '5:48'); await p.dispatchEvent('#pace', 'input');
    const t1 = await p.inputValue('#time'); await p.click('[data-u="km"]'); const t2 = await p.inputValue('#time');
    ok('Pace: marathon @5:48/mi solve time; switch to km → 2:32:04 both', t1 === '2:32:04' && t2 === '2:32:04', `${t1} / ${t2}`);

    let drift = [];
    for (const km of await p.$$eval('#presets [data-km]', b => b.map(x => x.dataset.km))) {
      await p.click('[data-u="mi"]'); await p.click('[data-solve="time"]'); await p.click(`#presets [data-km="${km}"]`);
      await p.fill('#pace', '7:30'); await p.dispatchEvent('#pace', 'input');
      const t0 = await p.inputValue('#time'); const seen = [t0];
      for (let i = 0; i < 3; i++) { await p.click('[data-u="km"]'); seen.push(await p.inputValue('#time')); await p.click('[data-u="mi"]'); seen.push(await p.inputValue('#time')); }
      if (new Set(seen).size !== 1) drift.push(`${km}: ${seen.join(',')}`);
    }
    ok('Pace: every preset, solve time, flip units 3× → time unchanged', !drift.length, drift.join(' ; '));
    ok('Pace: no console errors', !p.errors.length, p.errors.join(' | '));
    await ctx.close();
  }
  {
    const { ctx, page: p } = await fresh({ viewport: { width: 390, height: 844 } });
    await p.goto(BASE + '/tools/pace-calculator/');
    await p.click('[data-solve="pace"]'); await p.click('[data-u="mi"]'); await p.click('#presets >> text=100 mi'); await p.fill('#time', '20:00:00');
    await p.waitForTimeout(300);
    const r = await p.evaluate(() => {
      const card = document.querySelector('.res').getBoundingClientRect();
      const labs = [...document.querySelectorAll('#course .cp')].filter(c => !c.classList.contains('off')).map(c => c.querySelector('.lab').getBoundingClientRect());
      let overlap = 0, out = 0;
      labs.forEach((a, i) => { if (a.left < card.left - .5 || a.right > card.right + .5) out++;
        labs.slice(i + 1).forEach(b => { if (a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom) overlap++; }); });
      return { n: labs.length, overlap, out, big: document.getElementById('rbig').innerText };
    });
    ok('Pace: 100 mi 20:00:00 at 390px → labels no overlap, inside card', r.overlap === 0 && r.out === 0 && r.n > 1, JSON.stringify(r));
    await ctx.close();
  }

  // ---------- Treadmill ----------
  {
    const { ctx, page: p } = await fresh();
    await p.goto(BASE + '/tools/treadmill-incline-calculator/');
    await p.click('[data-mode="tf"]'); await p.click('[data-u="mi"]'); await p.fill('#speed', '6'); await p.fill('#grade', '8'); await p.selectOption('#cmp', 'tm');
    const big = await txt(p, '#rbig'), sub = await txt(p, '#rsub'), models = await txt(p, '#models');
    ok('Treadmill: 6 mph 8% vs 0% → 6:58 (8.61); ACSM 7:21 (8.16); Minetti 6:38 (9.06)',
      big.startsWith('6:58') && sub.startsWith('8.61 mph') && /7:21[\s\S]*8\.16/.test(models) && /6:38[\s\S]*9\.06/.test(models), `${big.replace(/\n/g, '')} | ${sub.slice(0, 12)} | ${models.replace(/\n/g, ' ')}`);
    await p.selectOption('#cmp', 'road');
    const road = await txt(p, '#rbig');
    ok('Treadmill: same vs outdoor road → 7:19/mi', road.startsWith('7:19'), road.replace(/\n/g, ''));
    await p.click('[data-mode="ft"]'); await p.fill('#flat', '7:00'); await p.fill('#grade', '8');
    const ft = await txt(p, '#rbig');
    ok('Treadmill: flat → treadmill, 7:00/mi road, 8% → 6.27 mph', ft.startsWith('6.27'), ft.replace(/\n/g, ''));
    await p.fill('#grade', '20');
    const err = await txt(p, '#err');
    ok('Treadmill: incline 20% → error', err === 'Enter an incline between 0 and 15%.', err);
    ok('Treadmill: no console errors', !p.errors.length, p.errors.join(' | '));
    await ctx.close();
  }

  // ---------- Race time predictor ----------
  {
    const set = (id, v) => `(e=>{e.value='${v}';e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))})(document.getElementById('${id}'))`;
    const unit = u => `document.querySelector('[data-u="${u}"]').click()`;
    const read = () => ({ big: document.getElementById('rbig').innerText, sub: document.getElementById('rsub').innerText, k: document.getElementById('rk').innerText,
      course: document.getElementById('course').innerText, vnote: document.getElementById('vnote').innerText, gain: document.getElementById('gain').value, loss: document.getElementById('loss').value });
    const run = async steps => { const { ctx, page: p } = await fresh(); await p.goto(BASE + '/tools/race-time-predictor/');
      for (const s of steps) await p.evaluate(s); const r = await p.evaluate(read); const e = p.errors; await ctx.close(); return { ...r, e }; };
    let a = await run([set('vol', '')]), b = await run([]);
    ok('Predictor: half 1:27:00 → marathon, no volume / 45 mi/week → 3:01:29 / 3:12:47', a.big === '3:01:29' && b.big === '3:12:47', `${a.big} / ${b.big}`);
    a = await run([set('gain', '815'), set('loss', '1275')]);
    ok('Predictor: Boston (815 ft up, 1275 down) → 3:13:06; course effect +0:19 (−0:50 to +1:27); long-descent warning',
      a.big === '3:13:06' && a.course.includes('+0:19') && a.course.includes('−0:50 to +1:27') && /descents/i.test(a.vnote), `${a.big} | ${a.course}`);
    a = await run([set('gain', '2182'), set('loss', '2528'), set('xt', '6')]);
    ok('Predictor: Big Sur + 6 h other cardio → 3:05:50–3:17:25; course effect +4:38; cross-training note',
      a.big === '3:05:50–3:17:25' && a.course.includes('+4:38') && /cross-training/i.test(a.vnote), `${a.big} | ${a.course}`);
    b = await run([set('gain', '2182'), set('loss', '2528'), set('xt', '6'), unit('km'), unit('mi'), unit('km')]);
    ok('Predictor: Big Sur, flip units 3× → range unchanged; 665 / 771 m', b.big === a.big && b.gain === '665' && b.loss === '771', `${b.big} | ${b.gain} / ${b.loss}`);
    a = await run([unit('km'), set('target', '10000'), set('gain', '30000')]);
    ok('Predictor: 10K target, 30000 m climb → course adjustment off with the trail note; "Predicted 10K"',
      !a.course && /trail-race/.test(a.vnote) && a.k.startsWith('Predicted 10K,'), `${a.k} | ${a.vnote.slice(0, 60)}`);
    a = await run([set('alt1', '5280')]);
    ok('Predictor: recent race at 5,280 ft → 3:04:45; 1:23:23 flat at sea level; VDOT 55.7; altitude −8:02 (−6:01 to −10:17)',
      a.big === '3:04:45' && a.k.includes('(1:23:23 on a flat course at sea level)') && a.sub.includes('VDOT 55.7') && a.course.includes('−8:02 (likely −6:01 to −10:17)'), `${a.big} | ${a.sub} | ${a.course}`);
    a = await run([set('alt2', '5280')]);
    ok('Predictor: target at 5,280 ft → 3:21:10; altitude +8:23', a.big === '3:21:10' && a.course.includes('+8:23'), `${a.big} | ${a.course}`);
    a = await run([set('alt1', '5280'), set('alt2', '5280')]);
    ok('Predictor: both races at 5,280 ft → 3:12:47; altitude effect none', a.big === '3:12:47' && a.course.includes('none, both races are at the same altitude'), `${a.big} | ${a.course}`);
    a = await run([set('gain1', '1000'), set('loss1', '1000')]);
    ok('Predictor: recent race 1000 ft up/down → 1:24:33 flat equivalent; 3:08:00; VDOT 54.8',
      a.big === '3:08:00' && a.k.includes('(1:24:33 on a flat course at sea level)') && a.sub.includes('VDOT 54.8'), `${a.big} | ${a.k}`);
    ok('Predictor: no console errors', !a.e.length && !b.e.length, [...a.e, ...b.e].join(' | '));
  }

  // ---------- Heart rate zones ----------
  {
    const { ctx, page: p } = await fresh();
    await p.goto(BASE + '/tools/heart-rate-zone-calculator/');
    const zones = () => p.$$eval('#zl .zr', rows => rows.map(r => r.querySelector('.z').textContent + ' ' + r.querySelector('.b').textContent).join(', '));
    await p.fill('#age', '30'); await p.selectOption('#sex', 'm'); await p.click('[data-m="max"]');
    let z = await zones(), big = await txt(p, '#rbig');
    ok('HR zones: age 30, male, % of max → max 187; Z1 94–112 … Z5 169–187', big.startsWith('187') && z === 'Z1 94–112, Z2 113–131, Z3 132–150, Z4 151–168, Z5 169–187', `${big.replace(/\n/g, '')} | ${z}`);
    await p.click('[data-m="hrr"]'); await p.fill('#rest', '50');
    z = await zones();
    ok('HR zones: heart rate reserve, rest 50 → Z1 119–132 … Z5 174–187', z === 'Z1 119–132, Z2 133–146, Z3 147–160, Z4 161–173, Z5 174–187', z);
    await p.click('[data-m="lthr"]'); await p.fill('#lthr', '172');
    z = await zones();
    ok('HR zones: threshold, LTHR 172 → Z1 < 146 … Z5c 183+', z === 'Z1 < 146, Z2 146–154, Z3 155–162, Z4 163–171, Z5a 172–176, Z5b 177–182, Z5c 183+', z);
    ok('HR zones: no console errors', !p.errors.length, p.errors.join(' | '));
    await ctx.close();
  }

  // ---------- Split planner ----------
  {
    const { ctx, page: p } = await fresh({ acceptDownloads: true });
    await p.goto(BASE + '/tools/split-planner/');
    await p.selectOption('#dist', '42.195'); await p.fill('#goal', '2:59:30'); await p.click('[data-u="mi"]'); await p.selectOption('#strat', 'neg'); await p.fill('#neg', '1');
    const big = await txt(p, '#rbig'), sub = await txt(p, '#rsub'), halves = (await txt(p, '#halves')).replace(/\s+/g, ' ');
    ok('Split planner: marathon 2:59:30, negative 1%, miles → start 6:53/mi, finish 6:49/mi; halves 1:30:12 / 1:29:18',
      big.startsWith('6:53') && sub.includes('6:49/mi') && halves.includes('1:30:12') && halves.includes('1:29:18'), `${big.replace(/\n/g, '')} | ${sub} | ${halves}`);

    await p.locator('#prof').scrollIntoViewIfNeeded();
    const bar = await p.locator('#prof i').nth(20).boundingBox();
    await p.mouse.move(bar.x + bar.width / 2, bar.y + bar.height - 3);
    const tip = (await txt(p, '.ptip')).replace(/\s+/g, ' ');
    ok('Split planner: hovering the 21st bar shows mi 21, 6:49 pace, split 6:49, elapsed 2:23:57',
      tip.includes('mi 21') && tip.includes('6:49 /mi pace') && tip.includes('Split 6:49') && tip.includes('Elapsed 2:23:57'), tip);
    await p.mouse.move(0, 0);

    const [dl] = await Promise.all([p.waitForEvent('download'), p.click('#csv')]);
    const csv = require('fs').readFileSync(await dl.path(), 'utf8').trim().split(/\r\n/);
    ok('Split planner: Download CSV → header + 27 rows, mi 21 row matches the table',
      dl.suggestedFilename() === 'splits-marathon-2-59-30.csv' && csv[0] === 'Split,Pace,Split time,Elapsed' && csv.length === 28 && csv[21] === 'mi 21,6:49,6:49,2:23:57',
      `${dl.suggestedFilename()} | ${csv.length} lines | ${csv[21]}`);

    await p.$eval('.scroll', s => { s.scrollTop = 300; });
    const offs = await p.$eval('.scroll', s => s.querySelector('thead th').getBoundingClientRect().top - s.getBoundingClientRect().top);
    ok('Split planner: table header stays at the top while the table scrolls', Math.abs(offs) < 1, `offset ${offs}`);
    ok('Split planner: no console errors', !p.errors.length, p.errors.join(' | '));
    await ctx.close();
  }

  // ---------- Index ----------
  {
    const { ctx, page: p } = await fresh();
    await p.goto(BASE + '/tools/');
    const vis = () => p.$$eval('#tools .tool:not([hidden])', a => a.map(e => e.querySelector('.nm').textContent + (e.tagName === 'A' ? '' : ' (soon)')));
    const LIVE5 = ['Pace calculator', 'Treadmill incline calculator', 'Race time predictor', 'Heart rate zone calculator', 'Split planner and pace band'];
    const count = await txt(p, '#count');
    const info = await p.$$eval('#tools .tool', a => a.map(e => ({ n: e.querySelector('.nm').textContent, link: e.tagName === 'A', soon: e.classList.contains('soon'), innerLinks: e.querySelectorAll('a').length })));
    ok('Index: load → "8 tools · 5 live"; the five live tools first as links; 3 coming soon, no links',
      count === '8 tools · 5 live' && JSON.stringify(info.slice(0, 5).map(x => x.link && x.n)) === JSON.stringify(LIVE5)
      && info.filter(x => x.soon && !x.link && !x.innerLinks).length === 3 && info.length === 8, `${count} | ${info.map(x => x.n)}`);
    ok('Index: no training pace calculator', !info.some(x => /training pace/i.test(x.n)), '');
    await p.click('#cats [data-c="body"]');
    const body = await vis(), hash = new URL(p.url()).hash;
    ok('Index: chip "Fixing the body" → ramp, mobility, benchmark; #body', JSON.stringify(body) === JSON.stringify(['Mileage ramp checker (soon)', 'Mobility planner (soon)', 'Body benchmark tracker (soon)']) && hash === '#body', `${body} ${hash}`);
    await p.click('#cats [data-c="cycling"]');
    const cyc = await vis();
    ok('Index: chip "Cycling" → heart rate zones (live), mobility planner (coming soon)', JSON.stringify(cyc) === JSON.stringify(['Heart rate zone calculator', 'Mobility planner (soon)']), `${cyc}`);
    await p.goto(BASE + '/tools/#triathlon'); await p.reload();
    const tri = await vis(), pressed = await p.getAttribute('#cats [data-c="triathlon"]', 'aria-pressed');
    ok('Index: /tools/#triathlon → chip selected; 5 tools, 4 live, pace first', pressed === 'true' && tri.length === 5 && tri.filter(x => !x.endsWith('(soon)')).length === 4 && tri[0] === 'Pace calculator', `${tri}`);
    await p.click('#cats [data-c="all"]');
    const search = async q => { await p.fill('#q', q); await p.waitForTimeout(250); return vis(); };
    let v = await search('treadmill');
    ok('Index: search "treadmill" → treadmill only', JSON.stringify(v) === JSON.stringify(['Treadmill incline calculator']), `${v}`);
    for (const q of ['hill', 'altitude']) { v = await search(q);
      const want = q === 'hill' ? ['Treadmill incline calculator', 'Race time predictor'] : ['Race time predictor'];
      ok(`Index: search "${q}" → ${want.join(' + ')} (predictor keywords added 2026-12-04)`, JSON.stringify([...v].sort()) === JSON.stringify([...want].sort()), `${v}`); }
    v = await search('marathon pace');
    ok('Index: search "marathon pace" → pace calculator, split planner', JSON.stringify(v) === JSON.stringify(['Pace calculator', 'Split planner and pace band']), `${v}`);
    const marks = await p.locator('#tools mark').count();
    ok('Index: matches highlighted with <mark>', marks > 0, `${marks} marks`);
    await p.fill('#q', 'swim'); await p.waitForTimeout(250);
    const emptyShown = await p.isVisible('#empty'), none = (await vis()).length;
    await p.click('#reset'); await p.waitForTimeout(100); const all = (await vis()).length;
    ok('Index: search "swim" → empty state; "Show all tools" → 8', emptyShown && none === 0 && all === 8, `empty=${emptyShown} after reset=${all}`);
    ok('Index: no console errors', !p.errors.length, p.errors.join(' | '));
    await ctx.close();
  }
  {
    const { ctx, page: p } = await fresh({ javaScriptEnabled: false });
    await p.goto(BASE + '/tools/');
    const n = await p.$$eval('#tools .tool', a => a.filter(e => e.offsetParent).length);
    const links = await p.$$eval('#tools a.tool', a => a.map(e => e.getAttribute('href')));
    const finder = await p.isVisible('#finder');
    ok('Index without JS: 8 cards visible, the 5 live ones are links, dead search box hidden', n === 8 && links.length === 5 && !finder, `${n} cards, links ${links}, finder visible=${finder}`);
    await ctx.close();
  }

  // ---------- Theme ----------
  {
    const { ctx, page: p } = await fresh({ colorScheme: 'dark' });
    await p.goto(BASE + '/tools/pace-calculator/');
    const bg = await p.evaluate(() => getComputedStyle(document.body).backgroundColor), th = await p.evaluate(() => document.documentElement.dataset.theme || '');
    ok('Theme: device dark, first visit → loads light', bg === 'rgb(255, 255, 255)' && th !== 'dark', `${bg} theme=${th}`);
    await p.click('#ab-theme');
    await p.reload({ waitUntil: 'commit' });
    // The theme attribute must be set before the stylesheet is applied: check at DOMContentLoaded and on first paint.
    const early = await p.evaluate(() => new Promise(r => { const f = () => r(document.documentElement.dataset.theme); document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', f) : f(); }));
    await p.goto(BASE + '/tools/treadmill-incline-calculator/');
    const other = await p.evaluate(() => ({ t: document.documentElement.dataset.theme, bg: getComputedStyle(document.body).backgroundColor, ac: document.getElementById('ab-theme').getAttribute('aria-checked'), left: document.getElementById('ab-theme').getBoundingClientRect().right <= document.querySelector('.ab-header .ab-logo').getBoundingClientRect().left }));
    ok('Theme: switch, reload, other page → dark, switch on, left of the logo', early === 'dark' && other.t === 'dark' && other.bg === 'rgb(31, 58, 51)' && other.ac === 'true' && other.left, JSON.stringify({ early, ...other }));
    const order = await p.evaluate(() => { const h = document.head.innerHTML; const i = h.indexOf("localStorage.getItem('ab-theme')==='dark'"); return i > -1 && i < h.indexOf('ab-tools.css'); });
    ok('Theme: no-flash script runs before the stylesheet', order);
    await ctx.close();
  }

  // ---------- Every page × width × theme: no horizontal scroll, no console errors ----------
  const pages = ['/tools/', '/tools/pace-calculator/', '/tools/treadmill-incline-calculator/', '/tools/race-time-predictor/', '/tools/heart-rate-zone-calculator/', '/tools/split-planner/'];
  const widths = [1440, 1024, 768, 390, 360];
  const bad = [];
  for (const theme of ['light', 'dark']) for (const w of widths) {
    const { ctx, page: p } = await fresh({ viewport: { width: w, height: 900 } });
    await ctx.addInitScript(t => { try { localStorage.setItem('ab-theme', t); } catch (e) {} }, theme);
    for (const u of pages) {
      p.errors.length = 0;
      await p.goto(BASE + u, { waitUntil: 'networkidle' });
      const m = await p.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
        hdr: document.querySelector('.ab-header').getBoundingClientRect().height, togg: (() => { const r = document.getElementById('ab-theme').getBoundingClientRect(); return r.width > 0 && r.right <= innerWidth; })() }));
      if (m.sw > m.cw) bad.push(`${u} ${w} ${theme}: horizontal scroll ${m.sw}>${m.cw}`);
      if (!m.togg) bad.push(`${u} ${w} ${theme}: toggle not visible`);
      if (p.errors.length) bad.push(`${u} ${w} ${theme}: ${p.errors.join(' | ')}`);
      if (SHOTS) await p.screenshot({ path: `${SHOTS}/${u.replace(/\//g, '_') || 'root'}-${w}-${theme}.png`, fullPage: w <= 390 || w === 1440 });
    }
    await ctx.close();
  }
  ok('All pages at 1440/1024/768/390/360, light + dark: no horizontal scroll, toggle visible, no console errors', !bad.length, bad.join(' ; '));

  await browser.close();
  const failed = results.filter(r => !r.pass).length;
  console.log(`\n${results.length - failed}/${results.length} passed`);
  process.exit(failed ? 1 : 0);
})();
