  // ---------------------------------------------------------------- messages of the app
  var TOUR_APP = '';
  W.addEventListener('message', function (e) {
    var d = e && e.data; if (!d || typeof d !== 'object') return;
    if (!fromApp(e)) return;          // only the parent window from the app's or the own origin
    if (d.digiThema === 'dark' || d.digiThema === 'light') { themeFromApp = d.digiThema; paint(); }
    if (d.digiSprache === 'de' || d.digiSprache === 'en') { if (d.digiSprache !== pageLang) setLang(d.digiSprache, false); }
    if ('digiStift' in d) PEN = !!d.digiStift;
    // 10.12.2026 (Sase, Runde 6, Werkstatt N): the app shows its own header while reading (as on the desk); the reader hides
    // its header and confirms with {digiKopfAppOk} (only then the app keeps its header). The buttons Suchen, Inhalt, Aa in the app's
    // header come as {digiLeserOeffne}: Inhalt folds the contents on the left in/out when it can be seen, else the sheet.
    // Runde 10 (Werkstatt A, stufe5-app): {unten:false} = on the phone the app shows its own bottom bar, the reader none;
    // {zurueck:'schreibtisch'} = „‹ Schreibtisch“ at the top of the contents, a click sends {digiZurueck:'schreibtisch'}
    if (d.digiKopfApp === true) {
      wrap.classList.add('l-appkopf'); if (d.unten === false) wrap.classList.add('l-ohne-unten');
      if (d.zurueck === 'schreibtisch' && !TO_DESK) { TO_DESK = true; paintToc(); }
      toApp({ digiKopfAppOk: true });
    }
    if (d.digiLeserZu === true) { tocPanel(false, true); closeSheet(); }     // Runde 11: the app closes panel and sheet (e.g. back key)
    if (d.digiLeserOeffne === 'suche') openSheet('suche');     // Stufe 7: only the search now ('inhalt' is done by the handle in the reader, 'aa' does not exist)
    if (SELECTION && 'digiVorschlagAn' in d) { SELECTION.setze(d.digiVorschlagAn === true); paintHeader(); }     // Stufe 3: only with an account (the app knows)
    // Runde 5 (29.11.2026): the app's pen starts the selection (like the own button), only after {digiVorschlagAn: true}
    if (SELECTION && d.digiVorschlagStart && SELECTION.an()) SELECTION.start({ hinweis: !(typeof d.digiVorschlagStart === 'object' && d.digiVorschlagStart.hinweis === false),
      zurueck: typeof d.digiVorschlagStart === 'object' && d.digiVorschlagStart.zurueck === true });   // R28 C: way „zurück“ = the place goes to the app's idea window
    if (SELECTION && d.digiVorschlagEnde && SELECTION.aktiv()) SELECTION.ende();     // R28 C: the app ends the pointing (window closed, pen). Runde 6: {hinweis: false} = the app shows its own hint
    if (SELECTION && d.digiVorschlagOk) SELECTION.antwort(true);
    if (SELECTION && d.digiVorschlagFehler) SELECTION.antwort(false, typeof d.digiVorschlagFehler === 'object' ? d.digiVorschlagFehler.grund : '');
    if (d.digiLernen && typeof d.digiLernen === 'object') {
      var L0 = d.digiLernen, wasValue = SETTINGS.app;
      SETTINGS.app = true; BACK = true;
      setGuest(L0.konto === false);      // Stufe 9e: konto missing (older website) = with account
      adoptSettings(L0, true);
      if ('fuehrung' in L0) TOUR_APP = String(L0.fuehrung);      // n2: the website can take over the last steps of the tour ('ja'), or its own is open ('warten')
      if (SELECTION && 'vorschlag' in L0) { SELECTION.setze(L0.vorschlag === true); paintHeader(); }
      if (L0.thema === 'dark' || L0.thema === 'light') { themeFromApp = L0.thema; paint(); }
      if (L0.sprache === 'de' || L0.sprache === 'en') { if (L0.sprache !== pageLang) setLang(L0.sprache, false); }
      settingsChanged(); paintHeader(); if (OPEN_SHEET === 'aa') refreshTextSettings();
      if (!wasValue) paintToc();
    }
    if (d.digiSprung && typeof d.digiSprung === 'object') {
      var j = d.digiSprung, k = parseInt(j.kapitel, 10), ab = /^(text|abbildung|uebung|code|ende)$/.test(j.abschnitt) ? j.abschnitt : null;
      var sid = typeof j.seite === 'string' && PAGE_BY_ID[j.seite] ? j.seite : k >= 1 && k <= N ? 'k' + k : null;
      if (sid) goTo(sid, ab, { fokus: false, still: true });
    }
    if (d.digiFortschrittSetzen && typeof d.digiFortschrittSetzen === 'object') {
      var q = d.digiFortschrittSetzen; if (q.nb === ID && q.stand && typeof q.stand === 'object') progressApply(q);
    }
  });
  // pins (Zentrale „Bearbeiten“): report the click place, only when the app switches the pen on (like the stand-in reader)
  var PEN = false;
  D.addEventListener('pointerup', function (ev) {
    if (!PEN || !APP_ORIGIN || (ev.target.closest && ev.target.closest('button,a,input,textarea,label'))) return;
    var t = ev.target.closest && ev.target.closest('[data-abschnitt]');
    toApp({ digiOrt: { fx: ev.clientX / (W.innerWidth || 1), fy: ev.clientY / (W.innerHeight || 1), zelle: null, abschnitt: (AKT ? AKT.titel : '') + (t ? ' · ' + t.getAttribute('data-abschnitt') : ''), was: (ev.target.textContent || '').trim().slice(0, 40), kapitel: AKT && AKT.kap ? AKT.kap.nr : null } });
  }, true);

  // ---------------------------------------------------------------- clicks in the text, keys
  wrap.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a');
    var g = e.target.closest && e.target.closest('.l-glos');
    if (g) { e.preventDefault(); showGlossary(g); return; }
    if (a && a.classList.contains('l-zitat')) { e.preventDefault(); showCitation(a); return; }
    if (a && a.classList.contains('nbr-nbjump')) {
      e.preventDefault();
      var tg = a.getAttribute('data-target') || (a.getAttribute('href') || '').replace(/^#/, ''), el = wrap.querySelector('[id="nbr-' + tg.replace(/^nbr-/, '') + '"]') || wrap.querySelector('[id="' + tg + '"]');
      var m = /ch(\d+)__/.exec(tg);
      if (m && PAGE_BY_ID['k' + m[1]]) goTo('k' + m[1], null, { fokus: true });
      else if (el) toSection(el.id, true);
      return;
    }
    if (a && /^#nbr-/.test(a.getAttribute('href') || '')) { e.preventDefault(); var el2 = wrap.querySelector('[id="' + a.getAttribute('href').slice(1) + '"]'); if (el2) { var s2 = el2.closest('.l-seite'); if (s2) goTo(s2.getAttribute('data-seite')); W.requestAnimationFrame(function () { scrollToElement(el2, true); }); } }
    if (a && a.getAttribute('href') && /^https?:/.test(a.getAttribute('href'))) { a.setAttribute('target', '_blank'); a.setAttribute('rel', 'noopener noreferrer'); }
  });
  wrap.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { if (tocOpen()) { e.preventDefault(); tocPanel(false); return; } if (OPEN_SHEET) { e.preventDefault(); closeSheet(); return; } }
    var t = e.target, tip = t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable);
    if (tip || e.altKey || e.ctrlKey || e.metaKey || OPEN_SHEET) return;
    if (e.key === '/') { e.preventDefault(); openSheet('suche'); return; }
    if ((e.key === 'ArrowRight' || e.key === 'ArrowLeft') && !(t && t.type === 'range') && AKT) {
      var i = PAGES.indexOf(AKT), j = e.key === 'ArrowRight' ? i + 1 : i - 1, s = PAGES[j];
      if (s && (!s.kap || chapterOpen(s.kap.i))) { e.preventDefault(); goTo(s.id, null, { fokus: true }); }
    }
  });
  if (HULL) D.addEventListener('keydown', function (e) { if (e.target === D.body && !e.defaultPrevented) { var ev = new W.KeyboardEvent('keydown', { key: e.key, bubbles: true, altKey: e.altKey, ctrlKey: e.ctrlKey, metaKey: e.metaKey }); if (e.key === '/' || e.key === 'Escape' || e.key === 'ArrowLeft' || e.key === 'ArrowRight') { main.dispatchEvent(ev); if (e.key === '/') e.preventDefault(); } } });

  // ---------------------------------------------------------------- start: open where one stopped
  FIGURES.forEach(function (A) { if (A.sl) setupSlider(A); });
  showPractice(); paint(); paintHeader();
  if (introSlot) {
    introSlot.appendChild(btn('l-knopf l-haupt', esc(w('losGehts')) + ic('rechts', 'l-k'), function () { goTo('k1', null, { fokus: true }); }));
  }
  gate();
  progressLast = progressRead();
  var startPage = null, startSection = null;
  (function () {
    var h = (W.location.hash || '').replace(/^#/, ''), m = /^(k\d+|fazit|quellen|einf)(?:-(text|abbildung|uebung|code|ende))?$/.exec(h);
    if (HULL && m && PAGE_BY_ID[m[1]] && m[1] !== 'einf') { startPage = m[1]; startSection = m[2] || null; return; }
    // Runde 10 (Sase 11.12.): the reader starts in the chapter; „Über dieses Notebook“ stays in the contents but is never the page on opening
    if (ORT && ORT.seite && PAGE_BY_ID[ORT.seite] && ORT.seite !== 'einf') { startPage = ORT.seite; startSection = ORT.abschnitt || null; return; }
    startPage = KS.length ? 'k1' : PAGES[0] && PAGES[0].id;
  })();
  // Runde 6 (29.11.2026): without hyphenation the browser broke page ranges of the sources after the dash („54–“ / „59.“);
  // an invisible word joiner (U+2060) after the dash between two digits keeps them together
  [].forEach.call(wrap.querySelectorAll('.l-quelle, [id*="-ref"], [id^="nbr-ref"]'), function (q) {
    var tw = D.createTreeWalker(q, 4, null), n;
    while ((n = tw.nextNode())) if (/\d[\u2013\u2014-]\d/.test(n.nodeValue)) n.nodeValue = n.nodeValue.replace(/(\d[\u2013\u2014-])(?=\d)/g, '$1\u2060');
  });
