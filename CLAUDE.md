# hsk3 — HSK 3 (3.0) vocabulary lessons PWA

Static site served from the repo root (Cloudflare Pages project, live at https://hsk3-2lf.pages.dev, auto-deploys on push to main; no build step). Lessons are explained in Thai for Pai (GP, Thai), HSK 3–4 level, with clinical (问诊) context.

## Layout
- `index.html`, `sw.js`, `manifest.webmanifest`, `icons/` — the deployed PWA (generated, don't hand-edit index.html).
- `HSK3-Lessons.pdf` — printable lessons (generated).
- `src/lessons/lessonNN.json` — lesson source: words (w, py, pos, th, col, ex), reading, notes, dialogue, exercises.
- `src/py.py` — pinyin helper (pypinyin + 一/不 sandhi + polyphone fixes). Add rules here when pinyin is wrong.
- `src/app_template.html` — web app template (`__DATA__` placeholder).
- `src/build_lessons.py` — builds `out/lessons_data.json`, the PDF and `out/index.html`.
- `src/build_pwa.py` — wraps `out/index.html` into `pwa/` (manifest, sw.js with content-hash version, icons).
- `src/validate.py` — checks every word appears in its reading, no duplicate words across lessons, exercise answers consistent.

## Rebuild
```
pip install weasyprint pypinyin pillow
npm pack @fontsource/sarabun && tar xzf fontsource-sarabun-*.tgz   # set F path in build_lessons.py to package/files
cd src && mkdir -p out && python3 validate.py && python3 build_lessons.py && python3 build_pwa.py
cp -r pwa/* .. && cp "out/HSK3 Lessons.pdf" ../HSK3-Lessons.pdf
```
Needs Noto Sans CJK fonts installed for Chinese in the PDF and icons.
Bumping index.html changes the sw.js version, so installed apps show the "อัปเดต" button.
