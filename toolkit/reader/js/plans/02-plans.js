/* Stufe 3 (28.11.2026, Werkstatt N) — THE PLANS OF THE BOARD: for each figure with sliders in Complex (cx1–cx7) and Sets (mg1–mg7) a
   drawing plan, a line-by-line translation of the Python drawing function (complex/chapters/c0N.py _render_*, sets/chapters/c0N.py
   _render_c0N) and its read-out values (_read_*). The build names it: slider_plot(…, plan="cx2"). 14 figures.
     zeichne(Z, v)  draws the values v with the commands of the board (plans/01-board.js): Z.linie, Z.punkte, Z.flaeche, Z.rechteck, Z.text
                    — sizes in pt like matplotlib (lw, ms, fs), z like zorder, colours like PAL (z, z2, sum, aux, warn, ghost, ink).
     werte(v, de)   the numbers under the picture [[name, value], …]; null starts a new group = a new row (as readout(…, …)) — numbers in the format of the Python reader (the reader sets comma and minus).
     griffe(v, de)  what can be grabbed: {ax, x, y, r, c, setze(x, y, v) → new values, wert(v) → text beside it}
     regler         sliders with few steps as buttons: {name: [[en, de], …]}
   When a Python drawing function changes, its plan must change too (tests/regress/r_leser_v189.py compares board and Python picture). */
