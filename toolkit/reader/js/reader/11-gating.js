  // ---------------------------------------------------------------- gating (as in Lab) and progress
  function route() { return SETTINGS.rechnen ? 'calc' : SETTINGS.code ? 'code' : ''; }
  function gateTask(kc) {           // the task chapter kc waits for (route of the setting)
    if (!kc.gateKey) return null;
    var r = route(); if (!r) return null;
    var kind = kc.gateKind === 'code' ? 'code' : r;
    var t = taskBy(kind, kc.gateKey);
    if (!t && kind === 'code' && taskBy('calc', kc.gateKey) && SETTINGS.rechnen) t = taskBy('calc', kc.gateKey);
    return t ? t : null;
  }
  // Stufe 3 (28.11.2026, Sase): ONE WRONG ATTEMPT OPENS NOTHING. The exercise (computing) opens the next chapter only when it is
  // solved or skipped (also: solution viewed = skipped). Only in the reader; in Lab it stays as it is (toolkit _is_locked).
  // Coding tasks stay as before (a run with an error counts as an attempt there, viewing the solution as „aufgegeben“).
  // (claimed before: every answer — a wrong one too — opens the next chapter, DONE = solved|wrong|skipped)
  var UNLOCKING = { solved: 1, skipped: 1 };
  function gateOpen(t) { return t.kind === 'calc' ? !!UNLOCKING[stOf(t)] : !!DONE[stOf(t)]; }
  function chapterOpen(i) { if (noProgress()) return true; var kc = KS[i]; if (!kc) return true; var t = gateTask(kc); return !t || gateOpen(t); }
  // R7 (23.11.2026): a chapter without a computing task no longer counts as done by itself (ML showed on first opening
  // „13 von 13 Kapiteln fertig“). Order: the task of the route (as before, as in Lab) → else all coding tasks of the
  // chapter (when „Programmieren“ is on) → else read (end of chapter in view or paged on to the next chapter).
  // (claimed before: without a task of the route an open chapter is done)
  function isRead(i) { var kc = KS[i]; return !!kc && load('gelesen.' + kc.seite.id, '') === '1'; }
  function markRead(kc) {
    if (!kc || load('gelesen.' + kc.seite.id, '') === '1') return;
    save('gelesen.' + kc.seite.id, '1'); paintToc(); progressSoon();   // R9: goes to the app as lesen.k<n> (digiFortschritt)
  }
  // R9 (24.11.2026, Sase point 9): ONE measure for reader and app — a chapter is done when all its tasks of the setting
  // (computing task with „Rechnen“, coding tasks with „Programmieren“) are solved or skipped; a chapter without such a
  // task (also: both off = read only) when it has been read. The app counts with the same rules (app.html kapStand).
  // (claimed before, R7: only the task of the route counts, a wrong answer made the chapter done, read only = never done)
  var FINISHED = { solved: 1, skipped: 1 };
  function chapterDone(i) {
    if (noProgress() || !chapterOpen(i)) return false;
    var ts = tasks.filter(function (x) { return x.kap === i && ((x.kind === 'calc' && SETTINGS.rechnen) || (x.kind === 'code' && SETTINGS.code)); });
    if (ts.length) return ts.every(function (x) { return !!FINISHED[stOf(x)]; });
    return isRead(i);
  }
  var gateTimer = 0;
  function gate() {
    var byKey = {};
    tasks.forEach(function (t) { if (t.kind === 'code') byKey[t.key] = t; });
    tasks.forEach(function (t) {
      var s = stOf(t), lock = false;
      if (t.kind === 'calc') lock = false;
      else { var g = byKey[t.guard]; lock = !!(t.guard && g && SETTINGS.code && !DONE[stOf(g)] && !UNTRACKED); }      // n2: trying out needs no order
      if (!chapterOpen(t.kap)) lock = true;
      if (lock && !DONE[s]) s = 'locked';
      if (t.el.getAttribute('data-st') !== s) t.el.setAttribute('data-st', s);
      if (t.kind === 'calc' && DONE[s] && !load('dset.' + t.key, '')) save('dset.' + t.key, difficulty());
      paintTask(t);
    });
    KS.forEach(function (kc) {
      var open = chapterOpen(kc.i);
      if (kc.tor) { kc.tor.setAttribute('data-st', open ? 'open' : 'locked'); kc.tor.style.setProperty('display', open ? '' : 'none', 'important'); }
      kc.seite.el.setAttribute('data-offen', open ? '1' : '0');
      paintLock(kc, open); paintEnd(kc);
    });
    paintToc(); paintHeader();
    W.clearTimeout(gateTimer); gateTimer = W.setTimeout(function () { progressDiff(); }, 0);
  }
  function showPractice() {
    wrap.setAttribute('data-rechnen', SETTINGS.rechnen ? '1' : '0'); wrap.setAttribute('data-code', SETTINGS.code ? '1' : '0');
  }
  function paintLock(kc, open) {
    kc.sperre.hidden = open; kc.text.hidden = !open; kc.ende.hidden = !open;
    if (open) { kc.sperre.innerHTML = ''; return; }
    var t = gateTask(kc), vk = t ? t.kap + 1 : kc.nr - 1, cd = t && t.kind === 'code';
    kc.sperre.innerHTML = '';
    kc.sperre.appendChild(mkh('div', 'l-schloss', ic('schloss')));
    var atFirst = firstParagraph(kc.text);
    if (atFirst) {
      kc.sperre.appendChild(mk('p', 'l-label', w('darum'))); var v = mk('div', 'l-vorschau'); v.setAttribute('aria-hidden', 'true'); v.setAttribute('data-ab-ok', 'vorschau');   /* Runde 6: preview of a locked chapter, faded out softly on purpose (abgeschnitten.js: exception with reason) */ var c = atFirst.cloneNode(true);
      [].forEach.call(c.querySelectorAll('[id]'), function (x) { x.removeAttribute('id'); });
      [].forEach.call(c.querySelectorAll('button,a'), function (x) { var s = mk('span'); while (x.firstChild) s.appendChild(x.firstChild); x.parentNode.replaceChild(s, x); });   // nothing operable in the preview
      v.appendChild(c); kc.sperre.appendChild(v);
    }
    var k = mk('div', 'l-weg-frei');
    k.appendChild(mk('h2', '', f(cd ? 'sperrTc' : 'sperrT', vk)));
    k.appendChild(mk('p', '', f(cd ? 'sperrSc' : 'sperrS', vk)));
    var ak = mk('div', 'l-aktionen');
    ak.appendChild(btn('l-knopf l-haupt', esc(f(cd ? 'zurProg' : 'zurUeb', vk)), function () { goTo('k' + vk, cd ? 'code' : 'uebung'); }));
    ak.appendChild(btn('l-knopf', esc(w(cd ? 'ueberWeiterC' : 'ueberWeiter')), function () { if (t) { skipTask(t, false); announce(f('jetztOffen', kc.nr)); goTo('k' + kc.nr, null, { fokus: true }); } }));
    k.appendChild(ak); kc.sperre.appendChild(k);
  }
  function keyPoints(kc) {      // 2–3 sentences from the chapter's key point
    var m0 = kc.merk[0]; if (!m0) return [];
    if (m0.__key && m0.__key.length) return m0.__key.map(function (x) { return esc(x.replace(/ ([=·+]) /g, '\u00a0$1\u00a0')).replace(/\^\(([^)]*)\)/g, '<sup>$1</sup>'); });      // n2: written by hand (register_keypoints)
    var m = m0.cloneNode(true); [].forEach.call(m.querySelectorAll('[data-nbrw-l="' + (isGerman ? 'en' : 'de') + '"]'), function (x) { x.remove(); });
    [].forEach.call(m.querySelectorAll('.l-rand,.l-zitat'), function (x) { x.remove(); });      // n2: a source is no key point
    [].forEach.call(m.querySelectorAll('[hidden]'), function (x) { x.removeAttribute('hidden'); });
    var h = m.innerHTML.replace(/<\/p>\s*<p[^>]*>/g, ' ').replace(/^<p[^>]*>|<\/p>$/g, '');
    var parts = [], cur = '', depth = 0;
    h.split(/(<[^>]+>)/).forEach(function (p) {
      if (p.charAt(0) === '<') { if (/^<svg/i.test(p)) depth++; else if (/^<\/svg/i.test(p)) depth--; cur += p; return; }
      if (depth) { cur += p; return; }
      var re = /([.!?])\s+(?=[A-ZÄÖÜ„“"(])/g, i = 0, m2;
      while ((m2 = re.exec(p))) { cur += p.slice(i, m2.index + 1); parts.push(cur); cur = ''; i = re.lastIndex; }
      cur += p.slice(i);
    });
    if (cur.replace(/<[^>]+>/g, '').trim()) parts.push(cur);
    parts = parts.map(function (x) { return x.trim(); }).filter(function (x) { return x.replace(/<[^>]+>/g, '').trim().length > 2; });
    if (parts.length > 3) { var long = parts.slice().sort(function (a, b) { return plain(b).length - plain(a).length; }).slice(0, 3); parts = parts.filter(function (x) { return long.indexOf(x) >= 0; }); }
    return parts;
  }
  function paintEnd(kc) {
    var e = kc.ende, r = noProgress() ? null : route(), nx = KS[kc.i + 1];
    var tCalc = tasks.filter(function (t) { return t.kap === kc.i && t.kind === 'calc'; })[0], tCode = tasks.filter(function (t) { return t.kap === kc.i && t.kind === 'code'; })[0];
    var mainBtn = r === 'calc' ? tCalc : r === 'code' ? tCode : null;
    var isDone = !r || !mainBtn || gateOpen(mainBtn), practice = mainBtn && stOf(mainBtn) === 'skipped', fal = mainBtn && stOf(mainBtn) === 'wrong';
    var sig = [r, mainBtn ? stOf(mainBtn) : '', tCode ? stOf(tCode) : '', nx ? chapterOpen(nx.i) : '', pageLang, GUEST].join('|');
    if (e.__sig === sig) return; e.__sig = sig;
    e.innerHTML = '';
    if (isDone && r) {
      e.appendChild(mkh('div', 'l-haken' + (RM ? '' : ' l-zieh'), ic('haken')));
      e.appendChild(mk('h2', '', f(practice || fal ? 'abgeschlossen' : 'geschafft', kc.nr)));
      e.appendChild(mk('p', 'l-ende-s', (practice ? w('uebersprS') : fal ? w('falschS') : '') + w('geschafftS')));
    } else if (!r) {
      e.appendChild(mkh('div', 'l-offen-ring', esc(String(kc.nr))));
      // nb191 (21.12.2026): guests read with exercises but without locks — no „abgeschlossen“, no „ohne Übungen“
      e.appendChild(mk('h2', '', f(noProgress() ? 'kapEnde' : 'abgeschlossen', kc.nr)));
      e.appendChild(mk('p', 'l-ende-s', w(UNTRACKED ? 'probeEndeS' : GUEST ? 'gastEndeS' : 'lesenS')));
    } else {
      e.appendChild(mkh('div', 'l-offen-ring', esc(String(kc.nr))));
      e.appendChild(mk('h2', '', nx ? f(r === 'code' ? 'nochEineC' : 'nochEine', kc.nr + 1) : f('abgeschlossen', kc.nr)));
      if (nx) e.appendChild(mk('p', 'l-ende-s', f(r === 'code' ? 'nochEineSc' : 'nochEineS', kc.nr + 1, nx.titel)));
    }
    var wi = keyPoints(kc);
    if (wi.length) {
      e.appendChild(mk('h3', 'l-label', w('wichtig')));
      var ol = mk('ol', 'l-wichtig'); wi.forEach(function (x, i) { var li = mk('li'); li.appendChild(mk('span', 'l-n', String(i + 1))); li.appendChild(mkh('span', '', x)); ol.appendChild(li); }); e.appendChild(ol);
    }
    if (r && (tCalc || tCode)) {
      e.appendChild(mk('h3', 'l-label', w('deineUeb')));
      var bz = mk('div', 'l-bilanz');
      function line(t, kind) {
        var s = stOf(t), z = counters(t.kind, t.key), d = mk('div', s === 'solved' ? 'l-ok' : DONE[s] ? 'l-warn' : '');
        var tt = kind === 'calc' ? (s === 'solved' ? w('uebGeloest') : s === 'wrong' ? w('uebFalsch') : DONE[s] ? w('uebUeber') : w('uebOffen')) : (s === 'solved' ? w('codeGeloest') : s === 'skipped' ? w('codeUeber') : s === 'wrong' ? w('codeFalsch') : w('codeOffen'));
        var sub = s === 'solved' ? (kind === 'calc' ? ((z.versuche || 1) <= 1 ? w('ersterV') : f('nterV', z.versuche)) : w('allePr')) : s === 'wrong' && kind === 'calc' ? w('nochmal') : DONE[s] ? w('nachholen') : (kind === 'code' ? w('freiw') : '');
        d.innerHTML = '<b>' + ic(s === 'solved' ? 'haken' : DONE[s] ? 'ueber' : 'info') + esc(tt) + '</b><span>' + esc(sub) + '</span>';
        bz.appendChild(d);
      }
      if (SETTINGS.rechnen && tCalc) line(tCalc, 'calc');
      if (SETTINGS.code && tCode) line(tCode, 'code');
      bz.appendChild(mkh('div', '', '<b>' + ic('uhr') + esc(f('etwa', kc.min)) + '</b><span>' + esc(w('fuerKap')) + '</span>'));
      e.appendChild(bz);
    }
    // Runde 9 (Sase 10.12.): no note on the chapter at the end of the chapter any more. Old notes („notiz.<n>“) stay in the browser and go
    // with „Fortschritt zurücksetzen“; the notes at places (margin column, reader/18-margin.js) stay.
    if (nx && chapterOpen(nx.i)) {
      var a = btn('l-naechstes', '<span><span class="l-klein">' + esc(f('weiterMit', nx.nr)) + '</span><b>' + esc(nx.titel) + '</b></span>' + ic('pfeilr'), function () { goTo('k' + nx.nr, null, { fokus: true }); });
      e.appendChild(a);
    } else if (nx) {
      var z0 = mkh('div', 'l-naechstes l-zu', '<span><span class="l-klein">' + esc(f(r === 'code' ? 'oeffnetNachC' : 'oeffnetNach', nx.nr)) + '</span><b>' + esc(nx.titel) + '</b></span>' + ic('schloss'));
      e.appendChild(z0);
    } else if (PAGE_BY_ID.fazit) {
      e.appendChild(btn('l-naechstes', '<span><span class="l-klein">' + esc(w('weiterFazit')) + '</span><b>' + esc(w('fazit')) + '</b></span>' + ic('pfeilr'), function () { goTo('fazit', null, { fokus: true }); }));
    }
    var un = mk('div', 'l-ende-unten');
    if (kc.i > 0) un.appendChild(btn('l-knopf l-leise', ic('links', 'l-k') + esc(f('kapZurueck', kc.nr - 1)), function () { goTo('k' + (kc.nr - 1), null, { fokus: true }); }));
    e.appendChild(un);
  }

