/* achedbody homepage: pain finder + mobile menu. No dependencies. */
(function () {
  'use strict';

  /* Mobile menu */
  var menuBtn = document.querySelector('.ab-menu-btn');
  var nav = document.getElementById('ab-nav');
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () {
      var open = nav.classList.toggle('is-open');
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  var dataEl = document.getElementById('ab-data');
  if (!dataEl) return;
  var D = JSON.parse(dataEl.textContent);
  var B = 'https://achedbody.com/';
  var YT_SEARCH = D.channel + '/search?query=';
  var STOP = ['the', 'and', 'pain', 'when', 'after', 'my', 'sore', 'tight', 'hurts', 'running', 'run', 'side', 'with', 'from', 'on'];
  var byId = {};
  D.areas.forEach(function (a) { byId[a.id] = a; });

  var input = document.getElementById('painq');
  var form = document.getElementById('ab-search');
  var chips = document.getElementById('ab-chips');
  var box = document.getElementById('ab-results');
  var titleEl = document.getElementById('ab-results-title');
  var list = document.getElementById('ab-results-list');
  var spots = Array.prototype.slice.call(document.querySelectorAll('.ab-hs'));
  var sel = null;

  /* Analytics: sends to whichever tool is installed (GA4, Plausible, Cloudflare Zaraz). No-op otherwise. */
  function track(name, params) {
    try {
      if (window.gtag) window.gtag('event', name, params);
      else if (window.plausible) window.plausible(name, { props: params });
      else if (window.zaraz && window.zaraz.track) window.zaraz.track(name, params);
    } catch (e) { /* never break the page for analytics */ }
  }

  function isSoon(a) { return !a.hub && !(a.articles && a.articles.length); }

  /* Scoring: ported exactly from the approved design */
  function match(raw) {
    var q = raw.toLowerCase().trim();
    if (q.length < 2) return [];
    var words = q.split(/[^a-z']+/).filter(function (w) { return w.length > 2 && STOP.indexOf(w) < 0; });
    return D.areas.map(function (a) {
      var s = 0;
      a.kw.forEach(function (k) {
        if (k.indexOf(' ') > -1 && q.indexOf(k) > -1) s += 3;
        words.forEach(function (w) { if (k === w) s += 2; else if (k.indexOf(w) === 0 && w.length > 3) s += 1; });
      });
      return { a: a, s: s };
    }).filter(function (x) { return x.s > 0; })
      .sort(function (x, y) { return y.s - x.s; })
      .slice(0, 2).map(function (x) { return x.a; });
  }

  function buildResults(areas) {
    var out = [], seenTools = {}, seenUrls = {};
    function push(kind, title, sub, url) {
      if (url && seenUrls[url]) return;
      if (url) seenUrls[url] = 1;
      out.push({ kind: kind, title: title, sub: sub, url: url });
    }
    areas.forEach(function (a) {
      var name = a.label.toLowerCase();
      if (a.hub) push('Guide', a.hubTitle || ('Fix your ' + name), 'The full guide: causes, trigger points, stretches and strength.', B + a.hub);
      else push('Guide', 'Full ' + name + ' guide', 'Coming soon.', null);
      (a.related || []).forEach(function (id) {
        var r = byId[id];
        if (r && r.hub) push('Guide', r.hubTitle || ('Fix your ' + r.label.toLowerCase()), a.label + ' pain often starts in the ' + r.label.toLowerCase() + '.', B + r.hub);
      });
      (a.articles || []).slice(0, 3).forEach(function (ar) { push('Article', ar[0], a.label, B + ar[1]); });
      if (a.video) push('Video', a.video.title, 'Watch on YouTube', 'https://www.youtube.com/watch?v=' + a.video.id);
      push('Video', a.label + ' videos on YouTube', 'Follow-along releases and stretches', YT_SEARCH + encodeURIComponent(a.searchTerm || name));
      (a.tools || []).forEach(function (t) {
        if (!seenTools[t] && D.tools[t]) { seenTools[t] = 1; push('Tool', D.tools[t].name, D.tools[t].desc + ' Coming soon.', B + '#tools'); }
      });
    });
    return out.slice(0, 10);
  }

  /* Links open in a new tab, except jumps within this page (the toolkit) */
  function newTab(a) {
    if (a.href.indexOf('#tools') > -1) return;
    a.target = '_blank';
    a.rel = 'noopener';
  }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  function render(areas, title) {
    list.textContent = '';
    var rows = buildResults(areas);
    if (!rows.length) {
      var p = el('p', 'ab-nomatch', 'Nothing matched that yet. Try a body part (calf, hip, foot) or a symptom, or ');
      var a = el('a', null, "tell me what you're dealing with");
      a.href = B + 'products-and-services/';
      newTab(a);
      p.appendChild(a); p.appendChild(document.createTextNode('.'));
      list.appendChild(p);
    }
    rows.forEach(function (r) {
      var row = el(r.url ? 'a' : 'div', 'ab-res');
      if (r.url) { row.href = r.url; newTab(row); }
      row.appendChild(el('span', 'ab-res-kind ab-k-' + r.kind.toLowerCase(), r.kind));
      var body = el('span', 'ab-res-body');
      body.appendChild(el('span', 'ab-res-title', r.title));
      body.appendChild(el('span', 'ab-res-sub', r.sub));
      row.appendChild(body);
      list.appendChild(row);
    });
    titleEl.textContent = title;
    box.hidden = false;
    chips.hidden = true;
  }

  function clearAll() {
    sel = null;
    input.value = '';
    box.hidden = true;
    chips.hidden = false;
    markSpots();
  }

  function markSpots() {
    spots.forEach(function (s) {
      var on = s.getAttribute('data-area') === sel;
      s.classList.toggle('is-on', on);
      s.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
  }

  var lastTracked = '';
  function runSearch(fromSubmit) {
    sel = null; markSpots();
    var q = input.value;
    if (q.trim().length < 2) { box.hidden = true; chips.hidden = false; return; }
    var m = match(q);
    render(m, m.length ? 'Fixes for ' + m.map(function (a) { return a.label.toLowerCase(); }).join(' and ') : 'No match yet');
    var key = q.trim().toLowerCase();
    if (fromSubmit || key !== lastTracked) {
      clearTimeout(runSearch.t2);
      runSearch.t2 = setTimeout(function () {
        lastTracked = key;
        track('pain_search', { query: key, matched_area: m.map(function (a) { return a.id; }).join(',') || 'none' });
      }, fromSubmit ? 0 : 1500);
    }
  }

  var timer;
  input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(function () { runSearch(false); }, 150); });
  form.addEventListener('submit', function (e) { e.preventDefault(); clearTimeout(timer); runSearch(true); });
  document.getElementById('ab-clear').addEventListener('click', function () { clearAll(); input.focus(); });

  Array.prototype.forEach.call(document.querySelectorAll('.ab-chip'), function (c) {
    c.addEventListener('click', function () { input.value = c.textContent; runSearch(true); });
  });

  spots.forEach(function (s) {
    s.addEventListener('click', function () {
      var a = byId[s.getAttribute('data-area')];
      if (!a) return;
      sel = a.id;
      input.value = a.label;
      markSpots();
      render([a], 'Fixes for your ' + a.label.toLowerCase());
      track('pain_spot', { area: a.id });
      /* On narrow screens the map sits below the results, so bring them into view */
      if (window.matchMedia('(max-width: 899px)').matches) {
        box.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
      }
    });
  });

  /* Email forms (only rendered when a provider is connected) */
  Array.prototype.forEach.call(document.querySelectorAll('form[data-list]'), function (f) {
    f.addEventListener('submit', function (e) { e.preventDefault(); });
  });
})();
