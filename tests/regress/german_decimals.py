"""German text has decimal commas (n2, 27.12.2026: "R = 8.314" stood in a German list of terms).

    python3 tests/regress/german_decimals.py [--dist dist] [--nb a,b]
Reads the German reader page by page (what one sees, also the answers behind the hints) and looks for numbers with a decimal point.
Left out: code, addresses, DOI, versions, sources, numbers of chapters and figures.
exit 0 = GERMAN DECIMALS OK."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _reader_pages import NBS, pages  # noqa: E402

TEXT = """()=>{const p=[...document.querySelectorAll('.l-seite')].find(s=>!s.hidden),out=[];const w=document.createTreeWalker(p,4);let n;
 while(n=w.nextNode()){const e=n.parentElement;if(!/\\d\\.\\d/.test(n.data)||e.closest('code,pre,textarea,script,style,.l-editor,.l-notiz,.l-quelle,.l-steckbrief,.l-rand,.l-label,.l-abb-nr,.l-formel-nr,[id^=nbr-ref],a,[data-nbrw-l=en]'))continue;
  out.push([n.data.trim().slice(0,90),e.closest('svg')?'figure':e.className||e.tagName])}return out}"""
HINTS = """()=>{const p=[...document.querySelectorAll('.l-seite')].find(s=>!s.hidden);for(let i=0;i<4;i++)p.querySelectorAll('.nbrw-hintbtn').forEach(b=>{if(b.getAttribute('aria-expanded')!=='true'||/\\d/.test(b.textContent))b.click()})}"""
OK = re.compile(r"\b(Abbildung|Figure|Abb\.|Kapitel|Abschnitt|section|BY-SA|Python|Version|v)\s?\d+\.\d+|\(\d+\.\d+\)|10\.\d{4,}/|https?://\S+|\b\d{1,2}\.\d{1,2}\.\d{2,4}\b")


def main():
    found, seen = [], 0
    for nb, size, page, pg in pages(NBS, ("laptop",)):
        seen += 1
        if page == "quellen":
            continue
        pg.evaluate(HINTS)
        for t, where in pg.evaluate(TEXT):
            if re.search(r"\d\.\d", OK.sub("", t)):
                found.append("%s %s [%s] %s" % (nb, page, where, t))
    print("%d pages read, %d places with a decimal point" % (seen, len(found)))
    for f in found[:int(os.environ.get("SHOW", "12"))]:
        print("  " + f)
    good = seen and not found
    print("GERMAN DECIMALS OK" if good else "GERMAN DECIMALS RED " + json.dumps(len(found)))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
