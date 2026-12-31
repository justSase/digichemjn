  // ---------------------------------------------------------------- small helpers
  function mk(tag, cls, txt) { var e = D.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  function mkh(tag, cls, html) { var e = D.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/[<]/g, '&lt;').replace(/[>]/g, '&gt;').replace(/"/g, '&quot;'); }
  function btn(cls, html, fn, title) {
    var b = mk('button', cls); b.type = 'button'; b.innerHTML = html;
    if (title) { b.title = title; b.setAttribute('aria-label', title); }
    if (fn) b.addEventListener('click', function (e) { e.preventDefault(); fn(b, e); });
    return b;
  }
  var IC = {
    links: '<path d="M12.5 4.5 7 10l5.5 5.5"/>', rechts: '<path d="M7.5 4.5 13 10l-5.5 5.5"/>', haken: '<path d="m4.5 10.5 3.6 3.6 7.4-8.2"/>',
    schloss: '<rect x="4.5" y="8.5" width="11" height="8" rx="2"/><path d="M7 8.5V6.3a3 3 0 0 1 6 0v2.2"/>',
    suche: '<circle cx="8.8" cy="8.8" r="5.3"/><path d="m12.8 12.8 3.7 3.7"/>', liste: '<path d="M7.5 5.5h9M7.5 10h9M7.5 14.5h9"/><circle cx="4" cy="5.5" r=".6"/><circle cx="4" cy="10" r=".6"/><circle cx="4" cy="14.5" r=".6"/>',
    zu: '<path d="m5 5 10 10M15 5 5 15"/>', uhr: '<circle cx="10" cy="10" r="7"/><path d="M10 6v4.3l2.8 1.7"/>',
    stift: '<path d="M4 16h3.2L16 7.2 12.8 4 4 12.8z"/><path d="m11 5.8 3.2 3.2"/>', code: '<path d="m7 6-4 4 4 4M13 6l4 4-4 4"/>',
    abb: '<path d="M3.5 16.5h13M3.5 16.5v-13"/><path d="M5.5 13c2.5-7 6-7 9.5-1"/>', merk: '<path d="M6 3.5h8v13l-4-3-4 3z"/>',
    start: '<path d="M6.5 4.5v11l9-5.5z"/>', zurueck: '<path d="M4 10a6 6 0 1 0 2-4.5"/><path d="M4 3.5v3.5h3.5"/>',
    lampe: '<path d="M7.5 14.5h5M8.3 17h3.4M10 3a5 5 0 0 0-3 9c.6.5 1 1.2 1 2h4c0-.8.4-1.5 1-2a5 5 0 0 0-3-9z"/>',
    auge: '<path d="M2.5 10s2.8-5 7.5-5 7.5 5 7.5 5-2.8 5-7.5 5-7.5-5-7.5-5z"/><circle cx="10" cy="10" r="2.2"/>',
    info: '<circle cx="10" cy="10" r="7"/><path d="M10 9v5M10 6.5v.1"/>', ueber: '<path d="M4 10h9M10 6l4 4-4 4M16.5 4.5v11"/>',
    pfeilr: '<path d="M4 10h11M11 6l4 4-4 4"/>', person: '<circle cx="10" cy="7" r="3.2"/><path d="M4 17c.8-3.2 3.2-4.8 6-4.8s5.2 1.6 6 4.8"/>',
    kopie: '<rect x="7" y="7" width="9.5" height="9.5" rx="2"/><path d="M13 7V5a1.5 1.5 0 0 0-1.5-1.5h-6A1.5 1.5 0 0 0 4 5v6A1.5 1.5 0 0 0 5.5 12.5H7"/>',
    buch: '<path d="M4 4.5h4.5a2 2 0 0 1 1.5 1v11a2 2 0 0 0-1.5-1H4zM16 4.5h-4.5a2 2 0 0 0-1.5 1v11a2 2 0 0 1 1.5-1H16z"/>',
    warn: '<path d="M10 3.5 17 16H3z"/><path d="M10 8.5v3.5M10 14v.1"/>'
  };
  IC.einst = '<circle cx="10" cy="10" r="2.6"/><path d="M10 2.8v2.4M10 14.8v2.4M2.8 10h2.4M14.8 10h2.4M4.9 4.9l1.7 1.7M13.4 13.4l1.7 1.7M4.9 15.1l1.7-1.7M13.4 6.6l1.7-1.7"/>';   // Runde 12: settings (instead of „Aa“)
  function ic(n, k) { return '<svg class="l-ic' + (k ? ' ' + k : '') + '" viewBox="0 0 20 20" aria-hidden="true" focusable="false">' + (IC[n] || '') + '</svg>'; }
  function now() { return Date.now(); }
  function numberText(x, nd) {
    if (!isFinite(x)) return String(x);
    var s = nd != null ? x.toFixed(nd) : String(Math.round(x * 1e6) / 1e6);
    if (isGerman) s = s.replace('.', ',');
    return s.replace(/^-/, '−');
  }
  function num(s) {
    s = String(s == null ? '' : s).replace(/\s+/g, '').replace(/[−–]/g, '-');
    if (/^[-+]?\d{1,3}(\.\d{3})+,\d+$/.test(s)) s = s.replace(/\./g, '');
    s = s.replace(',', '.');
    return /^[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?$/i.test(s) ? parseFloat(s) : null;
  }
  function dec(s) { try { return JSON.parse(W.atob(s || '')); } catch (e) { return null; } }
  function decodeText(s) {
    try { var b = W.atob(s || ''), u = new W.Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new W.TextDecoder().decode(u); }
    catch (e) { return ''; }
  }
  // the visible words of an element in the chosen language (the reading version carries both: [data-nbrw-l])
  function txt(el) {
    if (!el) return '';
    var c = el.cloneNode(true), sl = isGerman ? 'en' : 'de';
    [].forEach.call(c.querySelectorAll('[data-nbrw-l="' + sl + '"],svg,script,style,.l-sr'), function (x) { x.remove(); });
    return (c.textContent || '').replace(/\s+/g, ' ').trim();
  }
  function firstParagraph(box) {        // the first paragraph in the page's language (not the one of the other language hidden in the markup)
    var ps = box.querySelectorAll('p.l-lt');
    for (var i = 0; i < ps.length; i++) { var s = ps[i].closest('[data-nbrw-l]'); if (!s || s.getAttribute('data-nbrw-l') === pageLang) return ps[i]; }
    return ps[0] || null;
  }
  function plain(html) { var d = mk('div'); d.innerHTML = html; return txt(d); }
  var EMO = null; try { EMO = new RegExp('^[\\s\\p{Extended_Pictographic}\\uFE0F\\u200D]+', 'u'); } catch (e) {}
  function withoutEmoji(s) { return EMO ? String(s).replace(EMO, '') : String(s); }
  function stripStyles(el) {
    if (!el || el.nodeType !== 1) return;
    var list = el.querySelectorAll ? [el].concat([].slice.call(el.querySelectorAll('[style],[data-nbrw-s],[align],[width],[bgcolor]'))) : [el];
    list.forEach(function (x) {
      if (x instanceof W.SVGElement && x.tagName.toLowerCase() !== 'svg') return;
      if (x.tagName && x.tagName.toLowerCase() === 'svg') { var st = x.getAttribute('style') || ''; if (/height|width|vertical-align/.test(st)) { x.classList.add('l-svgf'); } return; }
      if (x.hasAttribute('hidden') && x.hasAttribute('data-nbrw-l')) { x.removeAttribute('style'); return; }
      x.removeAttribute('style'); x.removeAttribute('data-nbrw-s'); x.removeAttribute('align'); x.removeAttribute('width'); x.removeAttribute('bgcolor');
    });
  }

  // ---------------------------------------------------------------- origin (R2 security O1)
  function originOk(o) {
    if (!o || o === 'null') return false;
    if (o === W.location.origin) return true;
    try { var a = new W.URL(o); return a.protocol === W.location.protocol && a.hostname === W.location.hostname && /^https?:$/.test(a.protocol); } catch (e) { return false; }
  }
  function appOrigin() {
    var c = [];
    try { if (W.location.ancestorOrigins && W.location.ancestorOrigins.length) c.push(W.location.ancestorOrigins[0]); } catch (e) {}
    if (!c.length) {
      try { if (D.referrer) c.push(new W.URL(D.referrer).origin); } catch (e) {}
      try { var q = new W.URLSearchParams(W.location.search).get('app'); if (q) c.push(new W.URL(q).origin); } catch (e) {}
    }
    for (var i = 0; i < c.length; i++) if (originOk(c[i])) return c[i];
    return '';
  }
  function inFrame() { try { return W.parent && W.parent !== W && /^https?:$/.test(W.location.protocol) && W.location.origin && W.location.origin !== 'null'; } catch (e) { return false; } }
  var APP_ORIGIN = inFrame() ? appOrigin() : '';
  var SUGGEST_START_OK = false;      // Runde 5: {digiVorschlagStartOk} reported to the app → no button „Vorschlag machen“ of its own
  function toApp(msg) { if (!APP_ORIGIN) return; try { W.parent.postMessage(msg, APP_ORIGIN); } catch (e) {} }
  function fromApp(e) { try { return !!APP_ORIGIN && e.source === W.parent && W.parent !== W && originOk(e.origin); } catch (x) { return false; } }

  // ---------------------------------------------------------------- settings (app or here)
  // without app: compute/code per notebook (K.rechnen, K.code), convert the old mode choice once;
  // appearance digi.thema; language K.lang. (Stufe 7: no font size any more)
  (function () {
    var m = load('mode', '');
    if (m && load('rechnen', '') === '' && load('code', '') === '') {
      save('rechnen', m === 'calc' || m === 'both' ? '1' : '0'); save('code', m === 'code' || m === 'both' ? '1' : '0');
    }
    if (m) del('mode');
  })();
  var APP_LEARN = jload('app.lernen', null);           // the app's last values (before its message, against flicker)
  var LEVELS = ['gentle', 'standard', 'strict'];
  var SETTINGS = {
    rechnen: load('rechnen', '1') !== '0', code: load('code', '1') !== '0',
    genauigkeit: 'standard',      // Stufe 9i (21.12.2026, Sase): no choice of accuracy any more, always „Normal“
    app: false
  };
  // Stufe 7 (13.12.2026): no font size any more — the app no longer sends digiLernen.schrift; remembered values are dropped
  gsave('digi.lesen.schrift', null);
  if (APP_LEARN && 'schrift' in APP_LEARN) { delete APP_LEARN.schrift; try { W.localStorage.setItem(K + '.app.lernen', JSON.stringify(APP_LEARN)); } catch (e) {} }
  // Stufe 9i: delete the old choice (K.diff) and the app's remembered accuracy once
  try { W.localStorage.removeItem(K + '.diff'); } catch (e) {}
  if (APP_LEARN && 'genauigkeit' in APP_LEARN) { delete APP_LEARN.genauigkeit; try { W.localStorage.setItem(K + '.app.lernen', JSON.stringify(APP_LEARN)); } catch (e) {} }
  if (APP_LEARN && APP_ORIGIN) { SETTINGS.app = true; adoptSettings(APP_LEARN, false); }
  // Stufe 9e (17.12.2026, Sase): GUEST. Public: read, „Lösung zeigen“, run in the browser, download; nothing goes to the server.
  // Without an account no automatic check, no progress, no chapter lock; in their place one line each with a link to the sign-up of the
  // website (Stufe 9i: /anmelden). A guest is: in the website {digiLernen} with konto:false (remembered against flicker), lesen.html alone over
  // the network (without the website's frame). As before (with everything): {digiLernen} without konto (older website) or konto:true, on the PC itself
  // (localhost), offline (file:) and in Jupyter/VS Code (no hull).
  function isLocal() { try { return W.location.protocol === 'file:' || /^(localhost|127(\.\d{1,3}){3}|\[::1\])$/.test(W.location.hostname); } catch (e) { return true; } }
  var GUEST = HULL && (APP_ORIGIN ? !!(APP_LEARN && APP_LEARN.konto === false) : !isLocal());
  if (GUEST) MEM = {};
  function noProgress() { return GUEST || UNTRACKED; }      // n2: no lock, no marks, no counting
  function adoptSettings(o, remember) {
    if (typeof o.rechnen === 'boolean') SETTINGS.rechnen = o.rechnen;
    if (typeof o.code === 'boolean') SETTINGS.code = o.code;
    if (remember) { try { W.localStorage.setItem(K + '.app.lernen', JSON.stringify({ rechnen: SETTINGS.rechnen, code: SETTINGS.code, konto: !GUEST })); } catch (e) {} }
  }
  function difficulty() { return 'standard'; }      // Stufe 9i: hints always (except coding tasks), tolerance of the level „standard“ (5e-3)

  // ---------------------------------------------------------------- language
  var docLang = /^de/.test(root.getAttribute('lang') || D.documentElement.lang || '') ? 'de' : 'en';
  var pageLang = /^(en|de)$/.test(load('lang', '')) && !HULL ? load('lang', '') : docLang;
  isGerman = pageLang === 'de';

