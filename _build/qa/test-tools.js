// Phase 1 acceptance tests from TOOLS_HANDOFF.md section 5.4, plus widths/themes/console/no-JS checks.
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

  // ---------- Index ----------
  {
    const { ctx, page: p } = await fresh();
    await p.goto(BASE + '/tools/');
    const vis = () => p.$$eval('#tools .tool:not([hidden])', a => a.map(e => e.querySelector('.nm').textContent));
    const count = await txt(p, '#count');
    const info = await p.$$eval('#tools .tool', a => a.map(e => ({ n: e.querySelector('.nm').textContent, link: e.tagName === 'A', soon: e.classList.contains('soon'), innerLinks: e.querySelectorAll('a').length })));
    ok('Index: load → "9 tools · 2 live"; pace + treadmill first as links; 7 coming soon, no links',
      count === '9 tools · 2 live' && info[0].n === 'Pace calculator' && info[0].link && info[1].n === 'Treadmill incline calculator' && info[1].link
      && info.filter(x => x.soon && !x.link && !x.innerLinks).length === 7, count);
    await p.click('#cats [data-c="body"]');
    const body = await vis(), hash = new URL(p.url()).hash;
    ok('Index: chip "Fixing the body" → ramp, mobility, benchmark; #body', JSON.stringify(body) === JSON.stringify(['Mileage ramp checker', 'Mobility planner', 'Body benchmark tracker']) && hash === '#body', `${body} ${hash}`);
    await p.goto(BASE + '/tools/#triathlon'); await p.reload();
    const tri = await vis(), pressed = await p.getAttribute('#cats [data-c="triathlon"]', 'aria-pressed');
    ok('Index: /tools/#triathlon → chip selected; 5 tools, pace first', pressed === 'true' && tri.length === 5 && tri[0] === 'Pace calculator', `${tri}`);
    await p.click('#cats [data-c="all"]');
    for (const q of ['treadmill', 'hill']) { await p.fill('#q', q); await p.waitForTimeout(250); const v = await vis();
      ok(`Index: search "${q}" → treadmill only`, v.length === 1 && v[0] === 'Treadmill incline calculator', `${v}`); }
    await p.fill('#q', 'marathon pace'); await p.waitForTimeout(250); const mp = await vis();
    ok('Index: search "marathon pace" → pace, training pace, split planner',
      JSON.stringify([...mp].sort()) === JSON.stringify(['Pace calculator', 'Split planner and pace band', 'Training pace calculator']) && mp[0] === 'Pace calculator', `${mp}`);
    const marks = await p.locator('#tools mark').count();
    ok('Index: matches highlighted with <mark>', marks > 0, `${marks} marks`);
    await p.fill('#q', 'swim'); await p.waitForTimeout(250);
    const emptyShown = await p.isVisible('#empty'), none = (await vis()).length;
    await p.click('#reset'); await p.waitForTimeout(100); const all = (await vis()).length;
    ok('Index: search "swim" → empty state; "Show all tools" → 9', emptyShown && none === 0 && all === 9, `empty=${emptyShown} after reset=${all}`);
    ok('Index: no console errors', !p.errors.length, p.errors.join(' | '));
    await ctx.close();
  }
  {
    const { ctx, page: p } = await fresh({ javaScriptEnabled: false });
    await p.goto(BASE + '/tools/');
    const n = await p.$$eval('#tools .tool', a => a.filter(e => e.offsetParent).length);
    const links = await p.$$eval('#tools a.tool', a => a.map(e => e.getAttribute('href')));
    const finder = await p.isVisible('#finder');
    ok('Index without JS: 9 cards visible, live ones are links, dead search box hidden', n === 9 && links.length === 2 && !finder, `${n} cards, links ${links}, finder visible=${finder}`);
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
  const pages = ['/tools/', '/tools/pace-calculator/', '/tools/treadmill-incline-calculator/'];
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
