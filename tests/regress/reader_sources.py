"""The sources in the margin and on the page of sources read as running text (n2, 27.12.2026).

A bold year or volume stood alone in its line and the next line began with ". DOI:" (.l-notiz b was a block, meant for the
term of a glossary note).
    python3 tests/regress/reader_sources.py [--dist dist] [--nb a,b]
Every source of every notebook, laptop 1366, large monitor 2560 and phone (margin notes opened):
  S1  nothing inside a source is a block of its own
  S2  no line of a source begins with a full stop, comma, semicolon or colon
exit 0 = SOURCES OK."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _reader_pages import NBS, pages  # noqa: E402

MEASURE = """()=>{document.querySelectorAll('.l-rand').forEach(r=>{if(innerWidth<761)r.setAttribute('data-auf','1')});
 const out=[];for(const q of document.querySelectorAll('.nbrw .l-notiz .l-qt, .nbrw .l-quelle, .nbrw [id^=nbr-ref]')){if(!q.getClientRects().length)continue;
 const block=[...q.querySelectorAll('b,i,a,em,strong')].filter(e=>!/^inline/.test(getComputedStyle(e).display)).map(e=>e.textContent);
 const w=document.createTreeWalker(q,4),lines=[];let n,right=-1,low=-1;while(n=w.nextNode()){for(let i=0;i<n.length;i++){const c=n.data[i];if(/\\s/.test(c)||c==='\\u2060')continue;const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+1);const b=r.getBoundingClientRect();if(!b.width)continue;
  if(low>=0&&b.top>low-2&&b.left<right&&/[.,;:]/.test(c))lines.push(q.textContent.trim().slice(0,30)+' … '+n.data.slice(i,i+12));right=b.left;low=b.bottom}}
 out.push({block,lines})}return out}"""


def main():
    n, block, lines = 0, [], []
    for nb, size, page, pg in pages(NBS, ("laptop", "gross", "handy")):
        for m in pg.evaluate(MEASURE):
            n += 1
            block += ["%s %s %s: %s" % (nb, size, page, x) for x in m["block"]]
            lines += ["%s %s %s: %s" % (nb, size, page, x) for x in m["lines"]]
    print("%d sources seen" % n)
    for k, v in (("S1", block), ("S2", lines)):
        print("%s %s %d %s" % (k, "ok  " if n and not v else "RED ", len(v), json.dumps(v[:4], ensure_ascii=False)))
    good = n and not block and not lines
    print("SOURCES OK" if good else "SOURCES RED")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
