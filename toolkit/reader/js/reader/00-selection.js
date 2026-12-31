/* Stufe 3 (28.11.2026, Werkstatt N) — „VORSCHLAG MACHEN“ IN THE READER: hover highlights an element (paragraph, formula, key point,
   figure, exercise, code cell, chapter title), a click opens the text field beside it, Esc cancels. It is NOT sent to the
   server: the reader calls no server API (docs/PROTOKOLL-APP-LESER.md). It hands the finished suggestion by postMessage to the
   app (only to the checked app origin, never '*'):
       {digiVorschlag: {bereich: "notebooks", text, element: {ort, selektor, text, baustein, name, bild}}}
   Runde 5 (29.11.2026): baustein = general key (nb-titel, nb-kapitel, nb-absatz, nb-abbildung, nb-uebung, nb-code,
   nb-formel, nb-gliederung; bausteine.json), name = general, then specific („Abbildung: ‚2.1 Punkt, Länge und Winkel‘“).
   The app's pen starts the selection ({digiVorschlagStart: true}); the reader shows no button of its own in the app,
   and the app sends the suggestion to POST /api/vorschlaege (contract: werkstatt/wz/ABGABE/VERTRAG-vorschlag-element.md). Answer of the app:
   {digiVorschlagOk: {id}} or {digiVorschlagFehler: {grund}}.
   The button exists only when the app reports an account ({digiLernen: {…, vorschlag: true}} or {digiVorschlagAn: true}); without
   an account, outside the app (lesen.html alone, Lab, IDE) it stays away.
   The picture: SVG foreignObject with the page's rules → canvas → PNG, at most 300 KB (else scaled down, else without picture).
   Elements with data-vorschlag="nein" (and everything inside) cannot be chosen. */
