/* /ultimate-stretch/: theme toggle, reading progress, current-area highlight, mobile jump sheet,
   gallery counters, lightbox, click-to-load videos. No network calls until a video is clicked. */
(function () {
  var d = document, root = d.documentElement;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Theme toggle (the page sets data-theme before paint; see the inline script in <head>)
  var tb = d.querySelector('.ab-theme');
  function syncTheme() {
    var dark = root.getAttribute('data-theme') === 'dark';
    if (tb) { tb.setAttribute('aria-pressed', dark ? 'true' : 'false'); }
  }
  if (tb) tb.addEventListener('click', function () {
    var dark = root.getAttribute('data-theme') !== 'dark';
    root.setAttribute('data-theme', dark ? 'dark' : 'light');
    try { localStorage.setItem('ab-theme', dark ? 'dark' : 'light'); } catch (e) {}
    syncTheme();
  });
  syncTheme();

  // Reading progress
  var bar = d.querySelector('.ab-progress span');
  function progress() {
    var h = d.documentElement.scrollHeight - innerHeight;
    if (bar) bar.style.width = (h > 0 ? Math.min(100, scrollY / h * 100) : 0) + '%';
  }
  addEventListener('scroll', progress, { passive: true });
  addEventListener('resize', progress);
  progress();

  // Current area: sidebar + mobile button
  var areas = [].slice.call(d.querySelectorAll('.ab-sarea'));
  var tocLinks = [].slice.call(d.querySelectorAll('.ab-toc a[data-area], .ab-sheet a[data-area]'));
  var jumpBtn = d.querySelector('.ab-jumpbtn'), jumpLabel = jumpBtn && jumpBtn.querySelector('.ab-jump-cur');
  function setCurrent(id) {
    tocLinks.forEach(function (a) {
      var on = a.getAttribute('data-area') === id;
      a.classList.toggle('is-current', on);
      if (on) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
    });
    var a = id && d.getElementById(id);
    if (jumpLabel) jumpLabel.textContent = a ? a.getAttribute('data-short') : '';
  }
  if (areas.length) {
    // The current area is the one crossing a line 25% down the screen; none above the first or past the last
    var cur = null, ticking = false;
    function pick() {
      ticking = false;
      var line = innerHeight * 0.25, id = null;
      for (var i = 0; i < areas.length; i++) {
        var r = areas[i].getBoundingClientRect();
        if (r.top <= line && r.bottom > line) { id = areas[i].id; break; }
      }
      if (id !== cur) { cur = id; setCurrent(id); }
    }
    addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(pick); } }, { passive: true });
    addEventListener('resize', pick);
    pick();
  }
  if ('IntersectionObserver' in window && areas.length) {
    // Hide the jump button while the area grid (or the page top) is on screen
    var grid = d.querySelector('.ab-s-grid');
    if (grid && jumpBtn) new IntersectionObserver(function (es) {
      jumpBtn.classList.toggle('is-hidden', es[0].isIntersecting || scrollY < 200);
    }).observe(grid);
  }

  // Mobile sheet
  var sheet = d.querySelector('.ab-sheet');
  if (jumpBtn && sheet && sheet.showModal) {
    jumpBtn.addEventListener('click', function () { sheet.showModal(); jumpBtn.setAttribute('aria-expanded', 'true'); });
    sheet.addEventListener('close', function () { jumpBtn.setAttribute('aria-expanded', 'false'); });
    sheet.querySelector('.ab-x').addEventListener('click', function () { sheet.close(); });
    sheet.addEventListener('click', function (e) {
      if (e.target === sheet) sheet.close();
      if (e.target.closest('a')) sheet.close();
    });
  }

  // Swipe rows: dots + "Swipe · 1 of 3"
  [].forEach.call(d.querySelectorAll('.ab-row-wrap.has-swipe'), function (w) {
    var row = w.querySelector('.ab-row'), figs = row.children, n = figs.length;
    var dots = w.querySelector('.ab-dots'), txt = w.querySelector('.ab-row-n');
    for (var i = 0; i < n; i++) dots.appendChild(d.createElement('span'));
    function upd() {
      var i = Math.round(row.scrollLeft / (figs[0].getBoundingClientRect().width + 12));
      i = Math.max(0, Math.min(n - 1, i));
      [].forEach.call(dots.children, function (s, k) { s.classList.toggle('on', k === i); });
      txt.textContent = (i + 1) + ' of ' + n;
    }
    row.addEventListener('scroll', upd, { passive: true });
    upd();
  });

  // Lightbox: every image in a card, and links to image files
  var lb = d.querySelector('.ab-lightbox');
  if (lb && lb.showModal) {
    var lbImg = lb.querySelector('img'), lbCap = lb.querySelector('figcaption'), set = [], idx = 0;
    function show(i) {
      idx = (i + set.length) % set.length;
      var it = set[idx];
      lbImg.src = it.src; lbImg.alt = it.alt;
      lbCap.textContent = it.cap || '';
      lb.querySelector('.ab-lb-nav').hidden = set.length < 2;
    }
    function open(group, i) { set = group; show(i); lb.showModal(); }
    function itemsOf(scope) {
      return [].map.call(scope.querySelectorAll('[data-full]'), function (b) {
        return { src: b.getAttribute('data-full'), alt: b.getAttribute('data-alt') || '', cap: b.getAttribute('data-cap') || '', el: b };
      });
    }
    d.addEventListener('click', function (e) {
      var b = e.target.closest('[data-full]');
      if (!b) return;
      e.preventDefault();
      var scope = b.closest('.ab-scard, .ab-svar, .ab-sarea') || d;
      var group = itemsOf(scope), i = 0;
      for (var k = 0; k < group.length; k++) if (group[k].el === b) i = k;
      open(group, i);
    });
    lb.querySelector('.ab-lb-prev').addEventListener('click', function () { show(idx - 1); });
    lb.querySelector('.ab-lb-next').addEventListener('click', function () { show(idx + 1); });
    lb.querySelector('.ab-lb-close').addEventListener('click', function () { lb.close(); });
    lb.addEventListener('click', function (e) { if (e.target === lb) lb.close(); });
    lb.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') show(idx - 1);
      if (e.key === 'ArrowRight') show(idx + 1);
    });
  }

  // Videos: swap the facade for a youtube-nocookie player on click
  d.addEventListener('click', function (e) {
    var b = e.target.closest('.ab-vid-btn');
    if (!b) return;
    var f = d.createElement('iframe');
    var start = b.getAttribute('data-start');
    f.src = 'https://www.youtube-nocookie.com/embed/' + b.getAttribute('data-id') + '?autoplay=1&rel=0&playsinline=1' + (start ? '&start=' + start : '');
    f.title = b.getAttribute('data-title');
    f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
    f.allowFullscreen = true;
    b.replaceWith(f);
    f.focus();
  });

  // Copy-link buttons on headings
  d.addEventListener('click', function (e) {
    var a = e.target.closest('.ab-anchor');
    if (!a || !navigator.clipboard) return;
    navigator.clipboard.writeText(location.href.split('#')[0] + a.getAttribute('href')).catch(function () {});
  });

  if (reduce) root.style.scrollBehavior = 'auto';
})();
