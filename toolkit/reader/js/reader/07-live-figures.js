  // ---------------------------------------------------------------- Stufe 3: the board (figure in the browser, plans/01-board.js + plans/02-plans.js)
  // sliders with the full range from the first moment, grab and drag a point, header values at once; Python only where there is no plan.
  function boardData(el) {
    var b = el.getAttribute('data-tafel'); if (!b) return null;
    try { return JSON.parse(decodeText(b)); } catch (e) { return null; }
  }
  function boardStart(A) {
    var el = A.sl, T = boardData(el), PL = W.__nbPlaene, TF = W.__nbTafel;
    if (!T || !PL || !TF || !PL[T.p] || !A.svg) return false;
    var plan = PL[T.p], spec = (T.s || []).filter(function (x) { return x && x.name; });
    var v = {}; spec.forEach(function (x) { v[x.name] = x.value; }); for (var k0 in T.v) if (v[k0] == null) v[k0] = T.v[k0];
    var t = TF.neu({ plan: plan, daten: T, de: function () { return isGerman; }, zahl: function (x) { return displayNumber(x); },
      onZieh: function (next) { boardSet(A, next, true); }, onHover: function () { boardPaint(A); },
      onStart: function () { A.fig.setAttribute('data-zieht', '1'); }, onEnde: function () { A.fig.removeAttribute('data-zieht'); boardPaint(A); } });
    A.tafel = t; A.tv = v; A.tspec = spec; A.tplan = plan; A.tT = T; A.t0 = v; A.th0 = A.h0;
    A.tv0 = JSON.parse(JSON.stringify(v));
    if (!boardBind(A, A.svg) || !boardPaint(A)) { A.tafel = null; return false; }
    if (A.text) A.text.hidden = true;
    // the sliders: one row per value, buttons for steps (menu or plan), else a slider with the full range
    [].forEach.call(el.querySelectorAll('.nbrw-range,.nbrw-val'), function (x) { x.remove(); });
    var lines = mk('div', 'l-regler'); A.tz = [];
    spec.forEach(function (x, q) {
      var z = mk('div', 'l-rz'); z.setAttribute('data-q', String(q)); z.setAttribute('data-name', x.name);
      var rid = 'l-r-' + ID + '-' + A.nr + '-' + q, lab = mk('label', 'l-rname', x.desc || x.name);
      var steps = plan.regler && plan.regler[x.name], opts = x.art === 'menu' ? x.options : steps ? steps.map(function (l, i) { return [l, (x.min || 0) + i]; }) : null;
      var Z0 = { q: q, x: x, z: z };
      z.appendChild(lab);
      if (opts) {
        z.classList.add('l-rz-menu'); lab.id = rid;
        var seg = mk('div', 'l-seg'); seg.setAttribute('role', 'group'); seg.setAttribute('aria-labelledby', rid);
        opts.forEach(function (o) {
          var l = Array.isArray(o[0]) ? o[0][isGerman ? 1 : 0] : String(o[0]), wv = o[1];
          var b = btn('l-segb', esc(l), function () { var n = {}; n[x.name] = wv; boardSet(A, n, false); }, null);
          b.setAttribute('data-wert', JSON.stringify(wv)); seg.appendChild(b);
        });
        z.appendChild(seg); Z0.seg = seg;
      } else {
        var r = mk('input', 'l-range'); r.type = 'range'; r.id = rid; lab.htmlFor = rid;
        r.min = String(x.min); r.max = String(x.max); r.step = x.step > 0 ? String(x.step) : 'any'; r.value = String(v[x.name]);
        var out = mk('output', 'l-rwert'); out.setAttribute('for', rid);
        r.addEventListener('input', function () { var n = {}; n[x.name] = +r.value; boardSet(A, n, false); });
        z.appendChild(r); z.appendChild(out);
        var sk = mk('div', 'l-skala'); sk.setAttribute('aria-hidden', 'true');
        sk.innerHTML = '<span>' + esc(boardNumber(x, x.min)) + '</span><span>' + esc(boardNumber(x, x.max)) + '</span>'; z.appendChild(sk);
        Z0.r = r; Z0.out = out;
      }
      lines.appendChild(z); A.tz.push(Z0);
    });
    el.insertBefore(lines, el.firstChild);
    el.setAttribute('data-live', 'tafel'); el.setAttribute('data-ready', '1');
    A.fig.setAttribute('data-tafel', T.p);
    var hint = mk('span', 'l-abb-hinweis', plan.griffe ? w('tafelZiehen') : dragHint(lines)); A.fuss.appendChild(hint);
    var buttons = mk('span', 'l-abb-knoepfe'); A.fuss.appendChild(buttons);
    A.reset = function () { boardSet(A, JSON.parse(JSON.stringify(A.tv0)), false); };
    buttons.appendChild(btn('l-link', ic('zurueck', 'l-k') + esc(w('zurueck')), function () { A.reset(); }));
    codeButton(A, buttons);
    el.__nbrwShow = function (s, j) { var x = spec[s]; if (!x) return; var n = {}; n[x.name] = j; boardSet(A, n, false); };
    boardSliders(A);
    return true;
  }
  function boardNumber(x, val) {
    if (x.art === 'int') return displayNumber(String(Math.round(val)));
    var s = +x.step, m = /\.(\d+)$/.exec(String(s)), d = s > 0 && s < 1 ? (m ? Math.min(6, m[1].length) : 3) : 1;
    return displayNumber((+val).toFixed(d));
  }
  // set values: snap to step and range of the slider, then paint (dragging: at most once per frame)
  function boardSet(A, next, dragging) {
    var v = A.tv, frame = false, anders = false;
    A.tspec.forEach(function (x) {
      if (!(x.name in next)) return;
      var val = next[x.name];
      if (x.art !== 'menu') {
        val = +val; if (!isFinite(val)) return;
        var st = +x.step || 0;
        if (st > 0) val = x.min + Math.round((val - x.min) / st) * st;
        val = Math.min(x.max, Math.max(x.min, val));
        val = x.art === 'int' ? Math.round(val) : Math.round(val * 1e9) / 1e9;
      }
      if (v[x.name] !== val) { v[x.name] = val; anders = true; if ((A.tT.r || []).indexOf(x.name) >= 0) frame = true; }
    });
    if (!anders) return;
    if (frame) { boardFrame(A); return; }
    if (dragging) { if (!A.traf) A.traf = W.requestAnimationFrame(function () { A.traf = 0; boardPaint(A); boardSliders(A); }); }
    else { boardPaint(A); boardSliders(A); }
  }
  // a slider that changes the frame (Σ/Π): the build's picture for this value, then bind again
  function boardFrame(A) {
    var T = A.tT, key = null;
    (T.r || []).forEach(function (n) { var k = n + '=' + String(A.tv[n]); if (T.f && T.f[k]) key = k; });
    A.tAchsen = key ? T.f[key].a : T.a;
    showFrame(A, key ? T.f[key].h : A.th0);
    boardSliders(A);
  }
  function boardBind(A, svg) { return A.tafel.binde(svg, A.tAchsen || (A.tT && A.tT.a)); }
  function boardOff(A) { A.tafel = null; A.fig.removeAttribute('data-tafel'); }
  function boardPaint(A) {
    if (!A.tafel) return false;
    var ok = A.tafel.male(A.tv, A.fsMin || 0);
    if (ok) boardHeader(A);
    A.fig.setAttribute('data-tafel-ms', String(Math.round(A.tafel.ms * 100) / 100));
    return ok;
  }
  // the numbers from the plan: the same table as with the Python picture
  function boardNumbers(A, v) {
    function sp(x) { return Array.isArray(x) ? x[isGerman ? 1 : 0] : String(x); }
    return (A.tplan.werte ? A.tplan.werte(v) : []).map(function (p) { return p && [sp(p[0]), sp(p[1]), p[2]]; });
  }
  // the ends and the middle of (at most three) controls once through the table: it keeps the largest height from the start
  function roomForNumbers(A) {
    var all = [{}];
    A.tspec.slice(0, 3).forEach(function (x) {
      var at = x.art === 'menu' ? x.options.map(function (o) { return o[1]; }) : [x.min, x.art === 'int' ? Math.round((x.min + x.max) / 2) : (x.min + x.max) / 2, x.max], next = [];
      all.forEach(function (o) { at.forEach(function (val) { var n = {}; for (var k in o) n[k] = o[k]; n[x.name] = val; next.push(n); }); }); all = next;
    });
    all.forEach(function (o) { var v = {}, k; for (k in A.tv) v[k] = A.tv[k]; for (k in o) v[k] = o[k]; drawNumbers(A, boardNumbers(A, v)); });
  }
  function boardHeader(A) {
    var list = boardNumbers(A, A.tv);
    if (A.numbersWidth !== A.abl.clientWidth && A.abl.clientWidth) roomForNumbers(A);
    drawNumbers(A, list);
    if (A.svg) A.svg.setAttribute('aria-label', txt(A.fig.querySelector('.l-abb-t') || mk('i')) + numbersAloud(list));
  }
  function boardSliders(A) {
    (A.tz || []).forEach(function (Z0) {
      var x = Z0.x, val = A.tv[x.name];
      if (Z0.r) {
        if (+Z0.r.value !== val) Z0.r.value = String(val);
        var pc = x.max > x.min ? (val - x.min) / (x.max - x.min) * 100 : 0; Z0.r.style.setProperty('--p', pc + '%');
        var vt = boardNumber(x, val); Z0.out.textContent = vt; Z0.r.setAttribute('aria-valuetext', (x.desc || x.name) + ' ' + vt);
      }
      if (Z0.seg) [].forEach.call(Z0.seg.children, function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-wert') === JSON.stringify(val))); });
    });
  }
  function sliderFrames(A) {
    var el = A.sl, rs = [].slice.call(el.querySelectorAll('.nbrw-range')), os = [].slice.call(el.querySelectorAll('.nbrw-val'));
    var LV0 = sliderPython(A.nr), want = null;
    // shape: one row per slider (name · slider · value), menus as segments
    var lines = mk('div', 'l-regler');
    rs.forEach(function (r, q) {
      var o = os[q], desc = o ? o.getAttribute('data-desc') : (r.getAttribute('aria-label') || '');
      var z = mk('div', 'l-rz'); z.setAttribute('data-q', String(q));
      var lab = mk('label', 'l-rname', desc); var rid = 'l-r-' + ID + '-' + A.nr + '-' + q; r.id = rid; lab.htmlFor = rid;
      r.removeAttribute('style'); r.classList.add('l-range');
      if (o) { o.removeAttribute('style'); o.classList.add('l-rwert'); o.setAttribute('for', rid); }
      z.appendChild(lab); z.appendChild(r); if (o) z.appendChild(o);
      var sk = mk('div', 'l-skala'); sk.setAttribute('aria-hidden', 'true'); z.appendChild(sk);
      lines.appendChild(z);
      r.addEventListener('input', function () { if (!el.__nbrwShow) want = r; });
    });
    el.insertBefore(lines, el.firstChild);
    var hint = mk('span', 'l-abb-hinweis', dragHint(lines)); A.fuss.appendChild(hint);
    var buttons = mk('span', 'l-abb-knoepfe'); A.fuss.appendChild(buttons);
    if (!W.DecompressionStream || !W.Blob || !W.Response) return;
    el.setAttribute('data-live', 'vorschau');
    inflate(el.getAttribute('data-z')).then(function (P) {
      keepCaptionRoom(A, P.f);
      var cur0 = -1, live = null, liveP = null, busy = false, again = false, lt = 0;
      var par = LV0 ? rs.map(function (r, q) {
        var c = P.c[q] || { l: [] }, p0 = LV0.params[q] || {}, nums = c.l.map(jn), isN = nums.every(function (x) { return x != null; });
        return { name: p0.name || r.getAttribute('aria-label'), num: isN && p0.min != null && p0.max != null, nums: nums,
                 min: +p0.min, max: +p0.max, step: +p0.step || 0, value: p0.value != null ? +p0.value : nums[c.d] };
      }) : null;
      var menu = rs.map(function (r, q) { var c = P.c[q] || { l: [] }; return !c.l.every(function (x) { return jn(x) != null; }); });
      function fmt(q, x) { var s = par[q].step, m = /\.(\d+)$/.exec(String(s)), d = s > 0 && s < 1 ? (m ? Math.min(6, m[1].length) : 3) : 0; return numberText(x, d); }
      function isLive(q) { return !!(par && par[q] && par[q].num && live); }
      function value(q, v) { var c = P.c[q]; return isLive(q) ? fmt(q, +v) : String(c.l[v] != null ? c.l[v] : v).replace(/^-/, '−') + (c.u || ''); }   // c.u: text after the value („2 von 3“)
      function kw() {
        var o = {};
        // a menu: the value the program knows (spec), not the shown word
        rs.forEach(function (r, q) { var own = menu[q] && LV0.spec[q] && (LV0.spec[q].options || [])[+r.value]; if (own) { o[par[q].name] = own[1]; return; } o[par[q].name] = isLive(q) ? +r.value : (jn(P.c[q].l[+r.value]) != null ? jn(P.c[q].l[+r.value]) : P.c[q].l[+r.value]); });
        return o;
      }
      function pct(r) { var a = +r.min, b = +r.max, v = +r.value; return b > a ? (v - a) / (b - a) * 100 : 0; }
      function scale(q) {
        var r = rs[q], sk = lines.children[q].querySelector('.l-skala'), c = P.c[q];
        if (menu[q]) { sk.innerHTML = ''; return; }
        if (isLive(q)) sk.innerHTML = '<span>' + esc(numberText(+r.min)) + '</span><span>' + esc(numberText(+r.max)) + '</span>';
        else sk.innerHTML = '<span>' + esc(String(c.l[0]).replace(/^-/, '−')) + '</span><span>' + esc(String(c.l[c.l.length - 1]).replace(/^-/, '−')) + '</span>';
      }
      function paintValues() {
        rs.forEach(function (r, q) {
          var o = os[q]; r.style.setProperty('--p', pct(r) + '%');
          var vt = value(q, r.value); if (o) o.textContent = vt;
          r.setAttribute('aria-valuetext', (o ? o.getAttribute('data-desc') + ' ' : '') + vt);
          var seg = lines.children[q].querySelector('.l-seg');
          if (seg) [].forEach.call(seg.children, function (b, i) { b.setAttribute('aria-pressed', String(String(i) === String(r.value))); });
        });
      }
      function show(s, j) {
        var c = P.c[s]; if (!c) return;
        rs[s].value = String(j);
        if (!live) rs.forEach(function (r, q) { if (q !== s) r.value = String(P.c[q].d); });     // preview: one slider at a time
        paintValues();
        if (!live) { var fi = c.i[+j] || 0; if (fi !== cur0 && P.f[fi] != null) { showFrame(A, P.f[fi]); cur0 = fi; } el.setAttribute('data-frame', String(fi)); }
        if (LV0) ask();
      }
      function ask() {
        if (el.getAttribute('data-live') === 'aus') return;
        if (!live) {
          var mayRun = pyOk || (HULL && !isNarrow() && LV0);
          if (!liveP && mayRun) {
            el.setAttribute('data-live', 'laedt');
            var shown = pyShow(function (x) { hint.textContent = x; });
            liveP = pyWith(LV0.pkgs).then(function (Py) {
              shown(); hint.textContent = w('abbLaedt');
              return W.Promise.resolve().then(function () {
                var ns = Py.globals.get('dict')();
                return Py.runPythonAsync(LV0.code, { globals: ns }).then(function () {
                  live = { P: Py, ns: ns }; el.setAttribute('data-live', 'live'); hint.textContent = w('abbLive');
                  rs.forEach(function (r, q) { if (par[q].num) { var v0 = par[q].nums[+r.value]; r.min = String(par[q].min); r.max = String(par[q].max); r.step = par[q].step > 0 ? String(par[q].step) : 'any'; r.value = String(v0 != null ? v0 : par[q].value); r.setAttribute('data-live-range', '1'); scale(q); } });
                  paintValues(); ask();
                });
              });
            }).then(null, function () { shown(); liveP = null; el.setAttribute('data-live', 'aus'); hint.textContent = dragHint(lines); });
          }
          return;
        }
        if (busy) { again = true; return; }
        busy = true; var my = ++lt, args = JSON.stringify(kw());
        var call = LV0.html ? LV0.html + '(**__import__("json").loads(' + JSON.stringify(args) + '))' : '_nbrw_svg(' + LV0.fn + ', __import__("json").loads(' + JSON.stringify(args) + '))';
        call = '(globals().__setitem__("_NBRW_HANDY_JETZT", ' + (isPhoneNow() ? 'True' : 'False') + '), ' + call + ')[1]';   // R9: on the phone the phone version
        live.P.runPythonAsync(call, { globals: live.ns }).then(function (h) {
          h = String(h && h.toString ? h.toString() : h || '');
          if (my === lt && /<svg[\s>]/.test(h)) { showFrame(A, h); cur0 = -1; el.setAttribute('data-frame', 'live'); el.setAttribute('data-live-kw', args); }
        }, function () {}).then(function () { busy = false; if (again) { again = false; ask(); } });
      }
      rs.forEach(function (r, q) {
        if (menu[q]) {        // a menu: segments instead of a slider
          var seg = mk('div', 'l-seg'); seg.setAttribute('role', 'group'); seg.setAttribute('aria-label', os[q] ? os[q].getAttribute('data-desc') : '');
          P.c[q].l.forEach(function (lab, i) { seg.appendChild(btn('l-segb', esc(lab), function () { r.value = String(i); show(q, i); }, null)); });
          var z = lines.children[q]; z.classList.add('l-rz-menu'); r.hidden = true; if (os[q]) os[q].hidden = true; z.insertBefore(seg, z.querySelector('.l-skala'));
        }
        r.addEventListener('input', function () { show(q, isLive(q) ? +r.value : Math.round(+r.value)); });
        r.addEventListener('pointerdown', function () { if (LV0 && !live) ask(); });
        scale(q);
      });
      A.reset = function () { rs.forEach(function (r, q) { r.value = String(isLive(q) ? par[q].nums[P.c[q].d] : P.c[q].d); }); show(0, +rs[0].value); };
      buttons.appendChild(btn('l-link', ic('zurueck', 'l-k') + esc(w('zurueck')), function () { A.reset(); }));
      codeButton(A, buttons); hint.textContent = dragHint(lines);      // menus are known now
      el.setAttribute('data-ready', '1');
      el.__nbrwShow = function (s, j) { show(s, par && par[s] && par[s].num && live ? par[s].nums[j] : j); };
      paintValues();
      if (want) show(+want.getAttribute('data-s'), +want.value);
    }, function () {});
  }
  // „Code der Abbildung“: the author's drawing function (Python) — also with the board, so that one sees what is drawn
  function codeButton(A, buttons) {
    var LV0 = sliderPython(A.nr); if (!LV0 || !SETTINGS.code) return;
    var src = renderSource(LV0.code);
    if (src) buttons.appendChild(btn('l-link', ic('code', 'l-k') + esc(w('abbCode')), function (b) {
      if (A.codeBox) { A.codeBox.remove(); A.codeBox = null; b.setAttribute('aria-expanded', 'false'); return; }
      var box = mk('div', 'l-editor l-abb-code');
      box.appendChild(mkh('div', 'l-ek', '<span>' + ic('code', 'l-k') + esc(w('abbCodeT')) + '</span>'));
      box.appendChild(lineBox(src, false)); A.fuss.parentNode.insertBefore(box, A.fuss.nextSibling); A.codeBox = box; b.setAttribute('aria-expanded', 'true');
    }));
  }
  function renderSource(code) {      // only the author's drawing function (def _render…), not the toolkit's helpers
    var m = /^def (_render\w*|render\w*)\([\s\S]*?(?=^\S)/m.exec(code + '\n#');
    return m ? m[0].replace(/\s+$/, '') : '';
  }

  function dragHint(lines) { return w(!lines.querySelector('.l-range:not([hidden])') ? 'abbKnopf' : isNarrow() ? 'abbZiehenH' : 'abbZiehen'); }      // n2: a phone has no arrow keys
