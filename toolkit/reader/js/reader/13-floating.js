  // ---------------------------------------------------------------- floating: contents (phone), search, Aa
  var OPEN_SHEET = '', focusBefore = null;
  function closeSheet() {
    if (!OPEN_SHEET) return;
    floating.innerHTML = ''; OPEN_SHEET = '';
    [].forEach.call(wrap.querySelectorAll('[aria-expanded=true].l-wz,[aria-expanded=true].l-ub'), function (b) { b.setAttribute('aria-expanded', 'false'); });
    wrap.removeAttribute('data-l-blatt');
    if (focusBefore && focusBefore.isConnected) { try { focusBefore.focus({ preventScroll: true }); } catch (e) {} }
  }
  function trapFocus(dlg) {          // focus stays in the sheet (Tab / Shift+Tab)
    dlg.addEventListener('keydown', function (e) {
      if (e.key !== 'Tab') return;
      var fs = [].filter.call(dlg.querySelectorAll('button,input,textarea,a[href],[tabindex]:not([tabindex="-1"])'), function (x) { return !x.disabled && x.offsetParent !== null; });
      if (!fs.length) return;
      var a = fs[0], z = fs[fs.length - 1];
      if (e.shiftKey && D.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && D.activeElement === z) { e.preventDefault(); a.focus(); }
    });
  }
  // ---------------------------------------------------------------- Runde 11 (Sase 12.12.): on the phone the table of contents belongs in the
  // reader, as a side panel on the left. A small handle at the left edge opens it (tap or swipe right); swipe left, a tap
  // beside it, Esc or choosing an entry closes it. It is the same contents as on the PC (with „‹ Schreibtisch“, progress).
  // To the app: {digiInhalt:'auf'|'zu'}; from the app: {digiLeserZu:true} (close everything). Stufe 7: {digiLeserOeffne:'inhalt'} no longer exists.
  if (!nav.id) nav.id = 'l-' + ID + '-inhalt';
  var grip = btn('l-inhalt-griff', '<span class="l-griff-strich" aria-hidden="true"></span>', function () { tocPanel(!wrap.hasAttribute('data-l-inhalt-auf')); }, w('inhaltAuf'));
  grip.setAttribute('aria-label', w('inhaltAuf')); grip.setAttribute('aria-expanded', 'false'); grip.setAttribute('aria-controls', nav.id);
  var veil = mk('div', 'l-inhalt-schleier'); veil.setAttribute('aria-hidden', 'true');
  veil.addEventListener('click', function () { tocPanel(false); });
  wrap.appendChild(veil); wrap.appendChild(grip);
  var focusBeforePanel = null, pointerTime = 0;
  wrap.addEventListener('pointerdown', function () { pointerTime = now(); }, { passive: true, capture: true });
  wrap.addEventListener('touchstart', function () { pointerTime = now(); }, { passive: true, capture: true });
  function tocOpen() { return wrap.hasAttribute('data-l-inhalt-auf'); }
  function tocPanel(isOpen, noFocus) {
    if (isOpen && !isNarrow()) return;
    if (!!isOpen === tocOpen()) return;
    if (isOpen) {
      closeSheet(); focusBeforePanel = D.activeElement;
      wrap.setAttribute('data-l-inhalt-auf', ''); nav.setAttribute('role', 'dialog'); nav.setAttribute('aria-modal', 'true'); nav.setAttribute('aria-label', w('inhaltT'));
      W.setTimeout(function () { var cur = nav.querySelector('[aria-current=page]') || nav.querySelector('button'); if (cur) { try { cur.focus({ preventScroll: true, focusVisible: now() - pointerTime > 900 }); cur.scrollIntoView({ block: 'center' }); } catch (e) {} } }, 30);   // Runde 12: no focus ring after tap/swipe
    } else {
      wrap.removeAttribute('data-l-inhalt-auf'); nav.removeAttribute('role'); nav.removeAttribute('aria-modal');
      if (!noFocus) { var z = focusBeforePanel && focusBeforePanel.isConnected && !nav.contains(focusBeforePanel) ? focusBeforePanel : grip; try { z.focus({ preventScroll: true }); } catch (e) {} }
    }
    grip.setAttribute('aria-expanded', isOpen ? 'true' : 'false'); grip.setAttribute('aria-label', isOpen ? w('inhaltZu') : w('inhaltAuf'));
    [].forEach.call(wrap.querySelectorAll('.l-ub[data-was="inhalt"]'), function (b) { b.setAttribute('aria-expanded', isOpen ? 'true' : 'false'); });
    toApp({ digiInhalt: isOpen ? 'auf' : 'zu' });
  }
  // an entry chosen (chapter, section, „‹ Schreibtisch“): the panel closes, the reader jumps
  nav.addEventListener('click', function (e) { if (tocOpen() && e.target.closest && e.target.closest('button')) W.setTimeout(function () { tocPanel(false, true); }, 0); });
  nav.addEventListener('keydown', function (e) {          // focus stays in the open panel
    if (!tocOpen()) return;
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); tocPanel(false); return; }
    if (e.key !== 'Tab') return;
    var fs = [].filter.call(nav.querySelectorAll('button,a[href],[tabindex]:not([tabindex="-1"])'), function (x) { return !x.disabled && x.offsetParent !== null; });
    if (!fs.length) return;
    if (e.shiftKey && D.activeElement === fs[0]) { e.preventDefault(); fs[fs.length - 1].focus(); } else if (!e.shiftKey && D.activeElement === fs[fs.length - 1]) { e.preventDefault(); fs[0].focus(); }
  });
  // swipe: from the handle or the left edge (24 px) to the right opens, on the panel or beside it to the left closes
  var wx0 = null, wy0 = 0, swipeOpen = false;
  wrap.addEventListener('touchstart', function (e) {
    wx0 = null; if (!isNarrow() || e.touches.length !== 1) return;
    var t = e.touches[0], isOpen = tocOpen(), z = e.target.closest ? e.target : null;
    if ((!isOpen && (t.clientX <= 24 || (z && z.closest('.l-inhalt-griff')))) || (isOpen && z && (z.closest('.l-inhalt') || z.closest('.l-inhalt-schleier')))) { wx0 = t.clientX; wy0 = t.clientY; swipeOpen = isOpen; }
  }, { passive: true });
  wrap.addEventListener('touchend', function (e) {
    if (wx0 === null) return; var t = e.changedTouches[0], dx = t.clientX - wx0, dy = t.clientY - wy0; wx0 = null;
    if (Math.abs(dx) < 40 || Math.abs(dx) < Math.abs(dy) * 1.3) return;
    if (!swipeOpen && dx > 0) tocPanel(true); else if (swipeOpen && dx < 0) tocPanel(false);
  }, { passive: true });
  W.addEventListener('resize', function () { if (tocOpen() && !isNarrow()) tocPanel(false, true); });
  function openSheet(what, word) {
    if (what === 'inhalt' && isNarrow()) { tocPanel(!tocOpen()); return; }     // Runde 11: on the phone the side panel instead of the sheet
    if (OPEN_SHEET === what) { closeSheet(); return; }
    var wasValue = OPEN_SHEET; closeSheet(); if (!wasValue) focusBefore = D.activeElement;
    OPEN_SHEET = what; wrap.setAttribute('data-l-blatt', what);
    [].forEach.call(wrap.querySelectorAll('.l-ub[data-was="' + what + '"]'), function (b) { b.setAttribute('aria-expanded', 'true'); });
    var sl = mk('div', 'l-schleier' + (isNarrow() ? '' : ' l-klar')); sl.addEventListener('click', closeSheet); floating.appendChild(sl);
    var dlg = mk('div', 'l-blatt l-dialog l-blatt-' + what); dlg.setAttribute('role', 'dialog'); dlg.setAttribute('aria-modal', 'true');
    dlg.appendChild(mkh('div', 'l-griff', '')).setAttribute('aria-hidden', 'true');
    var kz = mk('div', 'l-blatt-kopf'), h = mk('h2', '', what === 'suche' ? w('suchen') : what === 'aa' ? w('aa') : w('inhalt'));
    h.id = 'l-' + ID + '-blatt-h'; dlg.setAttribute('aria-labelledby', h.id);
    var hk = mk('div'); hk.appendChild(h);
    if (what === 'inhalt' && route()) { var z = countDone(); hk.appendChild(mk('p', 'l-blatt-s', z.nf + ' ' + f('fertigVon', N) + ', ' + f('geloestVon', z.ng, z.nt))); }
    kz.appendChild(hk); kz.appendChild(btn('l-wz l-zu-knopf', ic('zu'), closeSheet, w('schliessen'))); dlg.appendChild(kz);
    if (what === 'suche' || what === 'inhalt') {
      var lab = mk('label', 'l-suchfeld'); lab.innerHTML = ic('suche', 'l-k');
      var inp = mk('input'); inp.type = 'search'; inp.placeholder = w('suchePh'); inp.setAttribute('aria-label', w('sucheL')); inp.value = word || '';
      inp.setAttribute('enterkeyhint', 'search'); inp.setAttribute('autocomplete', 'off');
      lab.appendChild(inp); dlg.appendChild(lab);
      var tr = mk('div', 'l-treffer'); tr.setAttribute('aria-live', 'polite'); dlg.appendChild(tr);
      var tc = null;
      if (what === 'inhalt') { tc = mk('div', 'l-blatt-toc'); tc.appendChild(tocList(true)); dlg.appendChild(tc); if (!SETTINGS.app) dlg.appendChild(mk('p', 'l-notiz-klein', w('lokal'))); }
      else tr.appendChild(mk('p', 'l-tk', w('sucheLeer')));
      inp.addEventListener('input', function () { search(inp.value, tr); if (tc) tc.hidden = !!inp.value.trim(); });
      inp.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowDown') { var x = tr.querySelector('button'); if (x) { e.preventDefault(); x.focus(); } }
        if (e.key === 'Enter') { var y = tr.querySelector('button'); if (y) { e.preventDefault(); y.click(); } }
      });
      tr.addEventListener('keydown', function (e) {
        var bs = [].slice.call(tr.querySelectorAll('button')), i = bs.indexOf(D.activeElement);
        if (e.key === 'ArrowDown' && i >= 0 && i < bs.length - 1) { e.preventDefault(); bs[i + 1].focus(); }
        if (e.key === 'ArrowUp') { e.preventDefault(); if (i > 0) bs[i - 1].focus(); else inp.focus(); }
      });
      if (word) search(word, tr);
      floating.appendChild(dlg);
      if (what === 'suche' || !isNarrow()) { try { inp.focus(); } catch (e) {} }
      else { var cur = dlg.querySelector('[aria-current=page]'); W.setTimeout(function () { (cur || inp).focus({ preventScroll: true }); if (cur) cur.scrollIntoView({ block: 'center' }); }, 20); }
    } else if (what === 'aa') {
      textSettings(dlg); floating.appendChild(dlg);
      W.setTimeout(function () { var hh = dlg.querySelector('h2'); hh.setAttribute('tabindex', '-1'); hh.focus(); }, 20);
    }
    trapFocus(dlg);
    [].forEach.call(headerEl.querySelectorAll('.l-wz'), function (b) { b.setAttribute('aria-expanded', 'false'); });
  }
  function seg(label, opts, active, fn) {
    var g = mk('div', 'l-segment'); g.setAttribute('role', 'radiogroup'); g.setAttribute('aria-label', label);
    opts.forEach(function (o) { var b = btn('', esc(o[1]), function () { fn(o[0]); }); b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', String(o[0] === active)); b.setAttribute('data-v', o[0]); g.appendChild(b); });
    return g;
  }
  function toggleRow(name, sentence, isOn, fn) {
    var z = mk('div', 'l-schalter-zeile'), id = 'l-s-' + Math.random().toString(36).slice(2, 8);
    var t = mk('span'); t.appendChild(mk('b', '', name)); t.lastChild.id = id; if (sentence) t.appendChild(mk('span', '', sentence)); z.appendChild(t);
    var b = btn('l-schalter', '', function () { fn(b.getAttribute('aria-checked') !== 'true'); }); b.setAttribute('role', 'switch'); b.setAttribute('aria-checked', String(isOn)); b.setAttribute('aria-labelledby', id);
    z.appendChild(b); z.addEventListener('click', function (e) { if (e.target !== b && !b.contains(e.target)) b.click(); });
    return z;
  }
  var CODEUI = { code: '', msg: '', ok: false, frage: false, rmsg: '' };
  function textSettings(dlg) {
    var bd = mk('div', 'l-aa');
    // 29.11.2026 (Sase 04:48): no line „Erscheinung“ any more — light/dark is set by the environment or the app
    if (!SETTINGS.app) {
      var z3 = mk('div', 'l-zeile'); z3.appendChild(mk('b', '', w('ueben'))); z3.appendChild(mk('p', 'l-erkl', w('uebenS')));
      z3.appendChild(toggleRow(w('rechenA'), w('rechenAS'), SETTINGS.rechnen, function (v) { SETTINGS.rechnen = v; save('rechnen', v ? '1' : '0'); settingsChanged(); refreshTextSettings(); }));
      z3.appendChild(toggleRow(w('progA'), w('progAS'), SETTINGS.code, function (v) { SETTINGS.code = v; save('code', v ? '1' : '0'); settingsChanged(); refreshTextSettings(); }));
      bd.appendChild(z3);
      var z5 = mk('div', 'l-zeile'); z5.appendChild(mk('b', '', w('sprache')));
      z5.appendChild(seg(w('sprache'), [['de', 'Deutsch'], ['en', 'English']], pageLang, function (v) { setLang(v, true); refreshTextSettings(); })); bd.appendChild(z5);
      var z6 = mk('div', 'l-zeile'); if (noProgress()) z6.hidden = true; z6.appendChild(mk('b', '', w('fortschritt'))); z6.appendChild(mk('p', 'l-erkl', w('fortS')));
      var row = mk('div', 'l-knopf-reihe');
      row.appendChild(btn('l-knopf', esc(w('codeZeigen')), function () { pcCode().then(function (c) { CODEUI.code = c; CODEUI.msg = ''; }, function () { CODEUI.code = ''; CODEUI.msg = w('cInsec'); CODEUI.ok = false; }).then(refreshTextSettings); }));
      z6.appendChild(row);
      if (CODEUI.code) {
        z6.appendChild(mk('p', 'l-erkl', w('codeKeep')));
        var pre = mk('pre', 'l-pcode', CODEUI.code); z6.appendChild(pre);
        z6.appendChild(btn('l-knopf l-leise', ic('kopie', 'l-k') + esc(w('kopieren').replace(/Code /, '')), function (b) { try { W.navigator.clipboard.writeText(CODEUI.code).then(function () { b.textContent = w('codeKopiert'); }, function () {}); } catch (e) {} }));
      }
      var ci = mk('input', 'l-eingabe'); ci.type = 'text'; ci.placeholder = w('codeEinPh'); ci.setAttribute('aria-label', w('codeEinPh')); ci.spellcheck = false; z6.appendChild(ci);
      z6.appendChild(btn('l-knopf', esc(w('codeLaden')), function () { pcApply(ci.value).then(function (r) { CODEUI.msg = r[1]; CODEUI.ok = r[0]; if (r[0]) CODEUI.code = ''; refreshTextSettings(); }); }));
      if (CODEUI.msg) { var m = mk('p', 'l-meldung ' + (CODEUI.ok ? 'l-ok' : 'l-no'), CODEUI.msg); m.setAttribute('role', 'status'); z6.appendChild(m); }
      bd.appendChild(z6);
      var z7 = mk('div', 'l-zeile'); z7.appendChild(mk('b', '', w('vonVorn'))); z7.appendChild(mk('p', 'l-erkl', w(UNTRACKED ? 'vonVornSP' : 'vonVornS')));
      if (!CODEUI.frage) z7.appendChild(btn('l-knopf l-gefahr', esc(w('vonVorn')), function () { CODEUI.frage = true; CODEUI.rmsg = ''; refreshTextSettings(); }));
      else {
        z7.appendChild(mk('p', 'l-erkl l-frage-z', w('sicher')));
        var q = mk('div', 'l-knopf-reihe');
        q.appendChild(btn('l-knopf l-gefahr', esc(w('ja')), function () { CODEUI.frage = false; resetAll(); CODEUI.rmsg = w('zurueckgesetzt'); refreshTextSettings(); }));
        q.appendChild(btn('l-knopf l-leise', esc(w('nein')), function () { CODEUI.frage = false; refreshTextSettings(); }));
        z7.appendChild(q);
      }
      if (CODEUI.rmsg) z7.appendChild(mk('p', 'l-meldung l-ok', CODEUI.rmsg));
      bd.appendChild(z7);
      if (!noProgress()) bd.appendChild(mk('p', 'l-notiz-klein', w('konto')));
    }
    bd.appendChild(mk('p', 'l-notiz-klein l-nur-breit', w('tasten')));
    dlg.appendChild(bd);
  }
  function refreshTextSettings() {
    var dlg = floating.querySelector('.l-blatt-aa'); if (!dlg) return;
    var fokus = D.activeElement, sel = fokus && fokus.getAttribute ? (fokus.getAttribute('data-v') ? '[data-v="' + fokus.getAttribute('data-v') + '"]' : fokus.classList.contains('l-gross') ? '.l-gross' : fokus.classList.contains('l-klein') ? '.l-klein' : '') : '';
    var bd = dlg.querySelector('.l-aa'), y = dlg.scrollTop; if (bd) bd.remove(); textSettings(dlg); dlg.scrollTop = y;
    var h = dlg.querySelector('h2'); if (h) h.textContent = w('aa');
    if (sel) { var x = dlg.querySelector(sel); if (x) x.focus(); }
  }
  function setGuest(b) {
    b = !!b; if (b === GUEST) return; GUEST = b; wrap.toggleAttribute('data-l-gast', GUEST && !UNTRACKED); if (!UNTRACKED) MEM = GUEST ? {} : null;
    tasks.forEach(function (t) { t.hint = Math.max(0, parseInt(load('hint.' + t.key, '0'), 10) || 0); t.hintAuf = false; if (t.rueck) t.rueck.hidden = true; });
    KS.forEach(function (kc) { kc.ende.__sig = null; }); tasks.forEach(function (t) { t.sol = false; }); gate(); paintToc(); if (OPEN_SHEET === 'aa') refreshTextSettings();
    var so2 = wrap.querySelector('.l-so .l-so2'); if (so2) so2.textContent = readingRule();   // nb191
  }
  function settingsChanged() { showPractice(); tasks.forEach(function (t) { paintTask(t); }); gate(); progressFull(); }

  // ---------------------------------------------------------------- search
  var IDX = null;
  function index() {
    if (IDX) return IDX;
    IDX = [];
    PAGES.forEach(function (s) {
      var kc = s.kap, wo0 = kc ? f('kap', kc.nr) : s.titel;
      IDX.push({ s: s, el: s.el.querySelector('h1'), art: w('artTitel'), t: s.titel, wo: wo0 });
      [].forEach.call(s.el.querySelectorAll('p.l-lt, p.l-mt, .l-begriffe dt, .l-ziel-t, h3.l-abb-t, .l-frage, h2.l-zw2, p.l-quelle'), function (el) {
        if (el.closest('.l-zu-seite,.l-rand')) return;
        var spr = el.closest('[data-nbrw-l]'); if (spr && spr.getAttribute('data-nbrw-l') !== pageLang) return;
        var dd = el.tagName === 'DT' ? el.nextElementSibling : null;
        var t = withoutCitation(el) + (dd ? ': ' + withoutCitation(dd) : '');
        if (!t) return;
        var type = el.closest('.l-merk') ? w('artMerk') : el.closest('.l-glossar') ? w('artGlossar') : el.closest('.l-begriffe') ? (s.id === 'fazit' ? w('artFazit') : w('artBegr')) : el.closest('.l-abb') ? w('artAbb')
          : el.closest('.l-code') ? w('artCode') : el.closest('.l-aufg') ? w('artUeb') : w('artText');
        IDX.push({ s: s, el: el, art: type, t: t, wo: wo0 });
      });
    });
    return IDX;
  }
  function withoutCitation(el) { var c = el.cloneNode(true); [].forEach.call(c.querySelectorAll('.l-zitat'), function (x) { x.remove(); }); return txt(c); }
  function norm(s) { return String(s).toLowerCase().normalize ? String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '') : String(s).toLowerCase(); }
  function search(q, tr) {
    q = q.trim(); tr.innerHTML = '';
    if (!q) { tr.appendChild(mk('p', 'l-tk', w('sucheLeer'))); return; }
    var nq = norm(q), hits = [];
    index().forEach(function (e) { var nt = norm(e.t), i = nt.indexOf(nq); if (i >= 0) hits.push({ e: e, i: i }); });
    hits.sort(function (a, b) { return (a.e.art === w('artTitel') ? 0 : 1) - (b.e.art === w('artTitel') ? 0 : 1); });
    tr.appendChild(mk('p', 'l-tk', !hits.length ? w('nichts') : hits.length === 1 ? f('treffer1', q) : f('treffer', hits.length, q)));
    hits.slice(0, 12).forEach(function (h) {
      var e = h.e, kc = e.s.kap, zu = kc && !chapterOpen(kc.i);
      var a = mk('button', 'l-treffer-a' + (zu ? ' l-zu' : '')); a.type = 'button';
      var t = e.t, st = Math.max(0, h.i - 60); st = st ? t.lastIndexOf(' ', st) + 1 : 0;
      var sn = (st ? '… ' : '') + t.slice(st, st + 170) + (t.length > st + 170 ? ' …' : '');
      var re = new RegExp('(' + q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'ig');
      a.innerHTML = '<span class="l-wo">' + esc(e.wo + ' · ' + e.art + (zu ? ' · ' + w('nochZuS') : '')) + '</span><span class="l-was">' + esc(sn).replace(re, '<mark>$1</mark>') + '</span>';
      a.addEventListener('click', function () {
        closeSheet(); goTo(e.s.id);
        W.requestAnimationFrame(function () {
          if (e.el && e.el.offsetParent !== null) { scrollToElement(e.el, false); if (!RM) { e.el.classList.remove('l-fund'); void e.el.offsetWidth; e.el.classList.add('l-fund'); } }
        });
      });
      tr.appendChild(a);
    });
    if (hits.length > 12) tr.appendChild(mk('p', 'l-tk', f('mehrTreffer', hits.length - 12)));
  }

