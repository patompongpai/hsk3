"""Pinyin helper: per-character pinyin with 一/不 tone sandhi and manual overrides."""
import re
from pypinyin import pinyin, Style, load_phrases_dict

# phrase-level fixes for this course's content
load_phrases_dict({
    "量了": [["liáng"], ["le"]], "量一下": [["liáng"], ["yí"], ["xià"]], "量身高": [["liáng"], ["shēn"], ["gāo"]],
    "得了": [["dé"], ["le"]], "觉得": [["jué"], ["de"]], "就行": [["jiù"], ["xíng"]],
    "没事儿": [["méi"], ["shì"], ["r"]], "聊天儿": [["liáo"], ["tiān"], ["r"]], "一点儿": [["yì"], ["diǎn"], ["r"]],
    "有点儿": [["yǒu"], ["diǎn"], ["r"]], "哪儿": [["nǎ"], ["r"]], "这儿": [["zhè"], ["r"]], "那儿": [["nà"], ["r"]],
    "一会儿": [["yí"], ["huì"], ["r"]], "一块儿": [["yí"], ["kuài"], ["r"]], "好玩儿": [["hǎo"], ["wán"], ["r"]],
    "先生": [["xiān"], ["sheng"]], "时候": [["shí"], ["hou"]], "舒服": [["shū"], ["fu"]],
    "朋友": [["péng"], ["you"]], "早上": [["zǎo"], ["shang"]], "晚上": [["wǎn"], ["shang"]],
    "太太": [["tài"], ["tai"]], "告诉": [["gào"], ["su"]], "谢谢": [["xiè"], ["xie"]],
    "休息": [["xiū"], ["xi"]], "床上": [["chuáng"], ["shang"]], "发了": [["fā"], ["le"]],
    "意思": [["yì"], ["si"]], "东西": [["dōng"], ["xi"]], "衣服": [["yī"], ["fu"]], "妈妈": [["mā"], ["ma"]],
    "爸爸": [["bà"], ["ba"]], "孩子": [["hái"], ["zi"]], "名字": [["míng"], ["zi"]], "认识": [["rèn"], ["shi"]],
    "不觉得": [["bù"], ["jué"], ["de"]], "第一": [["dì"], ["yī"]], "一种": [["yì"], ["zhǒng"]],
})

FIX = {
    "爷爷": "yé ye", "叔叔": "shū shu", "奶奶": "nǎi nai", "时候": "shí hou", "地方": "dì fang", "耳朵": "ěr duo",
    "故事": "gù shi", "凉快": "liáng kuai", "明白": "míng bai", "月亮": "yuè liang", "清楚": "qīng chu",
    "舒服": "shū fu", "喜欢": "xǐ huan", "对不起": "duì bu qǐ", "漂亮": "piào liang",
    "眼睛": "yǎn jing", "客气": "kè qi", "学生": "xué sheng", "钥匙": "yào shi", "咳嗽": "ké sou", "护士": "hù shi",
    "玩儿": "wánr -", "早点儿": "zǎo diǎnr -", "看看": "kàn kan", "尝尝": "cháng chang", "试试": "shì shi",
    "厉害": "lì hai", "疼得厉害": "téng de lì hai", "睡不着": "shuì bu zháo", "行李": "xíng li", "便宜": "pián yi",
    "你得早": "nǐ děi zǎo", "还你钱": "huán nǐ qián", "大夫": "dài fu", "衣服": "yī fu", "认识": "rèn shi",
    "面条儿": "miàn tiáor -", "朋友": "péng you", "小朋友": "xiǎo péng yǒu", "不好意思": "bù hǎo yì si", "爱人": "ài ren",
    "电子": "diàn zǐ", "照片": "zhào piàn", "药片": "yào piàn",
}

HAN = re.compile(r"[\u4e00-\u9fff]")


def tone_of(s):
    m = re.search(r"[āēīōūǖ]", s)
    if m: return 1
    if re.search(r"[áéíóúǘ]", s): return 2
    if re.search(r"[ǎěǐǒǔǚ]", s): return 3
    if re.search(r"[àèìòùǜ]", s): return 4
    return 5


