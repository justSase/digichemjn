  // ---------------------------------------------------------------- header, table of contents, bottom bar
  var AKT = null;         // current page
  var TO_DESK = false;  // Runde 10 (Werkstatt A, stufe5-app): „‹ Schreibtisch“ at the top of the contents when the app offers it
  var BACK = false;    // „‹ Übersicht“ only when the app offers it (digiLernen came)
  function isNarrow() { return (wrap.clientWidth || W.innerWidth) <= 760; }
  var headerSig = '';
  function paintHeader() {
    var sig = [pageLang, BACK, SELECTION && SELECTION.an(), SUGGEST_START_OK].join('|'), kk = AKT && AKT.art === 'kapitel' ? f('kapVon', AKT.kap.nr, N) : AKT ? AKT.titel : '';
    if (sig === headerSig) { var sm = headerEl.querySelector('.l-titel small'); if (sm) sm.textContent = kk; return; }
    headerSig = sig;
    headerEl.innerHTML = '';
    if (BACK) headerEl.appendChild(btn('l-wz l-zurueck', ic('links') + '<span class="l-wort">' + esc(w('uebersicht')) + '</span>', function () { toApp({ digiZurueck: true }); }, w('uebersichtT')));
    var ti = mk('div', 'l-titel'); ti.appendChild(mk('span', 'l-titel-t', TITLE));
    ti.appendChild(mk('small', '', kk)); headerEl.appendChild(ti);
    var re = mk('div', 'l-rechts');
    re.appendChild(btn('l-wz l-nur-breit', ic('suche') + '<span class="l-wort">' + esc(w('suchen')) + '</span>', function () { openSheet('suche'); }, w('suchenT')));
    re.appendChild(btn('l-wz l-nur-mittel', ic('liste') + '<span class="l-wort">' + esc(w('inhalt')) + '</span>', function () { openSheet('inhalt'); }, w('inhaltT')));
    if (SELECTION && SELECTION.an() && !SUGGEST_START_OK) re.appendChild(SELECTION.knopf('l-wz l-nur-breit l-vorschlag', ic('stift') + '<span class="l-wort">' + esc(w('vorschlag')) + '</span>', w('vorschlagT')));
    if (!APP_ORIGIN && !SETTINGS.app) re.appendChild(btn('l-wz l-nur-breit l-einst', ic('einst') + '<span class="l-wort">' + esc(w('aa')) + '</span>', function () { openSheet('aa'); }, w('aaT')));   // Runde 12: no „Aa“; settings only without app
    headerEl.appendChild(re); headerEl.appendChild(readProgress);
    if (SELECTION && SELECTION.hinweisEl()) headerEl.appendChild(SELECTION.hinweisEl());      // Runde 6: the hint stands in the header (covers nothing)
    [].forEach.call(re.children, function (b) { b.setAttribute('aria-expanded', 'false'); });
    // bottom (phone): Inhalt · Suchen · Einstellungen (only without app) — in thumb reach
    bottomBar.innerHTML = '';
    bottomBar.setAttribute('aria-label', w('inhalt'));
    [['inhalt', 'liste', w('inhalt')], ['suche', 'suche', w('suchen')]].concat(!APP_ORIGIN && !SETTINGS.app ? [['aa', 'einst', w('aa')]] : []).forEach(function (x) {
      var b = btn('l-ub', ic(x[1]) + '<span>' + esc(x[2]) + '</span>', function () { openSheet(x[0]); });
      b.setAttribute('aria-expanded', 'false'); b.setAttribute('data-was', x[0]); bottomBar.appendChild(b);
    });
    if (SELECTION && SELECTION.an() && !SUGGEST_START_OK) bottomBar.appendChild(SELECTION.knopf('l-ub l-vorschlag', ic('stift') + '<span>' + esc(w('vorschlagKurz')) + '</span>', w('vorschlagT')));
  }
  function chapterStatus(kc) {
    var off = chapterOpen(kc.i), fe = off && chapterDone(kc.i);   // R9: „nur lesen“ counts too (read)
    return fe ? 'fertig' : off ? 'offen' : 'zu';
  }
  // Stufe 3 (28.11.2026, Sase): THE PROGRESS AS A RING around the chapter number — share of the tasks of the setting that are solved
  // or skipped (computing and/or coding); a chapter without such a task: read = full. Full = done (tick).
  function chapterShare(i) {
    if (noProgress()) return 0;
    var ts = tasks.filter(function (x) { return x.kap === i && ((x.kind === 'calc' && SETTINGS.rechnen) || (x.kind === 'code' && SETTINGS.code)); });
    if (!ts.length) return isRead(i) ? 1 : 0;
    return ts.filter(function (x) { return !!FINISHED[stOf(x)]; }).length / ts.length;
  }
  function ring(p, inner, cls, sr) {
    var R = 12.5, U = 2 * Math.PI * R, a = Math.max(0, Math.min(1, p));
    return '<span class="l-nr l-ring' + (cls ? ' ' + cls : '') + '" data-anteil="' + Math.round(a * 100) + '">'
      + '<svg class="l-ring-s" viewBox="0 0 30 30" aria-hidden="true" focusable="false"><circle class="l-ring-g" cx="15" cy="15" r="' + R + '"/>'
      + (a > 0 ? '<circle class="l-ring-f" cx="15" cy="15" r="' + R + '" stroke-dasharray="' + (U * a).toFixed(2) + ' ' + U.toFixed(2) + '" transform="rotate(-90 15 15)"/>' : '')
      + '</svg><span class="l-ring-i">' + inner + '</span>' + (sr ? '<span class="l-sr">' + esc(sr) + '</span>' : '') + '</span>';
  }
  function tocList(withSub) {
    var ol = mk('ol', 'l-toc');
    function entry(id, nr, heading, st, sub, extraCls) {
      var li = mk('li', extraCls || ''), cur = AKT && AKT.id === id, kc1 = PAGE_BY_ID[id] && PAGE_BY_ID[id].kap, answer = kc1 ? chapterShare(kc1.i) : 0;
      var mark = st === 'fertig' ? ring(1, ic('haken'), 'l-fertig', w('fertig') + ': ')
        : st === 'zu' ? '<span class="l-nr l-gesperrt">' + ic('schloss') + '<span class="l-sr">' + esc(w('zu')) + ': </span></span>'
        : st === 'neben' ? '<span class="l-nr l-neben">' + ic(nr) + '</span>'
        : ring(answer, esc(String(nr)), cur ? 'l-hier' : '', answer > 0 ? f('anteilT', Math.round(answer * 100)) + ': ' : '');
      var a = btn('l-toc-a', mark + '<span class="l-toc-t">' + esc(heading) + '</span>', function () { closeSheet(); goTo(id, null, { fokus: true }); });
      if (cur) a.setAttribute('aria-current', 'page');
      if (st === 'zu') { var kc0 = PAGE_BY_ID[id] && PAGE_BY_ID[id].kap, t0 = kc0 && gateTask(kc0); a.title = t0 ? f(t0.kind === 'code' ? 'zuTc' : 'zuT', t0.kap + 1) : w('zu'); a.classList.add('l-zu'); }
      li.appendChild(a);
      if (cur && withSub && sub && sub.length > 1) {
        var ul = mk('ul', 'l-unter');
        sub.forEach(function (x) {
          if ((x.art === 'uebung' && !SETTINGS.rechnen) || (x.art === 'code' && !SETTINGS.code)) return;
          var b = btn('l-unter-a', esc(x.name), function () { closeSheet(); toSection(x.id, true); }); b.setAttribute('data-ziel', x.id); ul.appendChild(mk('li')).appendChild(b);
        });
        li.appendChild(ul);
      }
      ol.appendChild(li);
    }
    if (PAGE_BY_ID.einf) entry('einf', 'info', w('einf'), 'neben', PAGE_BY_ID.einf.abschnitte, 'l-neben-li');
    KS.forEach(function (kc) { entry(kc.seite.id, kc.nr, kc.titel, chapterStatus(kc), kc.abschnitte); });
    if (PAGE_BY_ID.fazit || PAGE_BY_ID.quellen) ol.appendChild(mk('li', 'l-trenn')).setAttribute('aria-hidden', 'true');
    if (PAGE_BY_ID.fazit) entry('fazit', 'merk', w('fazit'), 'neben', PAGE_BY_ID.fazit.abschnitte, 'l-neben-li');
    if (PAGE_BY_ID.quellen) entry('quellen', 'buch', w('quellen'), 'neben', null, 'l-neben-li');
    return ol;
  }
  function countDone() {
    var nf = 0, ng = 0, nt = 0;
    KS.forEach(function (kc) { if (chapterDone(kc.i) && chapterOpen(kc.i)) nf++; });
    tasks.forEach(function (t) { if ((t.kind === 'calc' && !SETTINGS.rechnen) || (t.kind === 'code' && !SETTINGS.code)) return; nt++; if (stOf(t) === 'solved') ng++; });
    return { nf: nf, ng: ng, nt: nt };
  }
  function progressBar(z) { var b = mk('div', 'l-balken'); b.setAttribute('aria-hidden', 'true'); KS.forEach(function (kc) { var i = mk('i'); if (chapterDone(kc.i) && chapterOpen(kc.i)) i.className = 'l-f'; b.appendChild(i); }); return b; }
  function paintToc() {
    nav.innerHTML = ''; nav.setAttribute('aria-label', w('inhaltT'));
    if (TO_DESK) nav.appendChild(btn('l-zur-app', ic('links') + '<span>' + esc(w('zumSchreib')) + '</span>', function () { toApp({ digiZurueck: 'schreibtisch' }); }));
    nav.appendChild(mk('h2', 'l-inhalt-h', w('inhalt')));
    nav.appendChild(tocList(true));
    var z = countDone(), fu = mk('div', 'l-inhalt-fuss');
    // n2: the guided tour of the introduction can be started again here (20-tour.js)
    if (root.getAttribute('data-nbrw-tour') === '1') nav.appendChild(btn('l-knopf l-leise l-tour-start', esc(w('tourStart')), function () { if (W.__nbTour) W.setTimeout(W.__nbTour.start, 60); }));
    if (UNTRACKED) { spy(); return; }      // n2: no progress, so no foot either
    if (GUEST) { fu.classList.add('l-gast-fuss'); fu.appendChild(guestLine()); nav.appendChild(fu); fitGuestLine(); spy(); return; }
    nav.style.scrollPaddingBottom = '';   // Stufe 9e/9g: no progress; the line once per notebook
    // R9: chapters count also with „nur lesen“ (read), as in the app; the line „gelöst“ only when tasks are on
    fu.appendChild(mkh('p', 'l-fort', '<b>' + z.nf + '</b> <span>' + esc(f('fertigVon', N)) + '</span>'));
    fu.appendChild(progressBar(z));
    if (route()) fu.appendChild(mk('p', 'l-fort-s', f('geloestVon', z.ng, z.nt)));
    if (!SETTINGS.app) fu.appendChild(mk('p', 'l-fort-s', w('lokal')));
    nav.appendChild(fu);
    spy();
  }

  // ---------------------------------------------------------------- change pages
  function sectionById(id) { var el = wrap.querySelector('[id="' + id + '"]'); return el; }
  function goTo(id, section, o) {
    o = o || {};
    if (typeof o.y !== 'number') RESTORE = null;      // Stufe 9e: another jump ends the restoring of the scroll height
    var s = PAGE_BY_ID[id]; if (!s) s = PAGES.filter(function (x) { return x.art === 'kapitel'; })[0] || PAGES[0];
    if (!s) return;
    var next = AKT !== s;
    if (next && AKT && AKT.art === 'kapitel' && s.art === 'kapitel' && s.kap && AKT.kap && s.kap.i === AKT.kap.i + 1) markRead(AKT.kap);   // R7: paged on = read
    if (next) { resetHolder(); PAGES.forEach(function (x) { x.el.hidden = x !== s; }); AKT = s; paintHeader(); paintToc(); }
    if (next && SELECTION && SELECTION.aktiv()) SELECTION.markiere();      // Runde 5: the new page carries data-baustein too
    W.requestAnimationFrame(function () {
      fitAllFigures(); if (next) checkDense('seite');
      var target = section ? s.el.querySelector('[data-abschnitt="' + section + '"]:not([hidden])') : null;
      if (typeof o.y === 'number') scrollTo(o.y, false);      // Stufe 9e: scroll height from last time
      else if (target && target.offsetParent !== null) scrollToElement(target, !next && !o.still); else if (next || o.oben) scrollTo(0, false);
      if (o.fokus) { var h = target ? (target.querySelector('h2,h3,.l-frage') || target) : s.el.querySelector('h1'); if (h) { if (!h.hasAttribute('tabindex')) h.setAttribute('tabindex', '-1'); try { h.focus({ preventScroll: true }); } catch (e) {} } }
      spy(); rememberPlace(true, target && target.offsetParent !== null ? section : null);
    });
    if (next) announce(s.art === 'kapitel' ? f('kapVon', s.kap.nr, N) + ': ' + s.titel : s.titel);
    if (HULL) { try { W.history.replaceState(null, '', '#' + s.id + (section ? '-' + section : '')); } catch (e) {} }
  }
  function toSection(elId, smooth) {
    var el = sectionById(elId); if (!el) return;
    var s = el.closest('.l-seite'); if (s && s.hidden) goTo(s.getAttribute('data-seite'));
    W.requestAnimationFrame(function () { scrollToElement(el, smooth); var h = el.querySelector('h2,h3,.l-frage,h1'); if (h) { if (!h.hasAttribute('tabindex')) h.setAttribute('tabindex', '-1'); try { h.focus({ preventScroll: true }); } catch (e) {} } });
  }
  function announce(s) { live.textContent = ''; W.setTimeout(function () { live.textContent = s; }, 30); }

  // reading place: section in view (scrollspy), progress line in the header, remember the place + report it to the app
  var spyT = 0, ORT = jload('ort', null), placeTimer = 0, lastPlace = '';
  // Stufe 9e: RESTORE = the scroll height that should come back on opening (until the reader scrolls, taps or clicks: USER_ACTED)
  var RESTORE = null, USER_ACTED = false;
  ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(function (ev) { D.addEventListener(ev, function () { USER_ACTED = true; }, { passive: true, capture: true }); });
  W.addEventListener('pagehide', function () { rememberPlace(true); });
  function currentSection() {
    if (!AKT) return null;
    var y = headerHeight() + 40 + (SC ? SC.getBoundingClientRect().top : 0), best = null;
    [].forEach.call(AKT.el.querySelectorAll('[data-abschnitt]'), function (el) {
      if (el.offsetParent === null) return;
      var r = el.getBoundingClientRect(); if (r.top <= y + 120) best = el;
    });
    return best || AKT.el.querySelector('[data-abschnitt]');
  }
  function spy() {
    if (!AKT) return;
    var a = currentSection(), id = a ? a.id : '';
    [].forEach.call(nav.querySelectorAll('.l-unter-a'), function (b) { b.classList.toggle('l-an', b.getAttribute('data-ziel') === id); if (b.getAttribute('data-ziel') === id) b.setAttribute('aria-current', 'location'); else b.removeAttribute('aria-current'); });
    // R7: end of chapter in view (the box „Kapitel geschafft“ reaches in by at least 40 px) = read
    if (AKT.art === 'kapitel' && AKT.kap && !AKT.kap.ende.hidden && AKT.kap.ende.offsetParent !== null) {
      var er = AKT.kap.ende.getBoundingClientRect(), un = SC ? SC.getBoundingClientRect().bottom : W.innerHeight;
      if (er.height > 0 && er.top < un - 40) markRead(AKT.kap);
    }
    var h = SC ? SC.scrollHeight - SC.clientHeight : D.documentElement.scrollHeight - W.innerHeight;
    readProgress.style.width = (h > 0 ? Math.min(100, scrollTop() / h * 100) : 0) + '%';
  }
  function rememberPlace(immediate, ab0) {
    if (!AKT) return;
    var a = currentSection(), ab = ab0 || (a ? a.getAttribute('data-abschnitt') : 'text');
    var o = { seite: AKT.id, kapitel: AKT.art === 'kapitel' ? AKT.kap.nr : null, abschnitt: ab, zeit: now(), y: Math.round(RESTORE && !USER_ACTED && RESTORE.seite === AKT.id ? RESTORE.y : scrollTop()) };
    var sig = o.seite + '|' + o.abschnitt;
    save('ort', JSON.stringify(o)); ORT = o;          // Stufe 9e: always, with scroll height (for reload); only in this browser
    if (sig === lastPlace) return;
    lastPlace = sig;
    W.clearTimeout(placeTimer);
    if (UNTRACKED) return;      // n2: the place stays in this browser, the app and the account get nothing
    placeTimer = W.setTimeout(function () { toApp({ digiOrt: { nb: ID, version: root.getAttribute('data-nbrw-v') || (W.DIGICHEMJN && W.DIGICHEMJN.v) || '', kapitel: o.kapitel, seite: o.seite, abschnitt: o.abschnitt, titel: AKT ? AKT.titel : '', von: N } }); }, immediate ? 300 : 1000);
  }
  var scT = 0, ySt = 0;
  (SC || W).addEventListener('scroll', function () {
    if (scT) return;
    scT = W.requestAnimationFrame(function () {
      scT = 0; spy(); W.clearTimeout(spyT); spyT = W.setTimeout(function () { rememberPlace(false); }, 400);
      var y = scrollTop();                          // bottom bar: away downwards while reading, back when scrolling back
      if (Math.abs(y - ySt) > 24) { wrap.toggleAttribute('data-l-weg', y > ySt && y > 200); ySt = y; }
    });
  }, { passive: true });
  // keyboard on the phone: the bottom bar disappears while a field has the focus (it would cover the input)
  wrap.addEventListener('focusin', function (e) { if (/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) wrap.setAttribute('data-l-tippen', '1'); });
  wrap.addEventListener('focusout', function () { W.setTimeout(function () { var a = D.activeElement; if (!a || !/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)) wrap.removeAttribute('data-l-tippen'); }, 50); });
  try {
    if (W.visualViewport) W.visualViewport.addEventListener('resize', function () {
      var a = D.activeElement;
      if (a && /^(INPUT|TEXTAREA)$/.test(a.tagName) && wrap.contains(a)) W.setTimeout(function () { var r = a.getBoundingClientRect(), vh = W.visualViewport.height; if (r.bottom > vh - 16 || r.top < headerHeight()) a.scrollIntoView({ block: 'center' }); }, 60);
    });
  } catch (e) {}

