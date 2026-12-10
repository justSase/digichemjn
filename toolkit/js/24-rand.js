/* 10.12.2026 (Werkstatt N, Runden 4–6; Sase 09.12. 23:59: „So wie davor mit Quellen und Notizen daneben war gut, gerne auch den Fortschritt
   an den Aufgaben, die Timeline brauchen wir gar nicht.“) — DIE RANDSPALTE DES LESERS: Quellen (wie bisher, .l-rand), dazu
   1. der Stand jeder Übung und Programmieraufgabe, auf Höhe ihrer Karte (Haken, „offen“, „noch nicht gelöst“, „übersprungen“);
   2. Notizen an Stellen (Vorschlag aus Runde 3): Zeigen auf einen Absatz, eine Formel, den Merksatz oder eine Abbildung zeigt am Rand
      einen Stift; die Notiz steht in der Randspalte auf Höhe ihrer Stelle. Gespeichert NUR in diesem Browser (localStorage
      „nbrw.stellen.<notebook>“), nicht im Konto, nicht am Server — keine neuen Daten für die App (Datenschutz: siehe Bericht).
   3. (Runde 6) der Stand jeder Übung auch im Inhaltsverzeichnis links (Kreis offen, Haken gelöst); dort steht er, solange das
      Verzeichnis zu sehen ist, sonst am Rand neben dem Kapitelanfang.
   Layout (Inhalt links, Text mittig, Rand rechts): 19-leser3o.css, Abschnitte Runde 4 und 6. */
