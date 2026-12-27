// Shared by every app page: <script src="../shell.js" data-color="#0e6b5c"></script> as the first thing in <body>.
// Adds the "back to all languages" bar, the install details, offline support, and remembers the last app opened.
(() => {
  const me = document.currentScript, base = new URL('.', me.src).href, color = me.dataset.color || '#223';
  const dir = location.pathname.replace(/\/(index\.html)?$/, '').split('/').pop();
  const head = (tag, attrs) => { const el = document.createElement(tag); for (const k in attrs) el.setAttribute(k, attrs[k]); document.head.append(el); };
  head('link', { rel: 'manifest', href: base + 'manifest.webmanifest' });
  head('link', { rel: 'icon', type: 'image/png', href: base + 'icons/icon-192.png' });
  head('link', { rel: 'apple-touch-icon', href: base + 'icons/apple-touch-icon.png' });
  head('meta', { name: 'theme-color', content: color });
  head('meta', { name: 'mobile-web-app-capable', content: 'yes' });
  head('meta', { name: 'apple-mobile-web-app-capable', content: 'yes' });

  const css = document.createElement('style');
  css.textContent = `#hubbar{background:${color};color:#fff;font:600 15px/1.4 "IBM Plex Sans Thai","Noto Sans Thai",Thonburi,"Leelawadee UI",sans-serif}
#hubbar a{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 16px;color:#fff;text-decoration:none}
#hubbar a:focus-visible{outline:2px solid #fff;outline-offset:-4px}
@media print{#hubbar{display:none}}`;
  document.head.append(css);
  const bar = document.createElement('div');
  bar.id = 'hubbar';
  bar.innerHTML = `<a href="${base}"><span aria-hidden="true">‹</span>ทุกภาษา</a>`;
  document.documentElement.insertBefore(bar, document.body); // outside <body> so each app's own layout is untouched

  const remember = () => { try { localStorage.setItem('lang-last', JSON.stringify({ dir, hash: location.hash })); } catch (e) {} };
  remember();
  addEventListener('hashchange', remember);
  addEventListener('pagehide', remember);
  if ('serviceWorker' in navigator) navigator.serviceWorker.register(base + 'sw.js').catch(() => {});
})();
