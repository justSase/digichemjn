  // ---------------------------------------------------------------- build the chapters
  var KS = [];          // per chapter: {i, nr, seite, titel, tor, gateKind, gateKey, merk[], abschnitte[], ende, sperre, text}
  function minutes(i, sections) {
    var L0 = lk(i); if (L0.minuten) return L0.minuten;
    var m = 3; sections.forEach(function (a) { m += a.art === 'uebung' ? 5 : a.art === 'abbildung' ? 2 : 0; }); return m;
  }
  CHAPTERS.forEach(function (det, i) {
    var nr = i + 1, s = newPage('k' + nr, 'kapitel', summaryText(det)), ctx = { i: i, nr: nr, abschnitte: [], merk: [], onP: marginNote };
    eqn = 0;
    var kc = { i: i, nr: nr, seite: s, titel: s.titel, det: det, merk: ctx.merk, abschnitte: ctx.abschnitte };
    var g = det.querySelector('[data-nbrw-gate]');
    if (g) { var gs = (g.getAttribute('data-nbrw-gate') || '').split(':'); kc.gateKind = gs.length > 1 && gs[0] === 'code' ? 'code' : 'calc'; kc.gateKey = gs.length > 1 ? gs[1] : gs[0]; }
    var hd = mk('header', 'l-kap-kopf'); hd.id = 'l-' + ID + '-k' + nr + '-text'; hd.setAttribute('data-abschnitt', 'text');
    hd.appendChild(mk('p', 'l-kicker', f('kapVon', nr, N)));
    var h1 = mk('h1', 'l-kap-titel', s.titel); h1.setAttribute('tabindex', '-1'); hd.appendChild(h1);
    s.el.appendChild(hd);   // Runde 9: no meta line (minutes, figures, exercises) under the chapter title
    var text = mk('div', 'l-text'); s.el.appendChild(text);
    var holder = mk('div'); [].slice.call(det.childNodes).forEach(function (c) { if (c.tagName !== 'SUMMARY') holder.appendChild(c); });
    buildBlocks(holder, text, ctx);
    kc.tor = ctx.tor || null; kc.text = text;
    if (kc.tor) { kc.tor.setAttribute('data-st', 'open'); }
    // start of chapter: section „Text“ first
    ctx.abschnitte.unshift({ id: hd.id, art: 'text', name: w('text') });
    kc.ende = mk('section', 'l-ende'); kc.ende.id = 'l-' + ID + '-k' + nr + '-ende'; kc.ende.setAttribute('data-abschnitt', 'ende');
    ctx.abschnitte.push({ id: kc.ende.id, art: 'ende', name: w('ende') });
    s.el.appendChild(kc.ende);
    kc.sperre = mk('div', 'l-zu-seite'); kc.sperre.hidden = true; s.el.insertBefore(kc.sperre, text);
    kc.min = minutes(i, ctx.abschnitte);
    s.abschnitte = ctx.abschnitte; s.kap = kc;
    // note (local only)
    KS.push(kc);
  });
  // first paragraph: larger (lead)
  KS.forEach(function (kc) { var p = firstParagraph(kc.text); if (p) p.classList.add('l-erst'); });

  // ---------------------------------------------------------------- margin notes (sources, glossary)
  function marginNote(p) {
    var cites = [].slice.call(p.querySelectorAll('a.nbr-cite-link'));
    if (!cites.length) return;
    var as = mk('aside', 'l-rand'); as.setAttribute('data-quellen', '1');
    cites.forEach(function (a) {
      var tg = a.getAttribute('data-target') || (a.getAttribute('href') || '').replace(/^#nbr-/, '');
      a.classList.add('l-zitat'); a.setAttribute('data-ref', tg); a.setAttribute('role', 'button');
      a.setAttribute('aria-label', f('quelle', a.textContent.trim()));
      a.setAttribute('href', '#');
      var n = mk('div', 'l-notiz'); n.setAttribute('data-ref', tg); n.appendChild(mk('span', 'l-typ', f('quelle', a.textContent.trim())));
      n.appendChild(mk('span', 'l-qt')); as.appendChild(n);
    });
    p.parentNode.insertBefore(as, p.nextSibling);
    p.classList.add('l-mit-rand');
  }
  // page ranges ("533–536") stay on one line, in the list of sources and in the margin
  function keepRanges(el) {
    var tw = D.createTreeWalker(el, 4, null), nodes = [], n;
    while ((n = tw.nextNode())) if (/\d–\d/.test(n.data) && !n.parentNode.closest('a,.l-spanne')) nodes.push(n);
    nodes.forEach(function (t) {
      var fr = D.createDocumentFragment();
      t.data.split(/(\d+–\d+)/).forEach(function (x, i) { if (i % 2) fr.appendChild(mk('span', 'l-spanne', x)); else if (x) fr.appendChild(D.createTextNode(x)); });
      t.parentNode.replaceChild(fr, t);
    });
  }
  function fillSources() {
    [].forEach.call(wrap.querySelectorAll('.l-rand .l-notiz[data-ref]'), function (n) {
      var tg = n.getAttribute('data-ref'), el = wrap.querySelector('[id="nbr-' + tg + '"]') || wrap.querySelector('[id="' + tg + '"]');
      var qt = n.querySelector('.l-qt'); if (!qt || !el) return;
      keepRanges(el);
      var c = el.cloneNode(true); c.removeAttribute('id'); var b = c.querySelector('b'); if (b && /^\[\d+\]$/.test(b.textContent.trim())) b.remove();
      qt.innerHTML = c.innerHTML.trim();
    });
  }
  var GLOSSARY = [];
  function markGlossary() {
    if (!GLOSSARY.length) return;
    var keys = GLOSSARY.map(function (g, gi2) {
      var t = g.term.replace(/\s+[^\s]*[()=|̄][^\s]*$/, '').replace(/\s+[a-zA-Zφ]$/, '').trim();
      return { re: new RegExp('(^|[^\\wÄÖÜäöüß])(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '[a-zäöüß]{0,3})(?=$|[^\\wÄÖÜäöüß])', 'i'), gi: gi2, len: t.length };
    }).filter(function (k) { return k.len >= 4; }).sort(function (a, b) { return b.len - a.len; });
    KS.forEach(function (kc) {
      var used = {};
      [].forEach.call(kc.text.querySelectorAll('p.l-lt'), function (p) {
        if (p.closest('.l-karte')) return;
        var tw = D.createTreeWalker(p, 4, null), nodes = [], n;
        while ((n = tw.nextNode())) { if (n.parentNode.closest('svg,a,.l-glos,[data-nbrw-l="' + (isGerman ? 'en' : 'de') + '"]')) continue; nodes.push(n); }
        keys.forEach(function (k) {
          if (used[k.gi]) return;
          for (var i = 0; i < nodes.length; i++) {
            var tn = nodes[i], m = k.re.exec(tn.nodeValue);
            if (!m) continue;
            var st = m.index + m[1].length, en = st + m[2].length;
            var after = tn.splitText(st); after.splitText(en - st);
            var sp = mk('button', 'l-glos'); sp.type = 'button'; sp.textContent = after.nodeValue; sp.setAttribute('data-g', String(k.gi));
            sp.setAttribute('aria-label', after.nodeValue + ', ' + w('glossarT'));
            after.parentNode.replaceChild(sp, after);
            nodes.splice(i, 1, tn, sp.nextSibling);
            keepPunctuation(sp, nodes); used[k.gi] = 1; break;
          }
        });
      });
    });
  }
  // A line may break after a button, so the full stop behind a glossary word could start the next line (Modeling 2 and 5 on
  // the phone). Word and punctuation share one span that does not wrap; also when the word is all of a <b> or <i>.
  function keepPunctuation(button, nodes) {
    var last = button, next = button.nextSibling;
    if (next && next.nodeType === 3 && !next.nodeValue && !next.nextSibling && last.parentNode.textContent === button.textContent) { last = button.parentNode; next = last.nextSibling; }
    var m = next && next.nodeType === 3 && /^[.,;:!?)\]…“”»]+/.exec(next.nodeValue); if (!m) return;
    var rest = next.splitText(m[0].length), at = nodes.indexOf(next), keep = mk('span', 'l-glos-satz');
    if (at >= 0) nodes.splice(at, 1, rest);
    last.parentNode.insertBefore(keep, last); keep.appendChild(last); keep.appendChild(next);
  }
  // R7 (23.11.2026): glossary words in directly consecutive lines. Their tap areas (6 px padding each at top and bottom,
  // R5) overlapped by ≈ 12 px on the phone; a tap there hit the wrong word. Where two areas overlap, the middle between
  // the two words now divides them: the upper one ends there, the lower one starts there. Otherwise everything stays at 6 px.
  // padding and border on an inline element move no line: the running text does not jump.
  var GP = 6;
  function glossarySpacing() {
    if (!AKT) return;
    var bs = [].filter.call(AKT.el.querySelectorAll('.l-glos'), function (b) { return b.offsetParent !== null; });
    bs.forEach(function (b) { b.style.paddingTop = b.style.paddingBottom = b.style.marginTop = b.style.marginBottom = ''; });
    var R = bs.map(function (b) { return { b: b, rs: [].slice.call(b.getClientRects()), pt: GP, pb: GP }; });
    for (var i = 0; i < R.length; i++) for (var j = 0; j < R.length; j++) {
      if (i === j) continue;
      R[i].rs.forEach(function (a) { R[j].rs.forEach(function (c) {
        var aU = a.bottom - GP, cO = c.top + GP;                       // bottom edge of the upper word, top edge of the lower word (without padding)
        if (!(cO > a.top + GP + 2) || c.top >= a.bottom || a.left >= c.right || c.left >= a.right) return;
        var middle = (aU + cO) / 2;
        R[i].pb = Math.min(R[i].pb, Math.max(0, middle - aU)); R[j].pt = Math.min(R[j].pt, Math.max(0, cO - middle));
      }); });
    }
    R.forEach(function (x) {
      if (x.pt < GP) { x.b.style.paddingTop = x.pt.toFixed(1) + 'px'; x.b.style.marginTop = (-x.pt).toFixed(1) + 'px'; }
      if (x.pb < GP) { x.b.style.paddingBottom = x.pb.toFixed(1) + 'px'; x.b.style.marginBottom = (-x.pb).toFixed(1) + 'px'; }
    });
  }
  function showGlossary(b) {
    var p = b.closest('p,dd,li') || b.parentNode, g = GLOSSARY[+b.getAttribute('data-g')]; if (!g) return;
    var as = p.nextElementSibling && p.nextElementSibling.classList.contains('l-rand') ? p.nextElementSibling : null;
    if (!as) { as = mk('aside', 'l-rand'); p.parentNode.insertBefore(as, p.nextSibling); p.classList.add('l-mit-rand'); }
    var da = as.querySelector('.l-notiz[data-g="' + b.getAttribute('data-g') + '"]');
    if (da && as.hasAttribute('data-auf') && isNarrow()) { as.removeAttribute('data-auf'); b.setAttribute('aria-expanded', 'false'); return; }
    if (!da) {
      da = mk('div', 'l-notiz l-notiz-g'); da.setAttribute('data-g', b.getAttribute('data-g'));
      da.appendChild(mk('span', 'l-typ', w('glossar'))); da.appendChild(mkh('b', '', g.termHtml)); da.appendChild(mkh('span', 'l-qt', g.defHtml));
      as.appendChild(da);
    }
    [].forEach.call(wrap.querySelectorAll('.l-notiz.l-blink'), function (x) { x.classList.remove('l-blink'); });
    as.setAttribute('data-auf', '1'); b.setAttribute('aria-expanded', 'true'); if (!RM) { void da.offsetWidth; da.classList.add('l-blink'); }
  }
  function showCitation(a) {
    var p = a.closest('p,li,dd') || a.parentNode, as = p.nextElementSibling && p.nextElementSibling.classList.contains('l-rand') ? p.nextElementSibling : null;
    if (!as) return;
    if (isNarrow()) { if (as.hasAttribute('data-auf')) { as.removeAttribute('data-auf'); a.setAttribute('aria-expanded', 'false'); } else { as.setAttribute('data-auf', '1'); a.setAttribute('aria-expanded', 'true'); } return; }
    var n = as.querySelector('.l-notiz[data-ref="' + a.getAttribute('data-ref') + '"]');
    if (n && !RM) { n.classList.remove('l-blink'); void n.offsetWidth; n.classList.add('l-blink'); }
  }

  // ---------------------------------------------------------------- appendix: conclusion + glossary, sources; introduction
  function appendixPage(det, id, heading, sentence) {
    var s = newPage(id, id, heading);
    var hd = mk('header', 'l-kap-kopf'); hd.id = 'l-' + ID + '-' + id + '-text'; hd.setAttribute('data-abschnitt', 'text');
    hd.appendChild(mk('p', 'l-kicker', id === 'einf' ? w('einfK') : w('amEnde')));
    var h1 = mk('h1', 'l-kap-titel', heading); h1.setAttribute('tabindex', '-1'); hd.appendChild(h1);
    s.el.appendChild(hd);   // Runde 9: no explanatory sentence under the title
    var text = mk('div', 'l-text'); s.el.appendChild(text);
    s.abschnitte = [{ id: hd.id, art: 'text', name: w('text') }];
    return { s: s, text: text };
  }
  var summaryDetails = null, sourceDetails = [];
  APPENDIX.forEach(function (det) { var tt = summaryText(det); if (!summaryDetails && /fazit|summary|conclusion|zusammenfassung/i.test(tt)) summaryDetails = det; else sourceDetails.push(det); });
  if (summaryDetails) {
    var fz = appendixPage(summaryDetails, 'fazit', w('fazit'), w('fazitS'));
    var hold = mk('div'); [].slice.call(summaryDetails.childNodes).forEach(function (c) { if (c.tagName !== 'SUMMARY') hold.appendChild(c); });
    buildBlocks(hold, fz.text, { nr: 0, ohneNr: true, abschnitte: [], onP: marginNote, breit: true });
    // recognise the glossary: a line „Glossar“, then a list of terms
    [].forEach.call(fz.text.querySelectorAll('.l-begriffe'), function (bx) {
      var pv = bx.previousElementSibling, lab = pv && /^(Glossar|Glossary)$/i.test(txt(pv)) ? pv : null;
      if (lab) {
        var h2 = mk('h2', 'l-zw2', txt(lab)); h2.id = 'l-' + ID + '-glossar'; lab.parentNode.replaceChild(h2, lab); bx.classList.add('l-glossar');
        [].forEach.call(bx.querySelectorAll('dt'), function (dt) { var dd = dt.nextElementSibling; GLOSSARY.push({ term: txt(dt), termHtml: dt.innerHTML, defHtml: dd ? dd.innerHTML : '' }); });
        fz.s.abschnitte.push({ id: h2.id, art: 'glossar', name: w('glossar') });
      } else if (pv && /:\s*$/.test(txt(pv))) { var h3 = mk('h2', 'l-zw2', txt(pv).replace(/:\s*$/, '')); pv.parentNode.replaceChild(h3, pv); }
    });
  }
  var introSlot = null;
  function readingRule() { return UNTRACKED ? w('soLiestP') : GUEST ? w('soLiestG') : w('soLiestL')[1]; }      // point 2 of „So liest du“
  if (INTRO.length) {
    var ef = appendixPage(null, 'einf', w('einf'), w('einfS'));
    var so = mk('section', 'l-so'); so.appendChild(mk('h2', 'l-zw2', w('soLiest')));
    var ol = mk('ol', 'l-wichtig'); w('soLiestL').forEach(function (x, i) { var li = mk('li'); li.appendChild(mk('span', 'l-n', String(i + 1))); li.appendChild(mk('span', i === 1 ? 'l-so2' : '', i === 1 ? readingRule() : x)); ol.appendChild(li); });
    so.appendChild(ol);
    INTRO.forEach(function (det, k) {
      var tt = summaryText(det);
      if (/benutz|how to use/i.test(tt)) { return; }     // „So liest du“ replaces the old manual (timeline, mode)
      var sec = mk('section', 'l-teil'); var h2 = mk('h2', 'l-zw2', tt); h2.id = 'l-' + ID + '-einf-' + k; sec.appendChild(h2);
      var hold2 = mk('div'); [].slice.call(det.childNodes).forEach(function (c) { if (c.tagName !== 'SUMMARY') hold2.appendChild(c); });
      buildBlocks(hold2, sec, { nr: 0, ohneNr: true, abschnitte: [], onP: marginNote });
      ef.text.appendChild(sec); ef.s.abschnitte.push({ id: h2.id, art: 'text', name: tt });
    });
    ef.text.appendChild(so);
    introSlot = mk('div', 'l-aktionen l-einf-los'); ef.text.appendChild(introSlot);
    // introduction before the chapters
    main.insertBefore(ef.s.el, main.firstChild); PAGES.splice(PAGES.indexOf(ef.s), 1); PAGES.unshift(ef.s);
  }
  if (sourceDetails.length) {
    var qs = appendixPage(null, 'quellen', w('quellen'), w('quellenS'));
    sourceDetails.forEach(function (det, k) {
      var sec = mk('section', 'l-teil'); var tt = summaryText(det);
      if (sourceDetails.length > 1) { var h2 = mk('h2', 'l-zw2', tt); sec.appendChild(h2); }
      var hold3 = mk('div'); [].slice.call(det.childNodes).forEach(function (c) { if (c.tagName !== 'SUMMARY') hold3.appendChild(c); });
      buildBlocks(hold3, sec, { nr: 0, ohneNr: true, abschnitte: [], onP: null });
      qs.text.appendChild(sec);
    });
    // facts (title/authors/licence …): two columns as a list
    [].forEach.call(qs.text.querySelectorAll('p.l-lt'), function () {});
  }
  // the reading version has moved: the hull is left (title card, contents list) — it stays hidden in .nbreading
  fillSources();
  markGlossary();

