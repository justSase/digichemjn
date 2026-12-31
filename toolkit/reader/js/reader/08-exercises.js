  // ---------------------------------------------------------------- counters per task (attempts, time, errors)
  function counters(kind, key) { return jload('zahl.' + (kind === 'code' ? 'code.' : 'task.') + key, {}); }
  function setCounters(kind, key, o) { save('zahl.' + (kind === 'code' ? 'code.' : 'task.') + key, JSON.stringify(o)); }
  function startTimer(t) { if (!t.t0) t.t0 = now(); }
  function countAttempt(t, errors, isDone) {
    var z = counters(t.kind, t.key);
    if (errors !== undefined) { z.versuche = (z.versuche || 0) + 1; if (errors) z.fehler = String(errors).slice(0, 80); else delete z.fehler; }
    if (t.t0) { z.zeit = Math.min(7200, (z.zeit || 0) + Math.round((now() - t.t0) / 1000)); t.t0 = isDone ? 0 : now(); }
    setCounters(t.kind, t.key, z);
  }

  // ---------------------------------------------------------------- exercises (computing, choice)
  function dataItem(t) {
    var L0 = DATA && (t.kind === 'code' ? DATA.code : DATA.aufgaben);
    if (!W.Array.isArray(L0)) return null;
    for (var i = 0; i < L0.length; i++) if (L0[i] && L0[i].task === t.key) return L0[i];
    return null;
  }
  function pickLang(x) {
    if (x == null) return null;
    if (typeof x === 'string') return x;
    if (W.Array.isArray(x)) return x.map(pickLang).filter(function (y) { return y != null && y !== ''; });
    if (typeof x !== 'object') return String(x);
    if ('gentle' in x || 'standard' in x || 'strict' in x) { var l = difficulty(); return pickLang(l in x ? x[l] : x.standard); }
    if ('en' in x || 'de' in x) return pickLang(x[pageLang] != null ? x[pageLang] : (x.en != null ? x.en : x.de));
    return null;
  }
  function hints(t) {
    if (t.kind === 'code' || difficulty() === 'strict') return [];
    var it = dataItem(t), h = it ? pickLang(it.hinweise != null ? it.hinweise : it.hints) : null;
    return W.Array.isArray(h) ? h : (typeof h === 'string' && h ? [h] : []);
  }
  function solutionData(t) {
    var it = dataItem(t), s = it ? (it.loesung != null ? it.loesung : it.solution) : null;
    if (s == null) return null;
    if (typeof s === 'object' && !W.Array.isArray(s) && ('code' in s || 'intro' in s)) return { intro: pickLang(s.intro) || '', code: pickLang(s.code) || '' };
    s = pickLang(s);
    return typeof s === 'string' && s ? (t.kind === 'code' ? { intro: '', code: s } : { intro: s, code: '' }) : null;
  }
  var TOLERANCE = { gentle: 2e-2, standard: 5e-3, strict: 1e-3 };
  function levelTolerances() { var s = DATA && DATA.schwierigkeit && DATA.schwierigkeit.stufen, o = {}; LEVELS.forEach(function (l) { o[l] = s && s[l] && s[l].tol > 0 ? +s[l].tol : TOLERANCE[l]; }); return o; }
  function tol(t, x, i) {
    var lv = difficulty(), it = dataItem(t), tz = it && it.toleranz && it.toleranz[lv];
    if (W.Array.isArray(tz) && tz[i] > 0) return +tz[i];
    var S = levelTolerances(), b = DATA && DATA.schwierigkeit && LEVELS.indexOf(DATA.schwierigkeit.gebaut) >= 0 ? DATA.schwierigkeit.gebaut : 'standard';
    return Math.abs(x[2] - S[b]) < 1e-12 ? S[lv] : x[2];
  }
  // nb192 (22.12.2026, Sase: so strict that trying around does not help): a number counts when it is rounded correctly.
  // tolerance = min(tolerance of the task, half a unit of the last digit entered): who gives more digits must round
  // correctly there too; the task's tolerance (default ±0.005 = two decimals) stays the upper limit.
  function decimalPlaces(raw) {
    var s = String(raw == null ? '' : raw).replace(/\s+/g, '').replace(/[−–]/g, '-');
    if (/e/i.test(s)) return null;
    if (/^[-+]?\d{1,3}(\.\d{3})+,\d+$/.test(s)) s = s.replace(/\./g, '');
    var m = /[.,](\d*)$/.exec(s); return m ? m[1].length : 0;
  }
  function strictTolerance(t, x, i, raw) {
    var tl = tol(t, x, i), d = decimalPlaces(raw);
    if (t.a && t.a.z) return tl;      // target task (slider onto the target): everything inside the target circle is right, rounding does not count there
    return d == null ? tl : Math.min(tl, 0.5 * Math.pow(10, -d) + 1e-9 * Math.max(1, Math.abs(x[1])));
  }
  function isNear(v, expected, tl, per) {
    var d = Math.abs(v - expected);
    if (per > 0) { d = ((v - expected) % per + per) % per; d = Math.min(d, per - d); }
    return d <= tl + 1e-12;
  }
  // one sentence about the error, from the value itself (without kernel): sign, order of magnitude, close, swapped, degrees/radians, square/root, reciprocal
  // An expected wrong answer has a sentence of its own (daten.json "falsch": [field, value, sentence], the same as in the Lab).
  function wrongSentence(t, field, v, raw) {
    var it = dataItem(t), rows = it && it.falsch ? it.falsch[isGerman ? 'de' : 'en'] || it.falsch.en : null, d = raw == null ? 0 : decimalPlaces(raw) || 0;
    if (!W.Array.isArray(rows)) return '';
    for (var i = 0; i < rows.length; i++) {
      var b = rows[i][1], tl = (d ? Math.min(0.5 * Math.pow(10, -d), 0.01 * Math.abs(b)) : 0) + 1e-9 * Math.max(1, Math.abs(b));
      if (rows[i][0] === field && Math.abs(v - b) <= tl) return plain(rows[i][2]);
    }
    return '';
  }
  function errorKind(v, x, allItems, t, i, raw) {
    var own = wrongSentence(t, x[0], v, raw); if (own) return ['eigen', own];
    // nb192: the typical errors (sign, power of ten, degrees, square …) only when the value fits exactly — as strict as
    // the check itself, no longer ±1 %: otherwise the sentence would give away that one is close.
    var expected = x[1], tl = Math.max(strictTolerance(t, x, i, raw), 1e-9), rel = function (a, b) { return Math.abs(a - b) <= Math.max(tl * Math.max(1, Math.abs(b / (expected || 1))), 1e-9 * Math.abs(b)) + 1e-12; };
    for (var j = 0; j < allItems.length; j++) if (j !== i && Math.abs(allItems[j][1] - expected) > tl && isNear(v, allItems[j][1], tol(t, allItems[j], j), allItems[j][3])) return ['tausch', f('fTausch', t.felder[j] ? t.felder[j].name : allItems[j][0])];
    if (expected !== 0 && rel(-v, expected)) return ['vorzeichen', w('fVorz')];
    if (expected !== 0 && v !== 0) {
      var r = v / expected, lr = Math.log(Math.abs(r)) / Math.LN10;
      // a rounded entry may differ by half its last digit, but by 5 % at most: "1" has not the digits of 700 (28.12.2026: it said so)
      var k10 = Math.round(lr), d10 = decimalPlaces(raw), b10 = expected * Math.pow(10, k10);
      if (k10 !== 0 && r > 0 && Math.abs(v - b10) <= Math.max(tl * Math.pow(10, k10), d10 == null ? 0 : Math.min(0.5 * Math.pow(10, -d10), 0.05 * Math.abs(b10))) + 1e-9 * Math.abs(b10)) return ['groessenordnung', w('fGroesse')];
      if (rel(v, expected * 180 / Math.PI)) return ['grad', w('fGrad')];
      if (rel(v, expected * Math.PI / 180)) return ['bogenmass', w('fRad')];
      if (Math.abs(expected) > 1e-9 && rel(v, expected * expected) && Math.abs(expected) !== 1) return ['quadrat', w('fQuadrat')];
      if (expected > 0 && rel(v, Math.sqrt(expected)) && expected !== 1) return ['wurzel', w('fWurzel')];
      if (rel(v, 1 / expected) && Math.abs(expected) !== 1) return ['kehrwert', w('fKehr')];
    }
    return ['anders', w('fAnders')];
  }
  function statusPill(st, kind) {
    if (noProgress()) return '';
    var cls = st === 'solved' ? 'ok' : st === 'skipped' ? 'warn' : '', h;
    if (st === 'solved') h = ic('haken') + esc(w('geloest'));
    else if (st === 'skipped') h = esc(w('ueberspr'));
    else if (st === 'wrong') h = esc(w('falsch'));      // a run with an error is „noch nicht gelöst“, not „aufgegeben“
    else if (st === 'locked') h = ic('schloss') + esc(w('zu').replace(/^./, function (c) { return c.toUpperCase(); }));
    else h = esc(kind === 'code' ? w('freiwillig') : w('offen'));
    return '<span class="l-pille ' + cls + '">' + h + '</span>';
  }
  function personalValue(p) {      // „Ihr/Dein persönlicher Wert ist q = 16“ → the number(s) as a note line
    var s = txt(p);
    if (!/pers[öo]nlich|personal value/i.test(s)) return null;
    var bs = [].slice.call(p.querySelectorAll('b')).map(function (b) { return txt(b); }).filter(function (x) { return /=/.test(x) && x.length < 40; });
    if (!bs.length) return null;
    var z = mk('p', 'l-wert-zeile');
    z.innerHTML = '<span class="l-wert">' + ic('person', 'l-k') + esc(f(bs.length > 1 ? 'deineZahlen' : 'deineZahl', bs.join(isGerman ? ' und ' : ' and '))) + '</span><span>' + esc(w('jede')) + '</span>';
    return z;
  }
  var exerciseCount = 0;
  function buildExercise(det, out, ctx) {
    var el = det.querySelector('.nbrw-task');
    var card = mk('section', 'l-karte l-aufg'); card.id = 'l-' + ID + '-k' + ctx.nr + '-uebung'; card.setAttribute('data-abschnitt', 'uebung');
    card.setAttribute('data-nur', 'rechnen');
    var key = el ? el.getAttribute('data-task') : '';
    var tn = ++exerciseCount;      // n2: exercises and coding tasks each count on their own (before, the task key: the only exercise of a notebook was no. 7)
    var kz = mk('div', 'l-kopfz'); card.appendChild(kz);
    var label = mk('span', 'l-label'); kz.appendChild(label);
    var pl = mk('span', 'l-pille-platz'); kz.appendChild(pl);
    var body = mk('div', 'l-aufg-body'); card.appendChild(body);
    var question = null, src = mk('div');
    [].slice.call(det.children).forEach(function (c) { if (c.tagName !== 'SUMMARY' && c !== el && !c.contains(el)) src.appendChild(c); });
    var tmp = mk('div'); buildBlocks(src, tmp, { nr: ctx.nr, ohneNr: true, abschnitte: [], merk: null, onP: null, inkWeg: false });
    // first bold line = question
    var first = firstParagraph(tmp);
    if (first && first.querySelector('b') && txt(first) === txt(first.querySelector('b'))) {
      question = mk('h3', 'l-frage'); var b = first.querySelector('b'); while (b.firstChild) question.appendChild(b.firstChild); first.remove();
    }
    if (question) { question.id = card.id + '-t'; card.setAttribute('aria-labelledby', question.id); body.appendChild(question); }
    [].slice.call(tmp.childNodes).forEach(function (n) {
      if (n.nodeType === 1 && n.tagName === 'P' && n.classList.contains('l-lt')) { var pz = personalValue(n); if (pz) body.appendChild(pz); }
      body.appendChild(n);
    });
    var notes = [].slice.call(body.querySelectorAll('.l-notiz-klein')); notes.forEach(function (n) { n.remove(); });
    ctx.abschnitte.push({ id: card.id, art: 'uebung', name: f('uebN', tn) });
    out.appendChild(card);
    if (!el) { label.innerHTML = ic('stift') + esc(w('uebung') + ' ' + tn); card.setAttribute('data-ohne', '1'); return; }
    el.removeAttribute('style'); el.classList.add('l-aufg-feld');
    var a = dec(el.getAttribute('data-a')) || {};
    var t = { el: el, card: card, kind: 'calc', key: key, nr: ctx.nr, tn: tn, a: a, felder: [], kap: ctx.i, hint: 0, hintAuf: false, sol: false };
    label.innerHTML = ic('stift') + esc(w('uebung') + ' ' + tn + ' · ' + (a.c != null ? w('auswahl') : w('rechnen')));
    t.pl = pl;
    // fields: name above the field, sentence below
    if (a.c == null) {
      var fields = mk('div', 'l-felder'), labs = [].slice.call(el.querySelectorAll('.nbrw-flab'));
      [].slice.call(el.querySelectorAll('input.nbrw-input')).forEach(function (inp, i) {
        var fd = mk('div', 'l-feld'), id = 'l-f-' + ID + '-' + key + '-' + i, name = (labs[i] ? txt(labs[i]) : inp.getAttribute('aria-label') || '').replace(/\s*=\s*$/, '');
        var lb = mk('label', 'l-fname', name); lb.htmlFor = id; inp.id = id; inp.removeAttribute('style');
        inp.setAttribute('inputmode', 'decimal'); inp.setAttribute('enterkeyhint', 'done'); inp.setAttribute('aria-label', name);
        var fm = mk('span', 'l-fm'); fm.id = id + '-m'; inp.setAttribute('aria-describedby', fm.id);
        fd.appendChild(lb); fd.appendChild(inp); fd.appendChild(fm); fields.appendChild(fd);
        t.felder.push({ inp: inp, fm: fm, name: name, f: inp.getAttribute('data-f') });
        inp.addEventListener('focus', function () { startTimer(t); });
        inp.addEventListener('input', function () { inp.removeAttribute('aria-invalid'); inp.classList.remove('l-ok'); fm.textContent = ''; fm.className = 'l-fm'; rememberInput(t); });
      });
      labs.forEach(function (l) { l.remove(); });
      el.insertBefore(fields, el.firstChild);
      var dz = mk('p', 'l-feld-hinweis', w('dezimal')); el.insertBefore(dz, fields.nextSibling);
    } else {
      var grp = mk('div', 'l-wahl'); grp.setAttribute('role', 'radiogroup'); if (question) grp.setAttribute('aria-labelledby', question.id);
      [].slice.call(el.querySelectorAll('label.nbrw-opt')).forEach(function (l) { l.removeAttribute('style'); l.classList.add('l-opt'); grp.appendChild(l); var r = l.querySelector('input'); if (r) { r.addEventListener('change', function () { startTimer(t); rememberInput(t); [].forEach.call(grp.children, function (x) { x.classList.toggle('l-an', x.contains(r) && r.checked); }); }); } });
      el.insertBefore(grp, el.firstChild);
    }
    var chk = el.querySelector('.nbrw-check'); chk.className = 'nbrw-check l-knopf l-haupt'; chk.innerHTML = esc(w('pruefen')); chk.removeAttribute('style');
    var current = mk('div', 'l-aktionen'); current.appendChild(chk);
    t.hb = btn('l-knopf nbrw-hintbtn', '', function () { hintClick(t); }); current.appendChild(t.hb);
    current.appendChild(mk('span', 'l-abstand'));
    t.kb = btn('l-knopf l-leise nbrw-skipbtn', esc(w('ueberspringen')), function () { skipTask(t, true); }); current.appendChild(t.kb);
    t.sb = btn('l-knopf l-leise nbrw-solbtn', esc(w('loesung')), function () { solutionClick(t); }); current.appendChild(t.sb);
    t.sz = mk('span', 'l-sol-zu', w('erstHinweise'));     // 10.12.2026 (Sase, Runde 7): in place of the button while hints are missing
    el.appendChild(current);
    t.fb = el.querySelector('.nbrw-fb') || mk('span', 'nbrw-fb'); t.fb.className = 'nbrw-fb l-sr';
    t.rueck = mk('div', 'l-rueck'); t.rueck.setAttribute('role', 'status'); t.rueck.setAttribute('aria-live', 'polite'); t.rueck.hidden = true;
    el.appendChild(t.rueck); el.appendChild(t.fb);
    t.hbox = mk('ol', 'l-hinweise'); t.hbox.hidden = true; el.appendChild(t.hbox);
    t.sbox = mk('div', 'l-loesung'); t.sbox.hidden = true; el.appendChild(t.sbox);
    notes.forEach(function (n) { if (!/Dezimal|decimal/i.test(txt(n))) el.appendChild(n); });
    chk.addEventListener('click', function (e) { e.preventDefault(); checkTask(t); });
    el.addEventListener('keydown', function (e) { if (e.key === 'Enter' && e.target && e.target.tagName === 'INPUT') { e.preventDefault(); checkTask(t); } });
    card.appendChild(el);
    t.hint = Math.max(0, parseInt(load('hint.' + key, '0'), 10) || 0);
    var old = jload('eingabe.' + key, null);
    if (old && W.Array.isArray(old.v)) {
      if (a.c == null) t.felder.forEach(function (fd, i) { if (old.v[i] != null) fd.inp.value = old.v[i]; });
      else { var r = el.querySelectorAll('input[type=radio]')[old.v[0]]; if (r) { r.checked = true; r.closest('label').classList.add('l-an'); } }
    }
    tasks.push(t);
  }
  function rememberInput(t) {
    var v = t.a.c == null ? t.felder.map(function (fd) { return fd.inp.value; }) : [[].indexOf.call(t.el.querySelectorAll('input[type=radio]'), t.el.querySelector('input[type=radio]:checked'))];
    save('eingabe.' + t.key, JSON.stringify({ v: v }));
  }
  function feedback(t, type, heading, sentence, extra) {
    t.rueck.hidden = false; t.rueck.className = 'l-rueck l-' + type + (RM ? '' : ' l-sanft');
    t.rueck.innerHTML = ic(type === 'ok' ? 'haken' : type === 'no' ? 'info' : type === 'warn' ? 'ueber' : 'auge') + '<div><b>' + esc(heading) + '</b>' + (sentence ? '<p>' + sentence + '</p>' : '') + '</div>';
    if (extra) t.rueck.lastChild.appendChild(extra);
    t.fb.textContent = (type === 'ok' ? '\u2713 ' : '') + heading + (sentence ? ' ' + plain(sentence) : '');
    if (type === 'ok') t.fb.setAttribute('data-ok', '1'); else if (type === 'no') t.fb.setAttribute('data-ok', '0'); else t.fb.removeAttribute('data-ok');
  }
  function guestLine() {      // Stufe 9e: one line, one link (the page on top changes to the website's sign-in page)
    // Without a frame a normal link to /anmelden; inside the website's frame it does not navigate (the frame stays sealed) but reports
    // {digiKonto:'anmelden'} (Stufe 9i; the website takes 'anmelden' and 'registrieren')
    // to the website (only to its origin) — it decides where to go.
    var p = mk('p', 'l-gast-hin'), a = mk('a', '', w('gastHin') + ' \u203a'); a.href = '/anmelden'; a.target = '_top'; p.appendChild(a);
    a.addEventListener('click', function (e) { var frame = true; try { frame = W.top !== W; } catch (x) {} if (!frame) return; e.preventDefault(); toApp({ digiKonto: 'anmelden' }); });
    return p;
  }
  // Stufe 9g.1 (20.12.2026): the line stays on one line — if the long text wraps (bar at 1366 px), the short one is shown
  function fitGuestLine() {
    [].forEach.call(nav.querySelectorAll('.l-gast-hin a'), function (a) {
      var lang = w('gastHin') + ' \u203a', short = w('gastHinK') + ' \u203a';
      if (a.textContent !== lang) a.textContent = lang;
      if (!a.getClientRects().length) return;
      if (a.getClientRects().length > 1) a.textContent = short;
    });
    // the fixed line covers nothing: jumps and focus in the content keep a distance to it (scroll-padding)
    var fu = nav.querySelector('.l-gast-fuss'); nav.style.scrollPaddingBottom = fu && fu.offsetHeight ? fu.offsetHeight + 8 + 'px' : '';
  }
  W.addEventListener('resize', function () { if (GUEST) fitGuestLine(); }, { passive: true });
  function nextButton(t) {
    var box = mk('div', 'l-aktionen');
    var ni = t.kap + 1;
    if (ni < N) box.appendChild(btn('l-knopf l-haupt', esc(f('weiterK', ni + 1)) + ic('rechts', 'l-k'), function () { goTo('k' + (ni + 1)); }));
    else if (PAGE_BY_ID.fazit) box.appendChild(btn('l-knopf l-haupt', esc(w('weiterF')) + ic('rechts', 'l-k'), function () { goTo('fazit'); }));
    box.appendChild(btn('l-knopf l-leise', esc(w('zumEnde')), function () { goTo('k' + (t.kap + 1), 'ende'); }));
    return box;
  }
  function checkTask(t) {
    if (t.el.getAttribute('data-st') === 'locked') return;       // Stufe 9g: checking also as a guest (result only until reload)
    // nb192: after three wrong attempts the next hint first (against trying around); once all hints are open, it goes on
    var hn = hints(t).length, hz = t.hint || 0;
    if (hn && hz < hn && (t.fehlv || 0) >= 3 * (hz + 1) && stOf(t) !== 'solved') { feedback(t, 'warn', w('erstHinweisT'), esc(f('erstHinweisS', hz + 1))); return; }
    startTimer(t);
    var a = t.a || {}, ok, what = stOf(t);
    if (a.c != null) {
      var r = t.el.querySelector('input[type=radio]:checked');
      if (!r) { feedback(t, 'no', w('waehle'), ''); return; }
      ok = +r.value === +a.c;
      if (!ok) t.fehlv = (t.fehlv || 0) + 1;      // nb192
      [].forEach.call(t.el.querySelectorAll('.l-opt'), function (l) { l.classList.remove('l-ok', 'l-no'); });
      r.closest('label').classList.add(ok ? 'l-ok' : 'l-no');
      countAttempt(t, ok ? '' : 'falsche Auswahl', ok);
      if (ok) { save('task.' + t.key, 'solved'); }
      else if (what !== 'solved') save('task.' + t.key, 'wrong');
      gate();
      if (ok) feedback(t, 'ok', w('richtig'), esc(w('richtigC')) + (nextOpen(t) ? ' ' + esc(f('jetztOffen', t.kap + 2)) : ''), nextButton(t));
      else feedback(t, 'no', w('nichtGanz'), esc(wrongSentence(t, '', +r.value) || w('falschC')) + (hints(t).length && !t.hint ? ' ' + esc(w('hinweisHilft')) : ''));
      return;
    }
    var F = a.f || [], empty = false, firstItem = null, sentences = [];
    ok = F.length > 0;
    F.forEach(function (x, i) {
      var fd = t.felder[i] || t.felder.filter(function (y) { return y.f === x[0]; })[0]; if (!fd) { ok = false; return; }
      var raw = fd.inp.value, v = num(raw);
      fd.inp.classList.remove('l-ok');
      if (!String(raw).trim()) { empty = true; ok = false; fd.fm.textContent = w('leer'); fd.fm.className = 'l-fm'; fd.inp.setAttribute('aria-invalid', 'true'); return; }
      if (v == null) { empty = true; ok = false; fd.fm.textContent = w('keineZahl'); fd.fm.className = 'l-fm l-no'; fd.inp.setAttribute('aria-invalid', 'true'); return; }
      var isGood = isNear(v, x[1], strictTolerance(t, x, i, raw), x[3]);   // nb192: strict
      fd.inp.setAttribute('aria-invalid', String(!isGood)); if (isGood) fd.inp.classList.add('l-ok');
      fd.fm.textContent = isGood ? w('stimmt') : w('stimmtNicht'); fd.fm.className = 'l-fm ' + (isGood ? 'l-ok' : 'l-no');
      if (!isGood) { ok = false; var fa = errorKind(v, x, F, t, i, raw); if (!firstItem) firstItem = fa[0]; sentences.push((F.length > 1 ? '<i>' + esc(fd.name) + '</i>: ' : '') + esc(fa[1])); }
    });
    if (empty && !sentences.length) { feedback(t, 'no', w('nichtGanz'), esc(w('zahlBitte'))); return; }
    if (!ok) t.fehlv = (t.fehlv || 0) + 1;      // nb192
    countAttempt(t, ok ? '' : (firstItem || 'leer'), ok);
    if (ok) save('task.' + t.key, 'solved'); else if (what !== 'solved') save('task.' + t.key, 'wrong');
    gate();
    if (ok) feedback(t, 'ok', w('richtig'), esc(w('richtigS')) + (nextOpen(t) ? ' ' + esc(f('jetztOffen', t.kap + 2)) : ''), nextButton(t));
    else feedback(t, 'no', w('nichtGanz'), sentences.join('<br>') + (empty ? ' ' + esc(w('unterJedem')) : '') + (hints(t).length && !t.hint ? ' ' + esc(w('hinweisHilft')) : ''));
    if (ok) announce(w('richtig'));
    revealFeedback(t.rueck);
  }
  function revealFeedback(el) {          // bring the feedback into view when it lies below the edge (phone, keyboard)
    W.requestAnimationFrame(function () { var r = el.getBoundingClientRect(), vh = (W.visualViewport && W.visualViewport.height) || W.innerHeight; if (r.bottom > vh - 80 && !wrap.hasAttribute('data-l-tippen')) scrollTo(scrollTop() + r.bottom - vh + 96, true); });
  }
  function nextOpen(t) { return !UNTRACKED && t.kap + 1 < N && chapterOpen(t.kap + 1); }
  function hintClick(t) {
    var H = hints(t); if (!H.length) return;
    if (!t.hintAuf) { t.hintAuf = true; if (!t.hint) t.hint = 1; }
    else if (t.hint < H.length) t.hint++;
    else t.hintAuf = false;
    var m = parseInt(load('hint.' + t.key, '0'), 10) || 0; if (t.hint > m) save('hint.' + t.key, t.hint);
    paintTask(t);
    if (t.hintAuf) { var li = t.hbox.lastElementChild; if (li && !RM) li.classList.add('l-sanft'); }
  }
  function skipTask(t, doShow) {
    var s = stOf(t), k = (t.kind === 'code' ? 'code.' : 'task.') + t.key;
    if (!DONE[s]) { save(k, 'skipped'); countAttempt(t, undefined, true); }
    gate();
    if (doShow) {
      if (t.kind === 'code') feedback(t, 'warn', w('ueberspr'), esc(w('codeSkip')));
      else feedback(t, 'warn', w('ueberspr'), esc(w('uebersprungen')), nextButton(t));
    }
  }
  function solutionText(t) {
    var a = t.a || {};
    if (a.c != null) { var l = t.el.querySelectorAll('label.nbrw-opt')[+a.c]; return l ? txt(l) : ''; }
    // nb192: the solution shown must itself pass the strict check — as many digits as the task's tolerance asks for
    // (±0.005 → two), else three as before (from 100 one); before, 123.456 showed „123,5“, and that did not count at ±0.005.
    return (a.f || []).map(function (x, i) { var fd = t.felder[i], tl = tol(t, x, i), nd = tl > 0 ? Math.max(0, Math.ceil(-Math.log(2 * tl) / Math.LN10 - 1e-9)) : 6;
      return (fd ? fd.name : x[0]) + ' = ' + numberText(x[1], Math.min(12, Math.max(nd, Math.abs(x[1]) >= 100 ? 1 : 3))).replace(/([,.]\d*?)0+$/, '$1').replace(/[,.]$/, ''); }).join(isGerman ? ' und ' : ' and ');
  }
  function solutionClick(t) {
    t.sol = !t.sol;
    if (t.sol) {
      var s = stOf(t), k = (t.kind === 'code' ? 'code.' : 'task.') + t.key;
      if (t.kind === 'code') { if (s !== 'solved' && s !== 'wrong') save(k, 'wrong'); }
      else if (!DONE[s]) save(k, 'skipped');
      gate();
    }
    paintTask(t);
    if (t.sol) { try { t.sbox.focus({ preventScroll: true }); } catch (e) {} }
  }
  function paintTask(t) {
    var s = t.el.getAttribute('data-st') || 'open', lk0 = s === 'locked';
    t.pl.innerHTML = statusPill(s, t.kind);
    t.card.setAttribute('data-st', s);
    if (t.kind === 'code') return paintCode(t);
    var H = hints(t), n = H.length;
    if (t.hint > n) t.hint = n;
    t.hb.hidden = !n || s === 'solved';
    t.hb.innerHTML = ic('lampe', 'l-k') + esc(!n ? '' : t.hintAuf && t.hint < n ? f('hinweisN', t.hint + 1, n) : t.hintAuf ? w('hinweiseZu') : t.hint ? w('hinweiseAuf') : f('hinweisN', 1, n));
    t.hb.setAttribute('aria-expanded', String(!!(t.hintAuf && n)));
    t.hbox.innerHTML = '';
    if (t.hintAuf) H.slice(0, t.hint).forEach(function (x, i) { var li = mk('li'); li.appendChild(mk('span', 'l-hn', f('hinweis', i + 1))); var p = mk('p'); p.innerHTML = x; li.appendChild(p); t.hbox.appendChild(li); });
    t.hbox.hidden = !(t.hintAuf && n);
    t.kb.hidden = s === 'solved' || s === 'skipped';
    t.sb.innerHTML = esc(t.sol ? w('loesungZu') : w('loesung')); t.sb.setAttribute('aria-expanded', String(t.sol));
    // 10.12.2026 (Sase, Runde 7: „Lösung zeigen erst nach dem letzten Hinweis“): with hints the button only appears when all
    // hints were open (t.hint, remembered like the progress) or the task is solved; before that it is NOT in the page
    // (not just hidden), a quiet sentence stands in its place. Without hints (also „streng“) as before.
    var isFree = !n || t.hint >= n || s === 'solved' || t.sol;
    if (isFree && t.sz.parentNode) t.sz.parentNode.replaceChild(t.sb, t.sz);
    else if (!isFree && t.sb.parentNode) t.sb.parentNode.replaceChild(t.sz, t.sb);
    t.sbox.innerHTML = '';
    if (t.sol) {
      var LD = solutionData(t), lt = solutionText(t);
      t.sbox.appendChild(mkh('div', 'l-rueck l-sol', ic('auge') + '<div><b>' + esc(f('loesungIst', lt)) + '</b>' + (LD && LD.intro ? '<p>' + LD.intro + '</p>' : '') + (s !== 'solved' && !noProgress() ? '<p>' + esc(w('loesungZaehlt')) + '</p>' : '') + '</div>'));
      t.sbox.setAttribute('tabindex', '-1');
    }
    t.sbox.hidden = !t.sol;
    [t.hb, t.kb, t.sb].forEach(function (b) { b.disabled = lk0; });
    t.el.querySelector('.nbrw-check').disabled = lk0;
    [].forEach.call(t.el.querySelectorAll('input'), function (x) { x.disabled = lk0; });
    if (s === 'solved' && t.rueck.hidden) { feedback(t, 'ok', w('geloest') + '.', esc(w('richtigS')), nextButton(t)); t.felder.forEach(function (fd) { if (fd.inp.value) fd.inp.classList.add('l-ok'); }); }
  }

