  // ---------------------------------------------------------------- figures
  var FIGURES = [];
  // the number of a control block is its place in the reading version, as daten.json regler[].nr counts it (toolkit/paket.py)
  [].forEach.call(root.querySelectorAll('.nbrw-slider'), function (x, i) { x.setAttribute('data-nr', String(i)); });
  function buildFigure(det, out, ctx) {
    var sliders = [].slice.call(det.querySelectorAll('.nbrw-slider')), hold = mk('div');
    // n2: a fixed picture that follows the slider in the source follows it on the page too (before: always first)
    var later = [].slice.call(det.querySelectorAll('svg.nbr-nbplot,img.nbr-nbplot')).filter(function (p) { return sliders.length && !p.closest('.nbrw-slider') && !!(sliders[0].compareDocumentPosition(p) & 4); });
    sliders.forEach(function (x) { x.remove(); });
    [].slice.call(det.childNodes).forEach(function (c) { if (c.tagName !== 'SUMMARY') hold.appendChild(c); });
    var plots = [].slice.call(hold.querySelectorAll('svg.nbr-nbplot,img.nbr-nbplot')).map(function (p) {
      var box = p.closest('.nbread-b') || p.parentNode, numbers = box && box.querySelector('.nbr-nbread');
      var html = [p.outerHTML + (numbers ? numbers.outerHTML : ''), later.indexOf(p) >= 0]; p.remove(); if (numbers) numbers.remove();
      if (box && !(box.textContent || '').trim() && !box.querySelector('svg,img')) box.remove();
      return html;
    });
    buildBlocks(hold, out, { nr: ctx.nr, ohneNr: true, abschnitte: [], onP: ctx.onP });
    ctx.abb = (ctx.abb || 0) + 1;
    var nr = ctx.nr + '.' + ctx.abb, li = lk(ctx.i);
    var fig = mk('figure', 'l-abb'); fig.id = 'l-' + ID + '-k' + ctx.nr + '-abbildung' + (ctx.abb > 1 ? '-' + ctx.abb : '');
    fig.setAttribute('data-abschnitt', 'abbildung');
    var kz = mk('div', 'l-kopfz'), h = mk('h3', 'l-abb-t', li.figur || f('abbN1', nr)); h.id = fig.id + '-t';
    kz.appendChild(h); kz.appendChild(mkh('span', 'l-label', ic('abb') + esc(f('abbN1', nr)))); fig.appendChild(kz);
    fig.setAttribute('aria-labelledby', h.id);
    ctx.abschnitte.push({ id: fig.id, art: 'abbildung', name: f('abbN1', nr) });
    out.appendChild(fig);
    plots.forEach(function (x) { if (!x[1]) freeFigure(fig, x[0]); });
    sliders.forEach(function (sl) { controlBlock(fig, sl, ctx); });
    plots.forEach(function (x) { if (x[1]) freeFigure(fig, x[0]); });
  }
  // one picture with its own values, legend, caption, controls and footer; a figure may hold several of them
  function controlBlock(fig, sl, ctx) {
    var abl = mk('div', 'l-ablesen'); abl.setAttribute('aria-live', 'polite');
    var picture2 = mk('div', 'l-abb-bild'), leg = mk('ul', 'l-legende'), cap = mk('p', 'l-abb-text'); cap.setAttribute('aria-live', 'polite'); cap.hidden = true;
    fig.appendChild(picture2); fig.appendChild(leg); fig.appendChild(abl); fig.appendChild(cap);
    sl.classList.add('l-regler-box'); sl.removeAttribute('style'); fig.appendChild(sl);
    var footer = mk('div', 'l-abb-fuss'); fig.appendChild(footer);
    var A = { fig: fig, sl: sl, abl: abl, bild: picture2, leg: leg, text: cap, fuss: footer, nr: +sl.getAttribute('data-nr'), kap: ctx.nr };
    FIGURES.push(A);
    var fg = sl.querySelector('.nbrw-fig'); if (fg) { showFrame(A, fg.innerHTML); fg.innerHTML = ''; fg.style.display = 'none'; }
  }
  // a fixed picture (without slider): like a preview picture, relabelled on the phone too
  function freeFigure(fig, html) {
    var A = { fig: fig, abl: mk('div', 'l-ablesen'), bild: mk('div', 'l-abb-bild'), leg: mk('ul', 'l-legende'), nr: -1, statisch: true };
    fig.appendChild(A.bild); fig.appendChild(A.leg); fig.appendChild(A.abl); FIGURES.push(A); showFrame(A, html);
    return A;
  }
  // a picture (preview or live): the numbers into the table under it, SVG into the picture, relabelled on the phone
  // R9 (24.11.2026, Sase point 10) — FIGURES ON THE PHONE: if the build has a phone version (panels stacked, toolkit
  // fig_to_html → handy.<lang>.json, key data-hk), the reader shows it on the phone (≤ 760 px) instead of the wide one. Only the SVG is
  // swapped; header values and legend stay. When the window becomes wide or narrow, fitAllFigures() redraws the matching version.
  function phoneVersion(html) {
    var H = NS.handy; if (!H || !isPhoneNow()) return html;
    var m = /<svg\b[^>]*\sdata-hk="([0-9a-f]{10})"[^>]*>/.exec(html);
    if (!m || /\sdata-handy=/.test(m[0]) || typeof H[m[1]] !== 'string') return html;
    var i = html.indexOf(m[0]), j = html.indexOf('</svg>', i);
    return j < 0 ? html : html.slice(0, i) + H[m[1]] + html.slice(j + 6);
  }
  var NS = W.DIGICHEMJN || {};
  function isPhoneNow() { try { return W.matchMedia('(max-width: 760px)').matches; } catch (e) { return (W.innerWidth || 0) <= 760; } }   // like the loader
  // R9 (Dirigent): header values in German with decimal comma and true minus — also those that Python draws in the browser (the
  // slider's program comes from the English run). English: only the leading minus as before.
  function displayNumber(v) {
    v = String(v || '');
    if (!isGerman) return v.replace(/(^|[^\w.,])-(?=\s?\d)/g, '$1\u2212');
    return v.replace(/(\d)\.(?=\d)/g, '$1,').replace(/(^|[^\w.,])-(?=\s?\d)/g, '$1\u2212');
  }
  // the numbers of a figure as a small table under the picture: name, value, two pairs a row (one on the phone), without rules.
  // list = [[name, value, class], …]; null starts a new group, a new group starts a new row. The boxes stay while only values
  // change, and the table keeps its largest height, so nothing below it moves.
  function drawNumbers(A, list) {
    var box = A.abl, shape = list.map(function (p) { return p ? p[0] : '|'; }).join('\n'), rows = [], group = [];
    list.concat([null]).forEach(function (p) { if (p) { group.push(p); return; } if (group.length) rows.push(group); group = []; });
    if (A.numbersShape !== shape) {
      A.numbersShape = shape; box.innerHTML = '';
      rows.forEach(function (g) { g.forEach(function () { var d = mk('div', 'l-zahl'); d.appendChild(mk('span')); d.appendChild(mk('b')); box.appendChild(d); }); });
    }
    var n = 0;
    rows.forEach(function (g) {
      g.forEach(function (p, i) {
        var d = box.children[n++], value = displayNumber(p[1]), name = p[0] || '';
        d.className = 'l-zahl' + (/[A-Za-zÄÖÜäöü]{4,}/.test(value) ? ' l-wort' : '') + (i % 2 ? '' : ' l-zeile') + (i % 2 === 0 && i === g.length - 1 ? ' l-ganz' : '')
          + (!name ? ' l-satz' : /^[^A-Za-zÄÖÜäöüß]*([A-Za-zφπ][^A-Za-zÄÖÜäöüß]*){1,2}$/.test(name) ? ' l-zeichen' : '') + (p[2] ? ' l-' + p[2] : '');
        if (d.firstChild.textContent !== name) d.firstChild.textContent = name;
        if (d.lastChild.textContent !== value) d.lastChild.textContent = value;
      });
    });
    var width = box.clientWidth; if (!width) return;
    if (A.numbersWidth !== width) { A.numbersWidth = width; A.numbersHeight = 0; box.style.minHeight = ''; }
    var height = box.offsetHeight; if (height > (A.numbersHeight || 0)) { A.numbersHeight = height; box.style.minHeight = height + 'px'; }
  }
  // steps with and without a caption: the longest one keeps its room (unseen), so the slider stays where it is
  function keepCaptionRoom(A, frames) {
    var best = '', t = D.createElement('template');
    (A.text ? frames : []).forEach(function (h) {
      t.innerHTML = h; [].forEach.call(t.content.querySelectorAll('svg,img,style,script,.nbr-nbread'), function (x) { x.remove(); });
      var s = t.content.textContent.trim(); if (s.length > best.length) best = s;
    });
    if (!best) return;
    A.longestText = mk('span', 'l-platz', best); A.longestText.setAttribute('aria-hidden', 'true'); A.text.appendChild(A.longestText);
    A.text.hidden = !!A.tafel;
  }
  function numbersAloud(list) { var x = list.filter(Boolean).map(function (p) { return (p[0] ? p[0] + ' ' : '') + displayNumber(p[1]); }); return x.length ? ': ' + x.join(', ') : ''; }
  // figures with the same frame have clip paths with the same id, and the browser takes the first one in the page. If that one is in
  // a hidden chapter, it does not clip at all: lines and points ran out of the frame. So every picture gets ids of its own
  var clipNr = 0;
  function ownClips(svg) {
    var own = {};
    [].forEach.call(svg.querySelectorAll('clipPath[id]'), function (c) { own[c.id] = c.id + '-' + (++clipNr); c.id = own[c.id]; });
    [].forEach.call(svg.querySelectorAll('[clip-path]'), function (e) {
      var m = /^url\(["']?#([^"')]+)["']?\)$/.exec(e.getAttribute('clip-path')); if (m && own[m[1]]) e.setAttribute('clip-path', 'url(#' + own[m[1]] + ')');
    });
  }
  function showFrame(A, html) {
    A.h0 = html; A.hs = isPhoneNow(); html = phoneVersion(html);   // R9
    var t = D.createElement('template'); t.innerHTML = html;
    var ro = [].slice.call(t.content.querySelectorAll('.nbr-nbread'));
    var pairs = [];
    ro.forEach(function (r) {
      if (pairs.length) pairs.push(null);
      [].forEach.call(r.querySelectorAll(':scope > span'), function (s) {
        if (s.classList.contains('nbr-nbread-g')) { pairs.push(null); return; }
        var k = s.querySelector('.nbr-nbread-k'), b = s.querySelector('b');
        if (b) pairs.push([k ? txt(k) : '', txt(b)]);
      });
      r.remove();
    });
    var svg = t.content.querySelector('svg');
    if (A.text) {      // what the author wrote beside the picture (the caption of a frame_player step)
      var rest = t.content.cloneNode(true); [].forEach.call(rest.querySelectorAll('svg,img,style,script'), function (x) { x.remove(); });
      A.text.innerHTML = '';
      var said = mk('span'); A.text.appendChild(said);
      if (rest.textContent.trim()) [].slice.call(rest.childNodes).forEach(function (n) { while (n.nodeType === 1 && n.firstChild) said.appendChild(n.firstChild); if (n.nodeType === 3) said.appendChild(n); });
      if (A.longestText) A.text.appendChild(A.longestText);
      A.text.hidden = !!A.tafel || !A.text.textContent.trim();      // the board writes its own values
    }
    if (!A.tafel) drawNumbers(A, pairs);
    A.bild.innerHTML = '';
    if (svg) {
      ownClips(svg);
      svg.removeAttribute('width'); svg.removeAttribute('height');
      svg.setAttribute('class', (svg.getAttribute('class') || '') + ' l-plot');
      svg.removeAttribute('style'); svg.setAttribute('role', 'img');
      var al = txt(A.fig.querySelector('.l-abb-t') || mk('i')) + numbersAloud(pairs);
      svg.setAttribute('aria-label', al);
      A.bild.appendChild(svg); A.svg = svg; A.w0 = 0;
      if (A.tafel && !boardBind(A, svg)) boardOff(A);     // Stufe 3: the board draws into every new picture (phone, frame per value)
      fitFigure(A);
      if (A.tafel) boardPaint(A);
    } else {
      var img = t.content.querySelector('img'); if (img) { img.removeAttribute('style'); img.className = 'l-plot-img'; A.bild.appendChild(img); }
    }
  }
  // On the phone the figure shrinks with the column (factor ≈ 0.5; R2: labels 6–8 px). Here it is
  // relabelled for the width: every font so large that it measures ≥ 14.5 px on screen; the drawing area grows by the
  // margin the larger text needs; axis labels that then overlap drop out in steps (every second);
  // a legend inside the picture is shown below as a list. On the desktop everything stays as matplotlib draws it (≥ 14.5 px).
  var TARGET_FONT_PX = 14.5;
  function fitFigure(A) {
    var svg = A.svg; if (!svg || !svg.isConnected || !svg.viewBox || !svg.viewBox.baseVal) return;
    var vb0 = A.vb0 || (A.vb0 = [svg.viewBox.baseVal.x, svg.viewBox.baseVal.y, svg.viewBox.baseVal.width, svg.viewBox.baseVal.height]);
    if (svg.getAttribute('data-l-vb0') == null) svg.setAttribute('data-l-vb0', vb0.join(' '));
    var texts = [].slice.call(svg.querySelectorAll('text'));
    texts.forEach(function (t) {
      if (t.getAttribute('data-l-fs') == null) {
        var m = /font-size:\s*([\d.]+)px/.exec(t.getAttribute('style') || '') || [0, t.getAttribute('font-size') || '12'];
        t.setAttribute('data-l-fs', String(parseFloat(m[1]) || 12));
      }
    });
    var cw = A.bild.clientWidth || svg.getBoundingClientRect().width;
    if (!cw) return;
    A.w0 = cw;
    // the real scale: a tall picture is limited by its max-height, not by the column (else its text would end below TARGET_FONT_PX)
    var mh = parseFloat(W.getComputedStyle(svg).maxHeight) || 1e9;
    function scaleOf(v) { return Math.min(cw / v[2], mh / v[3]); }
    var vb = vb0.slice(), k = 0, s = scaleOf(vb);
    function setValue(fs) { texts.forEach(function (t) { var o = +t.getAttribute('data-l-fs'); t.style.fontSize = Math.max(o, fs) + 'px'; }); }
    var small = s * Math.min.apply(null, texts.map(function (t) { return +t.getAttribute('data-l-fs'); }).concat([99])) < TARGET_FONT_PX - 0.01;
    svg.setAttribute('viewBox', vb0.join(' '));
    // the size matplotlib laid the picture out for; an empty font-size inherits the page's 17 px and runs out of legends and frames
    texts.forEach(function (t) { t.style.fontSize = t.getAttribute('data-l-fs') + 'px'; t.style.display = ''; });
    var lg = svg.querySelector('g[id*="legend"]'); if (lg) lg.style.display = '';
    A.leg.innerHTML = ''; A.leg.hidden = true; A.fig.removeAttribute('data-l-neu'); A.fsMin = 0;
    if (!small) return;
    A.fig.setAttribute('data-l-neu', '1');
    if (lg) { extractLegend(A, lg); lg.style.display = 'none'; }
    for (k = 0; k < 3; k++) {
      s = scaleOf(vb);
      setValue(TARGET_FONT_PX / s);
      thinOutTicks(svg, texts);
      var bb = null;
      texts.forEach(function (t) {
        if (t.style.display === 'none' || (lg && lg.contains(t))) return;
        var b; try { b = t.getBBox(); } catch (e) { return; }
        var m = t.getCTM && t.getCTM(), sm = svg.getCTM && svg.getCTM();
        var pts = [[b.x, b.y], [b.x + b.width, b.y], [b.x, b.y + b.height], [b.x + b.width, b.y + b.height]];
        if (m && sm) {
          var inv = sm.inverse().multiply(m);
          pts = pts.map(function (p) { return [inv.a * p[0] + inv.c * p[1] + inv.e, inv.b * p[0] + inv.d * p[1] + inv.f]; });
        }
        pts.forEach(function (p) {
          if (!bb) bb = [p[0], p[1], p[0], p[1]];
          bb[0] = Math.min(bb[0], p[0]); bb[1] = Math.min(bb[1], p[1]); bb[2] = Math.max(bb[2], p[0]); bb[3] = Math.max(bb[3], p[1]);
        });
      });
      if (!bb) break;
      var nx = Math.min(vb0[0], bb[0] - 2), ny = Math.min(vb0[1], bb[1] - 2), nx2 = Math.max(vb0[0] + vb0[2], bb[2] + 2), ny2 = Math.max(vb0[1] + vb0[3], bb[3] + 2);
      var nv = [nx, ny, nx2 - nx, ny2 - ny];
      if (Math.abs(nv[2] - vb[2]) < 0.5 && Math.abs(nv[3] - vb[3]) < 0.5) break;
      vb = nv; svg.setAttribute('viewBox', vb.map(function (x) { return Math.round(x * 100) / 100; }).join(' '));
    }
    s = scaleOf(vb); setValue(TARGET_FONT_PX / s); thinOutTicks(svg, texts); A.fsMin = TARGET_FONT_PX / s;   // Stufe 3: the board writes its texts just as large
  }
  function thinOutTicks(svg, texts) {
    // ticks per axis: if the numbers overlap, every second one stays (then every third …), first and last first
    ['xtick', 'ytick'].forEach(function (ax) {
      var gs = [].slice.call(svg.querySelectorAll('g[id*="matplotlib.axis"]'));
      gs.forEach(function (axg) {
        var ts = [].slice.call(axg.querySelectorAll('g[id*="' + ax + '"] text'));
        if (ts.length < 3) return;
        ts.forEach(function (t) { t.style.display = ''; });
        var boxes = ts.map(function (t) { try { return t.getBBox(); } catch (e) { return null; } });
        if (boxes.some(function (b) { return !b; })) return;
        var horiz = ax === 'xtick';
        for (var step = 1; step < ts.length; step++) {
          var ok = true, last = null;
          for (var i = 0; i < ts.length; i += step) {
            var b = boxes[i];
            if (last && (horiz ? b.x < last.x + last.width + 3 && b.x + b.width > last.x - 3 : b.y < last.y + last.height + 1 && b.y + b.height > last.y - 1)) { ok = false; break; }
            last = b;
          }
          if (ok) { ts.forEach(function (t, i) { t.style.display = i % step ? 'none' : ''; }); return; }
        }
      });
    });
  }
  function extractLegend(A, lg) {
    A.leg.innerHTML = '';
    var ts = [].slice.call(lg.querySelectorAll('text'));
    ts.forEach(function (t) {
      // the sample before it: the last line/marker before the text in the legend
      var col = '', node = t.closest('g') || t;
      var prev = node.previousElementSibling;
      for (var i = 0; i < 4 && prev && !col; i++) {
        var p = prev.querySelector('path,use,rect') || (/^(path|use|rect)$/i.test(prev.tagName) ? prev : null);
        if (p) { var cs = W.getComputedStyle(p); col = cs.stroke && cs.stroke !== 'none' ? cs.stroke : (cs.fill && cs.fill !== 'none' ? cs.fill : ''); }
        prev = prev.previousElementSibling;
      }
      var li = mk('li'), sw = mk('i'); if (col) sw.style.background = col; li.appendChild(sw); li.appendChild(mk('span', '', t.textContent)); A.leg.appendChild(li);
    });
    A.leg.hidden = !ts.length;
  }
  var figureTimer = 0;
  function fitAllFigures() {
    var hs = isPhoneNow();   // R9: across the 760 px limit → draw the other version (on the phone fetch the phone versions first)
    if (hs && !NS.handy && NS.handyLaden && !fitAllFigures.holt) { fitAllFigures.holt = 1; NS.handyLaden().then(function () { fitAllFigures(); }); }
    FIGURES.forEach(function (A) {
      if (A.h0 && A.hs !== hs) { showFrame(A, A.h0); return; }
      if (A.svg && A.fig.offsetParent !== null && Math.abs((A.bild.clientWidth || 0) - (A.w0 || 0)) > 1) fitFigure(A);
      if (A.tafel && A.abl.clientWidth && A.numbersWidth !== A.abl.clientWidth) boardHeader(A);      // the page is shown for the first time or got a new width
    });
    glossarySpacing();
  }
  W.addEventListener('resize', function () { W.clearTimeout(figureTimer); figureTimer = W.setTimeout(fitAllFigures, 150); });

  // sliders: preview (pictures of the build) first, then live with Python (like E38 J3, new shape)
  function inflate(b64) {
    var bin = W.atob(b64), u = new W.Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
    return new W.Response(new W.Blob([u]).stream().pipeThrough(new W.DecompressionStream('deflate'))).text().then(JSON.parse);
  }
  // the program in the reader's language: p.de = [[first line, number of lines, text], …] is what the German run has differently
  function programOf(code, patch) {
    if (typeof code !== 'string' || !isGerman || !W.Array.isArray(patch)) return code;
    var x = code.split('\n'); patch.forEach(function (c) { x.splice.apply(x, [c[0], c[1]].concat(c[2] == null ? [] : String(c[2]).split('\n'))); });
    return x.join('\n');
  }
  function sliderPython(nr) {
    var R = DATA && DATA.regler, r = null;
    if (W.Array.isArray(R)) for (var i = 0; i < R.length; i++) if (R[i] && +R[i].nr === nr) r = R[i];
    var p = r && (r.py || r.live);
    if (!p || typeof p !== 'object') return null;
    var code = programOf(p.code || p.quelle, p.de), fn = p.fn || p.funktion, ps = p.params || p.parameter;
    if (typeof code !== 'string' || !/^[A-Za-z_]\w*$/.test(String(fn || '')) || !W.Array.isArray(ps)) return null;
    return { code: code, fn: fn, html: /^[A-Za-z_]\w*$/.test(String(p.html || '')) ? p.html : '', params: ps, spec: p.spec || [], pkgs: W.Array.isArray(p.pkgs) ? p.pkgs : ['numpy', 'matplotlib'] };
  }
  function jn(s) { var v = parseFloat(String(s).replace(',', '.').replace(/[−–]/g, '-')); return isFinite(v) && /^\s*[-+−–]?[\d.,]/.test(String(s)) ? v : null; }
  function setupSlider(A) {
    if (boardStart(A)) return;
    sliderFrames(A);
  }
