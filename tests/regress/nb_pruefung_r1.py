"""Notebooks v1.92 (22.12.2026, Werkstatt N) — strenge Prüfung im Leser (Sase: Herumprobieren darf nicht reichen).
    python3 tests/regress/nb_pruefung_r1.py [--dist dist]
Einführung, Übung 3 (ein Zahlenfeld) und Übung 5 (Auswahl), als Gast (n2, 27.12.2026: vorher Übung 3 mit Quote und Übung 1).
  S1  richtig gerundet zählt, sonst nicht: die Quote auf 2 und auf 3 Stellen richtig gerundet → gelöst; 2 Stellen um 0,01 daneben
      und 3 Stellen um 0,001 daneben → nicht gelöst (vorher ging beides durch)
  S2  die Rückmeldung verrät keine Richtung und keine Nähe: ein Wert knapp daneben und einer weit daneben bekommen denselben Satz,
      ohne „knapp“, „deutlich“, „zu hoch“, „zu niedrig“ (de) bzw. „close“, „far“, „too high“, „too low“ (en)
  S3  nach drei falschen Versuchen kommt zuerst der nächste Hinweis: der vierte Versuch wird nicht geprüft; nach Hinweis 1 wieder
      drei Versuche; sind alle Hinweise offen, wird weiter geprüft (Auswahl und Zahlen)
  S4  keine Seitenfehler
  S5  Schutz: bei Zielaufgaben (Regler aufs Ziel, Vorlage Übung 5) zählt alles im Zielkreis, auch ohne „richtige Rundung“
      (2,45 statt 2,4 bei ±0,1 zählt)
exit 0 = NB PRUEFUNG R1 OK."""
import sys, os, re, json, glob, base64, threading, functools, http.server, socketserver
A = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DIST = os.path.abspath(A[A.index("--dist") + 1] if "--dist" in A else os.path.join(ROOT, "dist"))
fails = []
def row(n, ok, det):
    print("%-4s %s  %s" % (n, "ok  " if ok else "RED ", det)); sys.stdout.flush()
    if not ok: fails.append(n)
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=DIST)); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s
ZUST = """(k) => { const t = document.querySelector('.nbrw-task[data-task=' + k + ']'); const r = t.closest('.l-karte').querySelector('.l-rueck:not([hidden])');
  return { st: t.getAttribute('data-st'), rueck: r ? r.innerText.trim() : '' } }"""
def s5_ziel():
    from playwright.sync_api import sync_playwright
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    port = serve().server_address[1]; v = json.load(open(os.path.join(DIST, "inhalt", "vorlage", "aktuell.json")))["v"]
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"]); pg = b.new_page(viewport={"width": 1366, "height": 900}); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}")
        pg.goto("http://leser.test:%d/huelle/%s/lesen.html?nb=vorlage&v=%s&lang=de" % (port, tv, v)); pg.wait_for_timeout(2500)
        t = pg.evaluate("""() => { const t = document.querySelector('.nbrw-task[data-task=t5]'); return {a: JSON.parse(atob(t.getAttribute('data-a'))), sec: t.closest('section[id]').id} }""")
        m = re.match(r"l-vorlage-(.+)-(uebung|code|text)$", t["sec"]); pg.evaluate("([s, a]) => __nbReader.geh(s, a)", [m.group(1), m.group(2)]); pg.wait_for_timeout(300)
        F = t["a"]["f"]; werte = [("%.2f" % (F[0][1] + F[0][2] / 2)).replace(".", ","), ("%.1f" % F[1][1]).replace(".", ",")]
        inp = pg.locator('.nbrw-task[data-task="t5"] input.nbrw-input')
        for i, w in enumerate(werte): inp.nth(i).fill(w)
        pg.locator('.nbrw-task[data-task="t5"] .nbrw-check').first.click(); pg.wait_for_timeout(300)
        ok = pg.evaluate("() => document.querySelector('.nbrw-task[data-task=t5] .nbrw-fb').getAttribute('data-ok')") == "1"
        b.close()
    return ok, "Vorlage t5 Soll %s ± %s, eingegeben %s → %s" % ([round(x[1], 3) for x in F], [round(x[2], 3) for x in F], werte, "zählt" if ok else "zählt nicht")
