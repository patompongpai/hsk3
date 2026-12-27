import json, glob, re, sys
P = re.compile(r"[，。？！、：“”\s…]")
bad = 0
allw = {}
for f in sorted(glob.glob("lessons/lesson*.json")):
    L = json.load(open(f, encoding="utf-8"))
    n = L["id"]; ws = [w["w"] for w in L["words"]]
    msg = []
    if len(ws) != len(set(ws)): msg.append("dup words")
    for w in ws:
        if w in allw: msg.append(f"{w} also in lesson {allw[w]}")
        allw[w] = n
    read = "".join(p[0] for p in L["reading"]["paras"])
    miss = [w for w in ws if w not in read]
    if miss: msg.append("not in reading: " + " ".join(miss))
    dlg = "".join(l[1] for l in L["dialogue"]["lines"])
    for w in L["words"]:
        if len(w["col"]) < 2 or len(w["ex"]) < 2: msg.append("thin " + w["w"])
    X = L["exercises"]
    for s, a, t in X["fill"]["items"]:
        if a not in X["fill"]["bank"] or "____" not in s: msg.append("fill " + s)
    if len(set(a for s, a, t in X["fill"]["items"])) != len(X["fill"]["items"]): msg.append("fill answers repeat")
    for toks, a, t in X["order"]:
        if sorted("".join(toks)) != sorted(P.sub("", a)): msg.append("order " + a)
    for s, o, a, why in X["choice"]:
        if a not in o or "____" not in s: msg.append("choice " + s)
    for r, *_ in L["dialogue"]["lines"]:
        if r not in L["dialogue"]["roles"]: msg.append("role")
    print(f"lesson {n:2d} {L['title']}: {len(ws)} words, dialogue {len(L['dialogue']['lines'])} lines", "OK" if not msg else msg)
    bad += bool(msg)
print("total words", len(allw))
sys.exit(1 if bad else 0)
