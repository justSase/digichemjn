/* Stufe 3 (28.11.2026, Werkstatt N) — „VORSCHLAG MACHEN“ IM LESER: Hover hebt ein Element hervor (Absatz, Formel, Merksatz,
   Abbildung, Übung, Code-Zelle, Kapiteltitel), ein Klick öffnet das Textfeld daneben, Esc bricht ab. Gesendet wird NICHT an den
   Server: der Leser ruft keine Server-API auf (docs/PROTOKOLL-APP-LESER.md). Er gibt den fertigen Vorschlag per postMessage an die
   App (nur an die geprüfte App-Herkunft, nie '*'):
       {digiVorschlag: {bereich: "notebooks", text, element: {ort, selektor, text, baustein, name, bild}}}
   Runde 5 (29.11.2026): baustein = allgemeiner Schlüssel (nb-titel, nb-kapitel, nb-absatz, nb-abbildung, nb-uebung, nb-code,
   nb-formel, nb-gliederung; bausteine.json), name = allgemein, dann konkret („Abbildung: ‚2.1 Punkt, Länge und Winkel‘“).
   Der Stift der App startet die Auswahl ({digiVorschlagStart: true}); einen eigenen Knopf zeigt der Leser in der App nicht.
   und die App schickt ihn an POST /api/vorschlaege (Vertrag: werkstatt/wz/ABGABE/VERTRAG-vorschlag-element.md). Antwort der App:
   {digiVorschlagOk: {id}} oder {digiVorschlagFehler: {grund}}.
   Den Knopf gibt es nur, wenn die App ein Konto meldet ({digiLernen: {…, vorschlag: true}} oder {digiVorschlagAn: true}); ohne
   Konto, außerhalb der App (lesen.html allein, Lab, IDE) bleibt er weg.
   Das Bild: SVG-foreignObject mit den Regeln der Seite → Canvas → PNG, höchstens 300 KB (sonst kleiner gerechnet, sonst ohne Bild).
   Elemente mit data-vorschlag="nein" (und alles darin) sind nicht wählbar. */
