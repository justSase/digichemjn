  // ---------------------------------------------------------------- Python (Pyodide, only in the browser)
  // One loader for the coding tasks and the live figures. Every file is first fetched here, piece by piece: so the page can say
  // how much has arrived, it gives up only when NOTHING arrives for PY_QUIET (not after a fixed time: 60 people in one room
  // needed 84 s), and a failed file is tried again. Pyodide then takes the same files from the browser's cache and checks them itself.
  var PYV = '0.27.7', PYCDN = 'https://cdn.jsdelivr.net/pyodide/v' + PYV + '/full/';
  function pyUrl() { var u = W.DIGICHEMJN && W.DIGICHEMJN.pyodide; return typeof u === 'string' && /^https?:\/\/[^\s]+\/$/.test(u) ? u : PYCDN; }
  var pyP = null, pyOk = false;
  var PY_QUIET = 60000, PY_WAITS = [2000, 5000, 12000];
  var PY_CORE = { 'pyodide.js': 14913, 'pyodide.asm.js': 1255688, 'pyodide.asm.wasm': 10105545, 'python_stdlib.zip': 2360737, 'pyodide-lock.json': 112205 };   // bytes, unpacked
  // the packages the notebooks use, with everything they need: known beforehand, so the total does not grow on the way
  var PY_WHEEL = { 'numpy': 3061133, 'matplotlib': 6714844, 'contourpy': 112207, 'cycler': 8321, 'six': 11053, 'fonttools': 1073094, 'kiwisolver': 35233, 'packaging': 71930, 'pillow': 987254, 'pyparsing': 103246, 'python-dateutil': 229892, 'pytz': 505474, 'matplotlib-pyodide': 26183 };
  var PY_NEEDS = { numpy: ['numpy'], matplotlib: Object.keys(PY_WHEEL) };
  var pyLoad = { done: 0, total: 0, last: 0, files: {}, lock: null, tell: [] };
  function pyTell() { pyLoad.tell.forEach(function (fn) { fn(pyLoad.done, pyLoad.total); }); }
  function pyWait(ms) { return new W.Promise(function (ok) { W.setTimeout(ok, ms); }); }
  // the pause before try n (0, 1, 2): 2, 5, 12 s, a third more or less by chance, so a full room does not come back all at once;
  // a server that names its own pause (Retry-After, in seconds or as a date) is taken at its word, at most 2 minutes
  function pyPause(n, after) {
    var ms = PY_WAITS[n] * (0.67 + 0.66 * Math.random()), s = after ? (/^\s*\d+\s*$/.test(after) ? +after * 1000 : Date.parse(after) - Date.now()) : 0;
    return s > 0 ? Math.min(120000, s + 1000 * Math.random()) : ms;
  }
  function pyAgain(work, n) {      // work() again after a failure that can pass; three more tries
    n = n || 0;
    return work().then(null, function (e) {
      if ((e && e.final) || n >= PY_WAITS.length) throw e;
      return pyWait(pyPause(n, e && e.after)).then(function () { return pyAgain(work, n + 1); });
    });
  }
  function pyFail(text, final, after) { var e = new Error(text); e.final = !!final; e.after = after; return e; }
  function pyFile(name, size) {      // one file into the browser's cache; the promise gives its text for the lock file
    var F = pyLoad.files;
    if (F[name]) return F[name];
    var known = size || 0, got = 0;
    pyLoad.total += known;
    F[name] = pyAgain(function () {
      var stop = W.AbortController ? new W.AbortController() : null, t = 0, quiet = null;
      pyLoad.done -= got; got = 0; pyLoad.last = Date.now();
      return new W.Promise(function (ok, no) {
        t = W.setInterval(function () { if (Date.now() - pyLoad.last > PY_QUIET) { quiet = pyFail('nothing arrives', true); if (stop) stop.abort(); no(quiet); } }, 1000);
        W.fetch(pyUrl() + name, stop ? { signal: stop.signal } : {}).then(function (r) {
          pyLoad.last = Date.now();
          if (!r.ok) throw pyFail('HTTP ' + r.status, r.status >= 400 && r.status < 500 && r.status !== 408 && r.status !== 425 && r.status !== 429, r.headers.get('Retry-After'));
          if (!known) { known = +r.headers.get('Content-Length') || 0; pyLoad.total += known; }
          if (!r.body || !r.body.getReader || /\.json$/.test(name)) return r.text();
          var rd = r.body.getReader();
          return (function next() {
            return rd.read().then(function (x) {
              if (x.done) return '';
              pyLoad.last = Date.now(); got += x.value.length; pyLoad.done += x.value.length; pyTell();
              return next();
            });
          })();
        }).then(function (text) { pyLoad.done += known - got; got = known; pyLoad.last = Date.now(); pyTell(); ok(text); }, function (e) { no(quiet || e); });
      }).then(function (x) { W.clearInterval(t); return x; }, function (e) { W.clearInterval(t); throw e; });
    });
    F[name].then(null, function () { pyLoad.total -= known; pyLoad.done -= got; delete F[name]; });
    return F[name];
  }
  function py() {
    if (pyP) return pyP;
    var base = pyUrl();
    pyP = W.Promise.all(Object.keys(PY_CORE).map(function (n) { return pyFile(n, PY_CORE[n]); })).then(function (texts) {
      try { pyLoad.lock = JSON.parse(texts[Object.keys(PY_CORE).indexOf('pyodide-lock.json')]).packages; } catch (e) {}
      return pyAgain(function () {
        return new W.Promise(function (ok, no) {
          if (W.loadPyodide) { ok(); return; }
          var s = D.createElement('script'); s.src = base + 'pyodide.js'; s.async = true; s.crossOrigin = 'anonymous';
          s.onload = function () { if (W.loadPyodide) ok(); else no(new Error('no loader')); };
          s.onerror = function () { s.remove(); no(new Error('load')); };
          (D.head || D.documentElement).appendChild(s);
        }).then(function () { return W.loadPyodide({ indexURL: base }); });
      });
    }).then(function (P) { pyOk = true; return P; });
    pyP.then(null, function () { pyP = null; });
    return pyP;
  }
  function pyWheels(names) {      // the files of these packages and of everything they need
    var L0 = pyLoad.lock || {}, todo = names.slice(), seen = {}, out = [];
    while (todo.length) {
      var k = String(todo.pop()).toLowerCase().replace(/_/g, '-');
      if (seen[k] || !L0[k]) continue;
      seen[k] = 1; out.push({ file: L0[k].file_name, size: PY_WHEEL[k] }); todo = todo.concat(L0[k].depends || []);
    }
    return out;
  }
  // Python with these packages. A package that does not arrive after all tries: the promise fails with „pakete“.
  function pyWith(names) {
    var need = {}, ahead = 0;
    if (!pyLoad.lock) names.forEach(function (n) { (PY_NEEDS[n] || []).forEach(function (k) { if (!need[k]) { need[k] = 1; ahead += PY_WHEEL[k]; } }); });
    pyLoad.total += ahead;
    return py().then(null, function (e) { pyLoad.total -= ahead; throw e; }).then(function (P) {
      pyLoad.total -= ahead;
      if (!names.length) return P;
      return W.Promise.all(pyWheels(names).map(function (x) { return pyFile(x.file, x.size); })).then(function () {
        return pyAgain(function () { return pyPackages(function (cb) { return P.loadPackage(names, cb); }); });
      }).then(function () { return P; }, function () { throw new Error('pakete'); });
    });
  }
  function pyPackages(call) {
    var missing = [];
    return call({ errorCallback: function (m) { missing.push(String(m)); }, messageCallback: function () {} }).then(function () { if (missing.length) throw new Error('pakete'); });
  }
  // a line that shows the progress while Python loads: „Python lädt … 6 von 17 MB“; returns the function that ends it
  function pyShow(set) {
    var was = '';
    function line(done, total) {
      if (pyOk && done >= total) return;      // everything is there: nothing to announce
      var mb = function (x) { return String(Math.round(x / 1e6)); };
      var text = total > 1e6 && done < total ? f('pyLaedtMB', mb(done), mb(total)) : w('pyLaedt');
      if (text !== was) { was = text; set(text); }
    }
    line(pyLoad.done, pyLoad.total); pyLoad.tell.push(line);
    return function () { pyLoad.tell = pyLoad.tell.filter(function (x) { return x !== line; }); };
  }

