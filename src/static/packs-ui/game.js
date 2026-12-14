// GelasTinta study packs: the progress game, added when a pack is served (with shell.js).
// Reads the progress the pack already keeps (localStorage '<storeKey>-progress': slides seen,
// problems solved, best quiz score per sheet) and turns it into experience, levels, a daily goal,
// a study streak and badges. Nothing leaves the browser.
//   library home: a player card in the hero, a course deck with progress rings, and the badge shelf
//   every pack page: a level chip in the top strip, and a toast when a badge or a level is earned
(function () {
  'use strict';
  if (window.__gtGame) return; window.__gtGame = 1;
  var GT = window.GT; if (!GT) return;
  var d = document, app = d.getElementById('app'); if (!app) return;
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var strip = function (s) { return String(s || '').replace(/<[^>]+>/g, ''); };
  var get = function (k, v) { try { var x = localStorage.getItem(k); return x ? JSON.parse(x) : v; } catch (e) { return v; } };
  var put = function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { } };
  var reduced = function () { try { return matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; } };
  var lists = function () { return GT.library && GT.library.length ? GT.library : [{ pack: GT.pack, topics: GT.topics || [] }]; };
  var isLib = function () { return (GT.library || []).length > 1; };
  var GAME_KEY = isLib() ? 'gt-game-library' : 'gt-game-' + ((GT.pack && GT.pack.key) || 'pack');

  /* ---------- scoring: the same weights the pack uses for its own percentages ---------- */
  var XP = { slide: 5, problem: 20, repeat: 5, quizPoint: 10, sheet: 100, course: 500 };
  var DAILY = 100;
  var TRACK = { maths: ['Start here', 'var(--ink)'], mechanics: ['Structures and dynamics', 'var(--blue)'], fea: ['Structures and dynamics', 'var(--blue)'], vib: ['Structures and dynamics', 'var(--blue)'], thermo: ['Energy and fluids', 'var(--orange)'], materials: ['Materials', 'var(--teal)'], advmat: ['Materials', 'var(--teal)'], electronics: ['Systems and control', 'var(--violet)'], control: ['Systems and control', 'var(--violet)'], robotics: ['Systems and control', 'var(--violet)'] };
  var order = function (ts) { return ts.slice().sort(function (a, b) { return (a.term - b.term) || (a.wk - b.wk); }); };
  function quizN(t) { return Math.min(t.quizShow || 8, (t.quiz || []).length); }
  function sheetStats(t, p) {
    var slides = (t.slides || []).length, prac = (t.practice || []).length, qn = quizN(t);
    if (!p) return { pct: 0, seen: 0, solved: 0, quiz: 0, xp: 0, slides: slides, prac: prac, qn: qn, touched: false, reps: 0 };
    var seen = Math.min((p.seen || []).length, slides), sol = p.solved || {}, keys = Object.keys(sol), solved = Math.min(keys.length, prac || keys.length), quiz = Math.min(p.quiz || 0, qn || p.quiz || 0);
    var reps = 0; keys.forEach(function (k) { reps += Math.min(3, Math.max(0, (sol[k] || 0) - 1)); });
    var a = seen / Math.max(1, slides), b = solved / Math.max(1, prac), c = quiz / Math.max(1, qn);
    var pct = Math.round(100 * (0.4 * a + 0.4 * b + 0.2 * c));
    var xp = seen * XP.slide + solved * XP.problem + reps * XP.repeat + quiz * XP.quizPoint + (pct >= 100 ? XP.sheet : 0);
    return { pct: pct, seen: seen, solved: solved, quiz: quiz, xp: xp, slides: slides, prac: prac, qn: qn, touched: seen + solved + quiz > 0, reps: reps, fullQuiz: qn > 0 && quiz >= qn, fullRead: slides > 0 && seen >= slides };
  }
  function stats() {
    var S = { xp: 0, units: 0, sheets: 0, done: 0, solved: 0, started: 0, coursesDone: 0, fullQuiz: 0, fullRead: 0, courses: [] };
    lists().forEach(function (e) {
      var P = get(((e.pack && e.pack.storeKey) || 'gtm') + '-progress', {}) || {};
      var C = { key: e.pack.key, name: e.pack.name, total: e.topics.length, done: 0, pctSum: 0, started: false, next: null, locked: 0, xp: 0, open: 0 };
      order(e.topics).forEach(function (t) {
        var s = sheetStats(t, P[t.id]);
        S.xp += s.xp; C.xp += s.xp; S.units += s.seen + s.solved + s.reps + s.quiz; S.sheets++;
        S.solved += s.solved; if (s.fullQuiz) S.fullQuiz++; if (s.fullRead) S.fullRead++;
        if (s.pct >= 100) { S.done++; C.done++; }
        if (s.touched) C.started = true;
        C.pctSum += s.pct;
        if (t.locked) C.locked++; else C.open++;
        if (!C.next && s.pct < 100 && !t.locked) C.next = { id: t.id, code: t.code, title: strip(t.short || t.title), pct: s.pct };
      });
      C.pct = Math.round(C.pctSum / Math.max(1, C.total));
      if (C.started) S.started++;
      if (C.total && C.done === C.total) { S.coursesDone++; S.xp += XP.course; }
      S.courses.push(C);
    });
    return S;
  }
  /* levels: level L needs 50 (L - 1)(L + 2) XP in all, so 200, 500, 900, 1400 ... */
  var need = function (L) { return 50 * (L - 1) * (L + 2); };
  function levelOf(xp) { var L = 1; while (need(L + 1) <= xp) L++; return { lv: L, from: need(L), to: need(L + 1) }; }
  var RANKS = [[1, 'Apprentice'], [3, 'Technician'], [6, 'Engineer'], [10, 'Senior engineer'], [15, 'Chartered engineer'], [20, 'Principal engineer'], [30, 'Fellow']];
  var rank = function (L) { var r = RANKS[0][1]; RANKS.forEach(function (x) { if (L >= x[0]) r = x[1]; }); return r; };

  /* ---------- days, streak and the daily goal, kept on this device ---------- */
  var today = function () { var t = new Date(); return t.getFullYear() + '-' + String(t.getMonth() + 1).padStart(2, '0') + '-' + String(t.getDate()).padStart(2, '0'); };
  var dayBefore = function (s) { var p = s.split('-'), t = new Date(+p[0], +p[1] - 1, +p[2] - 1); return t.getFullYear() + '-' + String(t.getMonth() + 1).padStart(2, '0') + '-' + String(t.getDate()).padStart(2, '0'); };
  function track(S) {
    var g = get(GAME_KEY, null) || { days: [], units: S.units, day: { date: today(), xp0: S.xp }, badges: null, lv: null };
    var now = today();
    if (!g.day || g.day.date !== now) g.day = { date: now, xp0: Math.min(S.xp, g.lastXp == null ? S.xp : g.lastXp) };
    if (S.units > (g.units || 0) && g.days.indexOf(now) < 0) g.days.push(now);
    g.units = S.units; g.lastXp = S.xp;
    g.days = g.days.slice(-120);
    var streak = 0, day = g.days.indexOf(now) >= 0 ? now : dayBefore(now);
    while (g.days.indexOf(day) >= 0) { streak++; day = dayBefore(day); }
    g.streak = streak; g.todayXp = Math.max(0, S.xp - g.day.xp0); g.studiedToday = g.days.indexOf(now) >= 0;
    var best = 0, run = 0, prev = null; g.days.slice().sort().forEach(function (x) { run = prev && dayBefore(x) === prev ? run + 1 : 1; prev = x; best = Math.max(best, run); });
    g.best = best;
    return g;
  }

  /* ---------- badges ---------- */
  var ICON = {
    book: '<path d="M6 7h8a3 3 0 0 1 3 3v12a2.5 2.5 0 0 0-2.5-2.5H6z"/><path d="M26 7h-8a3 3 0 0 0-3 3v12a2.5 2.5 0 0 1 2.5-2.5H26z"/>',
    pages: '<rect x="8" y="6" width="16" height="20" rx="2"/><path d="M12 12h8M12 16h8M12 20h5"/>',
    wrench: '<path d="M21 6a5 5 0 0 0-4.6 6.9L7 22.3 9.7 25l9.4-9.4A5 5 0 0 0 26 11l-3 1-2-2 1-3z"/>',
    gear: '<circle cx="16" cy="16" r="4"/><path d="M16 5v4M16 23v4M5 16h4M23 16h4M8.2 8.2l2.8 2.8M21 21l2.8 2.8M8.2 23.8 11 21M21 11l2.8-2.8"/>',
    star: '<path d="m16 5 3.3 6.9 7.5 1-5.5 5.2 1.4 7.5L16 22l-6.7 3.6 1.4-7.5-5.5-5.2 7.5-1z"/>',
    check: '<circle cx="16" cy="16" r="10"/><path d="m11 16 3.5 3.5L21 13"/>',
    map: '<path d="m6 9 6-3 8 3 6-3v17l-6 3-8-3-6 3z"/><path d="M12 6v17M20 9v17"/>',
    compass: '<circle cx="16" cy="16" r="10"/><path d="m19.5 12.5-2 5-5 2 2-5z"/>',
    flame: '<path d="M16 5c1 4 6 6 6 12a6 6 0 0 1-12 0c0-3 2-4.5 2-7 2 1.5 3 3 3 5 1.5-2 1-6 1-10z"/>',
    cal: '<rect x="6" y="8" width="20" height="18" rx="2"/><path d="M6 13h20M11 5v6M21 5v6M11 18h3M18 18h3M11 22h3"/>',
    trophy: '<path d="M11 6h10v6a5 5 0 0 1-10 0z"/><path d="M11 8H7a3 3 0 0 0 4 5M21 8h4a3 3 0 0 1-4 5M16 17v4M12 26h8M13 21h6v5h-6z"/>',
    rank: '<path d="M8 25V12l8-6 8 6v13"/><path d="M12 25v-7h8v7M8 12h16"/>'
  };
  var BADGES = [
    { id: 'first', name: 'First page', how: 'Read your first lesson page', icon: 'book', of: function (S) { return [S.units > 0 ? 1 : 0, 1]; } },
    { id: 'read', name: 'Cover to cover', how: 'Read every page of one lesson', icon: 'pages', of: function (S) { return [Math.min(1, S.fullRead), 1]; } },
    { id: 'solve10', name: 'Problem solver', how: 'Solve 10 practice problems', icon: 'wrench', of: function (S) { return [Math.min(10, S.solved), 10]; } },
    { id: 'solve100', name: 'Hundred club', how: 'Solve 100 practice problems', icon: 'gear', of: function (S) { return [Math.min(100, S.solved), 100]; } },
    { id: 'ace', name: 'Full marks', how: 'Get every question right in a quiz', icon: 'star', of: function (S) { return [Math.min(1, S.fullQuiz), 1]; } },
    { id: 'master', name: 'Sheet mastered', how: 'Take one sheet to 100%', icon: 'check', of: function (S) { return [Math.min(1, S.done), 1]; } },
    { id: 'explore', name: 'Explorer', how: 'Start three different courses', icon: 'map', lib: true, of: function (S) { return [Math.min(3, S.started), 3]; } },
    { id: 'poly', name: 'Polymath', how: 'Start every course in the library', icon: 'compass', lib: true, of: function (S) { return [S.started, S.courses.length]; } },
    { id: 'streak3', name: 'On a roll', how: 'Study three days in a row', icon: 'flame', of: function (S, g) { return [Math.min(3, g.best), 3]; } },
    { id: 'streak7', name: 'Steady week', how: 'Study seven days in a row', icon: 'cal', of: function (S, g) { return [Math.min(7, g.best), 7]; } },
    { id: 'course', name: 'Course complete', how: 'Take every sheet of a course to 100%', icon: 'trophy', of: function (S) { return [Math.min(1, S.coursesDone), 1]; } },
    { id: 'senior', name: 'Senior engineer', how: 'Reach level 10', icon: 'rank', of: function (S) { return [Math.min(10, levelOf(S.xp).lv), 10]; } }
  ].filter(function (b) { return !b.lib || isLib(); });
  var svgIcon = function (k) { return '<svg viewBox="0 0 32 32" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + ICON[k] + '</svg>'; };
  var earnedOf = function (S, g) { return BADGES.filter(function (b) { var v = b.of(S, g); return v[0] >= v[1]; }).map(function (b) { return b.id; }); };

  /* ---------- small drawing helpers ---------- */
  function ring(pct, size, stroke, label) {
    var r = (size - stroke) / 2, c = 2 * Math.PI * r, off = c * (1 - Math.max(0, Math.min(100, pct)) / 100);
    return '<svg class="gx-ring" viewBox="0 0 ' + size + ' ' + size + '" width="' + size + '" height="' + size + '" aria-hidden="true">' +
      '<circle cx="' + size / 2 + '" cy="' + size / 2 + '" r="' + r + '" class="tr" stroke-width="' + stroke + '"/>' +
      '<circle cx="' + size / 2 + '" cy="' + size / 2 + '" r="' + r + '" class="fg" stroke-width="' + stroke + '" stroke-dasharray="' + c.toFixed(2) + '" stroke-dashoffset="' + off.toFixed(2) + '" transform="rotate(-90 ' + size / 2 + ' ' + size / 2 + ')"/>' +
      (label != null ? '<text x="50%" y="50%" dy=".35em" text-anchor="middle">' + label + '</text>' : '') + '</svg>';
  }
  var FLAME = '<svg viewBox="0 0 32 32" width="18" height="18" aria-hidden="true"><path d="M16 3c1.2 4.6 7.5 7 7.5 14a7.5 7.5 0 0 1-15 0c0-3.6 2.4-5.4 2.4-8.4 2.4 1.8 3.6 3.6 3.6 6 1.8-2.4 1.2-7.2 1.5-11.6z" fill="currentColor"/></svg>';
  var stars = function (C) {
    var n = C.done >= C.total && C.total ? 3 : C.pct >= 50 ? 2 : C.started ? 1 : 0;
    var s = ''; for (var i = 0; i < 3; i++) s += '<i class="' + (i < n ? 'on' : '') + '">' + svgIcon('star') + '</i>';
    return '<span class="gx-stars" aria-label="' + n + ' of 3 stars">' + s + '</span>';
  };

  /* ---------- the player card ---------- */
  function playerHtml(S, g) {
    var L = levelOf(S.xp), into = S.xp - L.from, span = L.to - L.from, pct = Math.round(100 * into / span);
    var day = Math.min(100, Math.round(100 * g.todayXp / DAILY)), earned = earnedOf(S, g).length;
    return '<div class="gx-player" id="gxPlayer">' +
      '<div class="gx-lv">' + ring(pct, 76, 7, null) + '<span class="gx-lvn"><small>Level</small><b>' + L.lv + '</b></span></div>' +
      '<div class="gx-pmain"><div class="gx-ptop"><b class="gx-rank">' + rank(L.lv) + '</b><span class="gx-xp">' + S.xp.toLocaleString('en-GB') + ' XP</span></div>' +
      '<div class="gx-bar" role="progressbar" aria-label="Progress to the next level" aria-valuemin="0" aria-valuemax="' + span + '" aria-valuenow="' + into + '"><i style="width:' + pct + '%"></i></div>' +
      '<span class="gx-sub">' + (L.to - S.xp).toLocaleString('en-GB') + ' XP to level ' + (L.lv + 1) + '</span></div>' +
      '<div class="gx-stats">' +
      '<span class="gx-stat' + (g.streak ? ' hot' : '') + '" title="Days in a row you studied">' + FLAME + '<b>' + g.streak + '</b><small>day' + (g.streak === 1 ? '' : 's') + ' in a row</small></span>' +
      '<span class="gx-stat goal" title="Today’s goal is ' + DAILY + ' XP">' + ring(day, 22, 4, null) + '<b>' + Math.min(g.todayXp, 999) + '</b><small>of ' + DAILY + ' XP today</small></span>' +
      '<span class="gx-stat"><b>' + S.done + '</b><small>of ' + S.sheets + ' sheets done</small></span>' +
      '<a class="gx-stat" href="#gxBadges"><b>' + earned + '</b><small>of ' + BADGES.length + ' badges</small></a>' +
      '</div></div>';
  }

  /* ---------- the course deck ---------- */
  var FILTER_KEY = 'gt-deck-filter';
  function deckHtml(S) {
    var f = get(FILTER_KEY, 'all');
    var cards = S.courses.map(function (C) {
      var tr = TRACK[C.key] || ['Course', 'var(--blue)'];
      var state = C.total && C.done === C.total ? 'done' : C.started ? 'going' : 'new';
      var next = C.next ? '<a class="gx-next" href="#' + esc(C.next.id) + '"><span>' + (C.started ? 'Continue' : 'Start') + '</span><b>' + esc(C.next.code) + ' · ' + esc(C.next.title) + '</b></a>'
        : (C.locked ? '<a class="gx-next lock" href="#p-' + esc(C.key) + '"><span>Free sheet done</span><b>' + C.locked + ' more sheets in the full library</b></a>' : '');
      return '<article class="gx-card" data-state="' + state + '" style="--c:' + tr[1] + '">' +
        '<a class="gx-cover" href="#p-' + esc(C.key) + '" aria-label="Open ' + esc(C.name) + '">' +
        '<span class="gx-track">' + esc(tr[0]) + '</span>' +
        '<span class="gx-name">' + esc(C.name) + '</span>' +
        '<span class="gx-meta">' + C.done + ' / ' + C.total + ' sheets · ' + C.xp.toLocaleString('en-GB') + ' XP</span>' +
        stars(C) +
        '<span class="gx-pct">' + ring(C.pct, 58, 6, C.pct + '%') + '</span>' +
        '</a>' + next + '</article>';
    }).join('');
    var seg = [['all', 'All'], ['going', 'In progress'], ['new', 'Not started'], ['done', 'Finished']].map(function (x) {
      return '<button type="button" data-f="' + x[0] + '" aria-pressed="' + (f === x[0]) + '">' + x[1] + '</button>';
    }).join('');
    return '<div class="gx-head"><div><span class="eyebrow">Your courses</span><h2>Pick up where you left off.</h2></div>' +
      '<div class="gx-seg" role="group" aria-label="Show courses">' + seg + '</div></div>' +
      '<div class="gx-grid" data-f="' + esc(f) + '">' + cards + '<p class="gx-empty">Nothing here yet.</p></div>';
  }
  function badgesHtml(S, g) {
    var got = earnedOf(S, g);
    return '<div class="gx-head"><div><span class="eyebrow">Badges · ' + got.length + ' of ' + BADGES.length + '</span><h2>Earn your badges.</h2></div>' +
      '<p class="gx-note">Progress is kept in this browser, on this device.</p></div>' +
      '<ul class="gx-badges">' + BADGES.map(function (b) {
        var v = b.of(S, g), on = v[0] >= v[1];
        return '<li class="gx-badge' + (on ? ' on' : '') + '"><span class="gx-medal">' + svgIcon(b.icon) + '</span><b>' + esc(b.name) + '</b><small>' + esc(b.how) + '</small>' +
          (on ? '<em>Earned</em>' : '<span class="gx-mini" aria-label="' + v[0] + ' of ' + v[1] + '"><i style="width:' + Math.round(100 * v[0] / v[1]) + '%"></i></span>') + '</li>';
      }).join('') + '</ul>';
  }

  /* ---------- toasts ---------- */
  var tray = null;
  function toast(kind, title, sub, icon) {
    if (!tray) { tray = d.createElement('div'); tray.className = 'gx-tray'; tray.setAttribute('aria-live', 'polite'); d.body.appendChild(tray); }
    var t = d.createElement('div'); t.className = 'gx-toast ' + kind;
    t.innerHTML = '<span class="gx-medal">' + svgIcon(icon) + '</span><span><small>' + esc(kind === 'level' ? 'Level up' : 'Badge earned') + '</small><b>' + esc(title) + '</b><span>' + esc(sub) + '</span></span>' +
      (reduced() ? '' : '<i class="gx-burst" aria-hidden="true">' + new Array(12).join('<s></s>') + '</i>');
    queue.push(t); if (!busy) next();
  }
  // one toast at a time, so a burst of rewards never covers the page (most of all on a phone)
  var queue = [], busy = false;
  function next() {
    var t = queue.shift(); if (!t) { busy = false; return; }
    busy = true; tray.appendChild(t);
    requestAnimationFrame(function () { requestAnimationFrame(function () { t.classList.add('in'); }); });
    setTimeout(function () { t.classList.remove('in'); setTimeout(function () { t.remove(); next(); }, 380); }, queue.length ? 3200 : 4600);
  }

  /* ---------- level chip in the strip ---------- */
  function chip(S, g) {
    var r = d.querySelector('.gts-r'); if (!r) return;
    var c = r.querySelector('.gx-chip');
    if (!c) { c = d.createElement('a'); c.className = 'gx-chip'; r.insertBefore(c, r.firstChild); }
    c.href = isLib() ? '#home' : '#home';
    var L = levelOf(S.xp);
    c.setAttribute('aria-label', 'Level ' + L.lv + ', ' + S.xp + ' XP' + (g.streak ? ', ' + g.streak + ' days in a row' : ''));
    c.innerHTML = '<b>Lv ' + L.lv + '</b><span>' + S.xp.toLocaleString('en-GB') + ' XP</span>' + (g.streak ? '<i class="hot">' + FLAME + g.streak + '</i>' : '');
  }

  /* ---------- put it on the page and keep it current ---------- */
  var lastSig = '';
  function render(force) {
    var S = stats(), g = track(S);
    // what changed since last time: new badges and new levels get a toast (not on the first visit)
    var earned = earnedOf(S, g), L = levelOf(S.xp).lv;
    if (g.badges) {
      var fresh = earned.filter(function (id) { return g.badges.indexOf(id) < 0; }).map(function (id) { return BADGES.filter(function (x) { return x.id === id; })[0]; }).filter(Boolean);
      // one toast each, but never a wall of them: past two, the rest share one toast
      fresh.slice(0, fresh.length > 2 ? 1 : 2).forEach(function (b) { toast('badge', b.name, b.how, b.icon); });
      if (fresh.length > 2) toast('badge', (fresh.length - 1) + ' more badges', fresh.slice(1).map(function (b) { return b.name; }).join(', '), 'trophy');
    }
    if (g.lv && L > g.lv) toast('level', 'Level ' + L + ' · ' + rank(L), 'You have ' + S.xp.toLocaleString('en-GB') + ' XP', 'rank');
    g.badges = earned; g.lv = L; put(GAME_KEY, g);
    chip(S, g);
    var sig = S.xp + '|' + g.streak + '|' + g.todayXp + '|' + earned.length + '|' + get(FILTER_KEY, 'all');
    var hero = app.querySelector('.cab-hero');
    if (!hero) { lastSig = ''; coursePanel(S); return; }
    if (!force && sig === lastSig && app.querySelector('#gxPlayer')) return;
    lastSig = sig;
    var copy = hero.querySelector('.cab-copy');
    if (copy) {
      var old = copy.querySelector('#gxPlayer'), html = playerHtml(S, g);
      if (old) old.outerHTML = html; else { var at = copy.querySelector('.resume') || copy.querySelector('.lib-search'); (at || copy.lastElementChild).insertAdjacentHTML('afterend', html); }
    }
    var deck = app.querySelector('#gxDeck');
    if (!deck) { deck = d.createElement('section'); deck.id = 'gxDeck'; deck.className = 'gx-sec gx-deck lib-wide'; deck.setAttribute('aria-label', 'Your courses'); hero.insertAdjacentElement('afterend', deck); }
    deck.innerHTML = deckHtml(S);
    var bad = app.querySelector('#gxBadges');
    if (!bad) { bad = d.createElement('section'); bad.id = 'gxBadges'; bad.className = 'gx-sec gx-shelf lib-wide'; bad.setAttribute('aria-label', 'Badges'); deck.insertAdjacentElement('afterend', bad); }
    bad.innerHTML = badgesHtml(S, g);
    var q = app.querySelector('#libq');
    if (q && !q.__gx) { q.__gx = 1; var sync = function () { app.querySelector('.lib3').classList.toggle('gx-searching', q.value.trim().length > 1); }; q.addEventListener('input', sync); sync(); }
  }
  // a course's contents page: its ring, stars, XP and the next sheet, under the course title
  function coursePanel(S) {
    var txt = app.querySelector('.wrap.cover .cover-txt'); if (!txt) return;
    var m = /^#p-([a-z]+)$/.exec(location.hash || ''), key = m ? m[1] : (!isLib() && GT.pack ? GT.pack.key : null);
    var C = S.courses.filter(function (c) { return c.key === key; })[0]; if (!C) return;
    var tr = TRACK[C.key] || ['Course', 'var(--blue)'];
    var html = '<div class="gx-course" id="gxCourse" style="--c:' + tr[1] + '">' + ring(C.pct, 64, 7, C.pct + '%') +
      '<div class="gx-cmain"><span class="gx-track">Your progress</span><b>' + C.done + ' of ' + C.total + ' sheets done · ' + C.xp.toLocaleString('en-GB') + ' XP</b>' + stars(C) + '</div>' +
      (C.next ? '<a class="gx-cgo" href="#' + esc(C.next.id) + '">' + (C.started ? 'Continue' : 'Start') + ' ' + esc(C.next.code) + ' <span aria-hidden="true">\u2192</span></a>' : '') + '</div>';
    var old = txt.querySelector('#gxCourse'); if (old) old.outerHTML = html; else txt.insertAdjacentHTML('beforeend', html);
  }
  app.addEventListener('click', function (ev) {
    var b = ev.target.closest && ev.target.closest('.gx-seg button[data-f]'); if (!b) return;
    put(FILTER_KEY, b.getAttribute('data-f')); render(true);
  });

  var queued = false;
  new MutationObserver(function () { if (queued) return; queued = true; setTimeout(function () { queued = false; render(false); }, 0); }).observe(app, { childList: true });
  addEventListener('storage', function () { render(false); });
  // progress changes inside a sheet (a quiz, a solved problem) without a redraw: look again now and then
  setInterval(function () { if (!d.hidden) render(false); }, 4000);
  d.addEventListener('visibilitychange', function () { if (!d.hidden) render(false); });
  render(true);
})();
