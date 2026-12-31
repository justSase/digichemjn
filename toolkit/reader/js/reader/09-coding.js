  // ---------------------------------------------------------------- coding tasks
  var KW = /^(False|None|True|and|as|assert|async|await|break|class|continue|def|del|elif|else|except|finally|for|from|global|if|import|in|is|lambda|nonlocal|not|or|pass|raise|return|try|while|with|yield)$/;
  function hl(src) {
    var re = /(#[^\n]*)|('{3}[\s\S]*?(?:'{3}|$)|"{3}[\s\S]*?(?:"{3}|$)|'(?:\\.|[^'\\\n])*'?|"(?:\\.|[^"\\\n])*"?)|(\b\d+(?:\.\d*)?(?:[eE][-+]?\d+)?j?\b)|([A-Za-z_]\w*)(\s*\()?/g;
    var out = '', i = 0, m, prevDef = false;
    while ((m = re.exec(src))) {
      out += esc(src.slice(i, m.index)); i = re.lastIndex;
      var wd = m[4] || m[0], c = m[1] ? 'c' : m[2] ? 's' : m[3] ? 'n' : KW.test(wd) ? 'k' : (prevDef || m[5]) ? 'f' : '';
      prevDef = m[4] ? (wd === 'def' || wd === 'class') : false;
      out += c ? '<span class="l-hl-' + c + '">' + esc(wd) + '</span>' : esc(wd);
      if (m[5]) out += esc(m[5]);
    }
    return out + esc(src.slice(i)) + '\n';
  }
  function lineBox(src, edit) {
    var z = mk('div', 'l-zeilen'), nrs = mk('div', 'l-nrs'), pre = mk('pre', 'l-hl nbrw-hl');
    z.setAttribute('data-ab-ok', 'code-scroll');   // Runde 6: the code editor scrolls horizontally (long lines stay unbroken) — on purpose, abgeschnitten.js rule c would otherwise count the scroll area as „rand“
    nrs.setAttribute('aria-hidden', 'true'); pre.setAttribute('aria-hidden', String(!!edit));
    z.appendChild(nrs); var box = mk('div', 'l-code-feld'); box.appendChild(pre); z.appendChild(box);
    function paintNumber(s) { var n = s.replace(/\n$/, '').split('\n').length; var a = []; for (var i = 1; i <= n; i++) a.push(i); nrs.textContent = a.join('\n'); }
    if (!edit) { pre.innerHTML = hl(src); paintNumber(src); pre.setAttribute('tabindex', '0'); return z; }
    z.__malNr = paintNumber; z.__pre = pre; z.__box = box;
    return z;
  }
  function checkLine(t) { var c = t.code0 || '', m = /^\s*pruefe\(.*$/m.exec(c); return m ? m[0].trim() : 'pruefe("' + t.key + '")'; }
  function buildCodeCard(det, out, ctx) {
    var el = det.querySelector('.nbrw-copy');
    var key = el ? el.getAttribute('data-task') : '', tn = key ? parseInt(key.replace(/\D+/g, ''), 10) || ctx.nr : ctx.nr;
    var card = mk('section', 'l-karte l-aufg l-code'); card.id = 'l-' + ID + '-k' + ctx.nr + '-code'; card.setAttribute('data-abschnitt', 'code');
    card.setAttribute('data-nur', 'code');
    var kz = mk('div', 'l-kopfz'); card.appendChild(kz);
    kz.appendChild(mkh('span', 'l-label', ic('code') + esc(w('prog') + ' ' + tn + ' · ' + w('python'))));
    var pl = mk('span', 'l-pille-platz'); kz.appendChild(pl);
    var cname = el ? el.getAttribute('data-cname') : '';
    var h = mk('h3', 'l-frage'); h.id = card.id + '-t'; card.setAttribute('aria-labelledby', h.id);
    if (cname) h.innerHTML = esc(w('schreibe')).replace('%s', '<code>' + esc(cname) + '</code>'); else h.textContent = w('prog') + ' ' + tn;
    card.appendChild(h);
    var src = mk('div'); [].slice.call(det.children).forEach(function (c) { if (c.tagName !== 'SUMMARY' && c !== el && !c.contains(el)) src.appendChild(c); });
    var tmp = mk('div'); buildBlocks(src, tmp, { nr: ctx.nr, ohneNr: true, abschnitte: [], merk: null, onP: null, inkWeg: true });
    while (tmp.firstChild) card.appendChild(tmp.firstChild);
    ctx.abschnitte.push({ id: card.id, art: 'code', name: f('codeN', tn) });
    out.appendChild(card);
    if (!el || !key) return;
    el.removeAttribute('style'); el.classList.add('l-code-box');
    var cd = [].filter.call(el.children, function (x) { return x.tagName === 'CODE'; }).pop();
    var t = { el: el, card: card, kind: 'code', key: key, nr: ctx.nr, tn: tn, kap: ctx.i, guard: el.getAttribute('data-guard') || '', code0: cd ? cd.textContent : '', cname: cname, sol: false };
    t.pl = pl;
    [].forEach.call(el.querySelectorAll('.nbrw-copytxt,.nbrw-copybtn'), function (x) { x.hidden = true; });
    if (cd) cd.hidden = true;
    var stub = (t.code0 || '').replace(/^\s*pruefe\(.*$\n?/m, '').replace(/\s+$/, '') + '\n';
    t.stub = stub;
    var ed = mk('div', 'l-editor');
    var ek = mk('div', 'l-ek'); ek.appendChild(mkh('span', '', ic('code', 'l-k') + esc(w('deinCode'))));
    ek.appendChild(btn('l-knopf l-leise l-klein', ic('zurueck', 'l-k') + esc(w('neu')), function () { t.ta.value = stub; t.draw(); del('src.' + key); t.ta.focus(); }));
    ed.appendChild(ek);
    var zb = lineBox(stub, true), pre = zb.__pre, ta = mk('textarea', 'nbrw-ta l-ta');
    ta.spellcheck = false; ta.setAttribute('autocomplete', 'off'); ta.setAttribute('autocapitalize', 'off'); ta.setAttribute('autocorrect', 'off');
    ta.setAttribute('aria-label', w('deinCode') + ', ' + w('prog') + ' ' + tn); ta.setAttribute('wrap', 'off');
    ta.value = load('src.' + key, stub);
    zb.__box.appendChild(ta); ed.appendChild(zb);
    function draw() { pre.innerHTML = hl(ta.value); zb.__malNr(ta.value); fit(); }
    // R5 (23.11.2026, wish R6): the height came from scrollHeight — 0 on a page that was still hidden, the input field stayed
    // 24–28 px high over code of 200 px (typing only in the first line). Now it fills the box (CSS inset:0);
    // it is measured only when the page is visible.
    function fit() { ta.style.height = ''; if (!ta.offsetParent) return; var hgt = Math.max(pre.scrollHeight, ta.scrollHeight); pre.style.minHeight = hgt + 'px'; }
    ta.addEventListener('input', function () { draw(); save('src.' + key, ta.value); startTimer(t); });
    ta.addEventListener('scroll', function () { pre.scrollLeft = ta.scrollLeft; });
    ta.addEventListener('keydown', function (e) {
      if (e.key === 'Tab' && !e.shiftKey && !e.ctrlKey && !e.altKey && !e.metaKey) {
        e.preventDefault(); var a = ta.selectionStart, b = ta.selectionEnd;
        ta.value = ta.value.slice(0, a) + '    ' + ta.value.slice(b); ta.selectionStart = ta.selectionEnd = a + 4; draw(); save('src.' + key, ta.value);
      } else if (e.key === 'Enter' && (e.shiftKey || e.ctrlKey || e.metaKey)) { e.preventDefault(); run(t); }
      else if (e.key === 'Escape') { ta.blur(); }
    });
    el.appendChild(ed);
    var current = mk('div', 'l-aktionen');
    t.rb = btn('nbrw-run l-knopf l-haupt', ic('start', 'l-k') + esc(w('ausfuehren')), function () { run(t); });
    current.appendChild(t.rb); t.rs = mk('span', 'nbrw-runst l-runst'); t.rs.setAttribute('role', 'status'); current.appendChild(t.rs);
    current.appendChild(mk('span', 'l-abstand'));
    t.kb = btn('l-knopf l-leise nbrw-skipbtn', esc(w('ueberspringen')), function () { skipTask(t, true); }); current.appendChild(t.kb);
    t.sb = btn('l-knopf l-leise nbrw-solbtn', esc(w('loesung')), function () { solutionClick(t); }); current.appendChild(t.sb);
    t.cb = btn('l-knopf l-leise', ic('kopie', 'l-k') + esc(w('kopieren')), function () { copyCode(t); }); t.cb.hidden = true; current.appendChild(t.cb);
    el.appendChild(current);
    t.aus = mk('div', 'l-ausgabe'); t.aus.hidden = true; el.appendChild(t.aus);
    t.out = mk('pre', 'nbrw-out'); t.out.hidden = true;
    t.fb = el.querySelector('.nbrw-fb') || mk('span', 'nbrw-fb'); t.fb.className = 'nbrw-fb l-sr';
    t.rueck = mk('div', 'l-rueck'); t.rueck.setAttribute('role', 'status'); t.rueck.hidden = true; el.appendChild(t.rueck); el.appendChild(t.fb);
    t.sbox = mk('div', 'l-loesung'); t.sbox.hidden = true; el.appendChild(t.sbox);
    t.sperr = mk('div', 'l-sperr-zeile'); t.sperr.hidden = true; el.insertBefore(t.sperr, ed);
    el.appendChild(mk('p', 'l-notiz-klein', w('pyNote')));
    card.appendChild(el);
    t.ta = ta; t.draw = draw;
    draw();
    tasks.push(t);
  }
  function paintCode(t) {
    var s = t.el.getAttribute('data-st') || 'open', lk0 = s === 'locked';
    var rl = ic('start', 'l-k') + esc(w('ausfuehren')); if (t.rb.__l !== rl) { t.rb.innerHTML = rl; t.rb.__l = rl; }   // Stufe 9e
    t.rb.disabled = lk0 || !!t.busy; t.ta.disabled = lk0; t.kb.disabled = lk0; t.sb.disabled = lk0;
    t.kb.hidden = s === 'solved' || s === 'skipped';
    t.sperr.hidden = !lk0;
    if (lk0) {
      var g = parseInt(String(t.guard).replace(/\D+/g, ''), 10);
      t.sperr.innerHTML = ''; t.sperr.appendChild(mkh('p', '', ic('schloss', 'l-k') + esc(f('codeZu', g))));
      var gt = taskBy('code', t.guard);
      if (gt) t.sperr.appendChild(btn('l-knopf', esc(f('zuCode', g)), function () { goTo('k' + (gt.kap + 1), 'code'); }));
    }
    t.sb.innerHTML = esc(t.sol ? w('loesungZu') : w('loesung')); t.sb.setAttribute('aria-expanded', String(t.sol));
    var LD = solutionData(t); t.sb.hidden = !LD || !LD.code;
    t.sbox.innerHTML = '';
    if (t.sol && LD && LD.code) {
      var box = mk('div', 'l-editor l-sanft-box'); box.appendChild(mkh('div', 'l-ek', '<span>' + ic('auge', 'l-k') + esc(w('loesung').replace(/ zeigen| solution/i, '') ) + '</span>'));
      box.appendChild(lineBox(LD.code.replace(/\s+$/, ''), false)); t.sbox.appendChild(box);
      if (!noProgress()) t.sbox.appendChild(mk('p', 'l-notiz-klein', w('loesungCode')));
    }
    t.sbox.hidden = !t.sol;
  }
  function trim(msg) {
    var ls = String(msg || '').split('\n'), o = [], skip = false;
    ls.forEach(function (l) { if (/^\s*File "\/lib\/python/.test(l)) { skip = true; return; } if (skip && /^\s{4}/.test(l)) return; skip = false; o.push(l); });
    return o.join('\n').trim();
  }
  function said(t, s) { t.rs.textContent = s; }
  function showOutput(t, txt0, err, pr) {
    t.aus.hidden = false; t.aus.innerHTML = '';
    if (!pr) { t.aus.appendChild(mkh('div', 'l-ek', '<span>' + esc(w('ausgabe')) + '</span>')); t.out.textContent = txt0 || ''; t.out.hidden = !txt0; t.out.className = 'nbrw-out l-out' + (err ? ' l-err' : ''); t.aus.appendChild(t.out); return; }   // Stufe 9e: guest
    var n = pr.filter(function (p) { return p[0] === true; }).length;
    var ek = mkh('div', 'l-ek', '<span>' + esc(w('ausgabe')) + '</span><span>' + esc(f('vonPr', n, pr.length)) + '</span>');
    t.aus.appendChild(ek);
    t.out.textContent = txt0 || ''; t.out.hidden = !txt0; t.out.className = 'nbrw-out l-out' + (err ? ' l-err' : ''); t.aus.appendChild(t.out);
    var ul = mk('ul', 'l-tests');
    pr.forEach(function (p) {
      var li = mk('li', p[0] === true ? 'l-ok' : p[0] === false ? 'l-no' : 'l-nicht');
      li.innerHTML = ic(p[0] === true ? 'haken' : p[0] === false ? 'zu' : 'info') + '<span>' + esc(p[1]) + (p[2] ? '<small>' + esc(p[2]) + '</small>' : '') + '</span>';
      ul.appendChild(li);
    });
    t.aus.appendChild(ul);
  }
  // Python runs on the page itself, so an endless loop would freeze the reader. This helper stops the reader's code after
  // RUN_LIMIT seconds (sys.monitoring, Python 3.12: it looks at the clock at every jump back and every call, only in the code
  // of the exercise). _nbrw_go calls the check: a check that raises, or a function that returns nothing, is a wrong answer.
  var RUN_LIMIT = 10;
  var HELPER = [
    'def _nbrw_helper():',
    '    import sys, time, functools',
    '    m, tool, end = getattr(sys, "monitoring", None), 4, [0.0]',
    '    class NbrwStop(BaseException): pass',
    '    def tick(code, *a):',
    '        if code.co_filename != "<exec>": return m.DISABLE',
    '        if time.monotonic() > end[0]:',
    '            m.set_events(tool, m.events.LINE | m.events.JUMP | m.events.PY_START)   # from now on at every line: "except:" cannot keep it',
    '            raise NbrwStop("NbrwStop")',
    '    def start(seconds):',
    '        end[0] = time.monotonic() + seconds',
    '        if not m: return',
    '        if m.get_tool(tool) is None: m.use_tool_id(tool, "nbrw")',
    '        for ev in (m.events.JUMP, m.events.PY_START, m.events.LINE): m.register_callback(tool, ev, tick)',
    '        m.set_events(tool, m.events.JUMP | m.events.PY_START)',
    '    def stop():',
    '        if m and m.get_tool(tool): m.set_events(tool, 0); m.free_tool_id(tool)',
    '    def go(ns, check, name, nothing, broke):',
    '        f, empty = ns.get(name), []',
    '        if callable(f) and not isinstance(f, type):',
    '            @functools.wraps(f)',
    '            def seen(*a, **k):',
    '                out = f(*a, **k); empty.append(out is None); return out',
    '            ns = dict(ns); ns[name] = seen',
    '        try:',
    '            ok, tip = check(ns)',
    '        except NbrwStop: raise',
    '        except BaseException as e:',
    '            ok, tip = False, broke % type(e).__name__',
    '        if not ok and empty and all(empty): tip = nothing',
    '        return bool(ok), tip',
    '    return start, stop, go',
    '_nbrw_start, _nbrw_stop, _nbrw_go = _nbrw_helper()', ''].join('\n');
  function run(t) {
    if (t.busy || t.el.getAttribute('data-st') === 'locked') return;
    t.busy = true; t.rb.disabled = true; startTimer(t);
    var src = t.ta.value, chk = decodeText(t.el.getAttribute('data-check')), pk = (t.el.getAttribute('data-pkgs') || '').split(/[\s,]+/).filter(Boolean);
    function end() { t.busy = false; t.rb.disabled = t.el.getAttribute('data-st') === 'locked'; }
    var shown = pyShow(function (x) { said(t, x); });
    var loaded = false;      // Python and the packages are there: from here on no error may say „Python cannot load“
    pyWith(pk).then(function (P) {
      shown();
      // a package that does not arrive (no network, server without packages): „pakete“, said honestly below
      return pyAgain(function () { return pyPackages(function (cb) { return P.loadPackagesFromImports(src + '\n' + chk, cb); }); }).then(function () {
        loaded = true; said(t, w('pyLaeuft'));
        var buf = [], keep = function (s) { if (buf.length < 2000) buf.push(s); };      // an endless loop may print without end
        P.setStdout({ batched: keep }); P.setStderr({ batched: keep });
        var ns = P.globals.get('dict')();
        var fnName = t.cname || '';
        var helper = { globals: ns, filename: 'nbrw_helper.py' };
        function stop() { return P.runPythonAsync('_nbrw_stop()', helper); }
        return P.runPythonAsync(HELPER + '_nbrw_start(' + RUN_LIMIT + ')', helper).then(function () { return P.runPythonAsync(src, { globals: ns }); }).then(function () {
          var has = null;
          if (fnName && /^[A-Za-z_]\w*$/.test(fnName)) { try { var o = ns.get(fnName); has = !!o && (typeof o === 'function' || (o.type && /function|builtin/.test(String(o.type)))); if (o && o.destroy) o.destroy(); } catch (x) { has = false; } }
          if (!chk) {
            var pr0 = [[true, w('prLaeuft')]]; if (has != null) pr0.push([has, f(has ? 'prFn' : 'prFnNicht', fnName)]);
            showOutput(t, buf.join('\n'), false, pr0); said(t, w('pyFertig')); return;
          }
          var call = '\n_nbrw_start(' + RUN_LIMIT + ')\n_nbrw_r = _nbrw_go(globals(), _nbrw_check, ' + [fnName, w('prNichts'), w('prAbbruch')].map(function (x) { return JSON.stringify(x); }).join(', ') + ')';
          return P.runPythonAsync(chk + call, { globals: ns }).then(function () {
            var r = ns.get('_nbrw_r'), ok = false, tip = '';
            try { var a = r && r.toJs ? r.toJs() : r; ok = !!(a && a[0]); tip = a && a[1] != null ? String(a[1]) : ''; } catch (x) {}
            if (r && r.destroy) r.destroy();
            tip = plain(tip);
            var pr = [[true, w('prLaeuft')]];
            if (has != null) pr.push([has, f(has ? 'prFn' : 'prFnNicht', fnName)]);
            pr.push(has === false ? [null, w('prErgNicht'), w('prNicht')] : [ok, w(ok ? 'prErg' : 'prErgNicht'), tip]);
            showOutput(t, buf.join('\n'), false, pr);
            countAttempt(t, ok ? '' : (tip || 'Prüfung').slice(0, 80), ok);
            if (ok) save('code.' + t.key, 'solved'); else if (stOf(t) !== 'solved') save('code.' + t.key, 'wrong');
            if (ok) { tip = tip.replace(/^\s*(Correct|Richtig|Stimmt)\s*[.:!,–]?\s*/i, ''); tip = !tip ? w('codeOk') : /^[a-zäöü]{2,}\s/.test(tip) ? tip.charAt(0).toUpperCase() + tip.slice(1) : tip; }      // the heading already says „Richtig.“: not twice
            if (ok) feedback(t, 'ok', w('ok'), esc(tip)); else feedback(t, 'no', w('nochNicht'), esc(tip));
            said(t, w('pyFertig')); gate();
          });
        }).then(stop, function (e) {
          stop();
          if (/NbrwStop/.test(String(e && e.message))) {
            var long = f('prZuLang', RUN_LIMIT);
            showOutput(t, buf.slice(0, 40).join('\n'), false, [[false, w('prAngehalten'), long]].concat(chk ? [[null, w('prErg'), w('prNicht')]] : []));
            feedback(t, 'no', w('nochNicht'), esc(long)); countAttempt(t, 'Zeit', false); said(t, ''); return;
          }
          var m = trim(e && e.message), typ = (/(\w+(?:Error|Exception))/.exec(m) || [])[1] || 'Fehler';
          showOutput(t, (buf.length ? buf.join('\n') + '\n' : '') + m, true, [[false, w('prLaeuftNicht'), typ]].concat(t.cname ? [[null, f('prFn', t.cname), w('prNicht')]] : []).concat(chk ? [[null, w('prErg'), w('prNicht')]] : []));
          feedback(t, 'no', w('nochNicht'), esc(w('prLaeuftNicht') + ' (' + typ + ').'));      // not the sentence of the run before
          countAttempt(t, typ, false);
          said(t, '');
        });
      });
    }).then(end, function (e) { shown(); if (loaded) { showOutput(t, trim(e && e.message), true, [[false, w('prLaeuftNicht')]]); said(t, ''); } else offline(t); end(); });
  }
  function offline(t) { var pl = checkLine(t); if (!/,/.test(pl)) pl = pl.replace(/\)\s*$/, ', …)'); said(t, f(UNTRACKED ? 'pyOffP' : 'pyOff', pl)); t.cb.hidden = false; }
  function copyCode(t) {
    var v = t.ta.value.replace(/\s+$/, ''), tx = /^\s*pruefe\(/m.test(v) ? v + '\n' : v + '\n\n' + checkLine(t) + '\n';
    function done(ok) { said(t, ok ? w('kopiert') : w('nichtKopiert')); }
    try { if (W.navigator.clipboard && W.isSecureContext) { W.navigator.clipboard.writeText(tx).then(function () { done(true); }, function () { done(false); }); return; } } catch (e) {}
    try { t.ta.focus(); t.ta.select(); done(D.execCommand('copy')); } catch (e) { done(false); }
  }
  W.addEventListener('storage', function (e) {       // pruefe() in another cell (output) of this notebook
    if (!e.key || e.key.indexOf(K + '.code.') !== 0) return;
    gate();
    tasks.forEach(function (t) { if (t.kind === 'code' && e.key === K + '.code.' + t.key) feedback(t, e.newValue === 'solved' ? 'ok' : 'no', e.newValue === 'solved' ? w('ok') : w('nochNicht'), ''); });
  });

