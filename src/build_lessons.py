"""Build lesson data (with pinyin), the lesson PDFs and the web app from lessons/*.json."""
import json, glob, html, os, random, sys, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ".")
os.makedirs("out", exist_ok=True)
from py import chars, line

e = html.escape
LESSONS = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob("lessons/lesson*.json"))]


def ruby(text):
    """[[char, pinyin], ...] for the web app."""
    return chars(text)


# ---------- data for the web app ----------
def enrich(L):
    D = json.loads(json.dumps(L))
    for w in D["words"]:
        w["col"] = [[a, b, line(a)] for a, b in w["col"]]
        w["ex"] = [[a, b, ruby(a)] for a, b in w["ex"]]
    D["reading"]["paras"] = [[a, b, ruby(a)] for a, b in D["reading"]["paras"]]
    for q in D["reading"]["questions"]:
        q["qpy"] = line(q["q"]); q["apy"] = line(q["a"])
    for n in D["notes"]:
        n["ex"] = [[a, b, line(a)] for a, b in n["ex"]]
    D["dialogue"]["lines"] = [[r, a, b, ruby(a)] for r, a, b in D["dialogue"]["lines"]]
    X = D["exercises"]
    X["translate"] = [[a, b, line(b)] for a, b in X["translate"]]
    return D


DATA = [enrich(L) for L in LESSONS]
json.dump(DATA, open("out/lessons_data.json", "w", encoding="utf-8"), ensure_ascii=False)

# ---------- PDF ----------
from weasyprint import HTML

