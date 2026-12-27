# hsk3 — HSK 3 (3.0) vocabulary lessons PWA

Static site served from the repo root (Cloudflare Pages project, live at https://hsk3-2lf.pages.dev, auto-deploys on push to main; no build step). Lessons are explained in Thai for Pai (GP, Thai), HSK 3–4 level, with clinical (问诊) context.

## Layout
- `index.html`, `sw.js`, `manifest.webmanifest`, `icons/` — the deployed PWA (generated, don't hand-edit index.html).
- `HSK3-Lessons.pdf` — printable lessons (generated).
- `src/lessons/lessonNN.json` — lesson source: words (w, py, pos, th, col, ex), reading, notes, dialogue, exercises.
- `src/vocab.json` — the word list page: all 500 HSK 3 words plus the 55 new HSK 1–2 words (n = syllabus number, tag = new / new12 / h4 / old). A word tagged new* must be taught in a lesson and takes its reading, meaning and example from there; the build asserts this.
- `src/py.py` — pinyin helper (pypinyin + 一/不 sandhi + polyphone fixes). Add rules here when pinyin is wrong.
- `src/app_template.html` — web app template (`__DATA__`, `__VOCAB__` placeholders). Views are hash routes: `#home`, `#vocab`, `#l3-read` (lesson 3, tab). Progress is in localStorage key `hsk3-lessons-v1` — keep its shape. Add a character to `TILE` for a new lesson.
- `src/build_lessons.py` — builds `out/lessons_data.json`, the PDF and `out/index.html`.
- `src/build_pwa.py` — wraps `out/index.html` into `pwa/` (manifest, sw.js with content-hash version, icons).
- `src/validate.py` — checks every word appears in its reading, no duplicate words across lessons, exercise answers consistent.

## Rebuild
```
pip install weasyprint pypinyin pillow
npm pack @fontsource/sarabun && tar xzf fontsource-sarabun-*.tgz   # then export SARABUN_DIR=$PWD/package/files
cd src && mkdir -p out && python3 validate.py && python3 build_lessons.py && python3 build_pwa.py
cp -r pwa/* .. && cp "out/HSK3 Lessons.pdf" ../HSK3-Lessons.pdf
```
Needs Noto Sans CJK fonts installed for Chinese in the PDF and icons.
`build_lessons.py --app` skips the PDF. Don't cache `index.html` by name in sw.js: Cloudflare redirects it to `/`, which breaks offline opening.
Bumping index.html changes the sw.js version, so installed apps show the "อัปเดต" button.
