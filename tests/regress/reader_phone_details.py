"""Small things on the phone, page by page (n2, 27.12.2026; the list is DURCHSICHT-2712, part "Handy").

    python3 tests/regress/reader_phone_details.py [--dist dist] [--nb a,b]
Phone 390 (P1 to P5) and laptop 1366 (P4, P6), German:
  P1  the code one starts from fits its field: no line runs out of it
  P2  no formula is shrunk below three quarters of its size
  P3  no number or word of a figure lies on another one
  P4  the exercises of a notebook are numbered 1, 2, 3 …
  P5  no hint names the arrow keys on the phone
  P6  no English word in a German formula, no hyphen as a minus sign before a number (code apart)
exit 0 = PHONE DETAILS OK."""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _reader_pages import NBS, pages  # noqa: E402

PHONE = """()=>{const s=[...document.querySelectorAll('.l-seite')].find(e=>!e.hidden),R=e=>e.getBoundingClientRect(),o={code:[],formula:[],over:[],hint:[]};
 for(const t of s.querySelectorAll('textarea.l-ta'))if(t.scrollWidth>t.clientWidth+1)o.code.push(t.value.split('\\n').sort((a,b)=>b.length-a.length)[0].trim());
 for(const f of s.querySelectorAll('.l-formel svg')){const em=parseFloat(f.style.height),fs=parseFloat(getComputedStyle(f).fontSize),k=R(f).width/(f.viewBox.baseVal.width*(em*fs/f.viewBox.baseVal.height));if(em&&k<.75)o.formula.push(k.toFixed(2)+' '+(f.getAttribute('aria-label')||''))}
 for(const svg of s.querySelectorAll('.l-abb svg')){if(R(svg).width<120)continue;const T=[...svg.querySelectorAll('text')].filter(t=>t.textContent.trim()&&R(t).width);
  for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const a=R(T[i]),b=R(T[j]),w=Math.min(a.right,b.right)-Math.max(a.left,b.left),h=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
   if(w>1.5&&h>3&&!/rotate\\(-9/.test(T[i].getAttribute('transform')||'')&&!/rotate\\(-9/.test(T[j].getAttribute('transform')||''))o.over.push(T[i].textContent.slice(0,18)+' x '+T[j].textContent.slice(0,18)+' '+h.toFixed(0))}}
 for(const h of s.querySelectorAll('.l-abb-hinweis'))if(/Pfeiltaste/.test(h.textContent))o.hint.push(h.textContent);
 return o}"""
NUMBERS = "()=>[...document.querySelectorAll('.l-aufg:not(.l-code) .l-kopfz .l-label')].map(e=>+(/\\d+/.exec(e.textContent)||[0])[0])"
MINUS = """()=>{const s=[...document.querySelectorAll('.l-seite')].find(e=>!e.hidden),w=document.createTreeWalker(s,4),out=[];let n;
 while(n=w.nextNode()){const e=n.parentElement;if(e.closest('code,pre,textarea,svg,.l-editor,.l-quelle,.l-notiz,.l-rand,.l-steckbrief,a,[hidden],[data-nbrw-l=en]'))continue;
  if(/(^|[\\s(=:;,])-\\d/.test(n.data))out.push(n.data.trim().slice(0,60))}return out}"""
ENGLISH = re.compile(r"\\mathrm\{(?:~|\\ )*(orders|slow|fast|white:?|black:?|gap|for|if|and|or|with|weights|output|train)\b")


def main():
    bad, seen = {k: [] for k in ("P1", "P2", "P3", "P4", "P5", "P6")}, 0
    for nb, size, page, pg in pages(NBS, ("handy", "laptop")):
        seen += 1
        where = "%s %s: " % (nb, page)
        if page == "k1":
            no = pg.evaluate(NUMBERS)
            if no != list(range(1, len(no) + 1)):
                bad["P4"].append("%s %s %s" % (nb, size, no))
        if size == "handy":
            pg.wait_for_timeout(250)
            o = pg.evaluate(PHONE)
            for k, x in (("P1", "code"), ("P2", "formula"), ("P3", "over"), ("P5", "hint")):
                bad[k] += [where + str(v) for v in o[x][:4]]
        else:
            bad["P6"] += [where + x for x in pg.evaluate(MINUS)]
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for nb in NBS:          # the formulas as they are written: the German half of _nbL, or the only one
        folder = os.path.join(root, "notebooks", nb, "chapters")
        for f in sorted(os.listdir(folder)):
            if re.match(r"(c|m|ch|k)\d+\.py$", f):
                with open(os.path.join(folder, f), encoding="utf-8") as fh:
                    src = re.sub(r"_nbL\(\s*r?\"(?:[^\"\\]|\\.)*\",\s*(r?\"(?:[^\"\\]|\\.)*\")\s*\)", r"\1", fh.read())
                bad["P6"] += ["%s %s: %s" % (nb, f, m.group(0)) for m in ENGLISH.finditer(src)]
    for k, v in bad.items():
        print("%s %s %d %s" % (k, "ok  " if seen and not v else "RED ", len(v), json.dumps(v[:int(os.environ.get("SHOW", "5"))], ensure_ascii=False)))
    good = seen and not any(bad.values())
    print("PHONE DETAILS OK" if good else "PHONE DETAILS RED")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
