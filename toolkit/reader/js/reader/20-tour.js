/* n2 (27.12.2026, Sase): THE GUIDED TOUR of the introduction (start-here): one light on a real part of the page at a time, the reader tries it,
   the bubble says "Geschafft", the arrow goes on. Only in a notebook with set_metadata(tour=True) → data-nbrw-tour on the reading version.
   The layer itself is 19-intro.js (one source with the website). It starts by itself on the first opening (remembered only in this browser,
   localStorage digichemjn.<id>.reader.tour, no progress) and later by the button under the contents (12-header.js, window.__nbTour).
   Inside the website the last two steps (exercises on/off, download) lie on the website's own page: when the app says that it can take
   over ({digiLernen: {fuehrung: 'ja' | 'warten'}}), the last arrow sends {digiFuehrung: {ab, von}} and the app goes on. 'warten' = the
   website's own introduction is open, the tour waits. */
(function () {
  var W = window, D = document, R = null, wrap = null, KEY = '', waitTimer = 0;
  var EN = {
    'Einführung': 'Tour', 'Einführung blättern': 'Tour steps', 'Einführung überspringen': 'Skip the tour', 'von': 'of', 'Weiter': 'Next', 'Zurück': 'Back', 'Fertig': 'Done', 'Geschafft': 'Done',
    'Inhalt': 'Contents', 'Hier stehen alle Kapitel.': 'All chapters are listed here.', 'Öffne Kapitel 2.': 'Open chapter 2.',
    'Weiterblättern': 'Next chapter', 'Am Ende eines Kapitels geht es hier weiter.': 'At the end of a chapter you go on here.', 'Klick auf das nächste Kapitel.': 'Click the next chapter.',
    'Suchen': 'Search', 'Die Suche findet Wörter im ganzen Notebook.': 'The search finds words in the whole notebook.', 'Such nach „Küvette“.': 'Search for “cuvette”.',
    'Formel und Begriff': 'Formula and term', 'Unterstrichene Wörter werden erklärt.': 'Underlined words are explained.', 'Klick auf ein unterstrichenes Wort.': 'Click an underlined word.',
    'Abbildung': 'Figure', 'Viele Abbildungen kannst du verändern.': 'You can change many figures.', 'Zieh am Regler.': 'Move the slider.',
    'Antwort prüfen': 'Check an answer', 'Du siehst sofort, ob deine Antwort stimmt.': 'You see at once whether your answer is right.', 'Rechne A aus und klick auf „Prüfen“.': 'Compute A and click “Check”.',
    'Hinweis': 'Hint', 'Hinweise helfen dir Schritt für Schritt.': 'Hints help you step by step.', 'Öffne beide Hinweise.': 'Open both hints.',
    'Lösung': 'Solution', 'Nach dem letzten Hinweis kannst du die Lösung ansehen.': 'After the last hint you can look at the solution.', 'Klick auf „Lösung zeigen“.': 'Click “Show solution”.',
    'Code ausführen': 'Run code', 'Python läuft im Browser. Du musst nichts installieren.': 'Python runs in the browser. You do not have to install anything.', 'Schreib e * c * d statt der Punkte und führ den Code aus.': 'Write e * c * d instead of the dots and run the code.',
    'Notiz': 'Note', 'Am Rand erscheint ein Stift, wenn du auf einen Absatz zeigst.': 'A pen appears in the margin when you point at a paragraph.', 'Klick auf den Stift und schreib etwas.': 'Click the pen and write something.',
    'Üben einstellen': 'Choose your exercises', 'Rechnen und Programmieren kannst du an- und ausschalten.': 'You can switch computing and programming on and off.', 'Leg einen Schalter um.': 'Flip a switch.'
  };
  function T(s) { return R && R.lang() === 'en' && EN[s] || s; }
  function seen(e) { return !!e && e.getClientRects().length > 0 && W.getComputedStyle(e).visibility !== 'hidden'; }
  function all(sel, root) { return [].filter.call((root || wrap).querySelectorAll(sel), seen); }
  function one(sel, root) { return all(sel, root)[0] || null; }
  function page() { return [].filter.call(wrap.querySelectorAll('.l-seite'), function (s) { return !s.hidden; })[0] || wrap; }
  function narrow() { return (wrap.clientWidth || W.innerWidth) <= 760; }
  function wait(ms) { return new Promise(function (r) { W.setTimeout(r, ms); }); }
  function box() { return wrap.getAttribute('data-host') === 'ausgabe'; }      // the reader scrolls in its own box (cell output)
  // One light around several parts together. It brings them into view itself: centred between the header and the bar, on the phone above
  // the bubble; when they are taller than that room, their end shows (the buttons and the answer stand there).
  function light(sel) {
    return function () {
      var es = []; sel.split('|').forEach(function (s) { es = es.concat(all(s, page())); });
      if (!es.length) return null;
      function rect() {
        var rs = es.map(function (e) { return e.getBoundingClientRect(); }), m = function (f, k) { return Math[f].apply(null, rs.map(function (r) { return r[k]; })); };
        return { left: m('min', 'left'), top: m('min', 'top'), right: m('max', 'right'), bottom: m('max', 'bottom') };
      }
      function headEnd() { var h = wrap.querySelector('.l-kopf'); return (box() ? wrap.getBoundingClientRect().top : 0) + (seen(h) ? h.offsetHeight : 0); }
      return {
        immer: true, getBoundingClientRect: function () { var b = rect(); b.top = Math.max(b.top, Math.min(headEnd() + 7, b.bottom - 20)); return b; },      // never over the header
        scrollIntoView: function () {
          var b = rect();
          var nav = wrap.querySelector('.dei-nav').getBoundingClientRect().top, k = narrow() ? wrap.querySelector('.dei-kasten').offsetHeight + 34 : 16;
          var top = headEnd() + 14, end = nav - k, room = end - top, high = b.bottom - b.top;
          var dy = high <= room ? b.top - (top + Math.min((room - high) / 2, 160)) : b.bottom - end;
          if (Math.abs(dy) > 2) (box() ? wrap : W).scrollBy(0, dy);
        }
      };
    };
  }
  function closeAll() { R.schliesse(); var v = wrap.querySelector('.l-inhalt-schleier'); if (v && wrap.hasAttribute('data-l-inhalt-auf')) v.click(); }
  function go(id, part) { return function () { closeAll(); R.geh(id, part || null, { still: true, oben: !part }); return wait(450); }; }
  // the visible part of the contents; when a chapter was chosen on the phone the panel is closed: then the title of the chapter
  function contents() {
    var toc = one('.l-inhalt .l-toc') || one('.l-blatt .l-toc');
    if (!toc) return one('.l-kap-kopf', page());
    var r = toc.getBoundingClientRect(), nav = wrap.querySelector('.dei-nav').getBoundingClientRect(), end = narrow() ? nav.top - wrap.querySelector('.dei-kasten').offsetHeight - 24 : nav.bottom;
    var li = [].filter.call(toc.children, function (x) { return x.getBoundingClientRect().bottom < end; }).pop();
    return { left: r.left, top: r.top, right: r.right, bottom: li ? li.getBoundingClientRect().bottom : r.bottom };
  }
  function sheet(sel) {          // the light has exactly the size of the sheet (the layer adds 6 px on every side)
    return function () { var e = one(sel); if (!e) return one('.l-kap-kopf', page()); var r = e.getBoundingClientRect(); return { left: r.left + 6, top: r.top + 6, right: r.right - 6, bottom: r.bottom - 6 }; };
  }
  function noteArea() {          // the first paragraphs and the margin beside them (there the pen and the note appear)
    var p = one('.l-text > .l-lt', page()), t = one('.l-text', page()), n = one('.l-rand-notiz', page()); if (!p || !t) return null;
    var a = light('.l-text > .l-lt:first-of-type')(); if (!a) return null; var f = a.getBoundingClientRect;
    a.getBoundingClientRect = function () { var b = f(), r = n && n.isConnected ? n.getBoundingClientRect() : null; return { left: b.left, top: b.top - 4, right: Math.max(b.right + 46, r ? r.right : 0), bottom: Math.max(b.bottom, r ? r.bottom : 0) }; };
    return a;
  }
  function steps(app) {
    var S = R.einstellungen(), moved = false, before = null, out = [];
    wrap.addEventListener('input', function h(e) { if (e.target.closest && e.target.closest('.l-abb')) { moved = true; wrap.removeEventListener('input', h); } });
    out.push({ titel: 'Inhalt', text: 'Hier stehen alle Kapitel.', tu: 'Öffne Kapitel 2.', ziel: contents, getan: function () { return R.seite() === 'k2'; },
      vorbereiten: function () { return go('k1')().then(function () { if (narrow()) { if (!wrap.hasAttribute('data-l-inhalt-auf')) wrap.querySelector('.l-inhalt-griff').click(); } else if (!one('.l-inhalt .l-toc')) R.oeffne('inhalt'); return wait(350); }); } });
    out.push({ titel: 'Weiterblättern', text: 'Am Ende eines Kapitels geht es hier weiter.', tu: 'Klick auf das nächste Kapitel.', vorbereiten: go('k2', 'ende'), getan: function () { return R.seite() === 'k3'; },
      ziel: function () { return R.seite() === 'k2' ? light('.l-naechstes')() : one('.l-kap-kopf', page()); } });
    out.push({ titel: 'Suchen', text: 'Die Suche findet Wörter im ganzen Notebook.', tu: 'Such nach „Küvette“.', ziel: sheet('.l-blatt-suche'), fokus: function () { return one('.l-blatt-suche input'); },
      vorbereiten: function () { return go('k1')().then(function () { R.oeffne('suche'); return wait(150); }); }, getan: function () { var i = one('.l-blatt-suche input'); return !!i && i.value.trim().length > 3 && !!one('.l-blatt-suche .l-treffer button'); } });
    out.push({ titel: 'Formel und Begriff', text: 'Unterstrichene Wörter werden erklärt.', tu: 'Klick auf ein unterstrichenes Wort.', vorbereiten: go('k1'), getan: function () { return !!one('.l-notiz-g', page()); },
      ziel: light('.l-text > .l-lt:first-of-type|.l-formel|.l-notiz-g') });
    out.push({ titel: 'Abbildung', text: 'Viele Abbildungen kannst du verändern.', tu: 'Zieh am Regler.', vorbereiten: go('k2', 'abbildung'), getan: function () { return moved; }, ziel: light('.l-abb') });
    if (S.rechnen) {
      out.push({ titel: 'Antwort prüfen', text: 'Du siehst sofort, ob deine Antwort stimmt.', tu: 'Rechne A aus und klick auf „Prüfen“.', vorbereiten: go('k3', 'uebung'), getan: function () { return !!one('.l-aufg .l-rueck', page()); }, ziel: light('.l-aufg:not(.l-code)') });
      out.push({ titel: 'Hinweis', text: 'Hinweise helfen dir Schritt für Schritt.', tu: 'Öffne beide Hinweise.', vorbereiten: go('k4', 'uebung'), getan: function () { return !!one('.nbrw-solbtn', page()); }, ziel: light('.l-aufg:not(.l-code)') });
      out.push({ titel: 'Lösung', text: 'Nach dem letzten Hinweis kannst du die Lösung ansehen.', tu: 'Klick auf „Lösung zeigen“.', getan: function () { return !!one('.l-loesung', page()); }, ziel: light('.l-aufg:not(.l-code)'),
        vorbereiten: function () { return go('k4', 'uebung')().then(function () { for (var i = 0; i < 5 && !one('.nbrw-solbtn', page()); i++) { var h = one('.nbrw-hintbtn', page()); if (h) h.click(); } return wait(100); }); } });
    }
    if (S.code) out.push({ titel: 'Code ausführen', text: 'Python läuft im Browser. Du musst nichts installieren.', tu: 'Schreib e * c * d statt der Punkte und führ den Code aus.', vorbereiten: go('k5', 'code'),
      getan: function () { return !!one('.l-code .l-rueck, .l-code .l-ausgabe', page()) || !!one('.l-code .l-aktionen .l-knopf.l-leise:not(.nbrw-skipbtn):not(.nbrw-solbtn)', page()); }, ziel: light('.l-code') });
    if (!narrow() && W.matchMedia && W.matchMedia('(hover:hover) and (min-width:761px)').matches) out.push({ titel: 'Notiz', text: 'Am Rand erscheint ein Stift, wenn du auf einen Absatz zeigst.', tu: 'Klick auf den Stift und schreib etwas.', vorbereiten: go('k1'), ziel: noteArea,
      getan: function () { return !!one('.l-rand-notiz', page()); } });
    if (!app && !R.imApp()) out.push({ titel: 'Üben einstellen', text: 'Rechnen und Programmieren kannst du an- und ausschalten.', tu: 'Leg einen Schalter um.', ziel: sheet('.l-blatt-aa'),
      vorbereiten: function () { return go('k1')().then(function () { var s = R.einstellungen(); before = [s.rechnen, s.code]; R.oeffne('aa'); return wait(150); }); }, getan: function () { var s = R.einstellungen(); return !!before && (s.rechnen !== before[0] || s.code !== before[1]); } });
    out.back = function () { if (before) R.ueben(before[0], before[1]); };      // it was only a try: the switches go back
    return out;
  }
  function start() {
    var I = W.digiEinfuehrung; if (!R || !I || I.offen) return;
    var app = R.fuehrung() === 'ja', S = steps(app), von = S.length + (app ? 2 : 0);
    remember(); wrap.setAttribute('data-l-tour', '');
    I.starten(S, { name: wrap.querySelector('.l-titel-t') ? wrap.querySelector('.l-titel-t').textContent : '', T: T, wo: wrap, mitmachen: true, kasten: box(), zaehler: app ? { ab: 0, von: von } : null,
      beendet: function (done) { wrap.removeAttribute('data-l-tour'); closeAll(); S.back(); if (done && app) R.anApp({ digiFuehrung: { ab: S.length, von: von } }); else if (done) R.geh('k1', null, { oben: true }); } });
  }
  function remember() { try { W.localStorage.setItem(KEY, '1'); } catch (e) {} }
  function known() { try { return W.localStorage.getItem(KEY) === '1'; } catch (e) { return true; } }      // no storage: not by itself every time
  function visible() {
    if (D.visibilityState === 'hidden' || !seen(wrap)) return false;
    var r = wrap.getBoundingClientRect(); return r.width > 200 && r.top < W.innerHeight * .6 && r.bottom > 200;
  }
  function look() {          // the first opening: as soon as the reader can be seen and nothing else asks for attention
    if (known()) { W.clearInterval(waitTimer); return; }
    if (visible() && R.fuehrung() !== 'warten' && !W.digiEinfuehrung.offen) { W.clearInterval(waitTimer); start(); }
  }
  var n = 0, t = W.setInterval(function () {
    R = W.__nbReader;
    if (!R || !R.root || !R.wrap.hasAttribute('data-bereit')) { if (++n > 300) W.clearInterval(t); return; }
    W.clearInterval(t);
    if (R.root.getAttribute('data-nbrw-tour') !== '1' || !W.digiEinfuehrung) { R = null; return; }
    wrap = R.wrap; KEY = 'digichemjn.' + R.id + '.reader.tour';
    W.__nbTour = { start: start, schritte: function () { return steps(R.fuehrung() === 'ja').map(function (s) { return s.titel; }); } };
    if (!known()) W.setTimeout(function () { look(); if (!known()) waitTimer = W.setInterval(look, 700); }, R.imApp() ? 1200 : 700);
  }, 100);
})();