F = os.environ.get("SARABUN_DIR", "/home/claude/fonts/package/files")  # folder with the sarabun-thai-*.woff files
CSS = f"""
@font-face {{ font-family: Sarabun; src: url(file://{F}/sarabun-thai-400-normal.woff); font-weight: 400; }}
@font-face {{ font-family: Sarabun; src: url(file://{F}/sarabun-thai-700-normal.woff); font-weight: 700; }}
@page {{ size: A4; margin: 15mm 14mm 16mm;
  @bottom-left {{ content: string(lt); font: 8pt Sarabun; color: #8a8f99; }}
  @bottom-right {{ content: counter(page); font: 8pt Sarabun; color: #8a8f99; }} }}
@page :first {{ @bottom-left {{ content: none; }} }}
body {{ font-family: Sarabun, "Noto Sans CJK SC", sans-serif; font-size: 10pt; line-height: 1.5; color: #1b2433; }}
.zh, .w, .big {{ font-family: "Noto Sans CJK SC", Sarabun, sans-serif; }}
.py {{ color: #1d5fbf; font-size: 8.6pt; font-family: "Noto Sans CJK SC", Sarabun, sans-serif; }}
.th {{ color: #5b6272; font-size: 9pt; }}
.hero {{ background: #0e6b5c; color: #fff; margin: -15mm -14mm 6mm; padding: 14mm 14mm 9mm; }}
.lt {{ string-set: lt content(text); display: none; }}
.hero .k {{ font-size: 10pt; opacity: .85; }}
.hero h1 {{ font-family: "Noto Sans CJK SC"; font-size: 34pt; margin: 1mm 0 0; line-height: 1.1; }}
.hero h2 {{ font-size: 15pt; margin: 1mm 0 3mm; font-weight: 700; }}
.hero p {{ margin: 0; font-size: 10.5pt; max-width: 150mm; }}
.wl {{ display: flex; flex-wrap: wrap; gap: 1.5mm; margin-top: 5mm; }}
.wl span {{ background: rgba(255,255,255,.16); border-radius: 3mm; padding: .6mm 2.6mm; font-family: "Noto Sans CJK SC"; font-size: 10.5pt; }}
h3 {{ font-size: 14pt; color: #0e6b5c; margin: 7mm 0 3mm; border-bottom: 1.5pt solid #0e6b5c; padding-bottom: 1mm; page-break-after: avoid; }}
h3 small {{ font-size: 10pt; color: #5b6272; font-weight: 400; }}
.para {{ margin-bottom: 3.2mm; page-break-inside: avoid; }}
.para .zh {{ font-size: 12.5pt; line-height: 1.7; }}
table.grid {{ width: 100%; border-collapse: separate; border-spacing: 2.5mm; margin: -2.5mm; table-layout: fixed; }}
table.grid tr {{ page-break-inside: avoid; }}
td.card {{ width: 50%; border: .6pt solid #d4dbe3; border-radius: 2.5mm; padding: 3mm 3.5mm; vertical-align: top; }}
.card .top {{ display: flex; align-items: baseline; gap: 2.5mm; }}
.card .w {{ font-size: 20pt; color: #0e6b5c; line-height: 1.1; }}
.card .pos {{ font-size: 7.5pt; background: #eef3f1; color: #0e6b5c; border-radius: 1.5mm; padding: 0 1.5mm; }}
.card .mean {{ font-weight: 700; margin: .6mm 0 1.6mm; }}
.lab {{ font-size: 7.8pt; color: #c2410c; font-weight: 700; margin-top: 1.2mm; }}
.col {{ font-size: 9pt; }}
.col b {{ font-family: "Noto Sans CJK SC"; font-weight: 400; color: #1b2433; }}
.ex {{ margin-top: .8mm; }}
.ex .zh {{ font-size: 10.2pt; }}
.note {{ background: #fff7ed; border-left: 2.5pt solid #ea7a1e; padding: 2.6mm 4mm; margin-bottom: 3mm; page-break-inside: avoid; }}
.note b.t {{ display: block; font-size: 11pt; margin-bottom: 1mm; }}
table.dlg {{ width: 100%; border-collapse: collapse; }}
table.dlg td {{ padding: 1.8mm 1.5mm; vertical-align: top; border-bottom: .5pt solid #e5e9ee; }}
table.dlg tr {{ page-break-inside: avoid; }}
td.role {{ width: 13mm; font-family: "Noto Sans CJK SC"; font-weight: 700; color: #fff; text-align: center; }}
td.role span {{ display: inline-block; border-radius: 1.5mm; padding: .3mm 1.8mm; font-size: 9pt; }}
.rA span {{ background: #0e6b5c; }} .rB span {{ background: #ea7a1e; }}
.dlg .zh {{ font-size: 11.5pt; }}
.ex-sec {{ margin-bottom: 5mm; page-break-inside: avoid; }}
.ex-sec h4 {{ font-size: 11pt; margin: 0 0 2mm; }}
.bank {{ display: flex; flex-wrap: wrap; gap: 2mm; margin-bottom: 2mm; }}
.bank span {{ border: .7pt solid #0e6b5c; border-radius: 2mm; padding: .2mm 2.5mm; font-family: "Noto Sans CJK SC"; }}
ol.q {{ margin: 0; padding-left: 6mm; }}
ol.q li {{ margin-bottom: 1.8mm; }}
ol.q .zh {{ font-size: 11pt; }}
.blank {{ display: inline-block; border-bottom: .7pt solid #1b2433; width: 16mm; }}
.match {{ display: flex; gap: 12mm; }}
.match div {{ font-family: "Noto Sans CJK SC"; font-size: 12pt; line-height: 2; }}
.tok span {{ display: inline-block; border: .6pt dashed #9aa3ae; border-radius: 1.5mm; padding: 0 2mm; margin-right: 1.5mm; font-family: "Noto Sans CJK SC"; }}
.line {{ border-bottom: .5pt solid #b8c0ca; height: 7mm; }}
.ans {{ page-break-before: always; }}
.ans .zh {{ font-size: 10pt; }}
.ans li {{ margin-bottom: 1mm; }}
.cover {{ background: #0e6b5c; color: #fff; margin: -15mm -14mm 8mm; padding: 30mm 14mm 16mm; }}
.cover h1 {{ font-size: 36pt; line-height: 1.15; margin: 2mm 0 5mm; }}
.cover p {{ font-size: 11.5pt; max-width: 150mm; margin: 0; }}
ol.toc {{ list-style: none; padding: 0; }}
ol.toc li {{ border-bottom: .5pt solid #e1e6ea; padding: 2.2mm 0; font-size: 11pt; }}
ol.toc a {{ color: inherit; text-decoration: none; display: block; }}
ol.toc a::after {{ content: target-counter(attr(href), page); float: right; color: #0e6b5c; font-weight: 700; }}
ol.toc i {{ color: #8a8f99; font-style: normal; font-size: 9pt; }}
"""


