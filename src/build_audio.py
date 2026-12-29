"""Record every Chinese text the HSK 3 app can read aloud, with the Kokoro v1.1-zh voice model (Apache 2.0).

The pinyin comes from py.py, the same readings the lessons show, so the voice says exactly what is printed.
Writes ../hsk3/audio/<pack>.mp3 (each clip is a complete mp3, clips are joined end to end) and ../hsk3/audio/index.json
{pack: {text: [start byte, length, clip key]}}. Only new or changed texts are recorded; finished clips are kept in out/clips/.

  curl -sL https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_1.tar.bz2 | tar xj
  pip install onnxruntime jieba pypinyin numpy      # and ffmpeg
  KOKORO_DIR=$PWD/kokoro-multi-lang-v1_1 python3 build_audio.py
"""
import glob, hashlib, json, os, re, subprocess, sys
import numpy as np

os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ".")
from py import chars
import jieba
from pypinyin.contrib.tone_convert import to_initials, to_finals, tone_to_tone3

jieba.setLogLevel(60)
MODEL = os.environ.get("KOKORO_DIR", "/home/claude/work/tts/kokoro-multi-lang-v1_1")
WOMAN, MAN, MAN2 = "zf_017", "zm_009", "zm_010"
WORD, SENT = 0.85, 0.9  # speaking speed: single words slower
VERSION = 1  # change to record everything again

# ---------- text -> the model's phonemes ----------
MAP = {"b": "ㄅ", "p": "ㄆ", "m": "ㄇ", "f": "ㄈ", "d": "ㄉ", "t": "ㄊ", "n": "ㄋ", "l": "ㄌ", "g": "ㄍ", "k": "ㄎ", "h": "ㄏ", "j": "ㄐ", "q": "ㄑ", "x": "ㄒ",
       "zh": "ㄓ", "ch": "ㄔ", "sh": "ㄕ", "r": "ㄖ", "z": "ㄗ", "c": "ㄘ", "s": "ㄙ", "a": "ㄚ", "o": "ㄛ", "e": "ㄜ", "ie": "ㄝ", "ai": "ㄞ", "ei": "ㄟ", "ao": "ㄠ",
       "ou": "ㄡ", "an": "ㄢ", "en": "ㄣ", "ang": "ㄤ", "eng": "ㄥ", "er": "ㄦ", "i": "ㄧ", "u": "ㄨ", "v": "ㄩ", "ii": "ㄭ", "iii": "十", "ve": "月", "ia": "压",
       "ian": "言", "iang": "阳", "iao": "要", "in": "阴", "ing": "应", "iong": "用", "iou": "又", "ong": "中", "ua": "穵", "uai": "外", "uan": "万", "uang": "王",
       "uei": "为", "uen": "文", "ueng": "瓮", "uo": "我", "van": "元", "vn": "云"}
PUNC = {"，": ", ", "、": ", ", "：": ", ", "；": ", ", "。": ". ", "？": "? ", "！": "! ", "…": ", ", "—": ", ", ",": ", ", ".": ". ", "?": "? ", "!": "! ", "/": ", ", " ": ""}
LATIN = {"HSK": "ˌAʧˌɛskˈA", "X": "ˈɛks", "A": "ˈA", "B": "bˈi", "C": "sˈi"}


def syllable(p):
    """'diǎnr' -> ['ㄉ', '言', 'R', 3]"""
    er = p.endswith("r") and p not in ("ér", "ěr", "èr", "er", "ēr")
    if er: p = p[:-1]
    t3 = tone_to_tone3(p, neutral_tone_with_five=True, v_to_u=False)
    tone = int(t3[-1]) if t3[-1].isdigit() else 5
    ini, fin = to_initials(p, strict=True), to_finals(p, strict=True, v_to_u=False)
    fin = fin.replace("ü", "v")
    if fin == "i" and ini in ("z", "c", "s"): fin = "ii"
    if fin == "i" and ini in ("zh", "ch", "sh", "r"): fin = "iii"
    return [MAP[ini] if ini else "", MAP[fin], "R" if er else "", tone]


def third_tones(words):
    """Third tone before third tone becomes second, inside a word and across short neighbours. Long runs are said in two groups."""
    run, prev = [], None
    def close():
        n = len(run)
        for i, syl in enumerate(run[:-1]):
            if not (n >= 4 and i == max(1, n - 4)): syl[3] = 2
        run.clear()
    for w in words:
        if isinstance(w, str): close(); prev = None; continue
        if not (prev and len(prev) + len(w) <= 3): close()
        for syl in w:
            if syl[3] != 3: close()
            else: run.append(syl)
        prev = w
    close()


