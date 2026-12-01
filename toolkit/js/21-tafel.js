/* Stufe 3 (28.11.2026, Werkstatt N) — DIE TAFEL: der Browser zeichnet eine Abbildung mit Reglern selbst, ohne Python.
   Sase-Vorschläge: „In Abbildung 2.1 springt die Zahl beim Ziehen hin und her“, „Beim Ziehen am Regler springt die Zahl erst
   nach einer Weile um“. Vorher zeigte der Leser 3–6 vorgerechnete Bilder je Regler (data-z) und wartete danach auf Python im
   Browser (Pyodide, 10–30 s beim ersten Mal); jetzt zeichnet er jeden Wert sofort (< 16 ms je Ziehschritt).
   Wie: Python liefert den RAHMEN (das Bild der Startwerte, Pixel für Pixel wie bisher). Jedes Element des Autors trägt dort eine
   gid „nbt-d<achse>-<n>“, jede Achse eine unsichtbare Bezugslinie „nbt-a<achse>“ von (xmin, ymin) nach (xmax, ymax). binde()
   nimmt die Elemente des Autors heraus, legt je Achse eine Ebene an ihre Stelle und liest aus der Bezugslinie, wo ein Datenpunkt im
   SVG liegt (auch in der Handy-Fassung und nach abbFix). male() zeichnet den Plan der Abbildung (22-plaene.js) in diese Ebenen:
   Linien, Punkte, Flächen und Texte in den Einheiten und Stilen von matplotlib (Linienbreite in pt, Strichmuster × Breite, Marken
   mit 1 pt Rand, Schrift ≥ 12,5 pt wie fig_to_html), Farben als dieselben Variablen (--nbplot-*): Hell und Dunkel folgen dem Leser.
   Ziehen: Griffe des Plans (ein Punkt, der Rand eines Balkens …) — Zeiger in der Nähe (≤ 24 px, Finger 30 px) greift, die Werte
   stehen daneben, losgelassen bleibt es stehen. Wo etwas fehlt (keine Bezugslinie, kein Plan, Fehler im Plan), gibt binde()/male()
   false zurück und der Leser bleibt bei den Bildern des Baus (Python). Keine Daten verlassen die Seite. */