def pdf_lesson(L, D):
    n = L["id"]
    letters = "ABCDEFGH"
    random.seed(n)
    H = []
    H.append(f'<div class="lt">HSK 3 · บทที่ {n} · {e(L["title"])} {e(L["title_th"])}</div>')
    H.append(f'<div class="hero" id="l{n}"><div class="k">HSK 3 ระบบ 3.0 · บทที่ {n}</div><h1>{e(L["title"])}</h1>'
             f'<h2>{e(L["title_th"])}</h2><p>เป้าหมาย: {e(L["goal"])}</p>'
             f'<div class="wl">{"".join(f"<span>{e(w["w"])}</span>" for w in L["words"])}</div></div>')
    # reading
    R = D["reading"]
    H.append(f'<h3>1 · บทอ่าน <span class="zh">{e(R["title"])}</span> <small>{e(R["title_th"])}</small></h3>')
    for zh, th, rb in R["paras"]:
        H.append(f'<div class="para"><div class="zh">{e(zh)}</div><div class="py">{e(" ".join(p for _, p in rb if p))}</div>'
                 f'<div class="th">{e(th)}</div></div>')
    H.append('<div class="ex-sec"><h4>ตอบคำถามจากบทอ่าน</h4><ol class="q">' + "".join(
        f'<li><span class="zh">{e(q["q"])}</span> <span class="th">({e(q["th"])})</span><div class="line"></div></li>' for q in R["questions"]) + "</ol></div>")
    # vocab
    H.append(f'<h3>2 · คำศัพท์ {len(L["words"])} คำ <small>พร้อมคำที่มักใช้คู่กัน</small></h3><table class="grid">')
    cells = []
    for w in D["words"]:
        cols = "".join(f'<div class="col"><b>{e(a)}</b> <span class="py">{e(p)}</span> · {e(b)}</div>' for a, b, p in w["col"])
        exs = "".join(f'<div class="ex"><div class="zh">{e(a)}</div><div class="py">{e(" ".join(x for _, x in r if x))}</div><div class="th">{e(b)}</div></div>' for a, b, r in w["ex"])
        cells.append(f'<td class="card"><div class="top"><span class="w">{e(w["w"])}</span><span class="py">{e(w["py"])}</span>'
                 f'<span class="pos">{e(w["pos"])}</span></div><div class="mean">{e(w["th"])}</div>'
                 f'<div class="lab">มักใช้คู่กับ</div>{cols}<div class="lab">ตัวอย่าง</div>{exs}</td>')
    for i in range(0, len(cells), 2):
        H.append("<tr>" + "".join(cells[i:i + 2]) + "</tr>")
    H.append("</table>")
    # notes
    H.append('<h3>3 · จุดที่มักใช้ผิด</h3>')
    for nt in D["notes"]:
        exs = "".join(f'<div class="ex"><span class="zh">{e(a)}</span> <span class="py">{e(p)}</span> — <span class="th">{e(b)}</span></div>' for a, b, p in nt["ex"])
        H.append(f'<div class="note"><b class="t">{e(nt["t"])}</b>{e(nt["b"])}{exs}</div>')
    # dialogue
    G = D["dialogue"]
    H.append(f'<h3>4 · บทสนทนา <span class="zh">{e(G["title"])}</span> <small>{e(G["title_th"])}</small></h3><table class="dlg">')
    for r, zh, th, rb in G["lines"]:
        H.append(f'<tr><td class="role r{r}"><span>{e(G["roles"][r])}</span></td><td><div class="zh">{e(zh)}</div>'
                 f'<div class="py">{e(" ".join(p for _, p in rb if p))}</div><div class="th">{e(th)}</div></td></tr>')
    H.append("</table>")
    # exercises
    X = L["exercises"]
    H.append('<h3>5 · แบบฝึกหัด</h3>')
    H.append('<div class="ex-sec"><h4>ก. เติมคำในช่องว่าง</h4><div class="bank">' + "".join(f"<span>{e(b)}</span>" for b in X["fill"]["bank"]) +
             '</div><ol class="q">' + "".join(f'<li><span class="zh">{e(s).replace("____", "<span class=blank></span>")}</span></li>' for s, a, t in X["fill"]["items"]) + "</ol></div>")
    rights = [b for a, b in X["match"]]; sh = rights[:]; random.shuffle(sh)
    H.append('<div class="ex-sec"><h4>ข. จับคู่คำให้เป็นคำที่ใช้คู่กัน</h4><div class="match"><div>' +
             "<br>".join(f"{i+1}. {e(a)}" for i, (a, b) in enumerate(X["match"])) + "</div><div>" +
             "<br>".join(f"{letters[i]}. {e(b)}" for i, b in enumerate(sh)) + "</div></div></div>")
    H.append('<div class="ex-sec"><h4>ค. เรียงคำให้เป็นประโยค</h4><ol class="q">' + "".join(
        f'<li><div class="tok">{"".join(f"<span>{e(t)}</span>" for t in random.sample(toks, len(toks)))}</div><div class="line"></div></li>' for toks, a, t in X["order"]) + "</ol></div>")
    H.append('<div class="ex-sec"><h4>ง. เลือกคำที่ถูกต้อง</h4><ol class="q">' + "".join(
        f'<li><span class="zh">{e(s).replace("____", "<span class=blank></span>")}</span><br>' + " &nbsp; ".join(f"□ <span class=zh>{e(o)}</span>" for o in opts) + "</li>" for s, opts, a, why in X["choice"]) + "</ol></div>")
    H.append('<div class="ex-sec"><h4>จ. แปลเป็นภาษาจีน</h4><ol class="q">' + "".join(
        f'<li>{e(th)}<div class="line"></div></li>' for th, zh in X["translate"]) + "</ol></div>")
    H.append('<div class="ex-sec"><h4>ฉ. ฝึกพูด (อัดเสียงตัวเองแล้วฟังซ้ำ)</h4><ol class="q">' + "".join(f"<li>{e(s)}</li>" for s in X["speak"]) + "</ol></div>")
    # answers
    A = ['<div class="ans"><h3>เฉลย · บทที่ %d</h3>' % n]
    A.append("<b>บทอ่าน</b><ol>" + "".join(f'<li class="zh">{e(q["a"])}</li>' for q in L["reading"]["questions"]) + "</ol>")
    A.append("<b>ก. เติมคำ</b><ol>" + "".join(f'<li><span class="zh">{e(s.replace("____", a))}</span> — <span class="th">{e(t)}</span></li>' for s, a, t in X["fill"]["items"]) + "</ol>")
    A.append("<b>ข. จับคู่</b><p class=zh>" + " · ".join(f"{i+1}-{letters[sh.index(b)]} ({e(a+b) if '/' not in b else e(a)+e(b)})" for i, (a, b) in enumerate(X["match"])) + "</p>")
    A.append("<b>ค. เรียงคำ</b><ol>" + "".join(f'<li><span class="zh">{e(a)}</span> — <span class="th">{e(t)}</span></li>' for toks, a, t in X["order"]) + "</ol>")
    A.append("<b>ง. เลือกคำ</b><ol>" + "".join(f'<li><span class="zh">{e(a)}</span> — {e(why)}</li>' for s, o, a, why in X["choice"]) + "</ol>")
    A.append("<b>จ. แปล</b><ol>" + "".join(f'<li><span class="zh">{e(zh)}</span> <span class="py">{e(line(zh))}</span></li>' for th, zh in X["translate"]) + "</ol></div>")
    return "".join(H) + "".join(A)