(function () {
  var W = window;
  if (W.__nbPlaene) return;
  var PI = Math.PI, TAU = 2 * Math.PI;
  function fx(x, n) { var s = (+x).toFixed(n); return /^-0(\.0+)?$/.test(s) ? s.slice(1) : s; }
  function angle(x) { return fx(x, 3) + ' rad = ' + fx(deg(x), 1) + '°'; }
  function zs(a, b, p) {     // complex/_setup_cx.py zs(z, prec): "a + ib"
    var fa = p ? fx(a, p) : String(Math.round(a)), fb = p ? fx(Math.abs(b), p) : String(Math.round(Math.abs(b)));
    if (Math.abs(b) < 1e-12) return fa;
    if (fb === '1') fb = '';
    return fa + ' ' + (b > 0 ? '+' : '-') + ' ' + fb + 'i';
  }
  function L(en, de) { return [en, de]; }
  function mod(x, m) { return ((x % m) + m) % m; }
  function atan2(y, x) { return Math.atan2(y, x); }
  // an arrow from the origin with a point (the drawing of arrow() in c03, repeated in c02–c07)
  function arrow(Z, i, x, y, c, lw, ms, ls, zl, zp) { Z.linie(i, [0, x], [0, y], { c: c, lw: lw, ls: ls, z: zl == null ? 3 : zl }); Z.punkte(i, [x], [y], { c: c, ms: ms, z: zp == null ? 4 : zp }); }
  function gripZ(ax, x, y, c, ms, setValues, value) { return { ax: ax, x: x, y: y, c: c, r: ms / 2, setze: setValues, wert: value }; }
  function deg(r) { return r * 180 / PI; }

  // Venn: two equal circles at (−d, 0) and (d, 0) with radius r — lens (A ∩ B) and edge of the union as rings
  function lens(d, r, n) {
    if (d >= r) return null;
    var al = Math.acos(d / r), A = [], B = [], k;
    for (k = 0; k <= n; k++) { var t = -al + 2 * al * k / n; A.push([-d + r * Math.cos(t), r * Math.sin(t)]); }
    for (k = 0; k <= n; k++) { var u = PI - al + 2 * al * k / n; B.push([d + r * Math.cos(u), r * Math.sin(u)]); }
    return A.concat(B);
  }
  function union(d, r, n) {
    if (d >= r) return null;
    var al = Math.acos(d / r), P = [], k;
    for (k = 0; k <= n; k++) { var t = al + (TAU - 2 * al) * k / n; P.push([-d + r * Math.cos(t), r * Math.sin(t)]); }
    for (k = 0; k <= n; k++) { var u = -(PI - al) + (TAU - 2 * al) * k / n; P.push([d + r * Math.cos(u), r * Math.sin(u)]); }
    return P;
  }
  function circle(cx, cy, r, n) { var P = []; for (var k = 0; k < n; k++) { var t = TAU * k / n; P.push([cx + r * Math.cos(t), cy + r * Math.sin(t)]); } return P; }

  var P = {};

  // ---------------------------------------------------------------- Complex
  P.cx1 = {   // c01 _render_c01(q): parabola x² + q
    zeichne: function (Z, v) {
      var q = v.q, xs = Z.lin(-4, 4, 400);
      Z.linie(0, xs, xs.map(function (x) { return x * x + q; }), { c: 'z2', lw: 2.4 });
      Z.linie(0, [-4, 4], [0, 0], { c: 'ink', lw: 1.1 });
      if (q < 0) { var r = Math.sqrt(-q); Z.punkte(0, [-r, r], [0, 0], { c: 'sum', ms: 8 }); }
      else Z.punkte(0, [0], [q], { c: 'warn', ms: 8 });
    },
    werte: function (v) {
      var q = v.q, r = q < 0 ? Math.sqrt(-q) : 0;
      return [[L('real roots', 'reelle Nullstellen'), q < 0 ? '2' : '0'],
              [L('x', 'x'), q < 0 ? '±' + fx(r, 3) : L('none on this line', 'keine auf dieser Geraden')]];
    },
    griffe: function (v) { return [gripZ(0, 0, v.q, v.q < 0 ? 'z2' : 'warn', 8, function (x, y) { return { q: y }; }, function (w) { return 'q = ' + fx(w.q, 1); })]; }
  };
  P.cx2 = {   // c02 _render_c02(a, b): point, length, angle
    zeichne: function (Z, v) {
      var a = v.a, b = v.b, r = Math.hypot(a, b), phi = atan2(b, a);
      if (r > 1e-9) {
        var th = Z.lin(0, phi, 80);
        Z.linie(0, th.map(function (t) { return 0.9 * Math.cos(t); }), th.map(function (t) { return 0.9 * Math.sin(t); }), { c: 'aux', lw: 1.6 });
        Z.text(0, 1.3 * Math.cos(phi / 2), 1.3 * Math.sin(phi / 2), 'φ', { c: 'aux', fs: 12, ha: 'center', va: 'center' });
      }
      arrow(Z, 0, a, b, 'z', 2.6, 10);
      Z.linie(0, [a, a], [0, b], { c: 'ghost', lw: 1.4, ls: ':' });
      Z.linie(0, [0, a], [b, b], { c: 'ghost', lw: 1.4, ls: ':' });
      [[4.8, 4.8, 'I'], [-4.8, 4.8, 'II'], [-4.8, -4.8, 'III'], [4.8, -4.8, 'IV']].forEach(function (q) { Z.text(0, q[0], q[1], '(' + q[2] + ')', { c: 'ink', a: 0.6, fs: 11, ha: 'center', va: 'center' }); });
    },
    werte: function (v) {
      var a = v.a, b = v.b, r = Math.hypot(a, b), phi = mod(atan2(b, a), TAU);
      var quad = (Math.abs(a) < 1e-9 || Math.abs(b) < 1e-9) ? 0 : (a > 0 && b > 0) ? 1 : (a < 0 && b > 0) ? 2 : (a < 0 && b < 0) ? 3 : 4;
      return [[L('|z|', '|z|'), fx(r, 3)], [L('φ', 'φ'), angle(phi)], null,
              [L('quadrant', 'Quadrant'), quad ? String(quad) : L('on an axis', 'auf einer Achse')]];
    },
    griffe: function (v) { return [gripZ(0, v.a, v.b, 'z', 10, function (x, y) { return { a: x, b: y }; }, function (w) { return zs(w.a, w.b, 1); })]; }
  };
  P.cx3 = {   // c03 _render_c03(a1, b1, a2, b2, op): parallelogram
    zeichne: function (Z, v) {
      var plus = String(v.op).indexOf('+') >= 0, x = plus ? v.a1 + v.a2 : v.a1 - v.a2, y = plus ? v.b1 + v.b2 : v.b1 - v.b2;
      arrow(Z, 0, v.a1, v.b1, 'z', 2.4, 8);
      if (plus) {
        arrow(Z, 0, v.a2, v.b2, 'z2', 2.4, 8);
        Z.linie(0, [v.a1, x], [v.b1, y], { c: 'z2', lw: 1.6, ls: '--', a: 0.85 });
        Z.linie(0, [v.a2, x], [v.b2, y], { c: 'z', lw: 1.6, ls: '--', a: 0.85 });
      } else {
        arrow(Z, 0, -v.a2, -v.b2, 'z2', 2.4, 8, '--');
        Z.linie(0, [v.a1, x], [v.b1, y], { c: 'z2', lw: 1.6, ls: '--', a: 0.85 });
      }
      arrow(Z, 0, x, y, 'sum', 3.0, 8);
    },
    werte: function (v) {
      var plus = String(v.op).indexOf('+') >= 0, sg = plus ? '+' : '−', x = plus ? v.a1 + v.a2 : v.a1 - v.a2, y = plus ? v.b1 + v.b2 : v.b1 - v.b2;
      return [[L('real', 'Realteil'), fx(v.a1, 1) + ' ' + sg + ' ' + fx(v.a2, 1) + ' = ' + fx(x, 1)], [L('imag', 'Imaginärteil'), fx(v.b1, 1) + ' ' + sg + ' ' + fx(v.b2, 1) + ' = ' + fx(y, 1)], null,
              [L(String(v.op), String(v.op)), zs(x, y, 1)]];
    },
    griffe: function (v) {
      var plus = String(v.op).indexOf('+') >= 0, s = plus ? 1 : -1;
      return [gripZ(0, v.a1, v.b1, 'z', 8, function (x, y) { return { a1: x, b1: y }; }, function (w) { return 'z₁ = ' + zs(w.a1, w.b1, 1); }),
              gripZ(0, s * v.a2, s * v.b2, 'z2', 8, function (x, y) { return { a2: s * x, b2: s * y }; }, function (w) { return (plus ? 'z₂ = ' : '−z₂ = ') + zs(s * w.a2, s * w.b2, 1); })];
    }
  };
  P.cx4 = {   // c04 _render_conj(a, b): z and z̄
    zeichne: function (Z, v) {
      arrow(Z, 0, v.a, v.b, 'z', 2.6, 9);
      arrow(Z, 0, v.a, -v.b, 'z2', 2.6, 9, '--');
      Z.linie(0, [v.a, v.a], [v.b, -v.b], { c: 'ghost', lw: 1.2, ls: ':' });
    },
    werte: function (v) { var r = Math.hypot(v.a, v.b); return [[L('z̄', 'z̄'), zs(v.a, -v.b, 1)], null, [L('z·z̄', 'z·z̄'), fx(r * r, 2)], [L('|z|', '|z|'), fx(r, 3)]]; },
    griffe: function (v) {
      return [gripZ(0, v.a, v.b, 'z', 9, function (x, y) { return { a: x, b: y }; }, function (w) { return 'z = ' + zs(w.a, w.b, 1); }),
              gripZ(0, v.a, -v.b, 'z2', 9, function (x, y) { return { a: x, b: -y }; }, function (w) { return 'z̄ = ' + zs(w.a, -w.b, 1); })];
    }
  };
  P.cx5 = {   // c05 _render_c05(a1, b1, a2, b2): moduli on the left, quotient on the right
    zeichne: function (Z, v) {
      var th = Z.lin(0, TAU, 300);
      [[v.a1, v.b1, 'z'], [v.a2, v.b2, 'z2']].forEach(function (p) {
        var r = Math.hypot(p[0], p[1]);
        Z.linie(0, th.map(function (t) { return r * Math.cos(t); }), th.map(function (t) { return r * Math.sin(t); }), { c: p[2], lw: 1.1, a: 0.45 });
        arrow(Z, 0, p[0], p[1], p[2], 2.5, 8);
      });
      var n = v.a2 * v.a2 + v.b2 * v.b2;
      if (Math.sqrt(n) > 1e-12) {
        var qr = (v.a1 * v.a2 + v.b1 * v.b2) / n, qi = (v.b1 * v.a2 - v.a1 * v.b2) / n;
        if (Math.abs(qr) <= 4 && Math.abs(qi) <= 4) arrow(Z, 1, qr, qi, 'sum', 2.8, 9);
        else {
          var m = Math.hypot(qr, qi), ux = qr / m * 3.8, uy = qi / m * 3.8;
          Z.linie(1, [0, ux], [0, uy], { c: 'warn', lw: 2.4, ls: '--', z: 3 });
          Z.text(1, ux * 0.55, uy * 0.55, Z.de ? 'außerhalb des Bildes' : 'off frame', { c: 'warn', fs: 9, ha: 'center' });
        }
      }
    },
    werte: function (v) {
      var r1 = Math.hypot(v.a1, v.b1), r2 = Math.hypot(v.a2, v.b2);
      if (r2 < 1e-12) return [[L('|z₁|', '|z₁|'), fx(r1, 3)], [L('|z₂|', '|z₂|'), '0'], null, [L('z₁/z₂', 'z₁/z₂'), L('undefined: z₂ is zero', 'nicht definiert: z₂ ist null')]];
      var n = r2 * r2, qr = (v.a1 * v.a2 + v.b1 * v.b2) / n, qi = (v.b1 * v.a2 - v.a1 * v.b2) / n;
      return [[L('|z₁|', '|z₁|'), fx(r1, 3)], [L('|z₂|', '|z₂|'), fx(r2, 3)], null, [L('z₁/z₂', 'z₁/z₂'), zs(qr, qi, 3)], null,
              [L('|z₁|/|z₂|', '|z₁|/|z₂|'), fx(r1 / r2, 4)], [L('|z₁/z₂|', '|z₁/z₂|'), fx(Math.hypot(qr, qi), 4)]];
    },
    griffe: function (v) {
      return [gripZ(0, v.a1, v.b1, 'z', 8, function (x, y) { return { a1: x, b1: y }; }, function (w) { return 'z₁ = ' + zs(w.a1, w.b1, 1); }),
              gripZ(0, v.a2, v.b2, 'z2', 8, function (x, y) { return { a2: x, b2: y }; }, function (w) { return 'z₂ = ' + zs(w.a2, w.b2, 1); })];
    }
  };
  function naive(a, b) { return Math.abs(a) > 1e-12 ? Math.atan(b / a) : (b > 0 ? 1 : b < 0 ? -1 : 0) * PI / 2; }
  P.cx6 = {   // c06 _render_trap(a, b): the arctan trap
    zeichne: function (Z, v) {
      var r = Math.max(Math.hypot(v.a, v.b), 1e-9), n = naive(v.a, v.b);
      Z.linie(0, [0, r * Math.cos(n)], [0, r * Math.sin(n)], { c: 'warn', lw: 2.4, ls: '--', z: 3 });
      arrow(Z, 0, v.a, v.b, 'z', 2.8, 9);
    },
    werte: function (v) {
      var n = naive(v.a, v.b), t = mod(atan2(v.b, v.a), TAU), ok = Math.abs(n - t) < 1e-9, turn = Math.abs(n + TAU - t) < 1e-9;      // turn: quadrant IV, the angle comes out negative
      return [[L('arctan(b/a)', 'arctan(b/a)'), angle(n)], [L('true φ', 'wahres φ'), angle(t)], null,
              [L('', ''), ok ? L('arctan is correct here', 'arctan stimmt hier') : turn ? L('arctan gives a negative angle: add 2π', 'arctan liefert einen negativen Winkel: 2π addieren') : L('arctan is off by π: add π', 'arctan liegt um π daneben: π addieren'), ok ? 'ok' : 'warn']];
    },
    griffe: function (v) { return [gripZ(0, v.a, v.b, 'z', 9, function (x, y) { return { a: x, b: y }; }, function (w) { return 'z = ' + zs(w.a, w.b, 1); })]; }
  };
  function polar(r, p) { return [r * Math.cos(p), r * Math.sin(p)]; }
  P.cx7 = {   // c07 _render_c07(r1, p1, r2, p2, op): rotate and stretch
    zeichne: function (Z, v) {
      var z1 = polar(v.r1, v.p1), z2 = polar(v.r2, v.p2), prod = String(v.op).indexOf('·') >= 0;
      var r = prod ? v.r1 * v.r2 : v.r1 / v.r2, p = prod ? v.p1 + v.p2 : v.p1 - v.p2, z = polar(r, p);
      [[z1, 'z', 2.5], [z2, 'z2', 2.5], [z, 'sum', 3.2]].forEach(function (x) { arrow(Z, 0, x[0][0], x[0][1], x[1], x[2], 8); });
      var a0 = atan2(z1[1], z1[0]), a1 = atan2(z[1], z[0]), rr = 0.55 * Math.min(v.r1, r), th = Z.lin(a0, a1, 90);
      Z.linie(0, th.map(function (t) { return rr * Math.cos(t); }), th.map(function (t) { return rr * Math.sin(t); }), { c: 'aux', lw: 2.0 });
    },
    werte: function (v) {
      var prod = String(v.op).indexOf('·') >= 0, r = prod ? v.r1 * v.r2 : v.r1 / v.r2, z = polar(r, prod ? v.p1 + v.p2 : v.p1 - v.p2);
      var p1 = mod(v.p1, TAU), p2 = mod(v.p2, TAU);
      return [[L('moduli', 'Beträge'), fx(v.r1, 2) + ' ' + (prod ? '×' : '÷') + ' ' + fx(v.r2, 2) + ' = ' + fx(r, 2)],
              [L('angles', 'Winkel'), fx(p1, 2) + ' ' + (prod ? '+' : '−') + ' ' + fx(p2, 2) + ' = ' + fx(mod(atan2(z[1], z[0]), TAU), 2)], null,
              [L('result', 'Ergebnis'), zs(z[0], z[1], 3)]];
    },
    griffe: function (v) {
      function setValue(rn, pn) { return function (x, y) { var o = {}; o[rn] = Math.hypot(x, y); o[pn] = mod(atan2(y, x), TAU); return o; }; }
      var z1 = polar(v.r1, v.p1), z2 = polar(v.r2, v.p2);
      return [gripZ(0, z1[0], z1[1], 'z', 8, setValue('r1', 'p1'), function (w) { return '|z₁| = ' + fx(w.r1, 2) + ' · φ₁ = ' + fx(mod(w.p1, TAU), 2); }),
              gripZ(0, z2[0], z2[1], 'z2', 8, setValue('r2', 'p2'), function (w) { return '|z₂| = ' + fx(w.r2, 2) + ' · φ₂ = ' + fx(mod(w.p2, TAU), 2); })];
    }
  };

  // ---------------------------------------------------------------- Sets
  function z8(v) { var w = TAU * Math.pow(10, v.lf) * v.R * 1e-6, n = 1 + w * w; return [v.R / n, -v.R * w / n]; }      // R / (1 + iωRC), C = 1 µF/cm²
  P.cx8 = {   // c08 _render_c08(lf, R): impedance of a membrane on its half circle
    zeichne: function (Z, v) {
      var t = Z.lin(0, PI, 120), h = v.R / 2, z = z8(v);
      Z.linie(0, t.map(function (x) { return h + h * Math.cos(x); }), t.map(function (x) { return -h * Math.sin(x); }), { c: 'aux', lw: 1.6, ls: '--' });
      Z.punkte(0, [h], [-h], { c: 'aux', ms: 6 });
      Z.text(0, h, -h - 85, Z.de ? 'Grenzfrequenz' : 'corner frequency', { c: 'aux', fs: 12, ha: 'center', va: 'center' });
      arrow(Z, 0, z[0], z[1], 'z', 2.6, 10);
    },
    werte: function (v) {
      var z = z8(v), f = Math.pow(10, v.lf), u = ' Ω·cm²';
      return [[L('f', 'f'), fx(f, f >= 10 ? 0 : 1) + ' Hz'], [L('corner frequency', 'Grenzfrequenz'), fx(1e6 / (TAU * v.R), 0) + ' Hz'], null,
              [L('Z', 'Z'), zs(z[0], z[1], 0) + u], null,
              [L('|Z|', '|Z|'), fx(Math.hypot(z[0], z[1]), 0) + u], [L('φ', 'φ'), angle(atan2(z[1], z[0]))]];
    },
    griffe: function (v) {
      var z = z8(v);
      return [gripZ(0, z[0], z[1], 'z', 10, function (x, y) { return { lf: Math.log(Math.max(1e-6, -y) / Math.max(1, x) / (TAU * v.R * 1e-6)) / Math.LN10 }; },
                    function (w) { return fx(Math.pow(10, w.lf), 0) + ' Hz'; })];
    }
  };
  P.mg1 = {   // c01 _render_c01(n): a set as a bag full of points
    zeichne: function (Z, v) {
      var n = Math.round(v.n), th = Z.lin(0, TAU, 220);
      Z.linie(0, th.map(function (t) { return 0.95 * Math.cos(t) - 0.15; }), th.map(function (t) { return 0.62 * Math.sin(t); }), { c: 'z2', lw: 2.0 });
      var rr = n > 3 ? 0.44 : 0, xs = [], ys = [];
      for (var k = 0; k < n; k++) { var a = 0.2 + TAU * k / n; xs.push(rr * Math.cos(a) - 0.15); ys.push(0.30 * Math.sin(a)); }
      Z.punkte(0, xs, ys, { c: 'sum', ms: 11, z: 3 });
      xs.forEach(function (x, k) { Z.text(0, x, ys[k], String(k + 1), { c: '#ffffff', fs: 8, ha: 'center', va: 'center', bold: true, z: 4 }); });
      Z.punkte(0, [1.08], [0.42], { c: 'z', ms: 11, z: 3 });
      Z.text(0, 1.08, 0.42, 'x', { c: '#ffffff', fs: 8, ha: 'center', va: 'center', bold: true, z: 4 });
      Z.text(0, 1.08, 0.62, 'x ∉ M', { c: 'ink', fs: 10, ha: 'center', va: 'bottom' });
      Z.text(0, -0.15, 0.66, 'M', { c: 'z2', fs: 13, ha: 'center', va: 'bottom', bold: true });
    },
    werte: function (v) {
      var n = Math.round(v.n);
      return [[L('kind', 'Art'), L('finite', 'endlich')], [L('is x in M?', 'ist x in M?'), L('no — x ∉ M', 'nein – x ∉ M')], null, [L('subsets of M', 'Teilmengen von M'), String(Math.pow(2, n))]];
    }
  };
  var OPN = ['A ∩ B', 'A ∪ B', 'A \\ B', 'Aᶜ'];
  var OPS = [L('in both', 'in beiden'), L('in at least one', 'in mindestens einer'), L('in A but not in B', 'in A, aber nicht in B'), L('everything in M outside A', 'alles in M außerhalb von A')];
  function frameM(Z, x, y, w, h, mx, my) {
    Z.rechteck(0, x, y, w, h, { ec: 'ink', lw: 1.2, ls: [5, 4], z: 1 });
    Z.text(0, mx, my, 'M', { c: 'ink', fs: 12, bold: true, ha: 'center', va: 'center' });
  }
  P.mg2 = {   // c02 _render_c02(shift, op): two discs, the answer filled
    zeichne: function (Z, v) {
      var d = v.shift, r = 0.72, op = Math.round(v.op), N = 160;
      frameM(Z, -1.82, -0.98, 3.64, 1.96, -1.62, 0.76);
      var A = circle(-d, 0, r, N), B = circle(d, 0, r, N), le = lens(d, r, 60), R = [[-1.82, -0.98], [1.82, -0.98], [1.82, 0.98], [-1.82, 0.98]];
      if (op === 0) { if (le) Z.flaeche(0, [le], { c: 'sum', a: 0.55 }); }
      else if (op === 1) { Z.flaeche(0, [A], { c: 'sum', a: 0.45 }); Z.flaeche(0, [B], { c: 'sum', a: 0.45 }); }
      else if (op === 2) Z.flaeche(0, le ? [A, le] : [A], { c: 'sum', a: 0.55 });
      else Z.flaeche(0, [R, A], { c: 'sum', a: 0.35 });
      var th = Z.lin(0, TAU, 400);
      Z.linie(0, th.map(function (t) { return -d + r * Math.cos(t); }), th.map(function (t) { return r * Math.sin(t); }), { c: 'z2', lw: 2.0, z: 3 });
      Z.linie(0, th.map(function (t) { return d + r * Math.cos(t); }), th.map(function (t) { return r * Math.sin(t); }), { c: 'z', lw: 2.0, z: 3 });
      Z.text(0, -d - 0.36, 0.34, 'A', { ha: 'center', va: 'center', c: 'z2', fs: 13, bold: true, z: 4 });
      Z.text(0, d + 0.36, 0.34, 'B', { ha: 'center', va: 'center', c: 'z', fs: 13, bold: true, z: 4 });
    },
    werte: function (v) {
      var op = Math.round(v.op), d = v.shift;
      return [[L('filled', 'gefärbt'), OPN[op]], [L('meaning', 'Bedeutung'), OPS[op]], [L('overlap', 'Überlapp'), fx(Math.max(0, 1 - d / 0.72) * 100, 0) + ' %'],
              [L('disjoint?', 'disjunkt?'), d >= 0.72 ? L('yes — A ∩ B = ∅', 'ja – A ∩ B = ∅') : L('no', 'nein')]];
    },
    griffe: function (v, de) {
      function w(x) { return (de ? 'Abstand ' : 'apart ') + fx(x.shift, 2); }
      return [{ ax: 0, x: v.shift, y: 0, c: 'z', r: 14, setze: function (x) { return { shift: x }; }, wert: w },
              { ax: 0, x: -v.shift, y: 0, c: 'z2', r: 14, setze: function (x) { return { shift: -x }; }, wert: w }];
    },
    regler: { op: OPN.map(function (s) { return L(s, s); }) }
  };
  P.mg3 = {   // c03 _render_c03(m1, m2): the Cartesian product as a grid
    zeichne: function (Z, v) {
      var m1 = Math.round(v.m1), m2 = Math.round(v.m2), xs = [], ys = [], i, j;
      for (j = 0; j < m2; j++) for (i = 0; i < m1; i++) { xs.push(i); ys.push(j); }
      Z.punkte(0, xs, ys, { c: 'sum', ms: 9, z: 3 });
      var a = [], b = []; for (i = 0; i < m1; i++) a.push(i); for (j = 0; j < m2; j++) b.push(j);
      Z.punkte(0, a, a.map(function () { return -0.38; }), { c: 'z2', ms: 7, m: 's', z: 3 });
      Z.punkte(0, b.map(function () { return -0.42; }), b, { c: 'z', ms: 7, m: 's', z: 3 });
    },
    werte: function (v) {
      var m1 = Math.round(v.m1), m2 = Math.round(v.m2);
      return [[L('#(M₁ × M₂)', '#(M₁ × M₂)'), m1 + ' · ' + m2 + ' = ' + (m1 * m2)], [L('#(M₁ × M₁)', '#(M₁ × M₁)'), m1 + '² = ' + (m1 * m1)]];
    },
    griffe: function (v) {
      return [{ ax: 0, x: Math.round(v.m1) - 1, y: Math.round(v.m2) - 1, c: 'sum', r: 4.5, setze: function (x, y) { return { m1: Math.round(x) + 1, m2: Math.round(y) + 1 }; },
                wert: function (w) { return Math.round(w.m1) + ' × ' + Math.round(w.m2); } }];
    }
  };
  var SIDE = [[L('A ∪ B', 'A ∪ B'), L('(A ∪ B)ᶜ', '(A ∪ B)ᶜ')], [L('Aᶜ', 'Aᶜ'), L('Aᶜ ∩ Bᶜ', 'Aᶜ ∩ Bᶜ')]];
  P.mg4 = {   // c04 _render_c04(which, step): De Morgan, left against right
    zeichne: function (Z, v) {
      var which = Math.round(v.which), step = Math.round(v.step), r = 0.70, d = 0.46, N = 160;
      frameM(Z, -1.88, -1.02, 3.76, 2.04, -1.66, 0.80);
      var R = [[-1.88, -1.02], [1.88, -1.02], [1.88, 1.02], [-1.88, 1.02]], A = circle(-d, 0, r, N), B = circle(d, 0, r, N), U = union(d, r, 120);
      if (which === 0 && step === 0) { Z.flaeche(0, [A], { c: 'aux', a: 0.45 }); Z.flaeche(0, [B], { c: 'aux', a: 0.45 }); }
      else if (which === 1 && step === 0) Z.flaeche(0, [R, A], { c: 'aux', a: 0.38 });
      else Z.flaeche(0, [R, U], { c: 'sum', a: 0.38 });
      var th = Z.lin(0, TAU, 400);
      Z.linie(0, th.map(function (t) { return -d + r * Math.cos(t); }), th.map(function (t) { return r * Math.sin(t); }), { c: 'z2', lw: 2.0, z: 3 });
      Z.linie(0, th.map(function (t) { return d + r * Math.cos(t); }), th.map(function (t) { return r * Math.sin(t); }), { c: 'z', lw: 2.0, z: 3 });
      Z.text(0, -d - 0.35, 0.34, 'A', { ha: 'center', va: 'center', c: 'z2', fs: 13, bold: true, z: 4 });
      Z.text(0, d + 0.35, 0.34, 'B', { ha: 'center', va: 'center', c: 'z', fs: 13, bold: true, z: 4 });
    },
    werte: function (v) {
      var which = Math.round(v.which), step = Math.round(v.step);
      return [[L('showing', 'zeigt'), SIDE[which][step]],
              [L('result', 'Ergebnis'), which === 0 ? '(A ∪ B)ᶜ' : 'Aᶜ ∩ Bᶜ'], null, [L('sets equal?', 'Mengen gleich?'), step === 1 ? L('yes — the same region', 'ja – dasselbe Gebiet') : L('not yet', 'noch nicht')]];
    },
    regler: { which: [L('left', 'links'), L('right', 'rechts')], step: [L('1', '1'), L('2', '2')] }
  };
  var SET = [L('ℕ = {1, 2, 3, …}', 'ℕ = {1, 2, 3, …}'), L('ℤ — with 0 and the negative numbers', 'ℤ – mit 0 und den negativen Zahlen'),
               L('ℚ — dense, but not complete', 'ℚ – dicht, aber nicht vollständig'), L('ℝ — complete', 'ℝ – vollständig')];
  var QPKT = {};
  function qPoints(n) {        // np.unique(concat(arange(-4, 5), [arange(-4k, 4k+1)/k for k in 1..n-1]))
    if (QPKT[n]) return QPKT[n];
    var s = {}, out = [], k, j;
    for (j = -4; j <= 4; j++) s[j.toFixed(12)] = j;
    for (k = 1; k < n; k++) for (j = -4 * k; j <= 4 * k; j++) { var x = j / k; s[x.toFixed(12)] = x; }
    for (var key in s) out.push(s[key]);
    return (QPKT[n] = out.sort(function (a, b) { return a - b; }));
  }
  P.mg5 = {   // c05 _render_c05(zoom, kind): the number sets on the line
    zeichne: function (Z, v) {
      var kind = Math.round(v.kind), z = v.zoom, i, pts = [];
      Z.linie(0, [-4.4, 4.4], [0, 0], { c: 'ink', lw: 1.2 });
      if (kind === 0) { for (i = 1; i < 5; i++) pts.push(i); Z.punkte(0, pts, pts.map(function () { return 0; }), { c: 'sum', ms: 10, z: 3 }); }
      else if (kind === 1) { for (i = -4; i < 5; i++) pts.push(i); Z.punkte(0, pts, pts.map(function () { return 0; }), { c: 'sum', ms: 10, z: 3 }); }
      else if (kind === 2) { pts = qPoints(Math.floor(4 + 34 * z + 1e-9)); Z.punkte(0, pts, pts.map(function () { return 0; }), { c: 'sum', ms: 4.5, a: 0.85, z: 3, dicht: true }); }
      else Z.linie(0, [-4.3, 4.3], [0, 0], { c: 'sum', lw: 7, a: 0.65, cap: 'butt', z: 2 });
      [[Math.SQRT2, '√2'], [PI, 'π']].forEach(function (w) {
        Z.punkte(0, [w[0]], [0], { c: 'z', ms: 9, m: 'v', z: 4 });
        Z.text(0, w[0], 0.16, w[1], { c: 'z', fs: 10, ha: 'center' });
      });
      var lab = SET[kind];
      Z.text(0, 0, -0.72, Z.de ? lab[1] : lab[0], { c: 'ink', fs: 12, ha: 'center', bold: true });
    },
    werte: function (v) {
      var kind = Math.round(v.kind);
      return [[L('new', 'neu'), [L('counting', 'Zählen'), L('subtraction', 'Subtraktion'), L('division', 'Division'), L('completeness', 'Vollständigkeit')][kind]], null,
              [L('countable?', 'abzählbar?'), kind < 3 ? L('yes', 'ja') : L('no — uncountable', 'nein – überabzählbar')], [L('contains √2?', 'enthält √2?'), kind === 3 ? L('yes', 'ja') : L('no', 'nein')]];
    },
    regler: { kind: [L('ℕ', 'ℕ'), L('ℤ', 'ℤ'), L('ℚ', 'ℚ'), L('ℝ', 'ℝ')] }
  };
  function terms(v) {
    var n = Math.round(v.n), m = Math.min(Math.round(v.m), n), mode = Math.round(v.mode), js = [], t = [];
    for (var j = m; j <= n; j++) { js.push(j); t.push(mode === 0 ? j * j : j); }
    return { n: n, m: m, mode: mode, js: js, t: t };
  }
  P.mg6 = {   // c06 _render_c06(n, m, mode): terms as bars, running sum/product (frame per mode: Σ linear, Π log)
    zeichne: function (Z, v) {
      var g = terms(v), run = [], acc = g.mode === 0 ? 0 : 1;
      g.js.forEach(function (j, k) {
        Z.rechteck(0, j - 0.31, 0, 0.62, g.t[k], { fill: true, c: 'z2', a: 0.75, z: 3 });
        Z.text(0, j, g.t[k] + (g.mode === 0 ? 2.5 : 0.3), String(g.t[k]), { c: 'ink', fs: 8.5, ha: 'center', z: 4 });
        acc = g.mode === 0 ? acc + g.t[k] : acc * g.t[k]; run.push(acc);
      });
      Z.linie(1, g.js, run, { c: 'sum', lw: 2.0, z: 5 });
      Z.punkte(1, g.js, run, { c: 'sum', ms: 6, z: 5 });
    },
    werte: function (v) {
      var g = terms(v), tot = g.t.reduce(function (s, x) { return g.mode === 0 ? s + x : s * x; }, g.mode === 0 ? 0 : 1);
      return [[L('number of terms', 'Zahl der Glieder'), String(g.js.length)], null,
              [L('written out', 'ausgeschrieben'), g.t.join(g.mode === 0 ? ' + ' : ' · ')], null, [L('result', 'Ergebnis'), String(tot)]];
    },
    griffe: function (v) {
      var g = terms(v);
      function w(x) { var h = terms(x); return 'j = ' + h.m + ' … ' + h.n; }
      return [{ ax: 0, x: g.m, y: g.t[0], c: 'z2', r: 6, setze: function (x) { return { m: Math.round(x) }; }, wert: w },
              { ax: 0, x: g.n, y: g.t[g.t.length - 1], c: 'z2', r: 6, setze: function (x) { return { n: Math.round(x) }; }, wert: w }];
    },
    regler: { mode: [L('Σ', 'Σ'), L('Π', 'Π')] }
  };
  function comb(n, k) { if (k < 0 || k > n) return 0; var r = 1; for (var i = 1; i <= k; i++) r = r * (n - k + i) / i; return Math.round(r); }
  function factorial(n) { var r = 1; for (var i = 2; i <= n; i++) r *= i; return r; }
  P.mg7 = {   // c07 _render_c07(n, k): Pascal's triangle
    zeichne: function (Z, v) {
      var n = Math.round(v.n), k = Math.min(Math.round(v.k), n), N = 8;
      for (var r = 0; r <= N; r++) for (var c = 0; c <= r; c++) {
        var on = r === n && c === k, row = r === n;
        Z.text(0, c - r / 2 + N / 2, r, String(comb(r, c)), { ha: 'center', va: 'center', fs: on ? 11.5 : 9.5, c: on ? '#ffffff' : row ? 'z2' : 'ink', bold: on || row, z: 4, kreis: on ? 'sum' : null });
      }
    },
    werte: function (v) {
      var n = Math.round(v.n), k = Math.min(Math.round(v.k), n);
      return [[L('ordered count', 'geordnete Anzahl'), n + '!/(' + n + '−' + k + ')! = ' + (factorial(n) / factorial(n - k))],
              [L('orders of the k elements', 'Reihenfolgen der k Elemente'), k + '! = ' + factorial(k)], null, [L('n choose k', 'n über k'), 'C(' + n + ', ' + k + ') = ' + comb(n, k)]];
    },
    griffe: function () {
      var out = [], N = 8;
      for (var r = 0; r <= N; r++) for (var c = 0; c <= r; c++) (function (r, c) {
        out.push({ ax: 0, x: c - r / 2 + N / 2, y: r, c: 'sum', r: 9, setze: function () { return { n: r, k: c }; }, wert: function () { return 'C(' + r + ', ' + c + ') = ' + comb(r, c); } });
      })(r, c);
      return out;
    }
  };

  W.__nbPlaene = P;
})();