(function () {
  var W = window;
  if (W.__nbAuswahl) return;
  var WAEHLBAR = 'p.l-lt,.l-formel,aside.l-merk,figure.l-abb,section.l-karte,.l-editor,h1.l-kap-titel,.l-begriffe,table,ol.l-wichtig>li,.l-anhang p';
  // Runde 5 (29.11.2026, Sase): auch der Titel des Notebooks im Kopf und die Gliederung sind wählbar (eigene Bausteine)
  var WAEHLBAR_EXTRA = '.l-kopf .l-titel-t,nav.l-inhalt';
  // BAUSTEINE — allgemein, dann das Konkrete (Sase 29.11.). Schlüssel und Namen wie in bausteine.json (Werkstatt K, Patch in der
  // Abgabe von N); {kap} Kapitelnummer, {nr} Nummer, {titel} Text. element.baustein = Schlüssel, element.name = fertiger Name.
  var BAUSTEINE = {
    'nb-titel':      { de: 'Notebook-Titel', en: 'Notebook title', aus: { de: 'Notebook-Titel: \u201a{titel}\u2018', en: 'Notebook title: \u201c{titel}\u201d' } },
    'nb-kapitel':    { de: 'Kapitel', en: 'Chapter', aus: { de: 'Kapitel {kap}: \u201a{titel}\u2018', en: 'Chapter {kap}: \u201c{titel}\u201d' } },
    'nb-absatz':     { de: 'Absatz', en: 'Paragraph', aus: { de: 'Absatz in Kapitel {kap}', en: 'Paragraph in chapter {kap}' } },
    'nb-abbildung':  { de: 'Abbildung', en: 'Figure', aus: { de: 'Abbildung: \u201a{nr} {titel}\u2018', en: 'Figure: \u201c{nr} {titel}\u201d' } },
    'nb-uebung':     { de: '\u00dcbung', en: 'Exercise', aus: { de: '\u00dcbung: \u201aKapitel {kap}, \u00dcbung {nr}\u2018', en: 'Exercise: \u201cChapter {kap}, exercise {nr}\u201d' } },
    'nb-code':       { de: 'Programmieraufgabe', en: 'Coding exercise', aus: { de: 'Programmieraufgabe: \u201aKapitel {kap}, Aufgabe {nr}\u2018', en: 'Coding exercise: \u201cChapter {kap}, task {nr}\u201d' } },
    'nb-formel':     { de: 'Formel', en: 'Formula', aus: { de: 'Formel {nr}', en: 'Formula {nr}' } },
    'nb-gliederung': { de: 'Gliederung', en: 'Outline', aus: { de: 'Gliederung', en: 'Outline' } }
  };
  function kurz(t, n) { t = String(t || '').replace(/[\u0000-\u001f\u007f<]/g, ' ').replace(/\s+/g, ' ').trim(); return t.length > n ? t.slice(0, n - 1) + '\u2026' : t; }
  // Schlüssel und Name des Bausteins zu einem wählbaren Element; der Ort außerhalb der Kapitel (Einführung, Fazit, Quellen)
  // heißt mit dem Seitentitel („Absatz in ‚Über dieses Notebook‘“)
  function baustein(e, lang) {
    var de = lang !== 'en', S = e.closest('.l-seite'), seite = S ? S.getAttribute('data-seite') || '' : '';
    var km = /^k(\d+)$/.exec(seite), kap = km ? km[1] : '';
    var stitel = S ? kurz((S.querySelector('h1.l-kap-titel') || {}).textContent, 80) : '';
    var key, v = { kap: kap, nr: '', titel: '' };
    if (e.matches('.l-kopf .l-titel-t')) { key = 'nb-titel'; v.titel = kurz(e.textContent, 80); }
    else if (e.matches('nav.l-inhalt')) key = 'nb-gliederung';
    else if (e.matches('h1.l-kap-titel')) { key = 'nb-kapitel'; v.titel = stitel; }
    else if (e.matches('figure.l-abb')) {
      key = 'nb-abbildung';
      var l = e.getAttribute('aria-labelledby') && e.ownerDocument.getElementById(e.getAttribute('aria-labelledby'));
      v.titel = kurz(l ? l.textContent : '', 80);
      var abbs = S ? [].slice.call(S.querySelectorAll('figure.l-abb')) : [e];
      v.nr = (kap ? kap + '.' : '') + (abbs.indexOf(e) + 1);
    }
    else if (e.matches('.l-editor') || e.matches('section.l-karte.l-code')) {
      key = 'nb-code'; var kc = e.closest('section.l-karte') || e;
      v.nr = String((S ? [].slice.call(S.querySelectorAll('section.l-karte.l-code')) : [kc]).indexOf(kc) + 1);
    }
    else if (e.matches('section.l-karte')) {
      key = 'nb-uebung';
      v.nr = String((S ? [].slice.call(S.querySelectorAll('section.l-karte:not(.l-code)')) : [e]).indexOf(e) + 1);
    }
    else if (e.matches('.l-formel')) { key = 'nb-formel'; v.nr = kurz((e.querySelector('.l-eqnr') || {}).textContent, 12) || (kap ? (de ? 'in Kapitel ' : 'in chapter ') + kap : ''); }
    else key = 'nb-absatz';
    var tpl = BAUSTEINE[key].aus[de ? 'de' : 'en'];
    if (!kap && /\{kap\}/.test(tpl)) {                 // nicht in einem Kapitel: der Seitentitel statt der Nummer
      if (key === 'nb-absatz') tpl = de ? 'Absatz in \u201a{titel}\u2018' : 'Paragraph in \u201c{titel}\u201d';
      else if (key === 'nb-kapitel') tpl = de ? 'Kapitel: \u201a{titel}\u2018' : 'Chapter: \u201c{titel}\u201d';      // allgemein zuerst, auch für Einführung/Fazit/Quellen
      else tpl = tpl.replace(/Kapitel \{kap\}, |Chapter \{kap\}, /, '');
      if (key === 'nb-absatz') v.titel = stitel;
    }
    var name = tpl.replace(/\{(\w+)\}/g, function (m, k) { return v[k] || ''; }).replace(/\s+/g, ' ').replace(/ \u2018/, '\u2018').trim();
    return { key: key, name: kurz(name, 120) };
  }
  var MAX_BILD = 300 * 1024;

  function cssPfad(el, wurzel) {          // ein kurzer, stabiler CSS-Pfad (id, sonst Klasse + :nth-of-type) — höchstens 300 Zeichen
    var teile = [];
    for (var e = el; e && e !== wurzel && e.nodeType === 1 && teile.length < 6; e = e.parentElement) {
      if (e.id && /^[A-Za-z][\w-]*$/.test(e.id)) { teile.unshift('#' + e.id); break; }
      var t = e.tagName.toLowerCase(), k = [].slice.call(e.classList).filter(function (c) { return /^l-[\w-]+$/.test(c) && !/^l-wahl/.test(c); })[0];
      var n = 1; for (var s = e.previousElementSibling; s; s = s.previousElementSibling) if (s.tagName === e.tagName) n++;
      teile.unshift(t + (k ? '.' + k : '') + ':nth-of-type(' + n + ')');
    }
    var p = teile.join(' > ');
    return p.length > 300 ? p.slice(p.length - 300) : p;
  }

  // Schriften der Seite als data:-URLs (ein Bild darf nichts nachladen): nur die lateinischen Teilmengen, einmal je Sitzung
  var SCHRIFT = null;
  function schriften() {
    if (SCHRIFT) return SCHRIFT;
    var jobs = [];
    [].forEach.call(document.styleSheets, function (s) {
      try {
        [].forEach.call(s.cssRules || [], function (x) {
          if (!/^@font-face/i.test(x.cssText) || /latin-ext/.test(x.cssText)) return;
          var m = /url\(["']?([^"')]+)["']?\)/.exec(x.cssText); if (!m || /^data:/.test(m[1])) return;
          var u = new URL(m[1], s.href || location.href).href;
          jobs.push(fetch(u).then(function (r) { return r.ok ? r.blob() : null; }).then(function (b) {
            if (!b) return '';
            return new Promise(function (ok) { var fr = new FileReader(); fr.onload = function () { ok(x.cssText.replace(m[0], 'url(' + fr.result + ')')); }; fr.onerror = function () { ok(''); }; fr.readAsDataURL(b); });
          }).then(null, function () { return ''; }));
        });
      } catch (e) {}
    });
    SCHRIFT = Promise.all(jobs).then(function (a) { return a.join('\n'); });
    return SCHRIFT;
  }
  // Bild des Elements: foreignObject mit den CSS-Regeln und Schriften der Seite (gleiche Herkunft)
  function bildVon(el, cb) {
    schriften().then(function (fonts) { bild2(el, cb, fonts); }, function () { bild2(el, cb, ''); });
  }
  function bild2(el, cb, fonts) {
    try {
      var r = el.getBoundingClientRect(), w = Math.ceil(r.width), h = Math.ceil(Math.max(r.height, el.scrollHeight || 0)) + 4;
      if (!w || !h || w > 4000 || h > 4000) { cb(null); return; }
      var css = fonts || '';
      [].forEach.call(document.styleSheets, function (s) { try { [].forEach.call(s.cssRules || [], function (x) { if (!/^@font-face/i.test(x.cssText)) css += x.cssText + '\n'; }); } catch (e) {} });
      var app = el.closest('.nbrw') || document.body, kl = el.cloneNode(true);
      kl.classList.remove('l-wahl-hover', 'l-wahl-an');
      [].forEach.call(kl.querySelectorAll('.l-wahl-hover,.l-wahl-an,.nbt-ring,.nbt-wert'), function (x) { if (x.classList.contains('nbt-ring') || x.classList.contains('nbt-wert')) x.remove(); else x.classList.remove('l-wahl-hover', 'l-wahl-an'); });
      var stil = getComputedStyle(app), vars = '';
      for (var i = 0; i < stil.length; i++) { var k = stil[i]; if (k.indexOf('--') === 0) vars += k + ':' + stil.getPropertyValue(k) + ';'; }
      var huelle = '<div xmlns="http://www.w3.org/1999/xhtml" class="' + app.className.replace(/"/g, '') + '" data-nbrw-theme="' + (app.getAttribute('data-nbrw-theme') || '') + '" style="' + vars.replace(/"/g, "'") + ';width:' + w + 'px;background:' + stil.getPropertyValue('--grund') + ';padding:0;margin:0">'
        + new XMLSerializer().serializeToString(kl) + '</div>';
      var svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + w + '" height="' + h + '"><foreignObject width="100%" height="100%"><style>' + css.replace(/<\//g, '<\\/') + '</style>' + huelle + '</foreignObject></svg>';
      var img = new Image();
      img.onload = function () {
        var k = Math.min(1, W.devicePixelRatio || 1), versuch = function (s) {
          var c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w * s)); c.height = Math.max(1, Math.round(h * s));
          var g = c.getContext('2d'); g.scale(s, s); g.drawImage(img, 0, 0);
          var u = c.toDataURL('image/png'), bytes = Math.floor((u.length - 22) * 3 / 4);
          return bytes <= MAX_BILD ? u : null;
        };
        try { var u = versuch(k) || versuch(0.75) || versuch(0.5) || versuch(0.35); cb(u); } catch (e) { cb(null); }
      };
      img.onerror = function () { cb(null); };
      img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
    } catch (e) { cb(null); }
  }

  function neu(C) {
    var D = C.D, an = false, aktiv = false, hover = null, wahl = null, panel = null, hinweis = null, knoepfe = [], zurueck = false;
    function waehlbar(t) {
      if (!t || !t.closest || !C.wrap.contains(t)) return null;
      if (t.closest('[data-vorschlag="nein"],.l-wahl-panel,.l-wahl-hinweis')) return null;
      var x = t.closest(WAEHLBAR_EXTRA);
      if (x && C.wrap.contains(x) && !x.closest('[hidden]')) return x;          // Runde 5: Notebook-Titel, Gliederung
      if (t.closest('.l-kopf,.l-unten,.l-schwebe,.l-inhalt')) return null;
      var e = t.closest(WAEHLBAR);
      return e && C.wrap.contains(e) && !e.closest('[hidden]') ? e : null;
    }
    function setHover(e) { if (hover === e) return; if (hover) hover.classList.remove('l-wahl-hover'); hover = e; if (e) e.classList.add('l-wahl-hover'); }
    function ueber(ev) { if (!aktiv || panel) return; setHover(waehlbar(ev.target)); }
    function klick(ev) {
      if (!aktiv) return;
      if (panel && panel.contains(ev.target)) return;
      if (hinweis && hinweis.contains(ev.target)) return;
      var e = waehlbar(ev.target);
      ev.preventDefault(); ev.stopPropagation();
      if (panel) { schliessePanel(); }
      if (!e) return;
      setHover(null);
      if (zurueck) { stelleZurueck(e); return; }     // R28 C: kein eigenes Feld; die Stelle geht mit Bild an das Ideen-Fenster der App
      oeffne(e);
    }
    function taste(ev) { if (aktiv && ev.key === 'Escape') { ev.preventDefault(); abbruch(); } }
    // R28 C (Sase 07.12. 06:48): im Weg „zurück“ meldet ein Abbruch (Esc, „Abbrechen“) der App {digiVorschlagBeendet} — ihr Fenster kommt zurück
    function abbruch() { var z = zurueck; ende(); if (z) C.anApp({ digiVorschlagBeendet: true }); }
    function stelleZurueck(e) {
      wahl = e; e.classList.add('l-wahl-an');
      var ort = C.ort(e), text = C.txt(e).replace(/[\u0000-\u001f\u007f<]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 500);
      var bs = baustein(e, C.lang ? C.lang() : 'de');
      var st = { ort: ort.slice(0, 300), selektor: cssPfad(e, C.wrap).replace(/[<]/g, ''), text: text, baustein: bs.key, name: bs.name, output: 'Notebook (Leser)' };
      var fertig = false, schick = function (bild) { if (fertig) return; fertig = true; if (bild && bild.indexOf('data:image/png;base64,') === 0) st.bild = bild;
        C.anApp({ digiVorschlagStelle: st }); ende(); };
      W.setTimeout(function () { schick(null); }, 6000);      // ohne Bild, wenn das Bild nicht fertig wird
      bildVon(e, schick);
    }
    function start(opt) {
      if (!an || aktiv) return;
      aktiv = true; C.wrap.setAttribute('data-auswahl', '1'); zurueck = !!(opt && opt.zurueck);
      markiere();
      // Runde 6 (29.11.2026): der Hinweis steht IM KOPF des Lesers (statt unten schwebend über dem Text), kurz und in einer Zeile;
      // kommt der Start von der App mit {hinweis: false}, zeigt die App ihren eigenen und der Leser keinen (nicht doppelt)
      if (!opt || opt.hinweis !== false) {
        hinweis = C.mk('div', 'l-wahl-hinweis'); hinweis.setAttribute('role', 'status'); hinweis.setAttribute('data-vorschlag', 'nein');
        hinweis.appendChild(C.mk('span', 'l-wahl-hinweis-t', C.w('vorschlagHinweis')));
        hinweis.appendChild(C.btn('l-link', C.esc(C.w('abbrechen')), function () { abbruch(); }));
        var kopf = C.wrap.querySelector('.l-kopf');
        (kopf || C.wrap).appendChild(hinweis);
      }
      D.addEventListener('pointerover', ueber, true); D.addEventListener('click', klick, true); D.addEventListener('keydown', taste, true);
      knoepfe.forEach(function (b) { b.setAttribute('aria-pressed', 'true'); });
      // Runde 5: kommt der Start vom Stift der App, liegt die Tastatur noch in der App — der Hinweis (sonst das Lesefenster) nimmt sie,
      // damit Esc wirkt
      try {
        var ab = hinweis && hinweis.querySelector('button');
        if (ab) ab.focus({ preventScroll: true, focusVisible: false });     // Fokus für Esc, ohne Fokusrahmen (keine Tastaturbedienung)
        else { if (!C.wrap.hasAttribute('tabindex')) C.wrap.setAttribute('tabindex', '-1'); C.wrap.focus({ preventScroll: true }); }
      } catch (e) {}
    }
    // Runde 5: jedes wählbare Element trägt data-baustein (der Schlüssel aus BAUSTEINE), solange die Auswahl läuft und danach
    function markiere() {
      var lang = C.lang ? C.lang() : 'de';
      [].forEach.call(C.wrap.querySelectorAll(WAEHLBAR + ',' + WAEHLBAR_EXTRA), function (e) {
        if (waehlbar(e) !== e) return;
        var k = baustein(e, lang).key; if (e.getAttribute('data-baustein') !== k) e.setAttribute('data-baustein', k);
      });
    }
    function ende() {
      aktiv = false; zurueck = false; C.wrap.removeAttribute('data-auswahl'); setHover(null); schliessePanel();
      if (hinweis) { hinweis.remove(); hinweis = null; }
      D.removeEventListener('pointerover', ueber, true); D.removeEventListener('click', klick, true); D.removeEventListener('keydown', taste, true);
      knoepfe.forEach(function (b) { b.setAttribute('aria-pressed', 'false'); });
    }
    function schliessePanel() { if (wahl) wahl.classList.remove('l-wahl-an'); wahl = null; if (panel) { panel.remove(); panel = null; } if (hinweis) hinweis.hidden = false; }
    function oeffne(e) {
      wahl = e; e.classList.add('l-wahl-an');
      if (hinweis) hinweis.hidden = true;      // Runde 5: solange das Feld offen ist, kein Hinweis
      // Runde 6 (29.11.2026): das Feld wie im Katalog (Werkstatt K): Kopf „Vorschlag machen“, darunter nur der Typ der Stelle
      // („Absatz“, „Abbildung“, „Übung“ …; die Stelle selbst ist gold markiert), Platzhalter „Was soll sich hier ändern?“,
      // Knöpfe rechts: Abbrechen, dann Senden
      var lang = C.lang ? C.lang() : 'de', typ = BAUSTEINE[baustein(e, lang).key][lang === 'en' ? 'en' : 'de'];
      panel = C.mk('div', 'l-wahl-panel'); panel.setAttribute('role', 'dialog'); panel.setAttribute('data-vorschlag', 'nein');
      var id = 'l-wahl-t-' + C.ID, kid = id + '-k', kopf = C.mk('b', 'l-wahl-kopf', C.w('vorschlag')); kopf.id = kid;
      panel.setAttribute('aria-labelledby', kid);
      var ty = C.mk('span', 'l-wahl-typ', typ);
      var ta = C.mk('textarea', 'l-wahl-text'); ta.id = id; ta.rows = 4; ta.maxLength = 2000; ta.placeholder = C.w('vorschlagFrage');
      ta.setAttribute('aria-label', C.w('vorschlagFrage'));
      var fm = C.mk('p', 'l-wahl-fm'); fm.setAttribute('role', 'status'); fm.hidden = true;
      var ak = C.mk('div', 'l-aktionen l-wahl-reihe');
      var senden = C.btn('l-knopf l-haupt', C.esc(C.w('senden')), function () { schicke(ta, fm, senden); });
      ak.appendChild(C.btn('l-knopf l-leise', C.esc(C.w('abbrechen')), function () { ende(); })); ak.appendChild(senden);
      panel.appendChild(kopf); panel.appendChild(ty); panel.appendChild(ta); panel.appendChild(fm); panel.appendChild(ak);
      // daneben: unter dem Element, in der Breite der Lesespalte (am Handy unten fest, per CSS)
      e.parentNode.insertBefore(panel, e.nextSibling);
      try { ta.focus({ preventScroll: true }); } catch (x) {}
      W.requestAnimationFrame(function () { var r = panel.getBoundingClientRect(); if (r.bottom > (W.innerHeight || 0)) panel.scrollIntoView({ block: 'nearest' }); });
    }
    function schicke(ta, fm, sb) {
      var t = String(ta.value || '').trim();
      if (!t) { fm.hidden = false; fm.className = 'l-wahl-fm l-no'; fm.textContent = C.w('vorschlagLeer'); ta.focus(); return; }
      var e = wahl; if (!e) return;
      sb.disabled = true;
      var ort = C.ort(e), text = C.txt(e).replace(/[\u0000-\u001f\u007f<]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 500);
      var bs = baustein(e, C.lang ? C.lang() : 'de');
      var el = { ort: ort.slice(0, 300), selektor: cssPfad(e, C.wrap).replace(/[<]/g, ''), text: text, baustein: bs.key, name: bs.name };
      bildVon(e, function (bild) {
        if (bild && bild.indexOf('data:image/png;base64,') === 0) el.bild = bild;
        var msg = { bereich: 'notebooks', baustein: ('leser:' + C.ID + ':' + (ort.split('/').pop() || '')).slice(0, 80), text: t.slice(0, 2000), element: el };
        C.letzter = msg;
        C.anApp({ digiVorschlag: msg });
        fm.hidden = false; fm.className = 'l-wahl-fm l-ok'; fm.textContent = C.w('vorschlagDanke');
        W.setTimeout(function () { if (fm.isConnected) ende(); }, 1600);
      });
    }
    function knopf(cls, html, title) {
      knoepfe = knoepfe.filter(function (x) { return x.isConnected; });
      var b = C.btn(cls, html, function () { if (aktiv) ende(); else start(); }, title);
      b.setAttribute('aria-pressed', 'false'); b.hidden = !an; b.setAttribute('data-vorschlag', 'nein');
      knoepfe.push(b); return b;
    }
    return {
      knopf: knopf,
      setze: function (x) { an = !!x; knoepfe.forEach(function (b) { b.hidden = !an; }); if (!an) ende(); },
      an: function () { return an; }, aktiv: function () { return aktiv; }, zurueck: function () { return aktiv && zurueck; }, start: start, ende: ende,
      antwort: function (ok, grund) { if (!panel) return; var fm = panel.querySelector('.l-wahl-fm'); if (!fm) return; fm.hidden = false; fm.className = 'l-wahl-fm ' + (ok ? 'l-ok' : 'l-no'); fm.textContent = ok ? C.w('vorschlagDanke') : C.w('vorschlagFehler') + (grund ? ' (' + String(grund).slice(0, 80) + ')' : ''); },
      bildVon: bildVon, cssPfad: cssPfad, markiere: markiere, hinweisEl: function () { return aktiv && hinweis ? hinweis : null; }, baustein: function (e) { return baustein(e, C.lang ? C.lang() : 'de'); }, waehlbar: waehlbar
    };
  }
  W.__nbAuswahl = { neu: neu, BAUSTEINE: BAUSTEINE, WAEHLBAR: WAEHLBAR, WAEHLBAR_EXTRA: WAEHLBAR_EXTRA };
})();