body = '<div style="page-break-before: always"></div>'.join(pdf_lesson(L, D) for L, D in zip(LESSONS, DATA))
if len(LESSONS) > 1:
    nw = sum(len(L["words"]) for L in LESSONS)
    toc = "".join(f'<li><a href="#l{L["id"]}"><b>บทที่ {L["id"]}</b> <span class="zh">{e(L["title"])}</span> · {e(L["title_th"])} <i>{len(L["words"])} คำ</i></a></li>' for L in LESSONS)
    cover = (f'<div class="cover"><div class="k">HSK 3 ระบบ 3.0</div><h1>คำศัพท์ใหม่<br>{len(LESSONS)} บทเรียน</h1>'
             f'<p>{nw} คำที่ไม่เคยอยู่ใน HSK 3 ระบบเดิม จัดตามหัวข้อ แต่ละบทมีบทอ่าน คำศัพท์พร้อมคำที่ใช้คู่กัน จุดที่มักใช้ผิด บทสนทนา แบบฝึกหัด และเฉลย</p></div>'
             f'<h3>สารบัญ</h3><ol class="toc">{toc}</ol><div style="page-break-before: always"></div>')
    body = cover + body
doc = f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'
name = "out/HSK3 Lesson %02d.pdf" % LESSONS[0]["id"] if len(LESSONS) == 1 else "out/HSK3 Lessons.pdf"
if "--app" not in sys.argv:  # --app rebuilds the web app only
    HTML(string=doc).write_pdf(name)
    print("pdf", name)

# ---------- web app ----------
tpl = open("app_template.html", encoding="utf-8").read()
blob = json.dumps(DATA, ensure_ascii=False).replace("</", "<\\/")
VOC = json.load(open("vocab.json", encoding="utf-8"))
taught = {w["w"] for L in LESSONS for w in L["words"]}
assert {v["w"] for v in VOC if v["tag"].startswith("new")} == taught, "vocab.json and the lessons disagree"
for v in VOC:
    if not v["tag"].startswith("new"):  # taught words take their example from the lesson
        v["r"] = ruby(v["zh"])
vblob = json.dumps(VOC, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
open("out/index.html", "w", encoding="utf-8").write(tpl.replace("__DATA__", blob).replace("__VOCAB__", vblob))
print("app out/index.html")