def phonemes(text):
    text = re.sub(r"[“”‘’《》（）()\"]", "", text)
    text = re.sub("…+", "…", text)
    out, at, cs = "", 0, chars(text)
    words = []  # lists of syllables; strings are punctuation
    for w in [w for part in re.findall("HSK|[A-Z]|[^A-Z]+", text) for w in jieba.lcut(part, HMM=False)]:
        part = cs[at:at + len(w)]; at += len(w)
        syl = [syllable(p) for _, p in part if p]
        if syl: words.append(syl)
        if w in LATIN: words.append(LATIN[w]); continue
        for c, p in part:
            if not p and c != "儿":
                assert c in PUNC, (c, text)
                words.append(PUNC[c])
    third_tones(words)
    for i, w in enumerate(words):
        if isinstance(w, str): out += w; continue
        if i and not isinstance(words[i - 1], str): out += "/"
        out += "".join(f"{a}{b}{r}{t}" for a, b, r, t in w)
    return out.strip()


# ---------- what the app reads aloud ----------
def packs():
    """{pack: {text: (voice, speed)}}; the first use of a text decides its voice."""
    P = {}
    for f in sorted(glob.glob("lessons/lesson*.json")):
        L = json.load(open(f, encoding="utf-8")); T = {}
        add = lambda t, v=WOMAN, s=SENT: T.setdefault(t, (v, s))
        D = L["dialogue"]["lines"]
        said = {r: "".join(th for q, _, th in D if q == r) for r in "AB"}
        voice = {r: WOMAN if re.search("ค่ะ|คะ|ฉัน|ดิฉัน", said[r]) else MAN for r in "AB"}
        if voice["A"] == voice["B"]: voice["B"] = MAN2 if voice["A"] == MAN else MAN
        for r, zh, _ in D: add(zh, voice[r])
        for zh, _ in L["reading"]["paras"]: add(zh)
        for q in L["reading"]["questions"]: add(q["q"])
        for w in L["words"]:
            add(w["w"], s=WORD)
            for c in w["col"]: add(c[0], s=WORD)
            for x in w["ex"]: add(x[0])
        for n in L["notes"]:
            for x in n["ex"]: add(x[0])
        X = L["exercises"]
        for s, a, _ in X["fill"]["items"]: add(s.replace("____", a))
        for a, b in X["match"]: add(a + b.split("/")[0].strip(), s=WORD)
        for o in X["order"]: add(o[1])
        for t in X["translate"]: add(t[1])
        P[f"l{L['id']:02d}"] = T
    # the word list page: every word in one pack, and the examples no lesson has in packs of 80
    voc = json.load(open("vocab.json", encoding="utf-8"))
    taught = {t for T in P.values() for t in T}
    P["words"] = {v["w"]: (WOMAN, WORD) for v in voc}
    rest = list(dict.fromkeys(v["zh"] for v in voc if not v["tag"].startswith("new") and v["zh"] not in taught))
    for i in range(0, len(rest), 80): P[f"ex{i // 80 + 1}"] = {t: (WOMAN, SENT) for t in rest[i:i + 80]}
    return P