(function () {
  var W = window;
  if (W.__nbTafel) return;
  var NS = 'http://www.w3.org/2000/svg';
  // dieselben Variablen wie toolkit _PLOT_VARS (das alte Hex bleibt Rückfall)
  var FARBE = { z: ['--nbplot-z', '#e0563f'], z2: ['--nbplot-acc', '#3f93d1'], sum: ['--nbplot-sum', '#37a06a'], aux: ['--nbplot-aux', '#b06fd0'],
                warn: ['--nbplot-warn', '#d99b2b'], ghost: ['--nbplot-ghost', '#9aa4ae'], ink: ['--nbplot-ink', '#8a94a0'] };
  function farbe(c) { var f = FARBE[c]; return f ? 'var(' + f[0] + ', ' + f[1] + ')' : (c || 'none'); }
  var FONT = "var(--nbplot-font, 'DejaVu Sans', sans-serif)";
  var MIN_FS = 12.5;            // fig_to_html: keine Schrift unter 12,5 pt (dpi 100)
  var MUSTER = { '--': [3.7, 1.6], ':': [1, 1.65], '-.': [6.4, 1.6, 1, 1.6] };   // matplotlib lines.*_pattern, × Linienbreite
  var NR = 0;

  function el(tag, at) { var e = document.createElementNS(NS, tag); if (at) for (var k in at) if (at[k] != null) e.setAttribute(k, at[k]); return e; }
  function r2(x) { return Math.round(x * 100) / 100; }
  function zahlen(s) { return (String(s || '').match(/-?\d+(?:\.\d+)?(?:e[-+]?\d+)?/gi) || []).map(Number); }
  function lin(a, b, n) { var o = []; for (var i = 0; i < n; i++) o.push(n > 1 ? a + (b - a) * i / (n - 1) : a); return o; }
  function idNr(e) { var m = /nbt-([da])(\d+)(?:-(\d+))?$/.exec(e.getAttribute('id') || ''); return m ? { art: m[1], ax: +m[2] } : null; }

  function neu(o) {
    var T = { plan: o.plan, daten: o.daten || {}, svg: null, ax: [], griffe: [], aktiv: -1, zieht: false, ms: 0, v: null, nr: ++NR };
    var A0 = o.daten && o.daten.a;      // Grenzen je Achse aus dem Bau: [x0, x1, y0, y1, xlog, ylog]

    // ---------------------------------------------------------------- an ein SVG binden
    T.binde = function (svg, achsen) {
      T.svg = null; T.ax = [];
      if (!svg) return false;
      var lim = achsen || A0 || [];
      var refs = [].slice.call(svg.querySelectorAll('[id*="nbt-a"]')).filter(function (g) { var x = idNr(g); return x && x.art === 'a'; });
      if (!refs.length) return false;
      refs.forEach(function (g) {
        var i = idNr(g).ax, p = g.tagName.toLowerCase() === 'path' ? g : g.querySelector('path'), L = lim[i];
        if (!p || !L) return;
        var z = zahlen(p.getAttribute('d'));
        if (z.length < 4) return;
        T.ax[i] = { X0: z[0], Y0: z[1], X1: z[2], Y1: z[3], x0: L[0], x1: L[1], y0: L[2], y1: L[3], xlog: !!L[4], ylog: !!L[5],
                    clip: p.getAttribute('clip-path') || null, ref: g, ebene: null };
      });
      if (!T.ax.length || T.ax.some(function (a) { return !a; })) return false;
      // die Elemente des Autors heraus, an die Stelle des ersten je Achse eine Ebene
      var dyn = [].slice.call(svg.querySelectorAll('[id*="nbt-d"]')).filter(function (g) { var x = idNr(g); return x && x.art === 'd'; });
      T.ax.forEach(function (a, i) {
        var erst = null;
        dyn.forEach(function (g) { if (!erst && idNr(g).ax === i) erst = g; });
        var e = el('g', { 'class': 'nbt-ebene', 'data-ax': String(i) });
        var ort = erst || a.ref;
        ort.parentNode.insertBefore(e, ort);
        a.ebene = e;
        a.clipG = el('g', a.clip ? { 'clip-path': a.clip } : null); a.freiG = el('g');
        e.appendChild(a.clipG); e.appendChild(a.freiG);
        a.defs = el('defs'); e.insertBefore(a.defs, e.firstChild);
      });
      dyn.forEach(function (g) { if (g.parentNode) g.parentNode.removeChild(g); });
      T.svg = svg;
      svg.classList.add('nbt-tafel');
      anfassen(svg);
      return true;
    };

    // ---------------------------------------------------------------- Daten → SVG
    function sx(a, x) { var u = a.xlog ? Math.log10(x) : x, u0 = a.xlog ? Math.log10(a.x0) : a.x0, u1 = a.xlog ? Math.log10(a.x1) : a.x1; return a.X0 + (u - u0) / (u1 - u0) * (a.X1 - a.X0); }
    function sy(a, y) { var u = a.ylog ? Math.log10(Math.max(y, 1e-300)) : y, u0 = a.ylog ? Math.log10(a.y0) : a.y0, u1 = a.ylog ? Math.log10(a.y1) : a.y1; return a.Y0 + (u - u0) / (u1 - u0) * (a.Y1 - a.Y0); }
    function dx(a, X) { var u0 = a.xlog ? Math.log10(a.x0) : a.x0, u1 = a.xlog ? Math.log10(a.x1) : a.x1, u = u0 + (X - a.X0) / (a.X1 - a.X0) * (u1 - u0); return a.xlog ? Math.pow(10, u) : u; }
    function dy(a, Y) { var u0 = a.ylog ? Math.log10(a.y0) : a.y0, u1 = a.ylog ? Math.log10(a.y1) : a.y1, u = u0 + (Y - a.Y0) / (a.Y1 - a.Y0) * (u1 - u0); return a.ylog ? Math.pow(10, u) : u; }
    // Maßstab: SVG-Einheiten (pt) je Dateneinheit — für Kreise in Daten (Venn) bei gleichem Maßstab
    function kx(a) { return Math.abs((a.X1 - a.X0) / (a.x1 - a.x0)); }

    // ---------------------------------------------------------------- Zeichenbefehle (wie matplotlib)
    var OPS = [];
    function strich(o, lw) {
      var s = 'fill: none; stroke: ' + farbe(o.c) + '; stroke-width: ' + lw;
      var ls = o.ls || '-';
      if (ls !== '-' && ls !== 'solid') {
        var m = Array.isArray(ls) ? ls : MUSTER[ls];
        if (m) s += '; stroke-dasharray: ' + m.map(function (x) { return r2(x * lw); }).join(' ');
        s += '; stroke-linecap: butt';
      } else s += '; stroke-linecap: ' + (o.cap || 'square');
      if (o.a != null && o.a < 1) s += '; stroke-opacity: ' + o.a;
      return s;
    }
    var Z = {
      // Linie durch Datenpunkte (ax.plot ohne Marke)
      linie: function (i, xs, ys, o) {
        o = o || {}; var a = T.ax[i], lw = o.lw == null ? 1.5 : o.lw, d = '';
        for (var k = 0; k < xs.length; k++) d += (k ? 'L' : 'M') + r2(sx(a, xs[k])) + ' ' + r2(sy(a, ys[k]));
        OPS.push({ i: i, z: o.z == null ? 2 : o.z, clip: o.clip !== false, e: el('path', { d: d, style: strich(o, lw) }) });
      },
      // Marken: o Kreis, s Quadrat, v Dreieck (Spitze unten); Größe ms in pt, Rand 1 pt in derselben Farbe
      punkte: function (i, xs, ys, o) {
        o = o || {}; var a = T.ax[i], ms = o.ms == null ? 6 : o.ms, h = ms / 2, d = '', seen = {};
        for (var k = 0; k < xs.length; k++) {
          var X = sx(a, xs[k]), Y = sy(a, ys[k]);
          if (o.dicht) { var key = Math.round(X * 4) + ',' + Math.round(Y * 4); if (seen[key]) continue; seen[key] = 1; }
          if (o.m === 's') d += 'M' + r2(X - h) + ' ' + r2(Y - h) + 'h' + ms + 'v' + ms + 'h' + (-ms) + 'z';
          else if (o.m === 'v') d += 'M' + r2(X) + ' ' + r2(Y + h) + 'L' + r2(X - h) + ' ' + r2(Y - h) + 'L' + r2(X + h) + ' ' + r2(Y - h) + 'z';
          else d += 'M' + r2(X - h) + ' ' + r2(Y) + 'a' + h + ' ' + h + ' 0 1 0 ' + ms + ' 0a' + h + ' ' + h + ' 0 1 0 ' + (-ms) + ' 0z';
        }
        var c = farbe(o.c), s = 'fill: ' + c + '; stroke: ' + c + '; stroke-width: ' + (o.mew == null ? 1 : o.mew) + (o.a != null && o.a < 1 ? '; fill-opacity: ' + o.a + '; stroke-opacity: ' + o.a : '');
        OPS.push({ i: i, z: o.z == null ? 2 : o.z, clip: o.clip !== false, e: el('path', { d: d, style: s + (o.m === 's' ? '; stroke-linejoin: miter' : '') }) });
      },
      // Fläche aus Ringen (je Ring [[x, y], …]); mehrere Ringe mit evenodd = Löcher (statt der weißen Masken des Python-Bilds)
      flaeche: function (i, ringe, o) {
        o = o || {}; var a = T.ax[i], d = '';
        ringe.forEach(function (R) { R.forEach(function (p, k) { d += (k ? 'L' : 'M') + r2(sx(a, p[0])) + ' ' + r2(sy(a, p[1])); }); d += 'z'; });
        var s = 'fill: ' + farbe(o.c) + (o.a != null && o.a < 1 ? '; fill-opacity: ' + o.a : '') + '; fill-rule: evenodd; stroke: none';
        OPS.push({ i: i, z: o.z == null ? 1 : o.z, clip: o.clip !== false, e: el('path', { d: d, style: s }) });
      },
      // Rechteck (Rahmen von M, Balken): ohne Füllung mit Rand, oder gefüllt
      rechteck: function (i, x, y, w, h, o) {
        o = o || {}; var a = T.ax[i], X0 = sx(a, x), X1 = sx(a, x + w), Y0 = sy(a, y), Y1 = sy(a, y + h);
        var at = { x: r2(Math.min(X0, X1)), y: r2(Math.min(Y0, Y1)), width: r2(Math.abs(X1 - X0)), height: r2(Math.abs(Y1 - Y0)) };
        at.style = o.fill ? 'fill: ' + farbe(o.c) + (o.a != null && o.a < 1 ? '; fill-opacity: ' + o.a : '') + '; stroke: none'
                          : strich({ c: o.ec || o.c, ls: o.ls, a: o.a, cap: 'butt' }, o.lw == null ? 1 : o.lw).replace('stroke-linecap: square', 'stroke-linecap: butt');
        OPS.push({ i: i, z: o.z == null ? 1 : o.z, clip: o.clip !== false, e: el('rect', at) });
      },
      // Text wie ax.text: Größe in pt (≥ 12,5), ha left|center|right, va baseline|center|bottom|top
      text: function (i, x, y, s, o) {
        o = o || {}; var a = T.ax[i], fs = Math.max(MIN_FS, o.fs || 10);
        var anc = { left: 'start', center: 'middle', right: 'end' }[o.ha || 'left'];
        var bl = { baseline: 'alphabetic', center: 'central', bottom: 'text-after-edge', top: 'text-before-edge' }[o.va || 'baseline'];
        var t = el('text', { x: r2(sx(a, x) + (o.px || 0)), y: r2(sy(a, y) + (o.py || 0)), 'data-l-fs': String(fs),
          style: 'font-size: ' + fs + 'px; font-family: ' + FONT + '; text-anchor: ' + anc + '; dominant-baseline: ' + bl + '; fill: ' + farbe(o.c || 'ink')
                 + (o.bold ? '; font-weight: 700' : '') + (o.a != null && o.a < 1 ? '; fill-opacity: ' + o.a : '') + (o.halo ? '; paint-order: stroke; stroke: var(--flaeche, #ffffff); stroke-width: 4px; stroke-linejoin: round' : '') });
        t.textContent = s;
        OPS.push({ i: i, z: o.z == null ? 3 : o.z, clip: false, e: t, kreis: o.kreis ? { c: o.kreis, fs: fs } : null });
      },
      // Hilfen für Pläne
      lin: lin,
      kreis: function (cx, cy, r, n, a0, a1) { var th = lin(a0 == null ? 0 : a0, a1 == null ? 2 * Math.PI : a1, n || 120); return th.map(function (t) { return [cx + r * Math.cos(t), cy + r * Math.sin(t)]; }); },
      ax: function (i) { var a = T.ax[i]; return { x0: a.x0, x1: a.x1, y0: a.y0, y1: a.y1 }; }
    };
    T.Z = Z;

    // ---------------------------------------------------------------- malen
    T.male = function (v, fsMin) {
      if (!T.svg) return false;
      var t0 = (W.performance && W.performance.now) ? W.performance.now() : Date.now();
      T.v = v; OPS = []; Z.de = !!(o.de && o.de());
      try { T.plan.zeichne(Z, v); } catch (e) { T.fehler = String(e && e.message || e); return false; }
      T.ax.forEach(function (a) { a.clipG.textContent = ''; a.freiG.textContent = ''; });
      OPS.map(function (op, k) { op.k = k; return op; }).sort(function (p, q) { return p.z - q.z || p.k - q.k; }).forEach(function (op) {
        var a = T.ax[op.i]; if (!a) return;
        (op.clip ? a.clipG : a.freiG).appendChild(op.e);
        // wie abbFix im Leser: am Desktop erbt jede Schrift die Größe der Seite (abbFix leert font-size), am Handy max(Bau, fsMin)
        if (op.e.tagName === 'text') op.e.style.fontSize = fsMin ? Math.max(+op.e.getAttribute('data-l-fs'), fsMin) + 'px' : (o.erben === false ? op.e.style.fontSize : '');
        if (op.kreis) {           // bbox=dict(boxstyle="circle,pad=0.28"): Kreis um den Text, dahinter
          var L = 0; try { L = op.e.getComputedTextLength(); } catch (e) {}
          var fs = parseFloat(getComputedStyle(op.e).fontSize) || op.kreis.fs, r = Math.max(L, fs * 1.16) / 2 + 0.28 * fs;
          var c = el('circle', { cx: op.e.getAttribute('x'), cy: op.e.getAttribute('y'), r: r2(r), style: 'fill: ' + farbe(op.kreis.c) + '; stroke: none' });
          op.e.parentNode.insertBefore(c, op.e);
        }
      });
      // Griffe: der aktive bekommt einen Ring und seinen Wert daneben
      T.griffe = (T.plan.griffe ? T.plan.griffe(v, Z.de) : []) || [];
      var g = T.griffe[T.aktiv];
      if (g && T.ax[g.ax]) {
        var a = T.ax[g.ax], X = sx(a, g.x), Y = sy(a, g.y), rr = (g.r || 6) + 5;
        a.freiG.appendChild(el('circle', { cx: r2(X), cy: r2(Y), r: rr, 'class': 'nbt-ring', style: 'fill: none; stroke: ' + farbe(g.c || 'ink') + '; stroke-width: 1.5; stroke-opacity: .9' }));
        var wt = g.wert ? g.wert(v) : ''; if (wt && o.zahl) wt = o.zahl(wt);     // Zahlen wie die Kopfwerte (deutsch: Komma, echtes Minus)
        if (wt) {
          var rechts = X < (a.X0 + a.X1) / 2, oben = Y > (a.Y0 + a.Y1) / 2;
          var t = el('text', { x: r2(X + (rechts ? rr + 4 : -rr - 4)), y: r2(Y + (oben ? -rr - 2 : rr + 12)), 'class': 'nbt-wert', 'data-l-fs': '13',
            style: 'font-size: ' + Math.max(13, fsMin || 0) + 'px; font-family: ' + FONT + '; font-weight: 700; text-anchor: ' + (rechts ? 'start' : 'end')
                   + '; fill: ' + farbe(g.c || 'ink') + '; paint-order: stroke; stroke: var(--flaeche, #ffffff); stroke-width: 4px; stroke-linejoin: round; font-variant-numeric: tabular-nums' });
          t.textContent = wt; a.freiG.appendChild(t);
        }
      }
      T.ms = ((W.performance && W.performance.now) ? W.performance.now() : Date.now()) - t0;
      return true;
    };

    // wo ein Griff auf dem Bildschirm liegt (Tests, Tastatur): {x, y} in CSS-Pixeln des Fensters
    T.griffOrt = function (j) {
      var g = T.griffe[j], a = g && T.ax[g.ax], m = T.svg && T.svg.getScreenCTM && T.svg.getScreenCTM(); if (!a || !m) return null;
      var p = T.svg.createSVGPoint(); p.x = sx(a, g.x); p.y = sy(a, g.y); p = p.matrixTransform(m);
      return { x: p.x, y: p.y };
    };
    // ---------------------------------------------------------------- greifen und ziehen
    function punkt(ev) {
      var m = T.svg && T.svg.getScreenCTM && T.svg.getScreenCTM(); if (!m) return null;
      var p = T.svg.createSVGPoint(); p.x = ev.clientX; p.y = ev.clientY;
      return p.matrixTransform(m.inverse());
    }
    function naechster(ev, weit) {
      var p = punkt(ev), m = T.svg && T.svg.getScreenCTM(); if (!p || !m) return -1;
      var k = Math.hypot(m.a, m.b) || 1, best = -1, bd = (weit || 24) / k;     // Bildschirm-Pixel → SVG-Einheiten
      T.griffe.forEach(function (g, j) {
        var a = T.ax[g.ax]; if (!a) return;
        var d = Math.hypot(sx(a, g.x) - p.x, sy(a, g.y) - p.y);
        if (d < bd) { bd = d; best = j; }
      });
      return best;
    }
    function zieh(ev) {
      var g = T.griffe[T.aktiv], p = punkt(ev); if (!g || !p) return;
      var a = T.ax[g.ax], neuV = g.setze(dx(a, p.x), dy(a, p.y), T.v);
      if (neuV && o.onZieh) o.onZieh(neuV);
    }
    function anfassen(svg) {
      if (svg.__nbtAn) return; svg.__nbtAn = 1;
      var fein = false;
      svg.addEventListener('pointermove', function (ev) {
        if (T.zieht) { ev.preventDefault(); zieh(ev); return; }
        if (ev.pointerType === 'touch') return;
        var j = naechster(ev, 24);
        if (j !== T.aktiv) { T.aktiv = j; svg.style.cursor = j >= 0 ? 'grab' : ''; if (o.onHover) o.onHover(); }
      });
      svg.addEventListener('pointerleave', function () { if (!T.zieht && T.aktiv >= 0) { T.aktiv = -1; svg.style.cursor = ''; if (o.onHover) o.onHover(); } });
      // am Handy: nur wer einen Griff trifft, zieht — sonst rollt die Seite wie immer
      svg.addEventListener('touchstart', function (ev) { var t = ev.touches && ev.touches[0]; if (t && naechster(t, 30) >= 0) ev.preventDefault(); }, { passive: false });
      svg.addEventListener('pointerdown', function (ev) {
        var j = naechster(ev, ev.pointerType === 'touch' ? 30 : 24);
        if (j < 0) return;
        ev.preventDefault();
        T.aktiv = j; T.zieht = true; fein = true;
        try { svg.setPointerCapture(ev.pointerId); } catch (e) {}
        svg.style.cursor = 'grabbing'; svg.classList.add('nbt-zieht');
        if (o.onStart) o.onStart(j);
        zieh(ev);
      });
      function los(ev) {
        if (!T.zieht) return;
        T.zieht = false; svg.classList.remove('nbt-zieht');
        try { svg.releasePointerCapture(ev.pointerId); } catch (e) {}
        svg.style.cursor = ev.pointerType === 'touch' ? '' : 'grab';
        if (ev.pointerType === 'touch') T.aktiv = -1;
        if (o.onEnde) o.onEnde();
      }
      svg.addEventListener('pointerup', los); svg.addEventListener('pointercancel', los);
      void fein;
    }
    return T;
  }

  W.__nbTafel = { neu: neu, farbe: farbe, lin: lin, fassung: '2026-11-28a' };
})();