(function () {
  var W = window, D = document;
  var T = {
    de: { aufgaben: 'Aufgaben in diesem Kapitel', uebung: 'Übung', code: 'Programmieraufgabe', offen: 'offen', geloest: 'gelöst', falsch: 'noch nicht gelöst', ueber: 'übersprungen',
          frei: 'freiwillig', zu: 'noch gesperrt', offenFeld: 'noch offen', notiz: 'Deine Notiz', weg: 'Löschen', neu: 'Notiz an dieser Stelle', ph: 'Was willst du dir hier merken?' },
    en: { aufgaben: 'Exercises in this chapter', uebung: 'Exercise', code: 'Coding exercise', offen: 'open', geloest: 'solved', falsch: 'not solved yet', ueber: 'skipped',
          frei: 'optional', zu: 'still locked', offenFeld: 'not filled in yet', notiz: 'Your note', weg: 'Delete', neu: 'Note at this place', ph: 'What do you want to remember here?' }
  };
  var STIFT = '<svg viewBox="0 0 20 20" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 16h3.2L16 7.2 12.8 4 4 12.8z"/><path d="m11 5.8 3.2 3.2"/></svg>';
  function mk(t, c, x) { var e = D.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  var app, L, key, NOT = {}, knopf, ziel = null;
  // ---------------------------------------------------------------- Runde 9 (Sase 10.12.): „Quellen und Lizenz“ als ruhiger Kasten
  // (Feld | Angabe). Leere Angaben und Platzhalter („… Autor:innen bitte eintragen …“, „noch nicht veröffentlicht“, DOI „wird bei der
  // Veröffentlichung vergeben“) stehen grau als „noch offen“.
  var LABEL = /^(Titel|Title|Autor:innen|Autorinnen und Autoren|Authors?|Einrichtung|Institution|Lizenz|Licen[cs]e|Version|DOI|Repositorium|Repository|Notebook-Id|Notebook id|Zielgruppe|Audience|Target group|Voraussetzungen|Prerequisites|Bearbeitungszeit|Time|Working time|Schlagwörter|Keywords|Inhaltliche Quelle|Content source|Source of the content|Lernziele|Learning (goals|objectives)|Zitieren als|Cite as|Kontakt|Contact|Förderung|Funding)$/i;
  var OFFEN = /(…|\.\.\.)\s*\S.*(eintragen|enter|ergänzen|add)\b|eintragen\s*…|Platzhalter|placeholder|\(Studiengang, Semester\)|^Stichwort \d|^Lernziel \d|^Quelle der Inhalte|^Source of the content|^Vorkenntnisse \(|^—$|^-$|^noch nicht veröffentlicht|^not published yet|^wird bei der Veröffentlichung vergeben|^reserved on publication/i;
  function sprachText(e) {          // nur die Wörter der eingestellten Sprache (beide Sprachen stehen im Markup)
    var lg = app.getAttribute('data-nbrw-lang') || 'de', c = e.cloneNode(true);
    [].forEach.call(c.querySelectorAll('[data-nbrw-l]'), function (x) { if (x.getAttribute('data-nbrw-l') !== lg) x.remove(); });
    return (c.textContent || '').replace(/\s+/g, ' ').trim();
  }
  function steckbrief(s) {
    if (s.__sb) return; s.__sb = true;
    var teil = s.querySelector('.l-teil') || s.querySelector('.l-text'); if (!teil) return;
    var kids = [].slice.call(teil.children), rows = [], i, erst = null, offen = [];
    for (i = 0; i < kids.length - 1; i++) {
      var k = kids[i];
      if (k.matches('p.l-lt') && LABEL.test(sprachText(k))) { rows.push([k, kids[i + 1]]); if (!erst) erst = k; i++; }
    }
    if (rows.length < 3) return;
    var box = mk('div', 'l-steckbrief'), dl = mk('dl'); box.appendChild(dl);
    teil.insertBefore(box, erst);
    rows.forEach(function (r) {
      var leer = OFFEN.test(sprachText(r[1])), dt = mk('dt'), dd = mk('dd', leer ? 'l-offen' : '');
      if (leer) offen.push(sprachText(r[0]));
      while (r[0].firstChild) dt.appendChild(r[0].firstChild);
      if (leer) { dd.textContent = L.offenFeld; r[1].remove(); } else dd.appendChild(r[1]);
      dl.appendChild(dt); dl.appendChild(dd); r[0].remove();
    });
    s.setAttribute('data-offen-felder', offen.join(' | '));
  }
  function tocStand() {
    [].forEach.call(app.querySelectorAll('.l-inhalt .l-unter-a[data-ziel]'), function (b) {
      var z = D.getElementById(b.getAttribute('data-ziel')), k = z && (z.classList.contains('l-karte') ? z : z.closest('.l-karte') || (z.nextElementSibling && z.nextElementSibling.classList.contains('l-karte') ? z.nextElementSibling : null));
      if (!k) return; var st = zst(k)[0];
      if (b.getAttribute('data-l-st') !== st) b.setAttribute('data-l-st', st);
      if (!b.querySelector('.l-toc-st')) { var i = mk('span', 'l-toc-st'); i.setAttribute('aria-hidden', 'true'); b.appendChild(i); }
      var t = zst(k)[1] + ': ' + zst(k)[2]; if (b.title !== t) b.title = t;
    });
  }
  function laden() { try { NOT = JSON.parse(W.localStorage.getItem(key) || '{}') || {}; } catch (e) { NOT = {}; } }
  function sichern() { try { W.localStorage.setItem(key, JSON.stringify(NOT)); } catch (e) { } }
  var SEL = '.l-text > .l-lt, .l-text > p, .l-text > .l-formel, .l-text > .l-merk, .l-text > .l-abb, .l-tor > .l-lt, .l-tor > p, .l-tor > .l-formel, .l-tor > .l-merk, .l-tor > .l-abb';
  function stellen(s) { return [].slice.call(s.querySelectorAll(SEL)); }
  function stelleKey(s, e) { return (s.id || 'seite') + ':' + stellen(s).indexOf(e); }
  // der Rand einer Stelle: die vorhandene Randnotiz (Quellen) direkt dahinter, sonst eine neue
  function randVon(e, art) {
    var n = e.nextElementSibling;
    while (n && n.classList.contains('l-rand')) { if (!art || n.classList.contains(art)) return n; n = n.nextElementSibling; }
    var r = mk('div', 'l-rand ' + (art || '')); var vor = e.nextElementSibling;
    while (vor && vor.classList.contains('l-rand')) vor = vor.nextElementSibling;
    e.parentNode.insertBefore(r, vor || null); return r;
  }
  // ---------------------------------------------------------------- Stand der Übungen
  function zst(k) { var st = k.getAttribute('data-st') || 'open'; var code = k.getAttribute('data-nur') === 'code' || !!k.querySelector('.l-code-box');
    return [st, (code ? L.code : L.uebung), st === 'solved' ? L.geloest : /^(wrong|fail)$/.test(st) ? L.falsch : /^skip/.test(st) ? L.ueber : st === 'locked' ? L.zu : code ? L.frei : L.offen]; }
  // Übungen und Programmieraufgaben laufen über die ganze Breite (auch unter dem Rand): ihr Stand steht gesammelt am Rand neben dem
  // Anfang des Kapitels, je Aufgabe eine Zeile (Haken, wenn gelöst); ein Klick springt zur Aufgabe. Die Karte selbst trägt ihre Pille.
  function stand() {
    [].forEach.call(app.querySelectorAll('.l-seite'), function (s) {
      var karten = [].slice.call(s.querySelectorAll('.l-karte')).filter(function (k) { return k.parentNode && k.parentNode.matches('.l-text, .l-tor'); });
      var erst = stellen(s)[0]; if (!karten.length || !erst) return;
      var r = randVon(erst, null), box = r.querySelector('.l-rand-stand-box') || r.insertBefore(mk('div', 'l-rand-stand-box'), r.firstChild);
      if (!box.querySelector('.l-rand-stand-h')) box.appendChild(mk('div', 'l-rand-stand-h', L.aufgaben));
      karten.forEach(function (k, i) {
        var z = zst(k), b = box.querySelectorAll('.l-rand-stand')[i];
        if (!b) { b = box.appendChild(mk('button', 'l-rand-stand')); b.type = 'button'; b.addEventListener('click', function () { k.scrollIntoView({ block: 'start', behavior: 'smooth' }); }); }
        if (b.getAttribute('data-st') !== z[0]) b.setAttribute('data-st', z[0]);
        var txt = z[1] + ': ' + z[2]; if (b.textContent !== txt) { b.innerHTML = ''; b.appendChild(mk('span', 'l-st-ic')).setAttribute('aria-hidden', 'true'); b.appendChild(mk('span', '', txt)); }
      });
    });
  }
  // ---------------------------------------------------------------- Notizen an Stellen
  function notiz(s, e, bearbeiten) {
    var k = stelleKey(s, e), r = randVon(e, null), box = r.querySelector('.l-rand-notiz[data-k="' + k + '"]');
    if (!NOT[k] && !bearbeiten) { if (box) box.remove(); if (!r.children.length) r.remove(); return; }
    if (!box) { box = mk('div', 'l-rand-notiz'); box.setAttribute('data-k', k); r.appendChild(box); r.classList.add('l-rand-eigen'); }
    box.innerHTML = '';
    var kopf = mk('div', 'l-rand-notiz-k'); kopf.appendChild(mk('span', '', L.notiz)); var weg = mk('button', '', L.weg); weg.type = 'button'; kopf.appendChild(weg); box.appendChild(kopf);
    weg.addEventListener('click', function () { delete NOT[k]; sichern(); notiz(s, e, false); });
    if (bearbeiten) {
      var ta = mk('textarea'); ta.value = NOT[k] || ''; ta.placeholder = L.ph; ta.setAttribute('aria-label', L.notiz); box.appendChild(ta);
      ta.addEventListener('input', function () { if (ta.value.trim()) NOT[k] = ta.value; else delete NOT[k]; sichern(); });
      ta.addEventListener('blur', function () { notiz(s, e, false); });
      W.setTimeout(function () { ta.focus(); }, 0);
    } else {
      var t = mk('div', 'l-rand-notiz-t', NOT[k]); t.tabIndex = 0; t.title = L.neu; box.appendChild(t);
      t.addEventListener('click', function () { notiz(s, e, true); });
    }
  }
  function zeigen(ev) {
    var e = ev.target.closest && ev.target.closest(SEL);
    if (e) { ziel = e; var r = e.getBoundingClientRect(); knopf.style.left = (r.right + 6) + 'px'; knopf.style.top = (r.top) + 'px'; knopf.hidden = false; }
    else if (!(ev.target.closest && ev.target.closest('.l-notiz-knopf'))) knopf.hidden = true;
  }
  var n = 0, t = W.setInterval(function () {
    app = D.querySelector('.nbrw.l-app[data-bereit]');
    if (!app) { if (++n > 300) W.clearInterval(t); return; }
    W.clearInterval(t);
    L = T[app.getAttribute('data-nbrw-lang')] || T.de;
    key = 'nbrw.stellen.' + (app.getAttribute('data-nbrw-id') || (app.querySelector('[id^="nbrw-lesen-"]') || {}).id || 'nb');
    laden(); stand(); tocStand();
    var sq = app.querySelector('.l-seite[data-seite=quellen]');
    try { if (sq) steckbrief(sq); } catch (e) { }
    var nv = app.querySelector('.l-inhalt'), tn = 0;
    if (nv) new MutationObserver(function () { W.clearTimeout(tn); tn = W.setTimeout(tocStand, 60); }).observe(nv, { childList: true, subtree: true });
    [].forEach.call(app.querySelectorAll('.l-seite'), function (s) { stellen(s).forEach(function (e) { if (NOT[stelleKey(s, e)]) notiz(s, e, false); }); });
    knopf = mk('button', 'l-notiz-knopf'); knopf.type = 'button'; knopf.hidden = true; knopf.innerHTML = STIFT; knopf.title = L.neu; knopf.setAttribute('aria-label', L.neu);
    knopf.addEventListener('click', function () { if (ziel) notiz(ziel.closest('.l-seite'), ziel, true); knopf.hidden = true; });
    app.appendChild(knopf);
    if (W.matchMedia && W.matchMedia('(hover:hover) and (min-width:761px)').matches) app.addEventListener('mouseover', zeigen);
    var tt = 0;
    new MutationObserver(function (ms) {
      for (var i = 0; i < ms.length; i++) if (ms[i].target.classList && ms[i].target.classList.contains('l-karte')) { W.clearTimeout(tt); tt = W.setTimeout(function () { stand(); tocStand(); }, 100); return; }
    }).observe(app, { subtree: true, attributes: true, attributeFilter: ['data-st'] });
    W.__nbRand = { notiz: function (sel) { var e = app.querySelector(sel); if (e) notiz(e.closest('.l-seite'), e, true); }, stand: stand };
  }, 100);
})();