(function () {
  var W = window;
  if (W.__nbAuswahl) return;
  var SELECTABLE = 'p.l-lt,.l-formel,aside.l-merk,figure.l-abb,section.l-karte,.l-editor,h1.l-kap-titel,.l-begriffe,table,ol.l-wichtig>li,.l-anhang p';
  // Runde 5 (29.11.2026, Sase): the notebook title in the header and the outline can be chosen too (elements of their own)
  var SELECTABLE_EXTRA = '.l-kopf .l-titel-t,nav.l-inhalt';
  // ELEMENTS — general, then the specific (Sase 29.11.). Keys and names as in bausteine.json (Werkstatt K, patch in the
  // delivery of N); {kap} chapter number, {nr} number, {titel} text. element.baustein = key, element.name = finished name.
  var ELEMENTS = {
    'nb-titel':      { de: 'Notebook-Titel', en: 'Notebook title', aus: { de: 'Notebook-Titel: \u201a{titel}\u2018', en: 'Notebook title: \u201c{titel}\u201d' } },
    'nb-kapitel':    { de: 'Kapitel', en: 'Chapter', aus: { de: 'Kapitel {kap}: \u201a{titel}\u2018', en: 'Chapter {kap}: \u201c{titel}\u201d' } },
    'nb-absatz':     { de: 'Absatz', en: 'Paragraph', aus: { de: 'Absatz in Kapitel {kap}', en: 'Paragraph in chapter {kap}' } },
    'nb-abbildung':  { de: 'Abbildung', en: 'Figure', aus: { de: 'Abbildung: \u201a{nr} {titel}\u2018', en: 'Figure: \u201c{nr} {titel}\u201d' } },
    'nb-uebung':     { de: '\u00dcbung', en: 'Exercise', aus: { de: '\u00dcbung: \u201aKapitel {kap}, \u00dcbung {nr}\u2018', en: 'Exercise: \u201cChapter {kap}, exercise {nr}\u201d' } },
    'nb-code':       { de: 'Programmieraufgabe', en: 'Coding exercise', aus: { de: 'Programmieraufgabe: \u201aKapitel {kap}, Aufgabe {nr}\u2018', en: 'Coding exercise: \u201cChapter {kap}, task {nr}\u201d' } },
    'nb-formel':     { de: 'Formel', en: 'Formula', aus: { de: 'Formel {nr}', en: 'Formula {nr}' } },
    'nb-gliederung': { de: 'Gliederung', en: 'Outline', aus: { de: 'Gliederung', en: 'Outline' } }
  };
  function short(t, n) { t = String(t || '').replace(/[\u0000-\u001f\u007f<]/g, ' ').replace(/\s+/g, ' ').trim(); return t.length > n ? t.slice(0, n - 1) + '\u2026' : t; }
  // key and name of the element for a choosable node; places outside the chapters (introduction, conclusion, sources)
  // are named with the page title („Absatz in ‚Über dieses Notebook‘“)
  function elementOf(e, lang) {
    var de = lang !== 'en', S = e.closest('.l-seite'), page = S ? S.getAttribute('data-seite') || '' : '';
    var km = /^k(\d+)$/.exec(page), chapter = km ? km[1] : '';
    var shortTitle = S ? short((S.querySelector('h1.l-kap-titel') || {}).textContent, 80) : '';
    var key, v = { kap: chapter, nr: '', titel: '' };
    if (e.matches('.l-kopf .l-titel-t')) { key = 'nb-titel'; v.titel = short(e.textContent, 80); }
    else if (e.matches('nav.l-inhalt')) key = 'nb-gliederung';
    else if (e.matches('h1.l-kap-titel')) { key = 'nb-kapitel'; v.titel = shortTitle; }
    else if (e.matches('figure.l-abb')) {
      key = 'nb-abbildung';
      var l = e.getAttribute('aria-labelledby') && e.ownerDocument.getElementById(e.getAttribute('aria-labelledby'));
      v.titel = short(l ? l.textContent : '', 80);
      var figures = S ? [].slice.call(S.querySelectorAll('figure.l-abb')) : [e];
      v.nr = (chapter ? chapter + '.' : '') + (figures.indexOf(e) + 1);
    }
    else if (e.matches('.l-editor') || e.matches('section.l-karte.l-code')) {
      key = 'nb-code'; var kc = e.closest('section.l-karte') || e;
      v.nr = String((S ? [].slice.call(S.querySelectorAll('section.l-karte.l-code')) : [kc]).indexOf(kc) + 1);
    }
    else if (e.matches('section.l-karte')) {
      key = 'nb-uebung';
      v.nr = String((S ? [].slice.call(S.querySelectorAll('section.l-karte:not(.l-code)')) : [e]).indexOf(e) + 1);
    }
    else if (e.matches('.l-formel')) { key = 'nb-formel'; v.nr = short((e.querySelector('.l-eqnr') || {}).textContent, 12) || (chapter ? (de ? 'in Kapitel ' : 'in chapter ') + chapter : ''); }
    else key = 'nb-absatz';
    var tpl = ELEMENTS[key].aus[de ? 'de' : 'en'];
    if (!chapter && /\{kap\}/.test(tpl)) {                 // not in a chapter: the page title instead of the number
      if (key === 'nb-absatz') tpl = de ? 'Absatz in \u201a{titel}\u2018' : 'Paragraph in \u201c{titel}\u201d';
      else if (key === 'nb-kapitel') tpl = de ? 'Kapitel: \u201a{titel}\u2018' : 'Chapter: \u201c{titel}\u201d';      // general first, also for introduction/conclusion/sources
      else tpl = tpl.replace(/Kapitel \{kap\}, |Chapter \{kap\}, /, '');
      if (key === 'nb-absatz') v.titel = shortTitle;
    }
    var name = tpl.replace(/\{(\w+)\}/g, function (m, k) { return v[k] || ''; }).replace(/\s+/g, ' ').replace(/ \u2018/, '\u2018').trim();
    return { key: key, name: short(name, 120) };
  }
  var MAX_IMAGE = 300 * 1024;

  function cssPath(el, root) {          // a short, stable CSS path (id, else class + :nth-of-type) — at most 300 characters
    var parts = [];
    for (var e = el; e && e !== root && e.nodeType === 1 && parts.length < 6; e = e.parentElement) {
      if (e.id && /^[A-Za-z][\w-]*$/.test(e.id)) { parts.unshift('#' + e.id); break; }
      var t = e.tagName.toLowerCase(), k = [].slice.call(e.classList).filter(function (c) { return /^l-[\w-]+$/.test(c) && !/^l-wahl/.test(c); })[0];
      var n = 1; for (var s = e.previousElementSibling; s; s = s.previousElementSibling) if (s.tagName === e.tagName) n++;
      parts.unshift(t + (k ? '.' + k : '') + ':nth-of-type(' + n + ')');
    }
    var p = parts.join(' > ');
    return p.length > 300 ? p.slice(p.length - 300) : p;
  }

  // the page's fonts as data: URLs (a picture may load nothing): only the Latin subsets, once per session
  var FONT = null;
  function fontFaces() {
    if (FONT) return FONT;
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
    FONT = Promise.all(jobs).then(function (a) { return a.join('\n'); });
    return FONT;
  }
  // picture of the element: foreignObject with the page's CSS rules and fonts (same origin)
  function imageOf(el, cb) {
    fontFaces().then(function (fonts) { bild2(el, cb, fonts); }, function () { bild2(el, cb, ''); });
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
      var style = getComputedStyle(app), vars = '';
      for (var i = 0; i < style.length; i++) { var k = style[i]; if (k.indexOf('--') === 0) vars += k + ':' + style.getPropertyValue(k) + ';'; }
      var hull = '<div xmlns="http://www.w3.org/1999/xhtml" class="' + app.className.replace(/"/g, '') + '" data-nbrw-theme="' + (app.getAttribute('data-nbrw-theme') || '') + '" style="' + vars.replace(/"/g, "'") + ';width:' + w + 'px;background:' + style.getPropertyValue('--grund') + ';padding:0;margin:0">'
        + new XMLSerializer().serializeToString(kl) + '</div>';
      var svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + w + '" height="' + h + '"><foreignObject width="100%" height="100%"><style>' + css.replace(/<\//g, '<\\/') + '</style>' + hull + '</foreignObject></svg>';
      var img = new Image();
      img.onload = function () {
        var k = Math.min(1, W.devicePixelRatio || 1), attempt = function (s) {
          var c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w * s)); c.height = Math.max(1, Math.round(h * s));
          var g = c.getContext('2d'); g.scale(s, s); g.drawImage(img, 0, 0);
          var u = c.toDataURL('image/png'), bytes = Math.floor((u.length - 22) * 3 / 4);
          return bytes <= MAX_IMAGE ? u : null;
        };
        try { var u = attempt(k) || attempt(0.75) || attempt(0.5) || attempt(0.35); cb(u); } catch (e) { cb(null); }
      };
      img.onerror = function () { cb(null); };
      img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
    } catch (e) { cb(null); }
  }

  function create(C) {
    var D = C.D, isOn = false, active = false, hover = null, choice = null, panel = null, hint = null, buttons = [], back = false;
    function selectable(t) {
      if (!t || !t.closest || !C.wrap.contains(t)) return null;
      if (t.closest('[data-vorschlag="nein"],.l-wahl-panel,.l-wahl-hinweis')) return null;
      var x = t.closest(SELECTABLE_EXTRA);
      if (x && C.wrap.contains(x) && !x.closest('[hidden]')) return x;          // Runde 5: notebook title, outline
      if (t.closest('.l-kopf,.l-unten,.l-schwebe,.l-inhalt')) return null;
      var e = t.closest(SELECTABLE);
      return e && C.wrap.contains(e) && !e.closest('[hidden]') ? e : null;
    }
    function setHover(e) { if (hover === e) return; if (hover) hover.classList.remove('l-wahl-hover'); hover = e; if (e) e.classList.add('l-wahl-hover'); }
    function ueber(ev) { if (!active || panel) return; setHover(selectable(ev.target)); }
    function click(ev) {
      if (!active) return;
      if (panel && panel.contains(ev.target)) return;
      if (hint && hint.contains(ev.target)) return;
      var e = selectable(ev.target);
      ev.preventDefault(); ev.stopPropagation();
      if (panel) { closePanel(); }
      if (!e) return;
      setHover(null);
      if (back) { restore(e); return; }     // R28 C: no field of its own; the place goes with its picture to the app's idea window
      open(e);
    }
    function keyHandler(ev) { if (active && ev.key === 'Escape') { ev.preventDefault(); cancel(); } }
    // R28 C (Sase 07.12. 06:48): on the way „zurück“ a cancel (Esc, „Abbrechen“) reports {digiVorschlagBeendet} to the app — its window comes back
    function cancel() { var z = back; end(); if (z) C.anApp({ digiVorschlagBeendet: true }); }
    function restore(e) {
      choice = e; e.classList.add('l-wahl-an');
      var place = C.ort(e), text = C.txt(e).replace(/[\u0000-\u001f\u007f<]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 500);
      var bs = elementOf(e, C.lang ? C.lang() : 'de');
      var st = { ort: place.slice(0, 300), selektor: cssPath(e, C.wrap).replace(/[<]/g, ''), text: text, baustein: bs.key, name: bs.name, output: 'Notebook (Leser)' };
      var done = false, send = function (image) { if (done) return; done = true; if (image && image.indexOf('data:image/png;base64,') === 0) st.bild = image;
        C.anApp({ digiVorschlagStelle: st }); end(); };
      W.setTimeout(function () { send(null); }, 6000);      // without picture when the picture is not ready
      imageOf(e, send);
    }
    function start(opt) {
      if (!isOn || active) return;
      active = true; C.wrap.setAttribute('data-auswahl', '1'); back = !!(opt && opt.zurueck);
      mark();
      // Runde 6 (29.11.2026): the hint stands IN THE READER'S HEADER (instead of floating at the bottom over the text), short and on one line;
      // when the app starts with {hinweis: false}, the app shows its own hint and the reader none (not twice)
      if (!opt || opt.hinweis !== false) {
        hint = C.mk('div', 'l-wahl-hinweis'); hint.setAttribute('role', 'status'); hint.setAttribute('data-vorschlag', 'nein');
        hint.appendChild(C.mk('span', 'l-wahl-hinweis-t', C.w('vorschlagHinweis')));
        hint.appendChild(C.btn('l-link', C.esc(C.w('abbrechen')), function () { cancel(); }));
        var header = C.wrap.querySelector('.l-kopf');
        (header || C.wrap).appendChild(hint);
      }
      D.addEventListener('pointerover', ueber, true); D.addEventListener('click', click, true); D.addEventListener('keydown', keyHandler, true);
      buttons.forEach(function (b) { b.setAttribute('aria-pressed', 'true'); });
      // Runde 5: when the start comes from the app's pen, the keyboard focus is still in the app — the hint (else the reading window) takes it,
      // so that Esc works
      try {
        var ab = hint && hint.querySelector('button');
        if (ab) ab.focus({ preventScroll: true, focusVisible: false });     // focus for Esc, without focus ring (no keyboard operation)
        else { if (!C.wrap.hasAttribute('tabindex')) C.wrap.setAttribute('tabindex', '-1'); C.wrap.focus({ preventScroll: true }); }
      } catch (e) {}
    }
    // Runde 5: every choosable element carries data-baustein (the key from ELEMENTS) while the selection runs and afterwards
    function mark() {
      var lang = C.lang ? C.lang() : 'de';
      [].forEach.call(C.wrap.querySelectorAll(SELECTABLE + ',' + SELECTABLE_EXTRA), function (e) {
        if (selectable(e) !== e) return;
        var k = elementOf(e, lang).key; if (e.getAttribute('data-baustein') !== k) e.setAttribute('data-baustein', k);
      });
    }
    function end() {
      active = false; back = false; C.wrap.removeAttribute('data-auswahl'); setHover(null); closePanel();
      if (hint) { hint.remove(); hint = null; }
      D.removeEventListener('pointerover', ueber, true); D.removeEventListener('click', click, true); D.removeEventListener('keydown', keyHandler, true);
      buttons.forEach(function (b) { b.setAttribute('aria-pressed', 'false'); });
    }
    function closePanel() { if (choice) choice.classList.remove('l-wahl-an'); choice = null; if (panel) { panel.remove(); panel = null; } if (hint) hint.hidden = false; }
    function open(e) {
      choice = e; e.classList.add('l-wahl-an');
      if (hint) hint.hidden = true;      // Runde 5: no hint while the field is open
      // Runde 6 (29.11.2026): the field as in the catalogue (Werkstatt K): header „Vorschlag machen“, below it only the type of the place
      // („Absatz“, „Abbildung“, „Übung“ …; the place itself is marked gold), placeholder „Was soll sich hier ändern?“,
      // buttons on the right: cancel, then send
      var lang = C.lang ? C.lang() : 'de', type = ELEMENTS[elementOf(e, lang).key][lang === 'en' ? 'en' : 'de'];
      panel = C.mk('div', 'l-wahl-panel'); panel.setAttribute('role', 'dialog'); panel.setAttribute('data-vorschlag', 'nein');
      var id = 'l-wahl-t-' + C.ID, kid = id + '-k', header = C.mk('b', 'l-wahl-kopf', C.w('vorschlag')); header.id = kid;
      panel.setAttribute('aria-labelledby', kid);
      var ty = C.mk('span', 'l-wahl-typ', type);
      var ta = C.mk('textarea', 'l-wahl-text'); ta.id = id; ta.rows = 4; ta.maxLength = 2000; ta.placeholder = C.w('vorschlagFrage');
      ta.setAttribute('aria-label', C.w('vorschlagFrage'));
      var fm = C.mk('p', 'l-wahl-fm'); fm.setAttribute('role', 'status'); fm.hidden = true;
      var ak = C.mk('div', 'l-aktionen l-wahl-reihe');
      var sendButton = C.btn('l-knopf l-haupt', C.esc(C.w('senden')), function () { sendNow(ta, fm, sendButton); });
      ak.appendChild(C.btn('l-knopf l-leise', C.esc(C.w('abbrechen')), function () { end(); })); ak.appendChild(sendButton);
      panel.appendChild(header); panel.appendChild(ty); panel.appendChild(ta); panel.appendChild(fm); panel.appendChild(ak);
      // beside it: below the element, in the width of the reading column (on the phone fixed at the bottom, by CSS)
      e.parentNode.insertBefore(panel, e.nextSibling);
      try { ta.focus({ preventScroll: true }); } catch (x) {}
      W.requestAnimationFrame(function () { var r = panel.getBoundingClientRect(); if (r.bottom > (W.innerHeight || 0)) panel.scrollIntoView({ block: 'nearest' }); });
    }
    function sendNow(ta, fm, sb) {
      var t = String(ta.value || '').trim();
      if (!t) { fm.hidden = false; fm.className = 'l-wahl-fm l-no'; fm.textContent = C.w('vorschlagLeer'); ta.focus(); return; }
      var e = choice; if (!e) return;
      sb.disabled = true;
      var place = C.ort(e), text = C.txt(e).replace(/[\u0000-\u001f\u007f<]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 500);
      var bs = elementOf(e, C.lang ? C.lang() : 'de');
      var el = { ort: place.slice(0, 300), selektor: cssPath(e, C.wrap).replace(/[<]/g, ''), text: text, baustein: bs.key, name: bs.name };
      imageOf(e, function (image) {
        if (image && image.indexOf('data:image/png;base64,') === 0) el.bild = image;
        var msg = { bereich: 'notebooks', baustein: ('leser:' + C.ID + ':' + (place.split('/').pop() || '')).slice(0, 80), text: t.slice(0, 2000), element: el };
        C.letzter = msg;
        C.anApp({ digiVorschlag: msg });
        fm.hidden = false; fm.className = 'l-wahl-fm l-ok'; fm.textContent = C.w('vorschlagDanke');
        W.setTimeout(function () { if (fm.isConnected) end(); }, 1600);
      });
    }
    function button(cls, html, title) {
      buttons = buttons.filter(function (x) { return x.isConnected; });
      var b = C.btn(cls, html, function () { if (active) end(); else start(); }, title);
      b.setAttribute('aria-pressed', 'false'); b.hidden = !isOn; b.setAttribute('data-vorschlag', 'nein');
      buttons.push(b); return b;
    }
    return {
      knopf: button,
      setze: function (x) { isOn = !!x; buttons.forEach(function (b) { b.hidden = !isOn; }); if (!isOn) end(); },
      an: function () { return isOn; }, aktiv: function () { return active; }, zurueck: function () { return active && back; }, start: start, ende: end,
      antwort: function (ok, reason) { if (!panel) return; var fm = panel.querySelector('.l-wahl-fm'); if (!fm) return; fm.hidden = false; fm.className = 'l-wahl-fm ' + (ok ? 'l-ok' : 'l-no'); fm.textContent = ok ? C.w('vorschlagDanke') : C.w('vorschlagFehler') + (reason ? ' (' + String(reason).slice(0, 80) + ')' : ''); },
      bildVon: imageOf, cssPfad: cssPath, markiere: mark, hinweisEl: function () { return active && hint ? hint : null; }, baustein: function (e) { return elementOf(e, C.lang ? C.lang() : 'de'); }, waehlbar: selectable
    };
  }
  W.__nbAuswahl = { neu: create, BAUSTEINE: ELEMENTS, WAEHLBAR: SELECTABLE, WAEHLBAR_EXTRA: SELECTABLE_EXTRA };
})();