def main():
    tv = os.path.basename(os.path.dirname(sorted(glob.glob(os.path.join(DIST, "huelle", "*", "lesen.html")))[-1]))
    port = serve().server_address[1]; v = json.load(open(os.path.join(DIST, "inhalt", "start-here", "aktuell.json")))["v"]
    from playwright.sync_api import sync_playwright
    fehler = []
    with sync_playwright() as P:
        b = P.chromium.launch(args=["--host-resolver-rules=MAP leser.test 127.0.0.1"])
        def neu(lang="de", sid="k3"):
            pg = b.new_page(viewport={"width": 1366, "height": 900}); pg.add_init_script("try{localStorage.setItem('digichemjn.start-here.reader.tour','1')}catch(e){}"); pg.on("pageerror", lambda e: fehler.append(str(e)[:150]))
            pg.goto("http://leser.test:%d/huelle/%s/lesen.html?nb=start-here&v=%s&lang=%s#%s" % (port, tv, v, lang, sid)); pg.wait_for_timeout(2500)
            pg.evaluate("(s) => __nbReader.geh(s, 'uebung')", sid); pg.wait_for_timeout(400); return pg
        def pruef(pg, k, werte):
            inp = pg.locator('.nbrw-task[data-task="%s"] input.nbrw-input' % k)
            for i, x in enumerate(werte): inp.nth(i).fill(x)
            pg.locator('.nbrw-task[data-task="%s"] .nbrw-check' % k).first.click(); pg.wait_for_timeout(350)
            return pg.evaluate(ZUST, k)
        # S1
        pg = neu(); a = json.loads(base64.b64decode(pg.evaluate("() => document.querySelector('.nbrw-task[data-task=t3]').getAttribute('data-a')")))
        pct = a["f"][0][1]
        faelle = [("2 Stellen richtig", "%.2f" % pct, True), ("3 Stellen richtig", "%.3f" % pct, True),
                  ("2 Stellen +0,01", "%.2f" % (round(pct, 2) + 0.01), False), ("3 Stellen +0,001", "%.3f" % (round(pct, 3) + 0.001), False)]
        s1 = []
        for name, wert, soll in faelle:
            pg.close(); pg = neu()
            st = pruef(pg, "t3", [wert])["st"]
            s1.append(((st == "solved") == soll, "%s (%s) → %s" % (name, wert, st)))
        pg.close()
        row("S1", all(x[0] for x in s1), "Soll %.5f: " % pct + " · ".join(x[1] for x in s1))
        # S2
        s2 = {}
        for lang in ("de", "en"):
            pg = neu(lang)
            nah = pruef(pg, "t3", ["%.2f" % (round(pct, 2) + 0.03)])["rueck"]
            pg.close(); pg = neu(lang)
            weit = pruef(pg, "t3", ["%.2f" % (pct * 3 + 17)])["rueck"]; pg.close()
            bad = re.findall(r"(?i)knapp|deutlich|zu hoch|zu niedrig|\bclose\b|\bfar\b|too high|too low", nah + " " + weit)
            s2[lang] = (nah == weit and not bad, "%s: knapp „%s“ · weit „%s“%s" % (lang, nah[:70], weit[:70], (" · verrät: %s" % bad) if bad else ""))
        row("S2", all(x[0] for x in s2.values()), " | ".join(x[1] for x in s2.values()))
        # S3: Auswahl t5 (k5) und Zahlen t3 (k3)
        s3 = []
        pg = neu(sid="k5"); c = json.loads(base64.b64decode(pg.evaluate("() => document.querySelector('.nbrw-task[data-task=t5]').getAttribute('data-a')")))["c"]
        falsch = [i for i in range(3) if i != c]
        def wahl(i):
            pg.locator(".nbrw-task[data-task=t5] input[type=radio]").nth(i).check()
            pg.locator(".nbrw-task[data-task=t5] .nbrw-check").first.click(); pg.wait_for_timeout(300); return pg.evaluate(ZUST, "t5")
        for n in range(3): wahl(falsch[n % 2])
        v4 = wahl(c)                       # vierter Versuch, richtig — darf noch nicht geprüft werden
        gesperrt = v4["st"] != "solved" and ("Hinweis 1" in v4["rueck"])
        hb1 = pg.locator(".nbrw-task[data-task=t5] .nbrw-hintbtn").first
        if hb1.is_visible(): hb1.click(); pg.wait_for_timeout(300)
        v5 = wahl(c)
        s3.append((gesperrt and v5["st"] == "solved", "Auswahl: 4. Versuch → %s „%s“ · nach Hinweis 1 → %s" % (v4["st"], v4["rueck"][:60], v5["st"])))
        pg.close()
        pg = neu()
        for n in range(3): pruef(pg, "t3", ["%.2f" % (pct + 5 + n)])
        z4 = pruef(pg, "t3", ["%.2f" % pct])
        pg.close(); pg = neu()          # Zahlen: frisch, alle Hinweise offen, dann viele falsche Versuche
        hb = pg.locator(".nbrw-task[data-task=t3] .nbrw-hintbtn").first
        for _ in range(4):
            if hb.count() and hb.is_visible() and not pg.locator(".nbrw-task[data-task=t3] .nbrw-solbtn").count(): hb.click(); pg.wait_for_timeout(250)
        for n in range(4): zx = pruef(pg, "t3", ["%.2f" % (pct + 9 + n)])
        z5 = pruef(pg, "t3", ["%.2f" % pct])
        s3.append((z4["st"] != "solved" and "Hinweis 1" in z4["rueck"] and z5["st"] == "solved",
                   "Zahlen: 4. Versuch → %s · alle Hinweise offen, 7 falsche, dann richtig → %s" % (z4["st"], z5["st"])))
        pg.close(); b.close()
    row("S3", all(x[0] for x in s3), " · ".join(x[1] for x in s3))
    s5 = s5_ziel()
    row("S5", s5[0], s5[1])
    row("S4", not fehler, "%d Seitenfehler %s" % (len(fehler), fehler[:3]))
    print("NB PRUEFUNG R1 OK" if not fails else "NB PRUEFUNG R1 RED: " + ", ".join(fails))
    return 0 if not fails else 1
if __name__ == "__main__":
    sys.exit(main())
