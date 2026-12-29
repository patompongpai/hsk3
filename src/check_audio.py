"""Listen to the recordings with a speech recogniser and record again any clip that is not understood as written.
Tones and homophones are not judged (the pinyin already fixes those); this catches stray sounds, swallowed and cut syllables.

  curl -sL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17.tar.bz2 | tar xj
  pip install sherpa-onnx ; ASR_DIR=... KOKORO_DIR=... python3 check_audio.py [part n]
"""
import os, re, subprocess, sys
import numpy as np
import sherpa_onnx
from pypinyin import lazy_pinyin
import build_audio as b

D = os.environ.get("ASR_DIR", "/home/claude/work/tts/sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2024-07-17")
R = sherpa_onnx.OfflineRecognizer.from_sense_voice(model=D + "/model.int8.onnx", tokens=D + "/tokens.txt", num_threads=1, language="zh", use_itn=False)


def hear(a):
    p = np.zeros(4800, dtype=np.float32); s = R.create_stream()
    s.accept_waveform(16000, np.concatenate([p, a, p])); R.decode_stream(s)
    return s.result.text


def load(path):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ar", "16000", "-ac", "1", "-"], capture_output=True).stdout, dtype=np.float32)


def syl(t): return [x.replace("ng", "n") for x in lazy_pinyin("".join(re.findall(r"[\u4e00-\u9fff]", t)).replace("儿", ""))]


def wrong(text, heard):
    x, y = syl(text), syl(heard); d = list(range(len(y) + 1))
    for i, p in enumerate(x, 1):
        q, d[0] = d[0], i
        for j, r in enumerate(y, 1): q, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, q + (p != r))
    return d[-1]


if __name__ == "__main__":
    part, n = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1)
    jobs = sorted({(t, *vs) for T in b.packs().values() for t, vs in T.items()})[part::n]
    v, left = None, 0
    for i, (t, voice, speed) in enumerate(jobs):
        if i % 200 == 0: print(i, "/", len(jobs), flush=True)
        f = f"out/clips/{b.key(t, voice, speed)}.mp3"; a = load(f); h = hear(a); e = wrong(t, h)
        if not e: continue
        v = v or b.Voice(); best, first = (e, h), h
        for sp in (speed - .06, speed + .05, speed + .1, speed - .12):
            b.record([(t, voice, speed)], v, sp, "out/clips/try%d" % part)
            c = "out/clips/try%d" % part; h = hear(load(c)); k = wrong(t, h)
            if k < best[0]: best = (k, h); os.replace(c, f)
            if not best[0]: break
        if best[0]: left += 1; print("CHECK", voice, t, ">", best[1], flush=True)
        else: print("fixed", t, "<", first, flush=True)
    print("done", len(jobs), "clips,", left, "still differ")