def chars(text, override=None):
    """Return list of (char, pinyin or '') covering every character of text."""
    raw = pinyin(text, style=Style.TONE, errors=lambda x: [[""] for _ in x], heteronym=False)
    out, i = [], 0
    # pinyin() returns one item per han char and one per non-han run char via errors callback
    flat = [r[0] for r in raw]
    assert len(flat) == len(text), (text, flat)
    for ch, p in zip(text, flat):
        out.append([ch, p if HAN.match(ch) else ""])
    # erhua: merge 儿 into previous syllable when phrase dict already did (pinyin gives '' or 'ér')
    for k in range(len(out)):
        ch, p = out[k]
        nxt = next((out[j][1] for j in range(k + 1, len(out)) if out[j][1]), "")
        nch = out[k + 1][0] if k + 1 < len(out) else ""
        if ch == "不" and p == "bù" and tone_of(nxt) == 4:
            out[k][1] = "bú"
        if ch == "一":
            prev = out[k - 1][0] if k else ""
            if prev in ("第", "十", "期") or (prev == "周" and nch not in ("次", "个")): out[k][1] = "yī"; continue
            if p != "yī": continue
            if (prev and prev in "第十") or nch in "月号日楼层二三四五六七八九十零" or not HAN.match(nch or "x"):
                continue
            t = tone_of(nxt)
            out[k][1] = "yí" if t == 4 or nch == "个" else ("yì" if t in (1, 2, 3) else "yī")
    for k in range(len(out)):
        if out[k][0] == "儿" and out[k][1] == "r" and k:
            out[k - 1][1] += "r"; out[k][1] = ""
    for k in range(len(out)):
        if out[k][0] == "个" and out[k][1] == "gè": out[k][1] = "ge"
        ch = out[k][0]; prev = out[k - 1][0] if k else ""; nch = out[k + 1][0] if k + 1 < len(out) else ""
        if ch == "为" and nch == "什": out[k][1] = "wèi"
        if ch == "假" and prev != "真": out[k][1] = "jià"
        if ch == "得" and nch and nch in "很太不快真特非多好越更挺" : out[k][1] = "de"
        if ch == "都": out[k][1] = "dū" if prev in ("成", "首") else "dōu"
        if ch == "相" and prev in ("照", "张"): out[k][1] = "xiàng"
        if ch == "种" and prev and prev in "这那哪几一两多每各": out[k][1] = "zhǒng"
        if ch == "背" and nch in ("书", "包") and k + 2 < len(out) and (out[k + 2][0] == "包" or nch == "包"): out[k][1] = "bēi"
        if ch == "血": out[k][1] = "xuè"
        if ch == "着" and prev in ("不", "得") and k > 1 and out[k - 2][0] == "睡": out[k][1] = "zháo"
        if ch == "空" and nch == "课": out[k][1] = "kòng"
        if ch == "间" and out[k][1] == "jiàn" and prev == "中": out[k][1] = "jiān"
        if ch == "大" and nch == "夫": out[k][1] = "dài"; out[k + 1][1] = "fu"
        if out[k][0] == "长":
            prev = out[k - 1][0] if k else ""; nch = out[k + 1][0] if k + 1 < len(out) else ""
            out[k][1] = "zhǎng" if (nch in "大高得了" and nch) or (prev and prev in "成生校家班士部") else "cháng"
        if out[k][0] == "发":
            prev = out[k - 1][0] if k else ""
            out[k][1] = "fa" if prev == "头" else ("fà" if prev == "理" else "fā")
    # whole-word readings that win over pypinyin's phrase dictionary
    for w, syl in FIX.items():
        at = text.find(w)
        while at >= 0:
            for j, p in enumerate(syl.split()):
                out[at + j][1] = "" if p == "-" else p
            at = text.find(w, at + 1)
    if override:
        for k, v in override.items():
            out[k][1] = v
    return out


def line(text):
    return " ".join(p for _, p in chars(text) if p)


if __name__ == "__main__":
    for s in ["量了身高和体重", "一点儿也不觉得疼", "不用打针", "查个血就行", "一种很常见的病", "住了三天院",
              "不知道该怎么办", "可以出院了", "发了一条短信", "你没事儿吧？", "用手机和朋友聊天儿", "第一名", "一个星期"]:
        print(s, "|", line(s))
