"""R5 (23.11.2026, Werkstatt R5-Notebooks) — MEHRERE NOTEBOOKS, NICHTS GETEILT, im neuen Leser (Ersatz für env_multi.py, E26 Teil 3:
dieselbe Eigenschaft — Stand, Hinweise, Code eines Notebooks erscheinen nie in einem anderen; die alte Fassung brauchte das alte
Fenster im Kernel-Nachbau).
    python3 tests/regress/r5_getrennt.py [--dist dist] [--nb vorlage,complex-numbers,…]
Ein Browser (ein Ursprung, ein localStorage) öffnet nacheinander lesen.html jedes Notebooks; im ersten wird Aufgabe t1 übersprungen
und ein Code-Entwurf gespeichert. Gemessen in jedem weiteren: t1 offen, Fortschritt 0, kein Entwurf; jeder Schlüssel trägt die
eigene id (digichemjn.<id>.reader.*). Zuletzt zurück zum ersten: sein Stand ist noch da. exit 0 = R5-GETRENNT OK."""
import sys, os, re, functools, threading, http.server, socketserver
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
A = sys.argv[1:]
def opt(k, d=None): return A[A.index(k) + 1] if k in A else d
DIST = os.path.abspath(opt("--dist", os.path.join(ROOT, "dist")))
NBS = opt("--nb", "complex-numbers,vorlage,intro-modeling,sets,start-here,ml-llm-ai").split(",")
rows, fails = [], []
def row(n, ok, det):
    rows.append(n); print("%-24s %s  %s" % (n, "ok " if ok else "RED", det), flush=True)
    if not ok: fails.append(n)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.ThreadingTCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIST)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start(); PORT = srv.server_address[1]
TK = sorted(os.listdir(os.path.join(DIST, "huelle")))[-1]
ST = """() => { const ts = __nbReader.tasks(); const keys = Object.keys(localStorage).filter(k => k.startsWith('digichemjn.'));
  return {id: __nbReader.id, t1: (ts.find(t => t.key === 't1' && t.kind !== 'code') || ts.find(t => t.key === 't1') || {}).st,
          fort: ts.filter(t => t.st === 'solved' || t.st === 'skipped').length, keys: keys,
          entwurf: Object.keys(localStorage).filter(k => k.startsWith('digichemjn.' + __nbReader.id + '.reader.src.')).length}; }"""
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 1366, "height": 900}); pg = c.new_page(); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
    def auf(nb):
        pg.goto("http://127.0.0.1:%d/huelle/%s/lesen.html?nb=%s&lang=de" % (PORT, TK, nb))
        pg.wait_for_selector(".l-app[data-bereit]", state="attached", timeout=30000); pg.wait_for_timeout(500)
    erst = NBS[0]; auf(erst)
    pg.evaluate("() => __nbReader.geh('k1', 'uebung')"); pg.wait_for_timeout(300)
    pg.evaluate("() => { const b = document.querySelector('.nbrw-task[data-task=t1] .nbrw-skipbtn'); if (b) b.click(); }"); pg.wait_for_timeout(300)
    pg.evaluate("() => { const t = document.querySelector('.l-seite[data-seite=k1] textarea.l-ta'); if (t) { t.value += '\\n# Entwurf'; t.dispatchEvent(new Event('input', {bubbles: true})); } }")
    pg.wait_for_timeout(300); s0 = pg.evaluate(ST)
    row("1 %s" % erst, s0["t1"] == "skipped" and s0["fort"] == 1 and s0["entwurf"] >= 1, "t1 %s · Fortschritt %d · Entwurf %d" % (s0["t1"], s0["fort"], s0["entwurf"]))
    for nb in NBS[1:]:
        auf(nb); s = pg.evaluate(ST)
        # jeder Leser-Schlüssel gehört genau einem Notebook (digichemjn.<id>.reader.…); ohne id = geteilt
        fremd = [k for k in s["keys"] if ".reader." in k and k.split(".")[1] not in NBS]
        row("2 %s" % nb, s["t1"] in ("open", "locked", None) and s["fort"] == 0 and s["entwurf"] == 0 and not fremd,
            "id %s · t1 %s · Fortschritt %d · Entwurf %d · Leser-Schlüssel ohne Notebook-id %s" % (s["id"], s["t1"], s["fort"], s["entwurf"], fremd[:2]))
    auf(erst); s = pg.evaluate(ST)
    row("3 %s wieder" % erst, s["t1"] == "skipped" and s["fort"] == 1 and s["entwurf"] >= 1, "t1 %s · Fortschritt %d · Entwurf %d" % (s["t1"], s["fort"], s["entwurf"]))
    b.close()
print("R5-GETRENNT OK (%d Zeilen)" % len(rows) if not fails else "R5-GETRENNT FAIL: %s" % ", ".join(fails))
sys.exit(1 if fails else 0)
