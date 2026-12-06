// Verify rendered pages against BRAND_GUIDE.md v1.1: palette colours, fonts, WCAG contrast, Ember usage, backgrounds.
const { chromium } = require('playwright');
const BASE = process.argv[2] || 'http://127.0.0.1:8787';
const PALETTE = { Pine: '#1F3A33', Ember: '#E2632B', 'Ember Deep': '#2A1309', Sage: '#A8BFA3', White: '#FFFFFF', Chalk: '#F4F1EA', Asphalt: '#2B2E33',
  'Asphalt Muted': '#5A5D62', 'Ember Tint': '#F5C9B3', 'Ember Hover': '#CC5520', 'Pine Card': '#28483F', 'Pine Line': '#3D6157', 'Pine Deep': '#14271F',
  Mist: '#E6E3DB', 'Sage Light': '#B9C9BC', 'Light line': '#DCD7CB', 'Warning bg': '#FBEFE8', 'Warning bg dark': '#2A1F1A' };
const pages = ['/tools/', '/tools/pace-calculator/', '/tools/treadmill-incline-calculator/', '/tools/race-time-predictor/', '/tools/heart-rate-zone-calculator/', '/tools/split-planner/', '/sitemap/', '/'];

(async () => {
  const browser = await chromium.launch();
  const report = [];
  for (const theme of ['light', 'dark']) for (const u of pages) {
    const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
    await ctx.addInitScript(t => localStorage.setItem('ab-theme', t), theme);
    const p = await ctx.newPage();
    await p.goto(BASE + u, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    // Open the FAQ so its text is checked too
    await p.evaluate(() => document.querySelectorAll('details').forEach(d => d.open = true));
    const r = await p.evaluate((PALETTE) => {
      const hex = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
      const PAL = Object.entries(PALETTE).map(([n, h]) => [n, hex(h)]);
      const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const v = m[1].split(/[ ,/]+/).filter(Boolean).map(Number); return [v[0], v[1], v[2], v.length > 3 ? v[3] : 1]; };
      const near = rgb => PAL.find(([, q]) => Math.abs(q[0] - rgb[0]) + Math.abs(q[1] - rgb[1]) + Math.abs(q[2] - rgb[2]) <= 3);
      const lum = ([r, g, b]) => { const f = x => (x /= 255) <= .03928 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4; return .2126 * f(r) + .7152 * f(g) + .0722 * f(b); };
      const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + .05) / (y + .05); };
      const blend = (top, under) => [0, 1, 2].map(i => top[i] * top[3] + under[i] * (1 - top[3]));
      const bgOf = el => { const stack = []; for (let e = el; e; e = e.parentElement) { const c = parse(getComputedStyle(e).backgroundColor); if (c && c[3] > 0) { stack.push(c); if (c[3] >= 1) break; } }
        let base = [255, 255, 255]; for (const c of stack.reverse()) base = blend(c, base); return base; };
      const off = new Map(), lowContrast = [], fonts = new Set(), emberText = [];
      const note = (c, where) => { const v = parse(c); if (!v || v[3] === 0) return; if (!near(v)) { const k = `rgb(${v.slice(0, 3).join(',')})`; if (!off.has(k)) off.set(k, where); } };
      for (const el of document.querySelectorAll('body *')) {
        const cs = getComputedStyle(el), rect = el.getBoundingClientRect();
        if (cs.display === 'none' || cs.visibility === 'hidden' || !rect.width || el.closest('[hidden],.ab-sr,svg,script,style')) continue;
        const where = (el.id ? '#' + el.id : el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.split(' ')[0] : ''));
        note(cs.backgroundColor, where + ' background');
        ['Top', 'Left'].forEach(s => { if (parseFloat(cs['border' + s + 'Width'])) note(cs['border' + s + 'Color'], where + ' border'); });
        const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
        if (!own) continue;
        fonts.add(cs.fontFamily.split(',')[0].replace(/["']/g, '').trim());
        note(cs.color, where + ' text');
        let op = 1; for (let e = el; e; e = e.parentElement) op *= parseFloat(getComputedStyle(e).opacity);
        if (op === 0) continue;  // invisible until hovered (e.g. homepage body-map tooltips)
        const fg = parse(cs.color), bg = bgOf(el), size = parseFloat(cs.fontSize), bold = +cs.fontWeight >= 700;
        const fgb = blend([fg[0], fg[1], fg[2], fg[3] * op], bg);
        const large = size >= 24 || (bold && size >= 18.66), cr = ratio(fgb, bg), need = large ? 3 : 4.5;
        const text = el.textContent.trim().slice(0, 40);
        if (cr < need) lowContrast.push(`${where} "${text}" ${cr.toFixed(2)}:1 (needs ${need}) ${size}px${op < 1 ? ' opacity ' + op.toFixed(2) : ''}`);
        const e = near(fg); if (e && e[0] === 'Ember' && !large) emberText.push(`${where} "${text}" ${size}px`);
      }
      // Ember area share in the first screen
      let ember = 0; for (const el of document.querySelectorAll('body *')) { const c = parse(getComputedStyle(el).backgroundColor); const n = c && near(c);
        if (n && n[0] === 'Ember' && c[3] >= .9) { const b = el.getBoundingClientRect(); ember += Math.max(0, b.width) * Math.max(0, b.height); } }
      return { off: [...off].map(([k, w]) => `${k} (${w})`), lowContrast, fonts: [...fonts], emberText, emberPct: (100 * ember / (document.documentElement.scrollWidth * document.documentElement.scrollHeight)).toFixed(2),
        bodyBg: getComputedStyle(document.body).backgroundColor, h1: getComputedStyle(document.querySelector('h1')).color,
        btnText: [...document.querySelectorAll('.cta')].map(b => getComputedStyle(b).color) };
    }, PALETTE);
    report.push({ page: u, theme, ...r });
    await ctx.close();
  }
  await browser.close();
  for (const r of report) {
    console.log(`\n== ${r.page} [${r.theme}]  body ${r.bodyBg}  h1 ${r.h1}  CTA text ${[...new Set(r.btnText)]}  Ember area ${r.emberPct}%`);
    console.log('fonts:', r.fonts.join(', '));
    console.log('off-palette colours:', r.off.length ? '\n  ' + r.off.join('\n  ') : 'none');
    console.log('contrast failures:', r.lowContrast.length ? '\n  ' + r.lowContrast.join('\n  ') : 'none');
    console.log('small Ember text:', r.emberText.length ? '\n  ' + r.emberText.join('\n  ') : 'none');
  }
})();
