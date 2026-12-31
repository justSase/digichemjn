"""Formulas inside a sentence have the size of the text and stand on its baseline (n2, 27.12.2026).

    python3 tests/regress/reader_inline_math.py [--dist dist] [--nb a,b]
Opens every page of every notebook (laptop 1366, phone 390, German) and measures each svg.nbr-imath / svg.imath that can be seen:
  M1  one size: height of the small letters against the text around it, all formulas alike (0.92 … 1.08)
  M2  baseline: the formula's baseline lies on the baseline of the line (at most 0.06 em off)
  M3  gap: a full stop or comma follows within 0.25 em (a closing bracket has some air of its own)
  M4  not bold: no stroke
exit 0 = INLINE MATH OK."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from _reader_pages import DIST, NBS, pages  # noqa: E402

MEASURE = """()=>{const out=[];for(const s of document.querySelectorAll('.nbrw svg.imath,.nbrw svg.nbr-imath')){if(!s.getClientRects().length)continue;
 const p=s.parentElement,cs=getComputedStyle(p),fs=parseFloat(cs.fontSize),r=s.getBoundingClientRect(),vb=s.viewBox.baseVal,g=s.querySelector('g[transform^=translate]');
 const y=g?parseFloat(/translate\\(\\S+[ ,]([\\d.]+)/.exec(g.getAttribute('transform'))[1]):0,unit=r.height/vb.height;
 const c=document.createElement('canvas').getContext('2d');c.font=cs.fontStyle+' '+cs.fontWeight+' 100px '+cs.fontFamily;const x=c.measureText('x').actualBoundingBoxAscent/100;
 const q=document.createElement('span');q.style.cssText='display:inline-block;width:0;height:0;vertical-align:baseline';p.insertBefore(q,s);const base=q.getBoundingClientRect().bottom,same=Math.abs(q.getBoundingClientRect().left-s.getBoundingClientRect().left)<9;const rr=s.getBoundingClientRect();q.remove();
 let gap=null;const n=s.nextSibling;if(n&&n.nodeType===3&&/^\\s*[.,;:]/.test(n.nodeValue)){const t=document.createRange(),i=n.nodeValue.search(/[.,;:]/);t.setStart(n,i);t.setEnd(n,i+1);const k=t.getBoundingClientRect();if(Math.abs(k.top-r.top)<fs*1.5&&k.left>r.left){const bb=s.getBBox();gap=(k.left-r.left-(bb.x+bb.width-vb.x)*unit)/fs}}
 out.push({t:(p.textContent||'').trim().slice(0,40),size:unit*16*.431/(x*fs),base:same?(rr.top+y*unit-base)/fs:0,gap,stroke:s.getAttribute('stroke')})}return out}"""


def main():
    rows, bad = 0, {"M1": [], "M2": [], "M3": [], "M4": []}
    sizes = []
    for nb, size, page, pg in pages(NBS, ("laptop", "handy")):
        for m in pg.evaluate(MEASURE):
            rows += 1
            sizes.append(m["size"])
            where = "%s %s %s „%s“" % (nb, size, page, m["t"])
            if not .92 <= m["size"] <= 1.08:
                bad["M1"].append("%s: %.2f" % (where, m["size"]))
            if abs(m["base"]) > .06:
                bad["M2"].append("%s: %.2f em" % (where, m["base"]))
            if m["gap"] is not None and m["gap"] > .25:
                bad["M3"].append("%s: %.2f em" % (where, m["gap"]))
            if m["stroke"] not in (None, "none"):
                bad["M4"].append(where)
    print("%d formulas measured in %s; size %.2f … %.2f" % (rows, DIST, min(sizes or [0]), max(sizes or [0])))
    for k, v in bad.items():
        print("%s %s %d %s" % (k, "ok  " if rows and not v else "RED ", len(v), json.dumps(v[:4], ensure_ascii=False)))
    good = rows and not any(bad.values())
    print("INLINE MATH OK" if good else "INLINE MATH RED")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
