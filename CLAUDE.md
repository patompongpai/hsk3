# Language apps site (repo name: hsk3)

Pai's personal language-learning apps (Thai GP; he is the only user). Static site on Cloudflare Pages, served from the repo root,
live at https://hsk3-2lf.pages.dev. Every push to `main` goes live by itself in a minute or two; there is no build step on the host.
More than one Claude chat works here (a Chinese one and a Burmese one): **`git pull` before you start, and change only your own folders.**

## Layout
| Path | What | Edited by |
|---|---|---|
| `index.html` | home page: cards for every app, progress, "เรียนต่อ" | either, rarely |
| `apps.js` | the one list of apps (home page and offline support both read it) | either, when an app is added or its card changes |
| `shell.js` | back bar, install details, offline registration; every app page loads it | either, rarely |
| `sw.js` | offline support for the whole site | either, rarely |
| `hsk3/` | HSK 3 lessons. **Generated from `src/`, never edit by hand** | Chinese chat |
| `doctor-chinese/index.html` | หมอพูดจีน 医生说中文, edited directly | Chinese chat |
| `burmese-101/index.html` | ภาษาพม่า 101, edited directly | Burmese chat |
| `burmese-opd/index.html` | พม่าในห้องตรวจ, edited directly | Burmese chat |
| `bedside-english/index.html` | Bedside English (29 lessons), edited directly | the chat Pai asks |
| `src/` | HSK 3 lesson source and build scripts, icon script | Chinese chat |

The files here are the source of truth. The Claude artifacts the apps came from are old copies.

## Rules for every app page
- One self-contained `index.html` per folder. The first thing in `<body>` is
  `<script src="../shell.js" data-color="#rrggbb"></script>` (bar colour: a dark shade of the app's own colour). Keep that line.
- Progress lives in localStorage on Pai's phone. Keep each key and the shape of what is in it, or his progress is lost:
  `hsk3-lessons-v1`, `mor-phut-jeen-v1`, `mm-101` (lesson index → stars 1–3), `mm-opd` ({star, miss}, keyed by the Burmese text),
  `bse-prog` (lesson id → sections done; also `bse-last`, `bse-rate`).
  All apps share one origin, so a new app needs a key of its own. `lang-last` belongs to `shell.js`.
  `mm-101` uses the lesson's position: add new lessons at the end, and don't reorder.
  `apps.js` has the lesson totals for the progress bars; update them when lessons are added.
- Pages are fetched network first, so edits need no version bump. Link to folders (`burmese-101/`), never to `index.html`: the host redirects
  `/x/index.html` to `/x/`, and a redirected answer cannot open a page offline.
- Only the listed pages are saved in advance for offline use. Other files (images, `hsk3/audio/` packs) are saved
  once opened. An `<audio src>` pointing straight at a file sends range requests, which `sw.js` leaves to the network; to work offline, `fetch()` it and play a blob, as the HSK 3 app does.
- `window.claude` (including its text-to-speech) does not exist here; code must work without it.
- The site and the repo are public. No patient data, no private notes, no keys.
- Layout must work at 390 px wide without sideways scrolling, in light and dark.

## Adding an app
Make `<dir>/index.html` by the rules above and add an entry to `apps.js`. That is all.

## Check before pushing
Serve the root (`python3 -m http.server`), open the home page and the page you changed, and look for console errors.

## HSK 3 lessons
Explained in Thai, HSK 3–4 level, with clinical (问诊) context.
- `src/lessons/lessonNN.json`: words (w, py, pos, th, col, ex), reading, notes, dialogue, exercises.
- `src/vocab.json`: the word list page: all 500 HSK 3 words plus the 55 new HSK 1–2 words (n = syllabus number, tag = new / new12 / h4 / old).
  A word tagged new* must be taught in a lesson and takes its reading, meaning and example from there; the build asserts this.
- `src/py.py`: pinyin helper (pypinyin + 一/不 sandhi + polyphone fixes). Add rules here when pinyin is wrong.
- `src/app_template.html`: the web app (`__DATA__`, `__VOCAB__`). Hash routes `#home`, `#vocab`, `#l3-read`. Add a character to `TILE` for a new lesson.
- `src/validate.py`: every word appears in its reading, no duplicates across lessons, exercise answers consistent.

```
pip install weasyprint pypinyin pillow
npm pack @fontsource/sarabun && tar xzf fontsource-sarabun-*.tgz   # then export SARABUN_DIR=$PWD/package/files
cd src && mkdir -p out && python3 validate.py && python3 build_lessons.py && python3 build_pwa.py
```
### Voice
The app plays recordings in `hsk3/audio/` and falls back to the device's Chinese voice for a text that has none.
After any change to a Chinese text or its pinyin, run `src/build_audio.py` (Kokoro v1.1-zh, takes its reading from `py.py`; setup is in the file) and then
`src/check_audio.py`, or that text is read by the device voice. A fresh clone has no `src/out/clips/`: `python3 build_audio.py --unpack` restores them from the
packs first, so that only new texts are recorded. Texts of up to 6 characters are recorded after a lead-in sentence that is cut off, since the model adds a stray sound to short ones.
Commit `hsk3/audio/`. The Claude artifact copy (บทเรียนคำศัพท์ HSK 3) needs the same `audio/` files published beside its page.

`build_pwa.py` writes `hsk3/index.html` and copies the PDF. `build_lessons.py --app` skips the PDF. The PDF needs Noto Sans CJK installed.
