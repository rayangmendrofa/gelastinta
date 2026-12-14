// GelasTinta study packs: the site layer added when a pack is served (netlify/functions/packs.mts).
// It runs after the pack has drawn its first page and follows every redraw:
//   a strip back to gelastinta.com, the current nav tab kept in view on phones,
//   and each sheet's lesson as a book you turn page by page
//   (swipe, arrow keys, the page edges or the buttons). The slides are still there under "Slides".
(function () {
  'use strict';
  if (window.__gtShell) return; window.__gtShell = 1;
  var GT = window.GT; if (!GT) return;
  var d = document, app = d.getElementById('app'); if (!app) return;
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var strip = function (s) { return String(s || '').replace(/<[^>]+>/g, ''); };
  var reduced = function () { try { return matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; } };
  var store = { get: function (k, v) { try { var x = localStorage.getItem(k); return x ? JSON.parse(x) : v; } catch (e) { return v; } }, set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { } } };
  var lists = function () { return GT.library && GT.library.length ? GT.library : [{ pack: GT.pack, topics: GT.topics || [] }]; };
  var isLib = function () { return (GT.library || []).length > 1; };
  function findTopic(id) { var L = lists(); for (var i = 0; i < L.length; i++) { var ts = L[i].topics || []; for (var j = 0; j < ts.length; j++) if (ts[j].id === id) return { t: ts[j], e: L[i] }; } return null; }

  /* ---------- strip back to the main site ---------- */
  var buyer = !d.querySelector('.gt-gate, .gt-sample'); // the free sample carries a sign in gate
  var here = location.pathname;
  var onLib = /\/packs\/library\/?$/.test(here);
  var arrow = '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M10 3 5 8l5 5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var bar = d.createElement('div');
  bar.className = 'gts';
  bar.innerHTML = '<div class="gts-in"><a class="gts-home" href="/">' + arrow + 'GelasTinta <span>gelastinta.com</span></a>' +
    '<nav class="gts-links" aria-label="GelasTinta site"><a href="/talks/">Talks</a><a href="/projects/">Projects</a><a href="/products/">Products</a><a href="/author/">About</a></nav>' +
    '<div class="gts-r"><a href="/products/#packs">All packs</a>' + (onLib ? '' : '<a href="/packs/library/">Library</a>') +
    '<a href="/packs/signin/?next=' + encodeURIComponent(here) + '">' + (buyer ? 'Your packs' : 'Sign in') + '</a></div></div>';
  app.parentNode.insertBefore(bar, app);

  /* ---------- keep the current tab in view on a phone ---------- */
  function navInView() {
    var nav = app.querySelector('.top nav'), cur = nav && nav.querySelector('[aria-current="page"]');
    if (!nav || !cur || nav.scrollWidth <= nav.clientWidth) return;
    nav.scrollLeft = Math.max(0, cur.offsetLeft - nav.clientWidth / 2 + cur.offsetWidth / 2);
  }

  /* ---------- the lesson as a book ---------- */
  var VIEW_KEY = 'gt-lesson-view';
  var AT = {}; // topic id -> page it was left open at
  var book = null; // live book controller, for the keyboard

  function tipParts(tip) {
    var m = /^\s*<b>([^<]{1,60}?)[:.]?\s*<\/b>\s*([\s\S]*)$/.exec(tip || '');
    if (!m) return { k: 'Keep in mind', b: tip };
    return { k: m[1], b: m[2].replace(/^(\s*(?:<[^>]+>\s*)*)([a-z])/, function (x, a, c) { return a + c.toUpperCase(); }) };
  }
  function figHtml(s) {
    if (!s.fig) return '';
    try { return typeof s.fig === 'function' ? s.fig(GT.h) : String(s.fig); } catch (e) { return ''; }
  }
  function pagesFor(t, e) {
    var pk = (e && e.pack) || GT.pack || {}, slides = t.slides || [], n = slides.length;
    var head = function (r) { return '<div class="pg-head"><span>' + esc(pk.name || 'GelasTinta') + '</span><span>' + esc(r) + '</span></div>'; };
    var foot = function (p) { return '<div class="pg-foot">' + p + '</div>'; };
    var title = strip(t.short || t.title);
    var pages = [];
    // cover
    var toc = slides.map(function (s, i) {
      return '<a href="#" data-go="' + (1 + 2 * i) + '"><span class="i">' + (i + 1) + '</span><span class="t">' + strip(s.t) + '</span><span class="d"></span><span class="p">' + (1 + 2 * i) + '</span></a>';
    }).join('');
    pages.push('<div class="pg pg-cover">' + head('Sheet ' + t.code) + '<div class="pg-main">' +
      '<span class="pg-lab">Sheet ' + esc(t.code) + ' \u00b7 the lesson</span><h2 class="pg-title">' + t.title + '</h2><hr class="pg-rule">' +
      (t.sum ? '<p class="pg-sum">' + t.sum + '</p>' : '') +
      ((t.out || []).length ? '<div class="pg-out">' + t.out.map(function (o) { return '<span>' + o + '</span>'; }).join('') + '</div>' : '') +
      (n > 1 ? '<nav class="pg-toc" aria-label="In this lesson"><span class="k">In this lesson</span>' + toc + '</nav>' : '') +
      '</div>' + foot('') + '</div>');
    slides.forEach(function (s, i) {
      var p = 1 + 2 * i, tp = s.tip ? tipParts(s.tip) : null, f = figHtml(s);
      pages.push('<div class="pg pg-text-page">' + head(title) + '<div class="pg-main">' +
        '<span class="pg-lab">\u00a7 ' + (i + 1) + (s.k ? ' \u00b7 ' + strip(s.k) : '') + '</span><h3 class="pg-title">' + s.t + '</h3><hr class="pg-rule">' +
        '<div class="pg-text">' + s.b + '</div></div>' + foot(p) + '</div>');
      pages.push('<div class="pg pg-fig-page">' + head('Sheet ' + t.code) + '<div class="pg-main">' +
        (f ? '<figure class="pg-fig" style="margin:0">' + f + '</figure><p class="pg-cap"><b>Figure ' + (i + 1) + '</b> \u00b7 ' + strip(s.t) + '</p>' : '<div class="pg-notes" aria-hidden="true"></div>') +
        (tp ? '<div class="pg-call"><span class="k">' + tp.k + '</span>' + tp.b + '</div>' : '') +
        '</div>' + foot(p + 1) + '</div>');
    });
    // last page: where to go next
    var T = (e && e.topics ? e.topics.slice() : []).sort(function (a, b) { return a.term - b.term || a.wk - b.wk; });
    var nx = T[T.indexOf(t) + 1];
    var go = function (tab, label, count, cls) { return count ? '<a href="#' + t.id + (tab ? '-' + tab : '') + '"' + (cls ? ' class="' + cls + '"' : '') + '>' + label + '<span>' + count + '</span></a>' : ''; };
    var cnt = function (k) { var x = app.querySelector('[data-tab="' + k + '"] .n'); return x ? +x.textContent || 0 : 0; };
    var labs = cnt('lab');
    pages.push('<div class="pg pg-end">' + head('Sheet ' + t.code) + '<div class="pg-main">' +
      '<span class="pg-lab">End of the lesson</span><h3 class="pg-title">Now try it yourself</h3><hr class="pg-rule">' +
      '<div class="pg-go">' + go('lab', 'Open the lab', labs ? labs + (labs > 1 ? ' labs' : ' lab') : 0) + go('practice', 'Practice problems', cnt('practice') ? cnt('practice') + ' problems' : 0) +
      go('quiz', 'Take the quiz', cnt('quiz') ? cnt('quiz') + ' questions' : 0) + go('formulas', 'Formula list', cnt('formulas')) +
      (nx ? '<a class="next" href="#' + nx.id + '">Next sheet, ' + esc(nx.code) + '<span>' + esc(strip(nx.short || nx.title)) + '</span></a>' : '') +
      '</div></div>' + foot(pages.length) + '</div>');
    return pages;
  }

  function drawOn(host) {
    if (reduced() || !host) return;
    var svg = host.querySelector('.pg-fig svg'); if (!svg) return;
    var els = svg.querySelectorAll('path, line, polyline, polygon, circle, rect, ellipse'), n = els.length;
    if (!n || n > 900) return;
    Array.prototype.forEach.call(els, function (el, k) {
      if (el.closest('text')) return;
      var len = 0; try { len = el.getTotalLength ? el.getTotalLength() : 0; } catch (e) { len = 0; }
      if (!(len > 0 && isFinite(len))) return;
      var delay = Math.min(900, (k / n) * 900);
      el.style.strokeDasharray = len + ' ' + len; el.style.strokeDashoffset = len;
      el.style.transition = 'stroke-dashoffset 800ms cubic-bezier(.4,.1,.2,1) ' + delay + 'ms';
      requestAnimationFrame(function () { requestAnimationFrame(function () { el.style.strokeDashoffset = '0'; }); });
      setTimeout(function () { el.style.strokeDasharray = ''; el.style.strokeDashoffset = ''; el.style.transition = ''; }, 900 + delay);
    });
  }

  function mountBook(pane, t, e) {
    var tools = pane.querySelector('.deck-tools'); if (!tools || pane.querySelector('.gtb')) return;
    var pages = pagesFor(t, e), N = pages.length;
    var view = store.get(VIEW_KEY, 'book');
    // view switch
    var sw = d.createElement('div'); sw.className = 'gtb-switch'; sw.setAttribute('role', 'group'); sw.setAttribute('aria-label', 'Lesson view');
    sw.innerHTML = '<button type="button" data-v="book">Book</button><button type="button" data-v="slides">Slides</button>';
    var acts = tools.querySelector('.deck-actions'); (acts || tools).insertAdjacentElement(acts ? 'afterbegin' : 'beforeend', sw);
    var eyebrow = tools.querySelector('.eyebrow'), slidesLabel = eyebrow ? eyebrow.textContent : '';

    var el = d.createElement('div');
    el.className = 'gtb'; el.tabIndex = 0;
    el.setAttribute('role', 'region'); el.setAttribute('aria-roledescription', 'book'); el.setAttribute('aria-label', 'Lesson book \u00b7 ' + strip(t.title));
    el.innerHTML = '<div class="gtb-stage"><div class="gtb-spread"><div class="gtb-pg l"></div><div class="gtb-pg r"></div></div>' +
      '<span class="gtb-edge p" aria-hidden="true"></span><span class="gtb-edge n" aria-hidden="true"></span></div>' +
      '<div class="gtb-bar"><button type="button" class="gtb-bk prev" aria-label="Previous page">\u2190</button><span class="gtb-n" aria-live="polite"></span>' +
      '<button type="button" class="gtb-bk next" aria-label="Next page">\u2192</button><span class="gtb-hint"></span></div>';
    var host = pane.querySelector('#deckHost'); pane.insertBefore(el, host || null);
    var stage = el.querySelector('.gtb-stage'), L = el.querySelector('.gtb-pg.l'), R = el.querySelector('.gtb-pg.r'), num = el.querySelector('.gtb-n');
    var two = function () { return pane.clientWidth >= 860; };
    var at = Math.min(AT[t.id] || 0, N - 1), busy = false, seenFig = {};
    var spreadOf = function (i) { return two() ? (i === 0 ? [-1, 0] : (i % 2 ? [i, i + 1] : [i - 1, i])) : [i]; };
    var first = function (i) { return two() ? (i === 0 ? 0 : (i % 2 ? i : i - 1)) : i; };
    var lastStart = function () { return first(N - 1); };
    var fill = function (box, i) {
      var ok = i >= 0 && i < N; box.classList.toggle('blank', !ok); box.innerHTML = ok ? pages[i] : '';
    };

    // every page as tall as the tallest one at this width, and never shorter than a book page
    function measure() {
      var w = two() ? Math.min(560, Math.floor(pane.clientWidth / 2)) : Math.min(620, pane.clientWidth);
      stage.style.width = (two() ? w * 2 : w) + 'px';
      var m = d.createElement('div'); m.className = 'gtb gtb-measure'; m.style.width = w + 'px';
      m.innerHTML = pages.map(function (p) { return '<div class="gtb-pg">' + p + '</div>'; }).join('');
      pane.appendChild(m);
      var h = 0; Array.prototype.forEach.call(m.children, function (c) { h = Math.max(h, c.offsetHeight); });
      m.remove();
      var min = Math.round(w * (two() ? 1.32 : 1.2));
      el.style.setProperty('--ph', Math.max(h + 4, min) + 'px');
    }
    function markSeen(i) {
      if (i < 1 || i > 2 * (t.slides || []).length) return;
      var k = (i - 1) >> 1, dot = pane.querySelector('#dots [data-k="' + k + '"]');
      if (dot && dot.getAttribute('aria-current') !== 'true') dot.click();
    }
    function label() {
      var sp = spreadOf(at).filter(function (i) { return i >= 0 && i < N; });
      var a = sp[0], b = sp[sp.length - 1];
      num.textContent = a === 0 ? 'Cover \u00b7 ' + (N - 1) + ' pages' : (a === b ? 'Page ' + a : 'Pages ' + a + ' and ' + b) + ' of ' + (N - 1);
      el.querySelector('.prev').disabled = at <= 0;
      el.querySelector('.next').disabled = at >= lastStart();
    }
    function show(anim) {
      el.classList.toggle('one', !two());
      el.querySelector('.gtb-hint').textContent = two() ? 'Turn with the arrow keys, the buttons or a click on the page edge' : 'Swipe the page to turn it';
      var sp = spreadOf(at);
      if (two()) { fill(L, sp[0]); fill(R, sp[1]); } else { fill(R, sp[0]); L.innerHTML = ''; }
      label(); AT[t.id] = at;
      sp.forEach(markSeen);
      if (anim !== false) [L, R].forEach(function (box) { var i = box === L ? sp[0] : sp[sp.length - 1]; if (i >= 0 && !seenFig[i] && box.querySelector('.pg-fig svg')) { seenFig[i] = 1; drawOn(box); } });
    }
    function turn(dir) {
      if (busy) return;
      var nextAt = dir > 0 ? (two() ? (at === 0 ? 1 : at + 2) : at + 1) : (two() ? (at <= 1 ? 0 : at - 2) : at - 1);
      if (nextAt < 0 || nextAt > lastStart() || nextAt === at) return;
      if (reduced()) { at = nextAt; show(); toTop(); return; }
      busy = true;
      var now = spreadOf(at), then = spreadOf(nextAt);
      var leaf = d.createElement('div');
      leaf.className = 'gtb-leaf ' + (two() ? (dir > 0 ? 'fwd' : 'back') : (dir > 0 ? 'fwd one' : 'back one'));
      leaf.innerHTML = '<div class="gtb-face front"></div><div class="gtb-face backf"></div>';
      var F = leaf.querySelector('.front'), B = leaf.querySelector('.backf');
      if (two()) {
        if (dir > 0) { fill(F, now[1]); fill(B, then[0]); fill(L, now[0]); fill(R, then[1]); }
        else { fill(F, now[0]); fill(B, then[1]); fill(L, then[0]); fill(R, now[1]); }
      } else if (dir > 0) { fill(F, now[0]); B.classList.add('blank'); fill(R, then[0]); }
      else { fill(F, then[0]); B.classList.add('blank'); fill(R, now[0]); }
      stage.appendChild(leaf);
      requestAnimationFrame(function () { requestAnimationFrame(function () { leaf.classList.add('go'); }); });
      setTimeout(function () { at = nextAt; show(); leaf.remove(); busy = false; }, 720);
      toTop();
    }
    // a new page starts at its top: bring the top of the book back into view if it scrolled away
    function toTop() {
      var top = el.getBoundingClientRect().top, bar = app.querySelector('.tabs'), off = (bar ? bar.getBoundingClientRect().bottom : 60) + 8;
      if (top < off - 4) window.scrollTo({ top: window.scrollY + top - off, behavior: reduced() ? 'auto' : 'smooth' });
    }
    function jump(i) { at = first(Math.max(0, Math.min(N - 1, i))); show(); toTop(); }
    el.querySelector('.prev').addEventListener('click', function () { turn(-1); });
    el.querySelector('.next').addEventListener('click', function () { turn(1); });
    el.querySelector('.gtb-edge.p').addEventListener('click', function () { turn(-1); });
    el.querySelector('.gtb-edge.n').addEventListener('click', function () { turn(1); });
    el.addEventListener('click', function (ev) {
      var a = ev.target.closest && ev.target.closest('[data-go]'); if (!a) return;
      ev.preventDefault(); jump(+a.getAttribute('data-go'));
    });
    var sx = null, sy = 0;
    stage.addEventListener('pointerdown', function (ev) { if (ev.pointerType !== 'mouse') { sx = ev.clientX; sy = ev.clientY; } });
    stage.addEventListener('pointerup', function (ev) {
      if (sx === null) return; var dx = ev.clientX - sx, dy = ev.clientY - sy; sx = null;
      if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.3) turn(dx < 0 ? 1 : -1);
    });
    stage.addEventListener('pointercancel', function () { sx = null; });
    el.addEventListener('keydown', function (ev) {
      if (ev.key === 'ArrowRight' || ev.key === 'PageDown') { ev.preventDefault(); turn(1); }
      if (ev.key === 'ArrowLeft' || ev.key === 'PageUp') { ev.preventDefault(); turn(-1); }
      if (ev.key === 'Home') { ev.preventDefault(); jump(0); }
      if (ev.key === 'End') { ev.preventDefault(); jump(N - 1); }
    });

    function setView(v) {
      view = v; store.set(VIEW_KEY, v);
      pane.classList.toggle('gtb-mode', v === 'book');
      sw.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-v') === v)); });
      if (eyebrow) eyebrow.textContent = v === 'book' ? 'Lesson \u00b7 ' + (N - 1) + ' pages' : slidesLabel;
      if (v === 'book') { measure(); show(false); }
    }
    sw.addEventListener('click', function (ev) { var b = ev.target.closest('button[data-v]'); if (b) setView(b.getAttribute('data-v')); });

    var lastW = 0, rt = 0;
    var onResize = function () {
      if (!d.body.contains(el)) { window.removeEventListener('resize', onResize); return; }
      clearTimeout(rt); rt = setTimeout(function () { if (Math.abs(pane.clientWidth - lastW) < 4 || view !== 'book') return; lastW = pane.clientWidth; at = first(at); measure(); show(false); }, 140);
    };
    window.addEventListener('resize', onResize, { passive: true });
    lastW = pane.clientWidth;
    book = { el: el, turn: turn, on: function () { return view === 'book' && d.body.contains(el); } };
    setView(view);
    // the fonts change the page heights once they arrive
    if (d.fonts && d.fonts.ready) d.fonts.ready.then(function () { if (view === 'book' && d.body.contains(el)) { measure(); } });
  }

  d.addEventListener('keydown', function (ev) {
    if (!book || !book.on() || ev.defaultPrevented || ev.altKey || ev.ctrlKey || ev.metaKey) return;
    if (d.body.classList.contains('presenting')) return;
    var tg = ev.target; if (tg && (tg.isContentEditable || /^(INPUT|TEXTAREA|SELECT|BUTTON)$/.test(tg.tagName)) && tg !== book.el) return;
    if (book.el.contains(tg)) return; // the book handles its own keys
    if (ev.key === 'ArrowRight') { ev.preventDefault(); book.turn(1); }
    if (ev.key === 'ArrowLeft') { ev.preventDefault(); book.turn(-1); }
  });

  /* ---------- follow every redraw ---------- */
  function enhance() {
    navInView();
    var pane = app.querySelector('#pane');
    var m = /^#([a-z][1-3]-\d\d)$/.exec(location.hash || '');
    if (pane && pane.querySelector('#deckHost') && m) { var f = findTopic(m[1]); if (f) mountBook(pane, f.t, f.e); }
    else if (!pane) book = null;
  }
  var queued = false;
  new MutationObserver(function () { if (queued) return; queued = true; Promise.resolve().then(function () { queued = false; enhance(); }); }).observe(app, { childList: true });
  enhance();

  /* ---------- enlarge a figure on a phone ----------
     Lesson figures and lab graphs are drawn for a wide screen, so on a phone their labels get small.
     Each one gets a small enlarge button that opens a copy full screen: drag or pinch to look around,
     or turn the phone sideways to see it whole. The lab itself stays live underneath. */
  var phone = window.matchMedia ? window.matchMedia('(max-width:640px)') : { matches: false };
  var ZOOM_ICON = '<svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true"><path d="M12 3h5v5M17 3l-6 6M8 17H3v-5M3 17l6-6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  function zoomButtons() {
    if (!phone.matches) return;
    Array.prototype.forEach.call(app.querySelectorAll('.pg-fig, .lab-stage'), function (host) {
      if (!host.querySelector('svg') || host.closest('.gtb-measure, .gtb-leaf') || host.querySelector(':scope > .gx-zoom')) return;
      var b = d.createElement('button'); b.type = 'button'; b.className = 'gx-zoom'; b.setAttribute('aria-label', 'Enlarge the figure');
      b.innerHTML = ZOOM_ICON; host.appendChild(b);
    });
  }
  function openZoom(host) {
    var svg = host.querySelector('svg:not(.gx-zoom svg)'); if (!svg) return;
    var copy = svg.cloneNode(true);
    Array.prototype.forEach.call(copy.querySelectorAll('[style]'), function (el) { el.style.strokeDasharray = ''; el.style.strokeDashoffset = ''; el.style.transition = ''; });
    var vb = svg.viewBox && svg.viewBox.baseVal, vw = vb && vb.width ? vb.width : svg.getBoundingClientRect().width * 2;
    var cap = host.parentNode && host.parentNode.querySelector('.pg-cap');
    var v = d.createElement('div'); v.className = 'gx-zv' + (host.classList.contains('lab-stage') ? ' lab' : '');
    v.setAttribute('role', 'dialog'); v.setAttribute('aria-modal', 'true'); v.setAttribute('aria-label', 'Enlarged figure');
    v.innerHTML = '<div class="gx-zv-bar"><span><i class="gx-zv-p">Drag or pinch to look around \u00b7 turn your phone sideways to see it whole</i><i class="gx-zv-l">Pinch to zoom in</i></span><button type="button" class="gx-zv-x" aria-label="Close">\u00d7</button></div><div class="gx-zv-in"></div>' +
      (cap ? '<p class="gx-zv-cap"></p>' : '');
    var inner = v.querySelector('.gx-zv-in'); inner.appendChild(copy);
    copy.style.width = Math.max(320, Math.min(Math.round(vw), 900)) + 'px'; copy.style.height = 'auto';
    if (cap) v.querySelector('.gx-zv-cap').textContent = cap.textContent;
    var back = d.activeElement;
    function close() { v.remove(); d.documentElement.classList.remove('gx-zv-open'); d.removeEventListener('keydown', key); if (back && back.focus) back.focus(); }
    function key(ev) { if (ev.key === 'Escape') close(); }
    v.querySelector('.gx-zv-x').addEventListener('click', close);
    d.addEventListener('keydown', key);
    d.body.appendChild(v); d.documentElement.classList.add('gx-zv-open');
    v.querySelector('.gx-zv-x').focus();
    // start centred on the figure
    requestAnimationFrame(function () { inner.scrollLeft = (inner.scrollWidth - inner.clientWidth) / 2; });
  }
  d.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('.gx-zoom'); if (!b) return;
    ev.preventDefault(); ev.stopPropagation(); openZoom(b.parentNode);
  }, true);
  var zq = false;
  new MutationObserver(function () { if (zq) return; zq = true; requestAnimationFrame(function () { zq = false; zoomButtons(); }); }).observe(app, { childList: true, subtree: true });
  if (phone.addEventListener) phone.addEventListener('change', zoomButtons);
  zoomButtons();
})();
