/* Shared media: image-row swipe counters, lightbox, click-to-load videos. Used by the pillar guides and every
   article built from the article template. No network calls until a video is clicked. Styles: _build/ab-media.css. */
(function () {
  var d = document;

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
      var scope = b.closest('.ab-scard, .ab-svar, .ab-sarea, .ab-abody') || d;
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
})();
