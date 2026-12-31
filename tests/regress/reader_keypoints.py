"""The end of a chapter shows sentences written for it (n2, Sase 27.12.2026).

"Das Wichtigste" was cut out of the key message by the reader: half sentences, and once a source ("Heidinger, Principles of …").
    python3 tests/regress/reader_keypoints.py [--dist dist] [--nb a,b]
  K1  every chapter of the subject notebooks and of the introduction ends with one to three sentences of its own (data-key)
  K2  each is a full sentence: begins with a capital letter, a digit or a symbol, ends with a full stop or question mark, no picture inside
  K3  no page errors
exit 0 = KEYPOINTS OK."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _reader_pages import NBS, pages  # noqa: E402

ASK = """()=>{const s=[...document.querySelectorAll('.l-seite')].find(e=>!e.hidden),e=s.querySelector('.l-ende');
 return [...e.querySelectorAll('ol li, ul li')].filter(x=>!x.closest('.l-aktionen')).map(x=>[x.textContent.trim(),!!x.querySelector('svg,.l-notiz')])}"""


def main():
    n, none, bad, errors, seen = 0, [], [], [], set()
    for lang in ("de", "en"):
        for nb, size, page, pg in pages([x for x in NBS if x != "vorlage"], ("laptop",), lang):
            if id(pg) not in seen:
                seen.add(id(pg))
                pg.on("pageerror", lambda e: errors.append(str(e)[:120]))
            if page[0] != "k":
                continue
            n += 1
            rows = [r for r in pg.evaluate(ASK) if len(r[0]) > 12]
            if not 1 <= len(rows) <= 3:
                none.append("%s %s %s: %d" % (nb, lang, page, len(rows)))
            for t, picture in rows:
                t = t.lstrip("123 ") if t[:1].isdigit() and t[1:2].isspace() else t
                if picture or t[-1] not in ".?!" or (t[0].isalpha() and t[0].islower() and t.split()[0] not in ("i", "z", "w", "n!", "k-means", "arctan(b/a)", "k-Means")):
                    bad.append("%s %s %s: %s" % (nb, lang, page, t[:70]))
    for k, v in (("K1", none), ("K2", bad), ("K3", errors)):
        print("%s %s %d %s" % (k, "ok  " if n and not v else "RED ", len(v), json.dumps(v[:5], ensure_ascii=False)))
    good = n and not (none or bad or errors)
    print("%d chapter ends · %s" % (n, "KEYPOINTS OK" if good else "KEYPOINTS RED"))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
