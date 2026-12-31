  // ---------------------------------------------------------------- progress to the app (R2 interface + attempts/time/errors)
  var progressLast = null, progressTimer = 0, PROGRESS_TIMES_KEY = 'fortschritt.zeit';
  function progressTimes() { try { return JSON.parse(load(PROGRESS_TIMES_KEY, '{}')) || {}; } catch (e) { return {}; } }
  function progressRead() {
    var out = {}, re = /^(task|code|hint|dset)\.(.+)$/, rz = /^zahl\.(task|code)\.(.+)$/, rg = /^gelesen\.k([1-9][0-9]{0,2})$/;
    try {
      for (var i = 0; i < W.localStorage.length; i++) {
        var k = W.localStorage.key(i); if (!k || k.indexOf(K + '.') !== 0) continue;
        var kk = k.slice(K.length + 1), v = W.localStorage.getItem(k), m = re.exec(kk), z = rz.exec(kk), g = rg.exec(kk);
        if (g) { if (v === '1') out['lesen.k' + g[1]] = { status: 'gelesen' }; }   // R9: „gelesen“ per chapter (protocol: lesen.k<n>)
        else if (m) {
          var a = (m[1] === 'code' ? 'code.' : 'task.') + m[2], o = out[a] || (out[a] = {});
          if (m[1] === 'task' || m[1] === 'code') o.status = v; else if (m[1] === 'hint') o.hinweise = parseInt(v, 10) || 0; else o.stufe = v;
        } else if (z) {
          var b = z[1] + '.' + z[2], q = null; try { q = JSON.parse(v); } catch (e) {}
          if (q && typeof q === 'object') { var o2 = out[b] || (out[b] = {}); if (q.versuche > 0) o2.versuche = Math.floor(q.versuche); if (q.zeit > 0) o2.zeit = Math.floor(q.zeit); if (q.fehler) o2.fehler = String(q.fehler).slice(0, 80); }
        }
      }
    } catch (e) {}
    Object.keys(out).forEach(function (a) { if (!out[a].status && !out[a].hinweise && !out[a].stufe && !out[a].versuche) delete out[a]; });
    return out;
  }
  function progressSend(state, full) {
    if (noProgress() || !APP_ORIGIN || (!Object.keys(state).length && !full)) return;
    toApp({ digiFortschritt: { nb: ID, version: root.getAttribute('data-nbrw-v') || (W.DIGICHEMJN && W.DIGICHEMJN.v) || '', stand: state, voll: !!full,
      gesamt: tasks.filter(function (t) { return (t.kind === 'calc' && SETTINGS.rechnen) || (t.kind === 'code' && SETTINGS.code); }).length } });
  }
  function progressDiff() {
    progressTimer = 0; if (!progressLast) return;
    var now0 = progressRead(), z = progressTimes(), t = now(), d = {}, n = 0;
    Object.keys(now0).concat(Object.keys(progressLast)).forEach(function (a) {
      if (d[a] !== undefined) return;
      var x = now0[a] ? JSON.stringify(now0[a]) : null, y = progressLast[a] ? JSON.stringify(progressLast[a]) : null;
      if (x === y) return;
      z[a] = t; d[a] = { stand: now0[a] || null, geaendert: t }; n++;
    });
    progressLast = now0;
    if (n) { try { W.localStorage.setItem(K + '.' + PROGRESS_TIMES_KEY, JSON.stringify(z)); } catch (e) {} progressSend(d, false); }
  }
  function progressSoon() { if (progressLast && !progressTimer) progressTimer = W.setTimeout(progressDiff, 250); }
  function progressFull() { if (!progressLast) return; var z = progressTimes(), d = {}; Object.keys(progressLast).forEach(function (a) { d[a] = { stand: progressLast[a], geaendert: z[a] || 1 }; }); progressSend(d, true); }
  function progressApply(q) {
    if (UNTRACKED) return;      // n2: an older state of the account is ignored
    var z2 = progressTimes(), n = 0, STS = { open: 1, wrong: 1, skipped: 1, solved: 1 };
    var newlyRead = 0;
    Object.keys(q.stand).forEach(function (a) {
      var lg = /^lesen\.k([1-9][0-9]{0,2})$/.exec(a), it0 = q.stand[a];   // R9: „gelesen“ from the account (other device)
      if (lg) {
        if (!it0 || typeof it0 !== 'object' || typeof it0.geaendert !== 'number' || !(it0.geaendert > (z2[a] || 0))) return;
        if (it0.stand && it0.stand.status === 'gelesen') { try { W.localStorage.setItem(K + '.gelesen.k' + lg[1], '1'); } catch (x) {} }
        else if (it0.stand === null) { try { W.localStorage.removeItem(K + '.gelesen.k' + lg[1]); } catch (x) {} }
        else return;
        z2[a] = it0.geaendert; n++; newlyRead++; return;
      }
      var m = /^(task|code)\.([A-Za-z0-9_.:-]{1,119})$/.exec(a), it = q.stand[a];
      if (!m || !it || typeof it !== 'object' || typeof it.geaendert !== 'number') return;
      if (!(it.geaendert > (z2[a] || 0))) return;
      var st = it.stand, key = m[2], rm = function (k) { try { W.localStorage.removeItem(K + '.' + k); } catch (x) {} }, put = function (k, v) { try { W.localStorage.setItem(K + '.' + k, String(v)); } catch (x) {} };
      if (st === null || typeof st !== 'object') { rm(a); rm('zahl.' + a); if (m[1] === 'task') { rm('hint.' + key); rm('dset.' + key); rm('eingabe.' + key); } }
      else {
        if (STS[st.status] && st.status !== 'open') put(a, st.status); else rm(a);
        if (m[1] === 'task' && typeof st.hinweise === 'number' && st.hinweise > 0) put('hint.' + key, Math.floor(st.hinweise));
        if (m[1] === 'task' && LEVELS.indexOf(st.stufe) >= 0) put('dset.' + key, st.stufe);
        var zz = {}; if (st.versuche > 0) zz.versuche = Math.floor(st.versuche); if (st.zeit > 0) zz.zeit = Math.floor(st.zeit); if (typeof st.fehler === 'string') zz.fehler = st.fehler.slice(0, 80);
        if (Object.keys(zz).length) put('zahl.' + a, JSON.stringify(zz));
      }
      z2[a] = it.geaendert; n++;
    });
    if (!n) return;
    try { W.localStorage.setItem(K + '.' + PROGRESS_TIMES_KEY, JSON.stringify(z2)); } catch (x) {}
    tasks.forEach(function (t) { t.hint = Math.max(0, parseInt(load('hint.' + t.key, '0'), 10) || 0); });
    gate(); if (newlyRead) { try { paintToc(); } catch (x) {} }
    var still = function () { if (progressTimer) { W.clearTimeout(progressTimer); progressTimer = 0; } progressLast = progressRead(); };
    still(); W.setTimeout(still, 0);
  }

  // ---------------------------------------------------------------- progress code (as in Lab: progress_code, same key)
  var PCKEY = 'digichemjn/progress-code/2026-09', PCS = { open: 'o', locked: 'o', solved: 'd', skipped: 's', wrong: 'f' }, PCB = { o: '', d: 'solved', s: 'skipped', f: 'wrong' };
  function pcOrder() { var o = DATA && DATA.gating && W.Array.isArray(DATA.gating.order) ? DATA.gating.order.slice() : []; if (!o.length) tasks.forEach(function (t) { if (t.key && o.indexOf(t.key) < 0) o.push(t.key); }); return o; }
  function pcTag(body) {
    if (!(W.crypto && W.crypto.subtle && W.TextEncoder)) return W.Promise.reject(new Error('insec'));
    var E = new W.TextEncoder(), C = W.crypto.subtle;
    return C.importKey('raw', E.encode(PCKEY), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']).then(function (k) { return C.sign('HMAC', k, E.encode(body)); })
      .then(function (s) { var u = new W.Uint8Array(s), h = ''; for (var i = 0; i < 4; i++) h += (u[i] < 16 ? '0' : '') + u[i].toString(16); return h; });
  }
  function b64u(s) { var u = new W.TextEncoder().encode(s), b = ''; for (var i = 0; i < u.length; i++) b += String.fromCharCode(u[i]); return W.btoa(b).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
  function unb64u(s) { s = s.replace(/-/g, '+').replace(/_/g, '/'); var r = W.atob(s + '==='.slice((s.length + 3) % 4)), u = new W.Uint8Array(r.length); for (var i = 0; i < r.length; i++) u[i] = r.charCodeAt(i); return new W.TextDecoder('utf-8', { fatal: true }).decode(u); }
  function pcCode() {
    var o = pcOrder();      // Stufe 9i: the fourth part (accuracy per task) is fixed to „s“ — the same length as before, older readers read it
    var body = (ID || 'nb') + '|' + o.map(function (k) { return PCS[stKey('calc', k)] || 'o'; }).join('') + '|' + o.map(function (k) { return PCS[stKey('code', k)] || 'o'; }).join('') + '|' + o.map(function () { return 's'; }).join('');
    return pcTag(body).then(function (tg) { return b64u(body + '|' + tg); });
  }
  function pcApply(code) {
    var raw = String(code || '').replace(/\s+/g, ''), body, tag, p;
    try { var sg = unb64u(raw), cut = sg.lastIndexOf('|'); body = sg.slice(0, cut); tag = sg.slice(cut + 1); p = body.split('|'); if (cut < 0 || p.length < 3) throw 0; }
    catch (e) { return W.Promise.resolve([false, w('cBad')]); }
    return pcTag(body).then(function (tg) {
      if (tg !== tag) return [false, w('cTag')];
      if (p[0] !== (ID || 'nb')) return [false, f('cOther', JSON.stringify(p[0]))];
      var o = pcOrder(), a = p[1], c = p[2];      // Stufe 9i: p[3] (accuracy) is no longer read; old codes stay valid
      if (a.length !== o.length || c.length !== o.length) return [false, f('cLen', a.length, o.length)];
      if (/[^odsf]/.test(a + c)) return [false, w('cBad')];
      o.forEach(function (k, n) {
        [['task.', a.charAt(n)], ['code.', c.charAt(n)]].forEach(function (q) { if (PCB[q[1]]) save(q[0] + k, PCB[q[1]]); else del(q[0] + k); });
        if (!PCB[a.charAt(n)]) del('dset.' + k);
      });
      gate(); progressDiff();
      return [true, f('cOk', o.length)];
    }, function () { return [false, w('cInsec')]; });
  }
  function resetAll() {
    var ks = [];
    try { for (var i = 0; i < W.localStorage.length; i++) { var k = W.localStorage.key(i); if (k && k.indexOf(K + '.') === 0 && /\.(task|code|hint|dset|zahl|eingabe|src|notiz|gelesen)\./.test(k.slice(K.length))) ks.push(k); } } catch (e) {}   // R7: gelesen.<seite> included
    ks.forEach(function (k) { try { W.localStorage.removeItem(k); } catch (e) {} });
    del('ort');
    tasks.forEach(function (t) {
      t.hint = 0; t.hintAuf = false; t.sol = false; if (t.rueck) t.rueck.hidden = true; t.fb.textContent = '';
      if (t.felder) t.felder.forEach(function (fd) { fd.inp.value = ''; fd.fm.textContent = ''; fd.inp.classList.remove('l-ok'); fd.inp.removeAttribute('aria-invalid'); });
      [].forEach.call(t.el.querySelectorAll('input[type=radio]'), function (x) { x.checked = false; });
      if (t.kind === 'code') { t.ta.value = t.stub; t.draw(); t.aus.hidden = true; }
    });
    KS.forEach(function (kc) { kc.ende.__sig = ''; });
    gate(); progressSoon();
  }

