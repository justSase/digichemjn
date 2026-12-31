/* 10.12.2026 (Werkstatt N, Runden 4–6; Sase 09.12. 23:59: „So wie davor mit Quellen und Notizen daneben war gut, gerne auch den Fortschritt
   an den Aufgaben, die Timeline brauchen wir gar nicht.“) — THE READER'S MARGIN COLUMN: sources (as before, .l-rand), plus
   1. the state of every exercise and coding task, level with its card (tick, „offen“, „noch nicht gelöst“, „übersprungen“);
   2. notes at places (suggestion from Runde 3): pointing at a paragraph, a formula, the key point or a figure shows a pen in the
      margin; the note stands in the margin column level with its place. Stored ONLY in this browser (localStorage
      "nbrw.stellen.<notebook>"), not in the account, not on the server — no new data for the app (privacy: see report).
   3. (Runde 6) the state of every exercise also in the table of contents on the left (circle open, tick solved); it stands there while the
      contents can be seen, else in the margin beside the start of the chapter.
   Layout (contents left, text in the middle, margin right): css/reader-fit.css, sections Runde 4 and 6. */
(function () {
  var W = window, D = document;
  var T = {
    de: { aufgaben: 'Aufgaben in diesem Kapitel', uebung: 'Übung', code: 'Programmieraufgabe', offen: 'offen', geloest: 'gelöst', falsch: 'noch nicht gelöst', ueber: 'übersprungen',
          frei: 'freiwillig', zu: 'noch gesperrt', offenFeld: 'noch offen', notiz: 'Deine Notiz', weg: 'Löschen', neu: 'Notiz an dieser Stelle', ph: 'Was willst du dir hier merken?' },
    en: { aufgaben: 'Exercises in this chapter', uebung: 'Exercise', code: 'Coding exercise', offen: 'open', geloest: 'solved', falsch: 'not solved yet', ueber: 'skipped',
          frei: 'optional', zu: 'still locked', offenFeld: 'not filled in yet', notiz: 'Your note', weg: 'Delete', neu: 'Note at this place', ph: 'What do you want to remember here?' }
  };
  var PEN = '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 16h3.2L16 7.2 12.8 4 4 12.8z"/><path d="m11 5.8 3.2 3.2"/></svg>';
  function mk(t, c, x) { var e = D.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  var app, L, key, NOTES = {}, button, target = null;
  // ---------------------------------------------------------------- Runde 9 (Sase 10.12.): „Quellen und Lizenz“ as a calm box
  // (field | value). Empty values and placeholders („… Autor:innen bitte eintragen …“, „noch nicht veröffentlicht“, DOI „wird bei der
  // Veröffentlichung vergeben“) stand grey as „noch offen“.
  var LABEL = /^(Titel|Title|Autor:innen|Autorinnen und Autoren|Authors?|Einrichtung|Institution|Lizenz|Licen[cs]e|Version|DOI|Repositorium|Repository|Notebook-Id|Notebook id|Zielgruppe|Audience|Target group|Voraussetzungen|Prerequisites|Bearbeitungszeit|Time|Working time|Schlagwörter|Keywords|Inhaltliche Quelle|Content source|Source of the content|Lernziele|Learning (goals|objectives)|Zitieren als|Cite as|Kontakt|Contact|Förderung|Funding)$/i;
  var OPEN = /(…|\.\.\.)\s*\S.*(eintragen|enter|ergänzen|add)\b|eintragen\s*…|Platzhalter|placeholder|\(Studiengang, Semester\)|^Stichwort \d|^Lernziel \d|^Quelle der Inhalte|^Source of the content|^Vorkenntnisse \(|^—$|^-$|^noch nicht veröffentlicht|^not published yet|^wird bei der Veröffentlichung vergeben|^reserved on publication/i;
  function langText(e) {          // only the words of the set language (both languages are in the markup)
    var lg = app.getAttribute('data-nbrw-lang') || 'de', c = e.cloneNode(true);
    [].forEach.call(c.querySelectorAll('[data-nbrw-l]'), function (x) { if (x.getAttribute('data-nbrw-l') !== lg) x.remove(); });
    return (c.textContent || '').replace(/\s+/g, ' ').trim();
  }
  function profile(s) {
    if (s.__sb) return; s.__sb = true;
    var part = s.querySelector('.l-teil') || s.querySelector('.l-text'); if (!part) return;
    var kids = [].slice.call(part.children), rows = [], i, first = null, open = [];
    for (i = 0; i < kids.length - 1; i++) {
      var k = kids[i];
      if (k.matches('p.l-lt') && LABEL.test(langText(k))) { rows.push([k, kids[i + 1]]); if (!first) first = k; i++; }
    }
    if (rows.length < 3) return;
    var box = mk('div', 'l-steckbrief'), dl = mk('dl'); box.appendChild(dl);
    part.insertBefore(box, first);
    rows.forEach(function (r) {
      var empty = OPEN.test(langText(r[1])), dt = mk('dt'), dd = mk('dd', empty ? 'l-offen' : '');
      if (empty) open.push(langText(r[0]));
      while (r[0].firstChild) dt.appendChild(r[0].firstChild);
      if (empty) { dd.textContent = L.offenFeld; r[1].remove(); } else dd.appendChild(r[1]);
      dl.appendChild(dt); dl.appendChild(dd); r[0].remove();
    });
    s.setAttribute('data-offen-felder', open.join(' | '));
  }
  function tocStatus() {
    [].forEach.call(app.querySelectorAll('.l-inhalt .l-unter-a[data-ziel]'), function (b) {
      var z = D.getElementById(b.getAttribute('data-ziel')), k = z && (z.classList.contains('l-karte') ? z : z.closest('.l-karte') || (z.nextElementSibling && z.nextElementSibling.classList.contains('l-karte') ? z.nextElementSibling : null));
      if (!k) return; var st = zst(k)[0];
      if (b.getAttribute('data-l-st') !== st) b.setAttribute('data-l-st', st);
      if (!b.querySelector('.l-toc-st')) { var i = mk('span', 'l-toc-st'); i.setAttribute('aria-hidden', 'true'); b.appendChild(i); }
      var t = zst(k)[1] + ': ' + zst(k)[2]; if (b.title !== t) b.title = t;
    });
  }
  function loadNotes() { try { NOTES = JSON.parse(W.localStorage.getItem(key) || '{}') || {}; } catch (e) { NOTES = {}; } }
  function saveNotes() { try { W.localStorage.setItem(key, JSON.stringify(NOTES)); } catch (e) { } }
  var SEL = '.l-text > .l-lt, .l-text > p, .l-text > .l-formel, .l-text > .l-merk, .l-text > .l-abb, .l-tor > .l-lt, .l-tor > p, .l-tor > .l-formel, .l-tor > .l-merk, .l-tor > .l-abb';
  function places(s) { return [].slice.call(s.querySelectorAll(SEL)); }
  function placeKey(s, e) { return (s.id || 'seite') + ':' + places(s).indexOf(e); }
  // the margin of a place: the existing margin note (sources) directly behind it, else a new one
  function marginOf(e, art) {
    var n = e.nextElementSibling;
    while (n && n.classList.contains('l-rand')) { if (!art || n.classList.contains(art)) return n; n = n.nextElementSibling; }
    var r = mk('div', 'l-rand ' + (art || '')); var before = e.nextElementSibling;
    while (before && before.classList.contains('l-rand')) before = before.nextElementSibling;
    e.parentNode.insertBefore(r, before || null); return r;
  }
  // ---------------------------------------------------------------- state of the exercises
  function zst(k) { var st = k.getAttribute('data-st') || 'open'; var code = k.getAttribute('data-nur') === 'code' || !!k.querySelector('.l-code-box');
    return [st, (code ? L.code : L.uebung), st === 'solved' ? L.geloest : /^(wrong|fail)$/.test(st) ? L.falsch : /^skip/.test(st) ? L.ueber : st === 'locked' ? L.zu : code ? L.frei : L.offen]; }
  // exercises and coding tasks run over the full width (also below the margin): their state stands collected in the margin beside the
  // start of the chapter, one line per task (tick when solved); a click jumps to the task. The card itself carries its pill.
  function status() {
    [].forEach.call(app.querySelectorAll('.l-seite'), function (s) {
      var cards = [].slice.call(s.querySelectorAll('.l-karte')).filter(function (k) { return k.parentNode && k.parentNode.matches('.l-text, .l-tor'); });
      var first = places(s)[0]; if (!cards.length || !first) return;
      var r = marginOf(first, null), box = r.querySelector('.l-rand-stand-box') || r.insertBefore(mk('div', 'l-rand-stand-box'), r.firstChild);
      if (!box.querySelector('.l-rand-stand-h')) box.appendChild(mk('div', 'l-rand-stand-h', L.aufgaben));
      cards.forEach(function (k, i) {
        var z = zst(k), b = box.querySelectorAll('.l-rand-stand')[i];
        if (!b) { b = box.appendChild(mk('button', 'l-rand-stand')); b.type = 'button'; b.addEventListener('click', function () { k.scrollIntoView({ block: 'start', behavior: 'smooth' }); }); }
        if (b.getAttribute('data-st') !== z[0]) b.setAttribute('data-st', z[0]);
        var txt = z[1] + ': ' + z[2]; if (b.textContent !== txt) { b.innerHTML = ''; b.appendChild(mk('span', 'l-st-ic')).setAttribute('aria-hidden', 'true'); b.appendChild(mk('span', '', txt)); }
      });
    });
  }
  // ---------------------------------------------------------------- notes at places
  function note(s, e, editing) {
    var k = placeKey(s, e), r = marginOf(e, null), box = r.querySelector('.l-rand-notiz[data-k="' + k + '"]');
    if (!NOTES[k] && !editing) { if (box) box.remove(); if (!r.children.length) r.remove(); return; }
    if (!box) { box = mk('div', 'l-rand-notiz'); box.setAttribute('data-k', k); r.appendChild(box); r.classList.add('l-rand-eigen'); }
    box.innerHTML = '';
    var header = mk('div', 'l-rand-notiz-k'); header.appendChild(mk('span', '', L.notiz)); var removeBtn = mk('button', '', L.weg); removeBtn.type = 'button'; header.appendChild(removeBtn); box.appendChild(header);
    removeBtn.addEventListener('click', function () { delete NOTES[k]; saveNotes(); note(s, e, false); });
    if (editing) {
      var ta = mk('textarea'); ta.value = NOTES[k] || ''; ta.placeholder = L.ph; ta.setAttribute('aria-label', L.notiz); box.appendChild(ta);
      ta.addEventListener('input', function () { if (ta.value.trim()) NOTES[k] = ta.value; else delete NOTES[k]; saveNotes(); });
      ta.addEventListener('blur', function () { note(s, e, false); });
      W.setTimeout(function () { ta.focus(); }, 0);
    } else {
      var t = mk('div', 'l-rand-notiz-t', NOTES[k]); t.tabIndex = 0; t.title = L.neu; box.appendChild(t);
      t.addEventListener('click', function () { note(s, e, true); });
    }
  }
  function show(ev) {
    var e = ev.target.closest && ev.target.closest(SEL);
    if (e) { target = e; var r = e.getBoundingClientRect(); button.style.left = (r.right + 6) + 'px'; button.style.top = (r.top) + 'px'; button.hidden = false; }
    else if (!(ev.target.closest && ev.target.closest('.l-notiz-knopf'))) button.hidden = true;
  }
  var n = 0, t = W.setInterval(function () {
    app = D.querySelector('.nbrw.l-app[data-bereit]');
    if (!app) { if (++n > 300) W.clearInterval(t); return; }
    W.clearInterval(t);
    L = T[app.getAttribute('data-nbrw-lang')] || T.de;
    key = 'nbrw.stellen.' + (app.getAttribute('data-nbrw-id') || (app.querySelector('[id^="nbrw-lesen-"]') || {}).id || 'nb');
    loadNotes(); status(); tocStatus();
    var sq = app.querySelector('.l-seite[data-seite=quellen]');
    try { if (sq) profile(sq); } catch (e) { }
    var nv = app.querySelector('.l-inhalt'), tn = 0;
    if (nv) new MutationObserver(function () { W.clearTimeout(tn); tn = W.setTimeout(tocStatus, 60); }).observe(nv, { childList: true, subtree: true });
    [].forEach.call(app.querySelectorAll('.l-seite'), function (s) { places(s).forEach(function (e) { if (NOTES[placeKey(s, e)]) note(s, e, false); }); });
    button = mk('button', 'l-notiz-knopf'); button.type = 'button'; button.hidden = true; button.innerHTML = PEN; button.title = L.neu; button.setAttribute('aria-label', L.neu);
    button.addEventListener('click', function () { if (target) note(target.closest('.l-seite'), target, true); button.hidden = true; });
    app.appendChild(button);
    if (W.matchMedia && W.matchMedia('(hover:hover) and (min-width:761px)').matches) app.addEventListener('mouseover', show);
    var tt = 0;
    new MutationObserver(function (ms) {
      for (var i = 0; i < ms.length; i++) if (ms[i].target.classList && ms[i].target.classList.contains('l-karte')) { W.clearTimeout(tt); tt = W.setTimeout(function () { status(); tocStatus(); }, 100); return; }
    }).observe(app, { subtree: true, attributes: true, attributeFilter: ['data-st'] });
    W.__nbRand = { notiz: function (sel) { var e = app.querySelector(sel); if (e) note(e.closest('.l-seite'), e, true); }, stand: status };
  }, 100);
})();
