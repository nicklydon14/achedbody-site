/* Pillar guides (/ultimate-stretch/, the trigger point guide): reading progress, current-area highlight,
   mobile jump sheet, heading copy links. Gallery counters, lightbox and click-to-load videos are in
   /assets/js/ab-media.js, shared with the article template. */
(function () {
  var d = document, root = d.documentElement;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Dark mode: the site-wide sun/moon switch in the shared header handles it.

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

  // Copy-link buttons on headings
  d.addEventListener('click', function (e) {
    var a = e.target.closest('.ab-anchor');
    if (!a || !navigator.clipboard) return;
    navigator.clipboard.writeText(location.href.split('#')[0] + a.getAttribute('href')).catch(function () {});
  });

  if (reduce) root.style.scrollBehavior = 'auto';
})();
