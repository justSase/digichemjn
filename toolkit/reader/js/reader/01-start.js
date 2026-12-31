/* R4 (22.11.2026, Werkstatt R4-Leser) — THE READER. Replaces the reading window of E26–R2 (cover, mode choice, start,
   tool column, timeline, drawers). Concept and plan: werkstatt/r3-notebook/ABGABE/{KONZEPT,BAUPLAN}.md.
   What stays as before (contracts): the reading version (.nbreading, E26) as the source; tasks .nbrw-task[data-kind][data-task]
   [data-st][data-a], code .nbrw-copy[data-check][data-guard], sliders .nbrw-slider[data-z]; keys digichemjn.<id>.reader.*
   (task. code. hint. dset. src); progress by postMessage (digiFortschritt / digiFortschrittSetzen, R2) with
   origin check; Pyodide only in the browser (own server in lesen.html, else jsDelivr); never a server API.
   New: the reader opens in the text at the last place. Header: „‹ Übersicht“ · „Suchen“ · „Inhalt“ · „Aa“. Chapters as pages
   (#k3, #k3-uebung …), table of contents with sections and progress, margin notes (sources, glossary; on the phone
   foldable footnotes), figures with large numbers and sliders (relabelled on the phone: text ≥ 14 px),
   exercises with feedback per field, hints in steps, skipping, solution; coding tasks with editor, output and
   check list; locked chapters with a reason and two ways; „Kapitel geschafft“; search; keyboard (← → / Esc).
   App ↔ reader (ABGABE/protokoll-app-leser.md): {digiLernen}, {digiSprung}, {digiThema}, {digiSprache}, {digiStift},
   {digiFortschrittSetzen} in; {digiBereit}, {digiOrt}, {digiZurueck}, {digiFortschritt} out — only the parent window and
   the app origin, never '*'. In Lab (JupyterLab/Notebook 7 with our widgets) the reader does not start (hosted, as before). */
(function () {
  var V = '__NBREADV__', ID = '__NBREADID__';
  var me = document.currentScript, root = null;
  if (me) { var p0 = me.previousElementSibling; if (p0 && p0.classList && p0.classList.contains('nbreading')) root = p0; }
  if (!root && me && me.closest) root = me.closest('.nbreading');
  if (!root) { var all0 = document.querySelectorAll('.nbreading:not([data-nbrw])'); root = all0.length ? all0[all0.length - 1] : null; }
  if (!root || root.getAttribute('data-nbrw')) return;
  var D = root.ownerDocument, W = D.defaultView;
  var HOSTED = '.jp-NotebookPanel,.jp-Notebook,#notebook';
  function hosted() { return !!(root.closest && root.closest(HOSTED)) || (!!D.querySelector(HOSTED) && !!D.querySelector('.acc-root,.nb-live')); }
  if (hosted()) return;
  root.setAttribute('data-nbrw', V);
  var HULL = !!(W.DIGICHEMJN && D.documentElement.hasAttribute('data-nbl'));
  var RM = false; try { RM = W.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}

  // ---------------------------------------------------------------- storage
  var K = 'digichemjn.' + (ID || 'nb') + '.reader';
  // Stufe 9g (20.12.2026, Sase): guests check in the browser; result, hints, inputs and „gelesen“ only last until reload
  // (MEM, not localStorage). The reading place (ort), own code (src) and settings stay in the browser as before.
  // n2 (27.12.2026, Sase): a notebook WITHOUT TRACKED PROGRESS (template, introduction: set_metadata(fortschritt=False) →
  // data-nbrw-fortschritt="0" on the reading version). Exercises can be tried and checked; the result only lives in MEM until
  // reload, nothing goes to the app or into the account, every chapter is open. Old stored values stay where they are, unread.
  var UNTRACKED = root.getAttribute('data-nbrw-fortschritt') === '0';
  var MEM = UNTRACKED ? {} : null;
  function memoryOnly(k) { return !!MEM && /^(task|code|hint|dset|zahl|eingabe|gelesen)\./.test(k); }
  function load(k, d) { if (memoryOnly(k)) return k in MEM ? MEM[k] : d; try { var v = W.localStorage.getItem(K + '.' + k); return v == null ? d : v; } catch (e) { return d; } }
  function save(k, v) { if (memoryOnly(k)) { MEM[k] = String(v); progressSoon(); return; } try { W.localStorage.setItem(K + '.' + k, String(v)); } catch (e) {} if (/^(task|code|hint|dset|zahl)\./.test(k)) progressSoon(); }
  function del(k) { if (memoryOnly(k)) { delete MEM[k]; progressSoon(); return; } try { W.localStorage.removeItem(K + '.' + k); } catch (e) {} if (/^(task|code|hint|dset|zahl)\./.test(k)) progressSoon(); }
  function gload(k, d) { try { var v = W.localStorage.getItem(k); return v == null ? d : v; } catch (e) { return d; } }
  function gsave(k, v) { try { if (v == null) W.localStorage.removeItem(k); else W.localStorage.setItem(k, String(v)); } catch (e) {} }
  function jload(k, d) { try { var v = JSON.parse(load(k, '')); return v && typeof v === 'object' ? v : d; } catch (e) { return d; } }
  // old keys of the reading window (styles, magnifier, controls, height, panel, reading height): tidy away silently
  ['skin', 'theme', 'z', 'gs', 'h', 'pw', 'panel', 'rl', 'view'].forEach(function (k) { try { W.localStorage.removeItem(K + '.' + k); } catch (e) {} });
  try { W.localStorage.removeItem(K + '.fs'); } catch (e) {}

  // ---------------------------------------------------------------- data of the package
  function packageData() {
    var d = W.DIGICHEMJN && W.DIGICHEMJN.daten;
    if (d && typeof d === 'object' && (!d.id || d.id === ID)) return d;
    var s = root.querySelector('script[type="application/json"][data-nbrw-daten]');
    if (s) { try { return JSON.parse(s.textContent); } catch (e) {} }
    return null;
  }
  var DATA = packageData();
  var READER_DATA = null;
  (function () { var s = root.querySelector('script[type="application/json"][data-nbrw-leser]'); if (s) { try { READER_DATA = JSON.parse(s.textContent); } catch (e) {} } })();
  // this reader does not need the old templates (cover, timeline)
  [].forEach.call(root.querySelectorAll('.nbrw-cover,template.nbrw-rail,script[data-nbrw-put]'), function (x) { x.parentNode && x.parentNode.removeChild(x); });