# ---------- the voice ----------
class Voice:
    def __init__(self):
        import onnxruntime as ort
        o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get("THREADS", "1"))
        self.s = ort.InferenceSession(f"{MODEL}/model.onnx", o, providers=["CPUExecutionProvider"])
        self.names = self.s.get_modelmeta().custom_metadata_map["speaker_names"].split(",")
        self.v = np.fromfile(f"{MODEL}/voices.bin", dtype=np.float32).reshape(len(self.names), 510, 1, 256)
        self.tok, self.lead = {}, {}
        for l in open(f"{MODEL}/tokens.txt", encoding="utf-8"):
            c, i = l.rstrip("\n").rsplit(" ", 1); self.tok[c or " "] = int(i)

    def run(self, ph, voice, speed):
        ids = [self.tok[c] for c in ph]
        a = self.s.run(None, {"tokens": np.array([[0] + ids + [0]], dtype=np.int64),
                              "style": self.v[self.names.index(voice)][min(len(ids), 509)],
                              "speed": np.array([speed], dtype=np.float32)})[0].reshape(-1)
        return a


    def say(self, text, voice, speed):
        ph = phonemes(text)
        if len(re.findall(r"[\u4e00-\u9fff]", text)) > 6: return self.run(ph, voice, speed)
        # On its own a short text comes out with a stray sound in front, so it is said after a lead-in that is then cut off.
        if (voice, speed) not in self.lead: 
            a = self.run(LEAD, voice, speed); e = np.sqrt(np.mean(a[:len(a) // 240 * 240].reshape(-1, 240) ** 2, axis=1))
            self.lead[voice, speed] = np.where(e > e.max() * .03)[0][-1]  # where its last sound ends, in 10 ms steps
        end = self.lead[voice, speed]
        for sp in (speed, speed - .04, speed + .04, speed - .08):
            a = self.run(LEAD + " " + ph + ("" if ph[-1] in ".?!" else "."), voice, sp)
            e = np.sqrt(np.mean(a[:len(a) // 240 * 240].reshape(-1, 240) ** 2, axis=1)); quiet = e < e.max() * .03
            gaps, i = [], 40
            while i < len(quiet):
                j = i
                while j < len(quiet) and quiet[j]: j += 1
                if j - i >= 11 and j < len(quiet) - 5: gaps.append((i, j))
                i = max(j, i + 1)
            # the lead-in ends at the last pause, not counting pauses the text has of its own
            own = len(re.findall(r"[,.?!] ", ph))
            if gaps and (not own or len(gaps) != own + 1): gaps = [min(gaps, key=lambda g: abs(g[0] - end))] if own else ([g for g in gaps if g[0] < end + 60] or gaps)[-1:]
            if gaps and gaps[0][0] > end - 30: return a[max(0, gaps[0][1] - 8) * 240:]
        print("no pause found, recorded alone:", text, flush=True)
        return self.run(ph, voice, speed)


def tidy(a, sr=24000):
    """Trim silence, leave a short lead and tail, even out the loudness."""
    f = sr // 100
    e = np.sqrt(np.convolve(a * a, np.ones(f) / f, "same"))
    on = np.where(e > max(e.max() * .02, 1e-4))[0]
    a = a[max(0, on[0] - int(.06 * sr)):on[-1] + int(.14 * sr)].copy()
    loud = np.sqrt(np.mean(a[np.abs(a) > .01] ** 2))
    a *= min(.12 / loud, .95 / np.abs(a).max())
    n = int(.02 * sr); a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
    return a


LEAD = phonemes("我们来读一个词。")


def key(text, voice, speed):
    return hashlib.sha1(f"{VERSION}|{phonemes(text)}|{voice}|{speed}".encode()).hexdigest()[:16]


def record(jobs, v=None, speed_used=None, path=None):
    v = v or Voice()
    for t, voice, speed in jobs:
        a = tidy(v.say(t, voice, speed_used or speed))
        out = path or f"out/clips/{key(t, voice, speed)}.mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "24000", "-ac", "1", "-i", "-", "-map_metadata", "-1", "-c:a", "libmp3lame",
                        "-b:a", "40k", "-write_xing", "0", "-id3v2_version", "0", "-f", "mp3", out + ".tmp"], input=a.astype(np.float32).tobytes(), check=True)
        os.rename(out + ".tmp", out)


if __name__ == "__main__":
    from multiprocessing import Pool
    os.makedirs("out/clips", exist_ok=True); os.makedirs("../hsk3/audio", exist_ok=True)
    P = packs()
    if "--unpack" in sys.argv:
        old = json.load(open("../hsk3/audio/index.json", encoding="utf-8"))
        for name, T in old.items():
            data = open(f"../hsk3/audio/{name}.mp3", "rb").read()
            for t, (at, n, k) in T.items(): open(f"out/clips/{k}.mp3", "wb").write(data[at:at + n])
    jobs = sorted({(t, *vs) for T in P.values() for t, vs in T.items() if not os.path.exists(f"out/clips/{key(t, *vs)}.mp3")})
    print(sum(map(len, P.values())), "texts,", len(jobs), "to record", flush=True)
    n = os.cpu_count()
    if jobs:
        with Pool(n) as pool: pool.map(record, [jobs[i::n] for i in range(n)])
    index = {}
    for name, T in P.items():
        data, I = b"", {}
        for t, vs in T.items():
            c = open(f"out/clips/{key(t, *vs)}.mp3", "rb").read(); I[t] = [len(data), len(c), key(t, *vs)]; data += c
        open(f"../hsk3/audio/{name}.mp3", "wb").write(data); index[name] = I
        print(name, len(I), len(data) // 1024, "KB")
    json.dump(index, open("../hsk3/audio/index.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
