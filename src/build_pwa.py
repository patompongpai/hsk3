"""Package the lesson web app as a PWA in pwa/ (static files for GitHub Pages or Cloudflare Pages)."""
import json, hashlib, os, shutil, time
from PIL import Image, ImageDraw, ImageFont

OUT = "pwa"
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(f"{OUT}/icons")

html = open("out/index.html", encoding="utf-8").read()
VERSION = hashlib.sha1(html.encode()).hexdigest()[:8]

HEAD = """<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#0e6b5c">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="HSK 3">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">
"""
UPD = """<div id="upd" style="display:none;position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:20;background:#18231f;color:#fff;border-radius:24px;padding:10px 18px;font-weight:600;box-shadow:0 6px 20px rgba(0,0,0,.3)">มีบทเรียนเวอร์ชันใหม่ <button id="updb" style="margin-left:8px;border:0;border-radius:16px;padding:6px 14px;background:#4fc2a8;color:#08201b;font-weight:700">อัปเดต</button></div>
<script>
if ('serviceWorker' in navigator) {
  addEventListener('load', () => {
    navigator.serviceWorker.register('sw.js').then(reg => {
      const show = w => { document.getElementById('upd').style.display = 'block'; document.getElementById('updb').onclick = () => w.postMessage('skip'); };
      if (reg.waiting && navigator.serviceWorker.controller) show(reg.waiting);
      reg.addEventListener('updatefound', () => { const w = reg.installing; w.addEventListener('statechange', () => { if (w.state === 'installed' && navigator.serviceWorker.controller) show(w); }); });
    }).catch(() => {});
    let done = false;
    navigator.serviceWorker.addEventListener('controllerchange', () => { if (!done) { done = true; location.reload(); } });
  });
}
</script>
"""
# viewport-fit for iOS standalone + safe-area padding on the header
html = html.replace('<meta name="viewport" content="width=device-width, initial-scale=1">',
                    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">' + "\n" + HEAD)
html = html.replace("header{background:var(--gd);color:#fff;padding:22px 0 18px}",
                    "header{background:var(--gd);color:#fff;padding:calc(22px + env(safe-area-inset-top)) 0 18px}")
html = html.replace("</body>", UPD + "</body>")
open(f"{OUT}/index.html", "w", encoding="utf-8").write(html)

manifest = {
    "name": "HSK 3 คำศัพท์ใหม่ · 13 บทเรียน",
    "short_name": "HSK 3",
    "description": "บทเรียนคำศัพท์ HSK 3 ระบบ 3.0 อธิบายภาษาไทย มีบทอ่าน บทสนทนา แบบฝึกหัด และแฟลชการ์ด",
    "lang": "th", "start_url": "./", "scope": "./", "display": "standalone",
    "background_color": "#0e6b5c", "theme_color": "#0e6b5c",
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
        {"src": "icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}
json.dump(manifest, open(f"{OUT}/manifest.webmanifest", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

SW = """// HSK 3 lessons service worker — version __V__
const CACHE = 'hsk3-__V__';
const SHELL = ['./', 'index.html', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL))); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE && k !== 'hsk3-fonts').map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('message', e => { if (e.data === 'skip') self.skipWaiting(); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET') return;
  if (u.hostname === 'fonts.googleapis.com' || u.hostname === 'fonts.gstatic.com') {
    e.respondWith(caches.open('hsk3-fonts').then(c => c.match(e.request).then(hit => hit || fetch(e.request).then(r => { c.put(e.request, r.clone()); return r; }).catch(() => hit))));
    return;
  }
  if (u.origin !== location.origin) return;
  // page: network first (to pick up new lessons), fall back to cache offline
  if (e.request.mode === 'navigate') {
    e.respondWith(fetch(e.request).then(r => { const cp = r.clone(); caches.open(CACHE).then(c => c.put('index.html', cp)); return r; }).catch(() => caches.match('index.html')));
    return;
  }
  e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request)));
});
""".replace("__V__", VERSION)
open(f"{OUT}/sw.js", "w", encoding="utf-8").write(SW)

# icons
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
if not os.path.exists(FONT):
    import glob
    FONT = (glob.glob("/usr/share/fonts/**/NotoSansCJK*Bold*", recursive=True) or glob.glob("/usr/share/fonts/**/NotoSansCJK*", recursive=True))[0]


def icon(size, pad_ratio, rounded, path):
    S = size * 4
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if rounded:
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * .22), fill="#0e6b5c")
    else:
        d.rectangle([0, 0, S, S], fill="#0e6b5c")
    inner = S * (1 - 2 * pad_ratio)
    f = ImageFont.truetype(FONT, int(inner * .62), index=2 if FONT.endswith(".ttc") else 0)
    d.text((S / 2, S / 2 - inner * .08), "汉", font=f, fill="white", anchor="mm")
    f2 = ImageFont.truetype(FONT, int(inner * .17), index=2 if FONT.endswith(".ttc") else 0)
    d.text((S / 2, S / 2 + inner * .36), "HSK 3", font=f2, fill="#bfe9df", anchor="mm")
    im.resize((size, size), Image.LANCZOS).save(path)


icon(192, .06, True, f"{OUT}/icons/icon-192.png")
icon(512, .06, True, f"{OUT}/icons/icon-512.png")
icon(512, .16, False, f"{OUT}/icons/maskable-512.png")
icon(180, .06, False, f"{OUT}/icons/apple-touch-icon.png")

README = """# HSK 3 คำศัพท์ใหม่ · 13 บทเรียน (PWA)

แอปบทเรียนคำศัพท์ HSK 3 ระบบ 3.0 อธิบายเป็นภาษาไทย ไฟล์ทั้งหมดเป็นเว็บแบบ static ไม่ต้องมีเซิร์ฟเวอร์

## ไฟล์
- `index.html` แอปทั้งหมด (ข้อมูล 13 บทฝังอยู่ในไฟล์)
- `manifest.webmanifest` ชื่อแอป ไอคอน สี
- `sw.js` service worker ทำให้เปิดออฟไลน์ได้ และอัปเดตเมื่อมีบทใหม่
- `icons/` ไอคอนแอป

## ขึ้นเว็บแบบเดียวกับ medisuem (Cloudflare Pages + GitHub)
1. สร้าง repo ใหม่บน GitHub เช่น `hsk3` แล้วอัปโหลดไฟล์ทั้งหมดในโฟลเดอร์นี้ไว้ที่ระดับบนสุดของ repo
2. Cloudflare → Workers & Pages → Create → Pages → Connect to Git → เลือก repo `hsk3`
3. Framework preset: None · Build command: เว้นว่าง · Build output directory: `/`
4. กด Deploy จะได้ลิงก์ `https://hsk3.pages.dev` ทุกครั้งที่อัปไฟล์ใหม่ขึ้น GitHub เว็บจะอัปเดตเอง

## หรือใช้ GitHub Pages
repo → Settings → Pages → Source: Deploy from a branch → Branch: `main` / `(root)` → Save
จะได้ลิงก์ `https://<ชื่อผู้ใช้>.github.io/hsk3/`

## ติดตั้งเป็นแอป
- iPhone (Safari): เปิดลิงก์ → ปุ่มแชร์ → เพิ่มไปยังหน้าจอโฮม
- Android (Chrome): เปิดลิงก์ → เมนู ⋮ → ติดตั้งแอป (หรือ เพิ่มลงในหน้าจอหลัก)

## อัปเดตบทเรียน
แทนที่ `index.html` และ `sw.js` ด้วยไฟล์ชุดใหม่ แอปที่ติดตั้งไว้จะขึ้นปุ่ม "อัปเดต" ครั้งถัดไปที่เปิดตอนมีเน็ต
ความคืบหน้าแฟลชการ์ดเก็บในเครื่องและไม่หายเมื่ออัปเดต
"""
open(f"{OUT}/README.md", "w", encoding="utf-8").write(README)
print("version", VERSION, os.listdir(OUT))
