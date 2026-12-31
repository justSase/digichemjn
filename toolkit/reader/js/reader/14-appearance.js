  // ---------------------------------------------------------------- appearance, font, language
  // 29.11.2026 (Sase 04:48): LIGHT AND DARK ALWAYS FOLLOW THE ENVIRONMENT; the reader has no switch of its own any more (the line
  // „Erscheinung“ in the Aa window is gone, the reader no longer writes digi.thema and sends the app no {digiThema}).
  // In the app (lesen.html) it follows the app's switch: {digiThema} by message, digiLernen.thema, else the app's digi.thema
  // (same origin, event storage/digi-thema). Otherwise the environment: nbUmgebung().
  var TK = 'digi.thema', themeFromApp = '';
  function themeStored() { if (!HULL) return ''; var v = gload(TK, ''); return v === 'dark' || v === 'light' ? v : ''; }
  // >>> umgebung — 29.11.2026 (Sase 04:48): LIGHT AND DARK ALWAYS FOLLOW THE ENVIRONMENT, the notebook has no switch
  // of its own. tests/regress/kein_schalter.py cuts this block out and tests it on mock pages (T2, T3).
  // Order: (1) JupyterLab, JupyterLite, Notebook 7:
  // body[data-jp-theme-light]; (2) VS Code: body.vscode-dark/-light/-high-contrast(-light), else the colour
  // --vscode-editor-background; (3) Colab: html[theme=dark|light], else the colour --colab-primary-surface-color
  // (Colab not really measured); (4) prefers-color-scheme. The own document is read first, then the parent page's
  // (where the browser allows it: output iframes in JupyterLab).
  function nbUmgebung(W) {
    var docs = [W.document], i, b, a, c, h;
    try { if (W.parent && W.parent !== W && W.parent.document) docs.push(W.parent.document); } catch (e) {}
    function lightDark(d, name) {
      var v = '', m, x;
      try { v = W.getComputedStyle(d.documentElement).getPropertyValue(name).trim(); } catch (e) {}
      m = /^#([0-9a-f]{6})$/i.exec(v) || /^#([0-9a-f]{3})$/i.exec(v);
      if (!m) return '';
      x = m[1].length === 3 ? m[1].replace(/./g, '$&$&') : m[1];
      return 0.2126 * parseInt(x.slice(0, 2), 16) + 0.7152 * parseInt(x.slice(2, 4), 16) + 0.0722 * parseInt(x.slice(4, 6), 16) < 128 ? 'dark' : 'light';
    }
    for (i = 0; i < docs.length; i++) {
      b = docs[i].body; a = b && b.getAttribute('data-jp-theme-light');
      if (a === 'true') return 'light';
      if (a === 'false') return 'dark';
    }
    for (i = 0; i < docs.length; i++) {
      c = (docs[i].body && docs[i].body.className) || '';
      if (typeof c !== 'string') c = '';
      if (/\bvscode-(high-contrast-light|light)\b/.test(c)) return 'light';
      if (/\bvscode-(dark|high-contrast)\b/.test(c)) return 'dark';
      h = lightDark(docs[i], '--vscode-editor-background'); if (h) return h;
    }
    for (i = 0; i < docs.length; i++) {
      h = docs[i].documentElement.getAttribute('theme');
      if (h === 'dark' || h === 'light') return h;
      h = lightDark(docs[i], '--colab-primary-surface-color'); if (h) return h;
    }
    try { return W.matchMedia && W.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'; } catch (e) { return 'light'; }
  }
  // <<< umgebung
  function hostTheme() {     // only for data-nbrw-host now (no stylesheet rule reads it since 15-reader.css went)
    var c = (D.body && D.body.className) || '';
    if (/\bvscode-/.test(c)) return 'vscode';
    try { return W.getComputedStyle(D.documentElement).getPropertyValue('--vscode-editor-background').trim() ? 'vscode' : ''; } catch (e) { return ''; }
  }
  function themeNow() { return themeFromApp || themeStored() || nbUmgebung(W); }     // the app (message, then its digi.thema), else the environment
  function paint() {
    var t = themeNow(), old = wrap.getAttribute('data-nbrw-theme');
    if (old === t) return;
    wrap.setAttribute('data-nbrw-theme', t);
    if (hostTheme()) wrap.setAttribute('data-nbrw-host', 'vscode'); else wrap.removeAttribute('data-nbrw-host');
    if (HULL) D.documentElement.setAttribute('data-theme', t);
    if (old && old !== t) { W.clearTimeout(figureTimer); figureTimer = W.setTimeout(function () { FIGURES.forEach(function (A) { if (A.svg) { A.w0 = 0; } }); fitAllFigures(); }, 30); }
  }
  function setLang(x, remember) {
    if (x !== 'de' && x !== 'en') return;
    if (HULL && remember && x !== docLang) {
      // lesen.html: load the version of the language (formulas, numbers and the kernel's feedback exist only in it)
      save('lang', x); save('ort', JSON.stringify(ORT || {}));
      try { var u = new W.URL(W.location.href); u.searchParams.set('lang', x); W.location.replace(u.href); return; } catch (e) {}
    }
    pageLang = x; isGerman = x === 'de'; if (remember) save('lang', x);
    wrap.setAttribute('data-nbrw-lang', x); wrap.setAttribute('lang', x); root.setAttribute('lang', x);
    // the reader's words anew, the content switches via [data-nbrw-l] (CSS)
    KS.forEach(function (kc) { kc.titel = kc.seite.titel = summaryText(kc.det); kc.seite.el.querySelector('h1').textContent = kc.titel; kc.ende.__sig = ''; });
    IDX = null;
    tasks.forEach(function (t) { if (t.rueck && !t.rueck.hidden && stOf(t) !== 'solved') t.rueck.hidden = true; });
    gate(); paintHeader(); paintToc();
  }
  W.addEventListener('storage', function (e) { if (e.key === TK || e.key === null) { themeFromApp = ''; paint(); } });
  W.addEventListener('digi-thema', function () { themeFromApp = ''; paint(); });
  try { var mq = W.matchMedia('(prefers-color-scheme: dark)'); (mq.addEventListener ? mq.addEventListener.bind(mq, 'change') : mq.addListener.bind(mq))(function () { paint(); }); } catch (e) {}
  // change at run time: the environment's theme on the own document and on the parent page (JupyterLab: output iframe)
  [D, (function () { try { return W.parent && W.parent !== W ? W.parent.document : null; } catch (e) { return null; } })()].forEach(function (d) {
    try {
      if (!d) return;
      var mo = new W.MutationObserver(function () { paint(); });
      if (d.body) mo.observe(d.body, { attributes: true, attributeFilter: ['class', 'data-jp-theme-light'] });
      mo.observe(d.documentElement, { attributes: true, attributeFilter: ['theme', 'style', 'class'] });
    } catch (e) {}
  });

