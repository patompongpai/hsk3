# HSK 3 คำศัพท์ใหม่ · 13 บทเรียน (PWA)

แอปบทเรียนคำศัพท์ HSK 3 ระบบ 3.0 อธิบายเป็นภาษาไทย ไฟล์ทั้งหมดเป็นเว็บแบบ static ไม่ต้องมีเซิร์ฟเวอร์

## ไฟล์
- `index.html` แอปทั้งหมด: หน้าหลัก รวมคำศัพท์ 555 คำ และ 13 บทเรียน
- `manifest.webmanifest` ชื่อแอป ไอคอน สี
- `sw.js` service worker ทำให้เปิดออฟไลน์ได้ และอัปเดตเมื่อมีบทใหม่
- `icons/` ไอคอนแอป

## ขึ้นเว็บแบบเดียวกับ medisuem (Cloudflare Pages + GitHub)
1. สร้าง repo ใหม่บน GitHub เช่น `hsk3` แล้วอัปโหลดไฟล์ทั้งหมดในโฟลเดอร์นี้ไว้ที่ระดับบนสุดของ repo
2. Cloudflare → Workers & Pages → Create → Pages → Connect to Git → เลือก repo `hsk3`
3. Framework preset: None · Build command: เว้นว่าง · Build output directory: `/`
4. กด Deploy ลิงก์จริง: `https://hsk3-2lf.pages.dev` ทุกครั้งที่อัปไฟล์ใหม่ขึ้น GitHub เว็บจะอัปเดตเอง

## หรือใช้ GitHub Pages
repo → Settings → Pages → Source: Deploy from a branch → Branch: `main` / `(root)` → Save
จะได้ลิงก์ `https://<ชื่อผู้ใช้>.github.io/hsk3/`

## ติดตั้งเป็นแอป
- iPhone (Safari): เปิดลิงก์ → ปุ่มแชร์ → เพิ่มไปยังหน้าจอโฮม
- Android (Chrome): เปิดลิงก์ → เมนู ⋮ → ติดตั้งแอป (หรือ เพิ่มลงในหน้าจอหลัก)

## อัปเดตบทเรียน
แทนที่ `index.html` และ `sw.js` ด้วยไฟล์ชุดใหม่ แอปที่ติดตั้งไว้จะขึ้นปุ่ม "อัปเดต" ครั้งถัดไปที่เปิดตอนมีเน็ต
ความคืบหน้าแฟลชการ์ดเก็บในเครื่องและไม่หายเมื่ออัปเดต
