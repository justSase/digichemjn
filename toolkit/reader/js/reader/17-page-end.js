  // ---------------------------------------------------------------- Runde 12 (12.12.2026, Sase): calm page end, short pages
  // 6. Jump at the page end (Firefox, phone): (a) heights in the flow hang on --l-vh in whole pixels, not on 100vh/100dvh (fractions,
  //    phone bars). Set anew at another width; at another height on the PC at once (at most every 0.5 s), with touch only from 100 px.
  //    (b) The holder at the end of main: when the page under the reader gets shorter or the window taller, it grows by exactly as much as
  //    keeps the scroll position (otherwise the browser clamps it and the page jumps). It shrinks only by the part that lies below the window
  //    — that never changes the scroll position. No message to the app, no height by content (the app gives the frame a fixed size).
  // 2. Short pages (up to 240 px over the window) move closer together (data-l-dicht 1|2, reader-fit.css) — only when it then fits.
  //    Checked on page change, at another width/--l-vh, after the fonts and when content comes later (denseObserver), never while
  //    scrolling: no loop.
  main.appendChild(holderEl);
  var VH = 0, VB = 0, vhTime = 0, vhTimer = 0, HH = 0, TL = 0, DENSE_MAX = 240, LOG = HULL && gload('digi.lesen.protokoll', '') === '1', logEl = null, logCount = { roll: 0, hoehe: 0, halter: 0, klemm: 0, vh: 0, dicht: 0 };
  function grob() { try { return W.matchMedia('(pointer: coarse)').matches; } catch (e) { return false; } }
  function docEl() { return D.documentElement; }
  function setVh(reason) {
    if (!HULL) return false;
    var h = Math.floor(docEl().clientHeight || W.innerHeight || 0), b = Math.floor(docEl().clientWidth || W.innerWidth || 0), t = now();
    if (!h) return false;
    var anders = b !== VB, dh = Math.abs(h - VH);
    if (VH && !anders && (dh === 0 || (grob() ? dh < 100 : t - vhTime < 500))) { if (!grob() && dh) { W.clearTimeout(vhTimer); vhTimer = W.setTimeout(function () { setVh('nach'); }, 520); } return false; }
    VH = h; VB = b; vhTime = t; wrap.style.setProperty('--l-vh', h + 'px'); logCount.vh++; logLine('vh ' + h + ' (' + reason + ')');
    return true;
  }
  function setHolder(hh) { hh = Math.max(0, Math.round(hh)); if (hh === HH) return; HH = hh; holderEl.style.height = hh ? hh + 'px' : ''; logCount.halter++; }
  function resetHolder() { setHolder(0); TL = 0; }
  function maxScroll() { return SC ? SC.scrollHeight - SC.clientHeight : docEl().scrollHeight - docEl().clientHeight; }
  function holdAfterLayout() {          // after every size change (content or window): prevent clamping
    var m = maxScroll(), y = scrollTop();
    if (TL > m + 0.5) {
      setHolder(HH + (TL - m)); logCount.klemm++;
      if (Math.abs(scrollTop() - TL) > 0.5) scrollTo(TL, false);
      logLine('gehalten ' + Math.round(TL) + ' (Halter ' + HH + ')');
    } else { TL = y; if (HH) shrinkHolder(); }
  }
  function shrinkHolder() {           // only the part below the window goes (the scroll position stays)
    var r = holderEl.getBoundingClientRect(), un = SC ? SC.getBoundingClientRect().bottom : (W.innerHeight || docEl().clientHeight);
    var visible = Math.max(0, Math.min(HH, un - r.top));
    if (visible < HH) setHolder(visible);
  }
  function holdAfterScroll() {          // the part of the holder below the window goes (the scroll position stays)
    TL = scrollTop(); logCount.roll++;
    if (HH) shrinkHolder();
  }
  // 24.12.2026 (T7 package 2, short pages; Sase approved): content that comes later (pictures, the margin column,
  // tables that settle) changes the page's height after the checks above, so the picture depended on timing (3 of 640 pages in
  // the reader snapshot). A ResizeObserver on the visible page checks again, at most every 150 ms, when the page's height differs
  // from its height after the last check (the check's own change never triggers it: no loop), and only until the reader first
  // presses a key or a pointer on this page (opening a hint or a solution never makes the spacing jump).
  // 26.12.2026: and only while the page stands at its top — a re-check below the top moved the text the reader looks at
  // (tests/regress/leser_r12.py R6c: a foreign relayout at the page end, 379 px).
  var denseHeight = -1, denseTimer = 0, denseEl = null, denseClosed = false, denseObserver = null;
  function pageHeight() { return AKT && AKT.el ? AKT.el.offsetHeight : -1; }
  function observeDense() {
    if (!denseObserver || !AKT || AKT.el === denseEl) return;
    if (denseEl) denseObserver.unobserve(denseEl);
    denseEl = AKT.el; denseObserver.observe(denseEl);
  }
  function checkDense(reason) {
    if (!AKT) return;
    if (reason === 'seite') denseClosed = false;
    var hh = HH; setHolder(0);
    var before = wrap.getAttribute('data-l-dicht') || '', u = function () { return Math.round(maxScroll()); }, level = '';
    wrap.removeAttribute('data-l-dicht');
    var ueber = u();
    if (ueber > 0 && ueber <= DENSE_MAX) {
      wrap.setAttribute('data-l-dicht', '1'); if (u() > 0) { wrap.setAttribute('data-l-dicht', '2'); if (u() > 0) wrap.removeAttribute('data-l-dicht'); else level = '2'; } else level = '1';
    }
    if (hh) setHolder(hh);
    denseHeight = pageHeight(); observeDense();
    if (level !== before) { logCount.dicht++; logLine('dicht ' + (level || '0') + ' (' + reason + ', vorher ' + ueber + ' px)'); }
  }
  function logWord(x) { var m = w('protW'); return (m && m[x]) || x; }
  function logLine(t) {
    if (!LOG) return;
    t = String(t).replace(/[A-Za-zÄÖÜäöüß]+/g, logWord);
    if (!logEl) { logEl = mk('div', 'l-protokoll'); logEl.setAttribute('aria-hidden', 'true'); wrap.appendChild(logEl); logEl.__z = []; }
    logEl.__z.unshift(new Date().toISOString().slice(14, 22) + ' ' + t); logEl.__z.length = Math.min(logEl.__z.length, 6);
    logEl.textContent = f('protKopf', logCount.roll, logCount.hoehe, logCount.klemm, logCount.vh, logCount.dicht) +
      '\n' + f('protZeile', Math.round(scrollTop()), Math.round(maxScroll()), docEl().clientHeight, HH) + '\n' + logEl.__z.join('\n');
  }
  if (HULL) {
    setVh('start');
    var holdObserver = W.ResizeObserver ? new W.ResizeObserver(function () { logCount.hoehe++; holdAfterLayout(); logLine('Größe'); }) : null;
    if (holdObserver) holdObserver.observe(main);
    W.addEventListener('resize', function () { var b = Math.floor(docEl().clientWidth || 0), newWidth = b !== VB; if (setVh('Fenster') || newWidth) checkDense('Fenster'); holdAfterLayout(); }, { passive: true });
    W.addEventListener('scroll', function () { holdAfterScroll(); if (LOG) logLine('rollt'); }, { passive: true });
    try { if (D.fonts && D.fonts.ready) D.fonts.ready.then(function () { checkDense('Schriften'); }); } catch (e) {}
    denseObserver = W.ResizeObserver ? new W.ResizeObserver(function () {
      if (denseClosed || pageHeight() === denseHeight || scrollTop() > 1) return;
      W.clearTimeout(denseTimer);
      denseTimer = W.setTimeout(function () { if (!denseClosed && pageHeight() !== denseHeight && scrollTop() <= 1) checkDense('Inhalt'); }, 150);
    }) : null;
    ['pointerdown', 'keydown'].forEach(function (n) { W.addEventListener(n, function () { denseClosed = true; }, { capture: true, passive: true }); });
    observeDense();
  }
  // Stufe 9e: reload — the same page as last time, plus roughly the same scroll height; late layout (fonts, figures) catches up
  if (ORT && ORT.seite === startPage && typeof ORT.y === 'number' && ORT.y > 0) RESTORE = { seite: startPage, y: ORT.y };
  goTo(startPage, startSection && startSection !== 'text' ? startSection : null, RESTORE ? { still: true, y: RESTORE.y } : { still: true });
  if (RESTORE) {
    [150, 500, 1200, 2500].forEach(function (ms) { return W.setTimeout(function () {
      if (!RESTORE || USER_ACTED || !AKT || AKT.id !== RESTORE.seite) return;
      if (Math.abs(scrollTop() - RESTORE.y) > 4) scrollTo(RESTORE.y, false);
      if (ms === 2500) { RESTORE = null; rememberPlace(false); }
    }, ms); });
    try { if (D.fonts && D.fonts.ready) D.fonts.ready.then(function () { if (RESTORE && !USER_ACTED && AKT && AKT.id === RESTORE.seite) scrollTo(RESTORE.y, false); }); } catch (e) {}
  }
  // Stufe 9e: send the whole state only once it is clear that there is an account (else it comes with {digiLernen}, settingsChanged)
  if (APP_ORIGIN) { if (APP_LEARN && APP_LEARN.konto === true) progressFull(); toApp({ digiBereit: { nb: ID, version: root.getAttribute('data-nbrw-v') || (W.DIGICHEMJN && W.DIGICHEMJN.v) || '', kapitel: N, protokoll: 1 } }); }
  // Runde 5 (29.11.2026): in the app the reader reports that it understands {digiVorschlagStart} — the app then shows its pen
  // in reading mode too, and the own button „Vorschlag machen“ in the header goes (one way to suggest). Without app (download, Lab,
  // IDE) there is neither report nor button: {digiVorschlagAn: true} never comes there, there is no server.
  if (APP_ORIGIN && SELECTION) { toApp({ digiVorschlagStartOk: true, zurueck: true }); SUGGEST_START_OK = true; paintHeader(); }   // R28 C: knows the way „zurück“

  wrap.setAttribute('data-bereit', '1');

  // Lab present after all (a front end that draws our widgets late): the reader steps back
  function back() {
    if (!wrap.parentNode || !hosted()) return;
    wrap.parentNode.removeChild(wrap); root.style.removeProperty('display'); root.removeAttribute('data-nbrw');
  }
  [1500, 4000].forEach(function (t) { W.setTimeout(back, t); });
  var api = {
    fuehrung: function () { return TOUR_APP; }, imApp: function () { return !!(APP_ORIGIN || SETTINGS.app); }, anApp: toApp, ueben: function (r, c) { if (SETTINGS.app) return; SETTINGS.rechnen = r; SETTINGS.code = c; save('rechnen', r ? '1' : '0'); save('code', c ? '1' : '0'); settingsChanged(); },      // n2: for the guided tour (20-tour.js)
    v: V, id: ID, root: root, wrap: wrap, geh: goTo, seite: function () { return AKT && AKT.id; }, einstellungen: function () { return JSON.parse(JSON.stringify(SETTINGS)); },
    lang: function () { return pageLang; }, oeffne: openSheet, schliesse: closeSheet,
    gate: gate, kapOffen: chapterOpen, tasks: function () { return tasks.map(function (t) { return { kind: t.kind, key: t.key, kap: t.kap + 1, st: t.el.getAttribute('data-st') }; }); },
    abb: function () { return FIGURES.length; }, ort: function () { return ORT; },
    tafel: function (figId) {     // Stufe 3 (tests): state of a board and where its handles lie
      var A = FIGURES.filter(function (a) { return a.fig && a.fig.id === figId && a.tafel; })[0];
      if (!A || !A.tafel) return null;
      return { plan: A.tT.p, v: JSON.parse(JSON.stringify(A.tv)), ms: A.tafel.ms, griffe: A.tafel.griffe.map(function (g, j) { return A.tafel.griffOrt(j); }) };
    },
    tafelSetze: function (figId, v) { var A = FIGURES.filter(function (a) { return a.fig && a.fig.id === figId && a.tafel; })[0]; if (A && A.tafel) boardSet(A, v, false); return !!(A && A.tafel); },
    auswahl: function () { return SELECTION ? { an: SELECTION.an(), aktiv: SELECTION.aktiv(), letzter: null } : null; },
    baustein: function (el) { return SELECTION && el ? SELECTION.baustein(el) : null; },      // Runde 5 (tests): {key, name}
  };
  try { (W.__nbReaders = W.__nbReaders || {})[ID] = api; } catch (e) {}
  W.__nbReader = api;
})();
