  // ---------------------------------------------------------------- rebuild the content (text, formula, terms, key point)
  var eqn = 0;
  function isOnlyFormula(el) {
    if (!el || el.nodeType !== 1 || el.tagName === 'svg') return false;
    var svg = el.querySelectorAll('svg');
    if (svg.length !== 1 || el.querySelector('svg svg')) return false;
    var c = el.cloneNode(true); [].forEach.call(c.querySelectorAll('svg'), function (x) { x.remove(); });
    return !(c.textContent || '').trim();
  }
  function isInline(n) {
    if (n.nodeType === 3) return true;
    if (n.nodeType !== 1) return false;
    var t = n.tagName.toLowerCase();
    if (t === 'svg') return !(n.parentNode && isOnlyFormula(n.parentNode) && n.parentNode.children.length === 1 && n.parentNode.tagName === 'DIV');
    if (/^(span|b|i|em|strong|a|code|sub|sup|small|u|mark|abbr|kbd|var|s|q)$/.test(t)) {
      if (t === 'span' && n.querySelector('div,table,ul,ol,p')) return false;
      return true;
    }
    return false;
  }
  function paragraph(out, nodes, cls) {
    var keep = nodes.filter(function (n) { return n.nodeType === 1 || (n.textContent || '').trim(); });
    if (!keep.length) return null;
    var p = mk('p', cls || 'l-lt');
    nodes.forEach(function (n) { p.appendChild(n); });
    stripStyles(p);
    // [ <a cite> ] → superscript number (brackets removed)
    [].forEach.call(p.querySelectorAll('a.nbr-cite-link'), function (a) {
      var pr = a.previousSibling, nx = a.nextSibling;
      if (pr && pr.nodeType === 3 && /\[\s*$/.test(pr.nodeValue)) pr.nodeValue = pr.nodeValue.replace(/\s*\[\s*$/, '');
      if (nx && nx.nodeType === 3 && /^\s*\]/.test(nx.nodeValue)) nx.nodeValue = nx.nodeValue.replace(/^\s*\]/, '');
      else if (nx && nx.nodeType === 3 && /^\s*,\s*$/.test(nx.nodeValue)) nx.nodeValue = '';
    });
    out.appendChild(p);
    return p;
  }
  function termsFrom(grid) {
    var kids = [].slice.call(grid.children), dl = mk('dl', 'l-begriffe-dl');
    for (var i = 0; i + 1 < kids.length; i += 2) {
      var dt = mk('dt'), dd = mk('dd');
      while (kids[i].firstChild) dt.appendChild(kids[i].firstChild);
      while (kids[i + 1].firstChild) dd.appendChild(kids[i + 1].firstChild);
      var last = dt.lastChild; if (last && last.nodeType === 3) last.nodeValue = last.nodeValue.replace(/\s*:\s*$/, '');
      stripStyles(dt); stripStyles(dd); dl.appendChild(dt); dl.appendChild(dd);
    }
    var box = mk('div', 'l-begriffe'); box.appendChild(mkh('p', 'l-label', esc(w('begriffe')))); box.appendChild(dl);
    return box;
  }
  // R9 (Sase 24.11.): learning goals write formulas as text („z = |z|e^{iφ}“) — set super- and subscripts, change nothing else
  function texScripts(el) {
    var RX = /\^\{([^{}]{1,24})\}|_\{([^{}]{1,24})\}/, w = D.createTreeWalker(el, 4), n, allItems = [];
    while ((n = w.nextNode())) if (RX.test(n.nodeValue)) allItems.push(n);
    allItems.forEach(function (n) {
      var t = n.nodeValue, f = D.createDocumentFragment(), m;
      while ((m = RX.exec(t))) {
        if (m.index) f.appendChild(D.createTextNode(t.slice(0, m.index)));
        f.appendChild(mk(m[1] != null ? 'sup' : 'sub', 'l-hoch', m[1] != null ? m[1] : m[2])); t = t.slice(m.index + m[0].length);
      }
      if (t) f.appendChild(D.createTextNode(t)); n.parentNode.replaceChild(f, n);
    });
  }
  function buildTable(tab, ctx) {
    var rows = [].slice.call(tab.querySelectorAll('tr'));
    var cols = rows.length ? Math.max.apply(null, rows.map(function (r) { return r.children.length; })) : 0;
    var learn = rows.length && /^K[1-6]$/.test(txt(rows[0].children[0] || mk('i')));
    if (learn) {          // learning goals: step · level · sentence → list with words
      var ul = mk('ul', 'l-ziele');
      rows.forEach(function (r) {
        var c = r.children, k = txt(c[0]), n = txt(c[1]), li = mk('li'), s = mk('span', 'l-ziel-t');
        while (c[2] && c[2].firstChild) s.appendChild(c[2].firstChild);
        stripStyles(s); texScripts(s); li.appendChild(s);
        var m = mk('span', 'l-ziel-m', [w('stufen')[k] || k, w('niveau')[n] || n].filter(Boolean).join(', '));
        m.title = k; li.appendChild(m); ul.appendChild(li);
      });
      return ul;
    }
    if (cols === 2) {
      var dl = mk('dl', 'l-begriffe-dl');
      rows.forEach(function (r) {
        var dt = mk('dt'), dd = mk('dd');
        while (r.children[0] && r.children[0].firstChild) dt.appendChild(r.children[0].firstChild);
        while (r.children[1] && r.children[1].firstChild) dd.appendChild(r.children[1].firstChild);
        stripStyles(dt); stripStyles(dd); dl.appendChild(dt); dl.appendChild(dd);
      });
      var box = mk('div', 'l-begriffe' + (ctx && ctx.breit ? ' l-breit' : '')); box.appendChild(dl);
      return box;
    }
    stripStyles(tab); tab.classList.add('l-tab');
    var sc = mk('div', 'l-tab-box'); sc.appendChild(tab); sc.setAttribute('tabindex', '0');
    return sc;
  }
  // a box of the reading version → elements in out
  function buildContent(box, out, ctx) {
    var run = [];
    function flush() { if (run.length) { var p = paragraph(out, run, ctx.pcls); if (p && ctx.onP) ctx.onP(p); } run = []; }
    function walk(parent) {
      [].slice.call(parent.childNodes).forEach(function (n) {
        if (n.nodeType === 8) return;
        if (n.nodeType === 1 && n.tagName === 'BR') { if (run.length && run[run.length - 1].nodeType === 1 && run[run.length - 1].tagName === 'BR') { run.pop(); flush(); } else run.push(n); return; }
        if (isInline(n)) { run.push(n); return; }
        if (n.nodeType !== 1) return;
        var t = n.tagName.toLowerCase();
        if (t === 'svg') { flush(); var fd = mk('div'); fd.appendChild(n); out.appendChild(buildFormula(fd, ctx)); return; }
        if (t === 'table') { flush(); out.appendChild(buildTable(n, ctx)); return; }
        if (t === 'ul' || t === 'ol') { flush(); stripStyles(n); n.classList.add('l-liste'); out.appendChild(n); return; }
        if (t === 'details') { flush(); return; }
        if (t === 'pre') { flush(); var ed = mk('div', 'l-editor'); ed.appendChild(lineBox(n.textContent.replace(/\s+$/, ''), false)); out.appendChild(ed); return; }      // a program in the text keeps its lines
        if (n.hasAttribute('data-nbrw-l')) {     // a language piece with blocks inside: the language stays on one container
          flush(); var sp = mk('div', 'l-spr'); sp.setAttribute('data-nbrw-l', n.getAttribute('data-nbrw-l')); if (n.hasAttribute('hidden')) sp.setAttribute('data-l-aus', '1');
          out.appendChild(sp); buildContent(n, sp, ctx); return;
        }
        if (t === 'hr') { flush(); return; }
        if (/^h[1-6]$/.test(t)) { flush(); var h = mk('h3', 'l-zw'); while (n.firstChild) h.appendChild(n.firstChild); stripStyles(h); out.appendChild(h); return; }
        if (isOnlyFormula(n) && n.querySelector('svg.nbr-nbplot')) { flush(); var pf = mk('figure', 'l-abb l-abb-frei'); out.appendChild(pf); freeFigure(pf, n.querySelector('svg').outerHTML); return; }
        if (isOnlyFormula(n)) { flush(); out.appendChild(buildFormula(n, ctx)); return; }
        var grid = (n.getAttribute('style') || '').indexOf('inline-grid') >= 0 ? n : n.querySelector(':scope > div[style*="inline-grid"]');
        if (grid && grid.children.length >= 2 && !n.querySelector('svg + svg')) { flush(); out.appendChild(termsFrom(grid)); return; }
        if (n.id && !(n.textContent || '').trim() && !n.querySelector('svg')) { flush(); var a = mk('span', 'l-anker'); a.id = n.id; out.appendChild(a); return; }
        if (n.id && /ref\d+/.test(n.id)) { flush(); var q = mk('p', 'l-quelle'); q.id = n.id; while (n.firstChild) q.appendChild(n.firstChild); stripStyles(q); out.appendChild(q); return; }
        flush(); walk(n); flush();
      });
    }
    walk(box); flush();
  }
  function buildFormula(div, ctx) {
    var svg = div.querySelector('svg'), f = mk('div', 'l-formel');
    f.setAttribute('role', 'math');
    if (svg) { svg.classList.add('l-formel-svg'); f.appendChild(svg); var lab = svg.getAttribute('aria-label'); if (lab) f.setAttribute('aria-label', lab); }
    if (ctx && ctx.nr && !ctx.ohneNr) { eqn++; var n = mk('span', 'l-eqnr', '(' + ctx.nr + '.' + eqn + ')'); n.setAttribute('aria-hidden', 'true'); f.appendChild(n); }
    return f;
  }
  function boxKind(nb) {     // .nbr-nbbox → kind
    var c = nb.className || '';
    if (/nbbox-interp|nbkey/.test(c)) return 'merk';
    if (/nbbox-warn/.test(c)) return 'warn';
    if (/nbbox-ex/.test(c)) return 'ex';
    if (/nbbox-viz/.test(c)) return 'viz';
    return 'text';
  }
  function buildBlocks(src, out, ctx) {
    [].slice.call(src.childNodes).forEach(function (n) {
      if (n.nodeType !== 1) { if (n.nodeType === 3 && n.nodeValue.trim()) { var p = mk('p', 'l-lt'); p.appendChild(n); out.appendChild(p); } return; }
      if (n.tagName === 'SUMMARY') return;
      if (n.tagName === 'DETAILS') {
        var k = n.getAttribute('data-kind');
        if (k === 'viz') return buildFigure(n, out, ctx);
        if (k === 'practice') return buildExercise(n, out, ctx);
        if (k === 'code') return buildCodeCard(n, out, ctx);
        var sub = mk('div', 'l-teil'); var h = mk('h2', 'l-zw2', summaryText(n)); sub.appendChild(h); buildBlocks(n, sub, ctx); out.appendChild(sub); return;
      }
      if (n.hasAttribute('data-nbrw-gate')) {
        var g = n; var inner = [].slice.call(g.childNodes); var holder = mk('div'); inner.forEach(function (x) { holder.appendChild(x); });
        g.removeAttribute('style'); g.classList.add('l-tor'); out.appendChild(g); buildBlocks(holder, g, ctx); ctx.tor = g; return;
      }
      if (n.classList.contains('nbrw-task') || n.classList.contains('nbrw-copy')) return;
      var nb = n.querySelector(':scope > .nbr-nbbox') || (n.classList.contains('nbr-nbbox') ? n : null);
      if (nb) {
        var type = boxKind(nb);
        if (type === 'merk' || type === 'warn') {
          var as = mk('aside', 'l-merk' + (type === 'warn' ? ' l-warn' : ''));
          as.setAttribute('aria-label', w(type === 'warn' ? 'achtung' : 'merksatz'));
          as.appendChild(mkh('p', 'l-label', ic(type === 'warn' ? 'warn' : 'merk') + esc(w(type === 'warn' ? 'achtung' : 'merksatz'))));
          var inn = mk('div', 'l-merk-t'); buildContent(nb, inn, { nr: ctx.nr, ohneNr: true, pcls: 'l-mt', onP: ctx.onP }); as.appendChild(inn);
          if (type === 'merk') { try { inn.__key = JSON.parse(nb.getAttribute('data-key') || 'null'); } catch (e) {} }      // n2: the sentences for the end of the chapter
          if (type === 'merk' && ctx.merk) ctx.merk.push(inn);
          out.appendChild(as); return;
        }
        buildContent(nb, out, ctx); return;
      }
      var ink = n.querySelector('.nbr-nbink');
      if (ink) { if (!ctx.inkWeg) { var q = mk('p', 'l-notiz-klein'); while (ink.firstChild) q.appendChild(ink.firstChild); stripStyles(q); out.appendChild(q); } return; }
      var isOn = n.querySelector(':scope > span[id]');
      if (isOn && !(n.textContent || '').trim() && !n.querySelector('svg')) { var a = mk('span', 'l-anker'); a.id = isOn.id; out.appendChild(a); return; }
      if (!(n.textContent || '').trim() && !n.querySelector('svg,img,table')) return;
      buildContent(n, out, ctx);
    });
  }

