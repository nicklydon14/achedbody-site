/* /tools/ search and category filter. The cards are already in the HTML (so the page works without JS);
   this only hides, sorts and highlights them. Search logic ported from _build/tools-reference/tools-index.html. */
{
const $ = id => document.getElementById(id);
const CAT_NAME = {};
document.querySelectorAll('#cats [data-c]').forEach(b => { CAT_NAME[b.dataset.c] = b.textContent; });
const grid = $('tools');
const cards = [...grid.querySelectorAll('.tool')].map((el, i) => ({
  el, i,
  name: el.querySelector('.nm').textContent,
  text: el.querySelector('p').textContent,
  kw: el.dataset.kw,
  cats: el.dataset.cats.split(' '),
  live: el.dataset.live === '1'
}));
const track = (n, p) => { if (window.abTrack) abTrack(n, p); };

let cat = 'all';
try { const h = location.hash.slice(1); if (CAT_NAME[h]) cat = h; } catch (x) {}
const esc = s => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const words = q => q.toLowerCase().split(/[^a-z0-9]+/).filter(w => w.length > 1);
const hl = (s, ws) => ws.length ? esc(s).replace(new RegExp(`(${ws.map(w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')})`, 'gi'), '<mark>$1</mark>') : esc(s);
function score(t, ws) {
  if (!ws.length) return 1;
  const name = t.name.toLowerCase(), hay = (t.name + ' ' + t.text + ' ' + t.kw + ' ' + t.cats.map(c => CAT_NAME[c]).join(' ')).toLowerCase();
  let s = 0;
  for (const w of ws) { if (name.includes(w)) s += 3; else if (hay.includes(w)) s += 1; else return 0; }
  return s;
}
let shown = cards.length;
function render() {
  const ws = words($('q').value);
  const list = cards.map(t => ({ t, s: score(t, ws) })).filter(x => x.s && (cat === 'all' || x.t.cats.includes(cat)))
    .sort((a, b) => (b.t.live - a.t.live) || (b.s - a.s) || (a.t.i - b.t.i));
  const on = new Set(list.map(x => x.t));
  cards.forEach(t => { t.el.hidden = !on.has(t); t.el.querySelector('.nm').innerHTML = hl(t.name, ws); t.el.querySelector('p').innerHTML = hl(t.text, ws); });
  list.forEach(({ t }) => grid.appendChild(t.el));
  const live = list.filter(x => x.t.live).length;
  shown = list.length;
  $('count').textContent = list.length ? `${list.length} tool${list.length > 1 ? 's' : ''}${cat !== 'all' ? ' in ' + CAT_NAME[cat] : ''} · ${live} live` : '';
  $('empty').hidden = list.length > 0;
  document.querySelectorAll('#cats .chip').forEach(c => c.setAttribute('aria-pressed', c.dataset.c === cat));
}
$('cats').addEventListener('click', e => { const b = e.target.closest('[data-c]'); if (!b) return; cat = b.dataset.c;
  try { history.replaceState(null, '', cat === 'all' ? location.pathname : '#' + cat); } catch (x) {} render();
  track('tools_filter', { category: cat }); });
let tmr, stmr; $('q').addEventListener('input', () => {
  clearTimeout(tmr); tmr = setTimeout(render, 120);
  clearTimeout(stmr); stmr = setTimeout(() => { const q = $('q').value.trim(); if (q.length > 1) track('tools_search', { query: q.toLowerCase().slice(0, 100), results: shown }); }, 1200);
});
$('reset').addEventListener('click', () => { $('q').value = ''; cat = 'all'; try { history.replaceState(null, '', location.pathname); } catch (x) {} render(); });
addEventListener('hashchange', () => { const h = location.hash.slice(1); cat = CAT_NAME[h] ? h : 'all'; render(); });
$('finder').hidden = false;
render();
}
