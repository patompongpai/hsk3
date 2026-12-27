// The one list of apps on this site. The home page draws its cards from it and sw.js uses it to keep every app offline.
// To add an app: put its page in <dir>/index.html, add an entry here, and commit. Nothing else needs changing.
//   lang      heading it goes under (see LANGS)
//   glyph     the large character on the card; color: card background, dark enough for white text
//   progress  optional: gets the app's own saved data (localStorage[key], parsed) and returns [done, total, unit]
self.LANGS = [['zh', 'ภาษาจีน', '中文'], ['my', 'ภาษาพม่า', 'မြန်မာစာ'], ['en', 'ภาษาอังกฤษ', 'English']];
self.APPS = [
  { dir: 'hsk3', lang: 'zh', title: 'คำศัพท์ HSK 3', sub: '13 บทเรียน และรวมคำศัพท์ 555 คำ', glyph: '汉', color: '#0e6b5c', key: 'hsk3-lessons-v1',
    progress: d => [Object.entries(d.cards || {}).filter(([id]) => id !== 'v').reduce((n, [, c]) => n + Object.values(c).filter(x => x === 'k').length, 0), 253, 'คำที่จำได้'] },
  { dir: 'doctor-chinese', lang: 'zh', title: 'หมอพูดจีน', sub: 'ซักประวัติและตรวจร่างกาย 16 บท', glyph: '医', color: '#a83626', key: 'mor-phut-jeen-v1',
    progress: d => [Object.values(d).filter(l => l && l.done && l.done.length >= 6).length, 16, 'บทที่เรียนจบ'] },
  { dir: 'burmese-101', lang: 'my', title: 'ภาษาพม่า 101', sub: 'เริ่มจากศูนย์ 11 บทสั้น ๆ พร้อมภาพและเกม', glyph: 'က', color: '#1f5fbf', key: 'mm-101',
    progress: d => [Object.keys(d).length, 11, 'บทที่เล่นเกมจบ'] },
  { dir: 'burmese-opd', lang: 'my', title: 'พม่าในห้องตรวจ', sub: 'ประโยคซักประวัติ OPD และไวยากรณ์', glyph: 'ဆ', color: '#a80f4c', key: 'mm-opd' },
  { dir: 'bedside-english', lang: 'en', title: 'Bedside English', sub: 'พูดกับคนไข้ต่างชาติใน OPD และ ER 29 บท', glyph: 'Aa', color: '#8a5a06', key: 'bse-prog',
    progress: d => [Object.values(d).filter(l => l && ['hook', 'scene', 'rp', 'flash', 'quiz'].every(s => l[s])).length, 29, 'บทที่เรียนจบ'] },
];
