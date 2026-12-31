"""E25.n · test_regress, stage 2 (scripts.txt) — Python workshop.
    python3 tests/regress/py_e25_n.py <notebook.ipynb>
  FEEDBACK — THE TEXT. E29 P5 (Nutzer 12.10. zu v1.75) replaces E25.n: no
  form, no mailto:, no error list sent — one line of text. 19.11. P0 (Sase): NO feedback line at all any more
  (feedback goes through the proposals of the digi app). A real kernel (its own HOME), en and de; the ⚙ drawer
  (an HTML widget's value, found by its font-size cell .nbfontcell) holds no .nbfb/.pg-fb, no address, no mailto:.
  (behauptete bisher, P0 first round: the line without address; E29 P5: the line with the private address.)
  (behauptete bisher, E25.n: JSON data-nbfeedback + a mailto: link with
  subject/body templates — exactly what E29 P5 takes out.) The cover's line:
  py_e29 P5. v1.75: red (link + JSON). Owner: Python.
exit 0 = REGRESS-PY-E25-N OK."""
import sys, os, re, json, shutil, tempfile, html as _h
from urllib.parse import urlsplit, parse_qs
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
MAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[a-z]{2,}")

def drawer(src, lang):
    from jupyter_client.manager import start_new_kernel
    nb = json.load(open(src))
    code = "".join(max(nb["cells"], key=lambda c: len("".join(c["source"])))["source"])
    tmp = tempfile.mkdtemp(prefix="e25n_")
    env = {k: v for k, v in os.environ.items() if not k.startswith("DIGICHEM_") and k != "PYCHARM_HOSTED"}
    if os.environ.get("DIGICHEM_LAB"): env["DIGICHEM_LAB"] = os.environ["DIGICHEM_LAB"]   # E38 P3: the Lab document (19.11.: kept for the kernel)
    env.update(HOME=tmp, DIGICHEM_LANG=lang)
    km, kc = start_new_kernel(kernel_name="python3", env=env, cwd=tmp)
    got = None
    try:
        kc.execute(code)
        while True:
            m = kc.get_iopub_msg(timeout=600)
            t, c = m["msg_type"], m["content"]
            if t in ("comm_open", "comm_msg"):
                v = ((c.get("data") or {}).get("state") or {}).get("value")
                if isinstance(v, str) and 'nbfontcell' in v:          # the ⚙ drawer (its font-size cell; 19.11.: no feedback cell to look for)
                    got = v
            elif t == "status" and c["execution_state"] == "idle" and m["parent_header"].get("msg_type") == "execute_request":
                break
    finally:
        km.shutdown_kernel(now=True); shutil.rmtree(tmp, ignore_errors=True)
    return got

def main():
    src = os.path.abspath([a for a in sys.argv[1:] if not a.startswith("--")][0])
    rows, fails = [], []
    for lang in ("en", "de"):
        v = drawer(src, lang)
        if not v:
            fails.append("E25.n %s: BAD no ⚙ drawer (.nbfontcell) from the kernel" % lang); continue
        fb = len(re.findall(r'class="nbcell pg-fb|class="nbfb|nbfb-to', v))
        rows.append("E25.n %s: feedback elements %d · address %s · mailto %d" % (lang, fb, bool(MAIL.search(v)), v.count("mailto:")))
        if fb or MAIL.search(v) or "mailto:" in v or "data-nbfeedback" in v:
            fails.append("E25.n %s: a feedback line is still in the ⚙ drawer (P0: none)" % lang)
    print("\n".join(rows))
    print("REGRESS-PY-E25-N OK" if not fails else "FAILURES:\n- " + "\n- ".join(fails))
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
