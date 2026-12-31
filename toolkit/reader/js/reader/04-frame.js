  // ---------------------------------------------------------------- frame
  var wrap = mk('div', 'nbrw l-app');
  wrap.setAttribute('data-nbrw-lang', pageLang); wrap.setAttribute('lang', pageLang);
  wrap.setAttribute('data-host', HULL ? 'seite' : 'ausgabe');
  var headerEl = mk('header', 'l-kopf'), gridEl = mk('div', 'l-raster'), nav = mk('nav', 'l-inhalt'), main = mk('main', 'l-lesen'), bottomBar = mk('nav', 'l-unten');
  var floating = mk('div', 'l-schwebe'), live = mk('div', 'l-sr'), readProgress = mk('span', 'l-lesefort');
  live.setAttribute('role', 'status'); live.setAttribute('aria-live', 'polite');
  main.setAttribute('tabindex', '-1'); main.id = 'nbrw-lesen-' + (ID || 'nb');
  var holderEl = mk('div', 'l-halter'); holderEl.setAttribute('aria-hidden', 'true');   // Runde 12: holds the scroll position at the page end
  gridEl.appendChild(nav); gridEl.appendChild(main);
  wrap.appendChild(headerEl); wrap.appendChild(gridEl); wrap.appendChild(bottomBar); wrap.appendChild(floating); wrap.appendChild(live);
  root.parentNode.insertBefore(wrap, root);
  root.style.setProperty('display', 'none', 'important');
  if (HULL) D.body.classList.add('l-body');
  if (GUEST && !UNTRACKED) wrap.setAttribute('data-l-gast', '');
  if (UNTRACKED) wrap.setAttribute('data-l-probe', '');      // n2: only trying out; no line about the account either
  // Stufe 3: „Vorschlag machen“ (reader/00-selection.js) — the button appears only when the app reports an account
  var SELECTION = W.__nbAuswahl ? W.__nbAuswahl.neu({ D: D, W: W, wrap: wrap, ID: ID, mk: mk, esc: esc, txt: txt, w: function (k) { return w(k); }, lang: function () { return pageLang; },
    btn: function (c, h, fn, t) { return btn(c, h, fn, t); }, anApp: function (m) { toApp(m); },
    ort: function (el) {
      var s = el.closest('.l-seite'), a = el.closest('[data-abschnitt]'), m = W.DIGICHEMJN && W.DIGICHEMJN.meta;
      return '/lesen/' + ID + '/' + ((m && (m.nb_version || m.version)) || '') + '/' + (s ? s.getAttribute('data-seite') : '') + (a ? '/' + a.getAttribute('data-abschnitt') : '');
    } }) : null;
  var SC = HULL ? null : wrap;             // who scrolls: the page (lesen.html) or the box (output in Jupyter, VS Code …)
  if (!HULL) {
    var hh = 0; try { hh = (W.screen && (W.screen.availHeight || W.screen.height)) || 0; } catch (e) {}
    wrap.style.setProperty('--nbrw-h', Math.max(520, Math.min(1400, (hh || 900) - 200)) + 'px');
  }
  function scrollTop() { return SC ? SC.scrollTop : (W.pageYOffset || D.documentElement.scrollTop || 0); }
  function scrollTo(y, smooth) {
    var o = { top: Math.max(0, y), behavior: smooth && !RM ? 'smooth' : 'auto' };
    if (SC) SC.scrollTo(o); else W.scrollTo(o);
  }
  function headerHeight() { return wrap.classList.contains('l-appkopf') ? 0 : (headerEl.offsetHeight || 56); }   // 10.12.2026: in the app the app's header is on top, the reader has none
  function scrollToElement(el, smooth) {
    if (!el) return;
    var r = el.getBoundingClientRect(), base = SC ? SC.getBoundingClientRect().top : 0;
    scrollTo(scrollTop() + r.top - base - headerHeight() - 20, smooth);
  }

  // ---------------------------------------------------------------- model: title, parts, chapters
  function summaryText(det) { var s = det.querySelector(':scope > summary'); return withoutEmoji(txt(s)).trim(); }
  var TITLE = txt(root.querySelector('.nbr-nbtitle-h')) || (W.DIGICHEMJN && W.DIGICHEMJN.meta && W.DIGICHEMJN.meta.title && (W.DIGICHEMJN.meta.title[pageLang] || W.DIGICHEMJN.meta.title.en)) || D.title || 'Notebook';
  var groups = [].slice.call(root.querySelectorAll('details[data-kind=group]'));
  var isContentGroup = function (g) { return !!g.querySelector('details[data-kind=practice],details[data-kind=viz],details[data-kind=code],.nbrw-task,.nbrw-slider,.nbrw-copy'); };
  var gi = -1; groups.forEach(function (g, i) { if (gi < 0 && isContentGroup(g)) gi = i; });
  function chaptersOf(g) { return [].slice.call(g.querySelectorAll(':scope > details[data-kind=chapter]')); }
  var CHAPTERS = [], INTRO = [], APPENDIX = [];
  groups.forEach(function (g, i) { var c = chaptersOf(g); if (i < gi) INTRO = INTRO.concat(c); else if (i === gi) CHAPTERS = CHAPTERS.concat(c); else APPENDIX = APPENDIX.concat(c); });
  if (gi < 0) CHAPTERS = [].slice.call(root.querySelectorAll('details[data-kind=chapter]'));
  var N = CHAPTERS.length;
  var LK = (READER_DATA && READER_DATA.kapitel) || [];
  function lk(i) { return LK[i] || {}; }

  // tasks (engine as before, new shape)
  var DONE = { solved: 1, wrong: 1, skipped: 1 };
  var tasks = [];
  function taskBy(kind, key) { for (var i = 0; i < tasks.length; i++) if (tasks[i].kind === kind && tasks[i].key === key) return tasks[i]; return null; }
  function stOf(t) {
    var v = load((t.kind === 'code' ? 'code.' : 'task.') + t.key, '');
    return DONE[v] ? v : 'open';
  }
  function stKey(kind, key) { var v = load((kind === 'code' ? 'code.' : 'task.') + key, ''); return DONE[v] ? v : 'open'; }

  // pages: einf, k1 … kN, fazit, quellen
  var PAGES = [], PAGE_BY_ID = {};
  function newPage(id, type, heading) { var s = { id: id, art: type, titel: heading, el: mk('section', 'l-seite'), abschnitte: [] }; s.el.setAttribute('data-seite', id); s.el.hidden = true; PAGES.push(s); PAGE_BY_ID[id] = s; main.appendChild(s.el); return s; }

