/* 방문 측정: 구글 애널리틱스, Microsoft Clarity, 네이버 애널리틱스
   주소 뒤에 ?notrack=1 을 붙여 한 번 열면 그 기기는 측정에서 빠진다(?notrack=0 으로 되돌림). */
(function () {
  try {
    var q = new URLSearchParams(location.search).get('notrack');
    if (q === '1') localStorage.setItem('sd_notrack', '1');
    if (q === '0') localStorage.removeItem('sd_notrack');
    if (localStorage.getItem('sd_notrack') === '1') return;
  } catch (e) {}

  function load(src) {
    var s = document.createElement('script');
    s.async = true; s.src = src;
    document.head.appendChild(s);
    return s;
  }

  // 구글 애널리틱스(GA4)
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { dataLayer.push(arguments); };
  gtag('js', new Date());
  gtag('config', 'G-RZEY153VR2');
  load('https://www.googletagmanager.com/gtag/js?id=G-RZEY153VR2');

  // Microsoft Clarity
  window.clarity = window.clarity || function () { (window.clarity.q = window.clarity.q || []).push(arguments); };
  load('https://www.clarity.ms/tag/zvycj4l7f0');

  // 네이버 애널리틱스
  window.wcs_add = window.wcs_add || {};
  window.wcs_add['wa'] = '374070caa7aec0';
  load('https://wcs.pstatic.net/wcslog.js').onload = function () {
    if (window.wcs) { window.wcs.inflow && window.wcs.inflow('sdlaw.kr'); window.wcs_do(); }
  };

  // 문의 단추 클릭: 전화, 카카오톡, 이메일
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest && ev.target.closest('a[href]');
    if (!a) return;
    var h = a.getAttribute('href') || '';
    var method = /^tel:/i.test(h) ? 'phone' : /pf\.kakao\.com/i.test(h) ? 'kakao' : /^mailto:/i.test(h) ? 'email' : '';
    if (!method) return;
    var page = location.pathname.replace(/^\//, '') || 'index.html';
    gtag('event', 'contact_click', { method: method, page_name: page, link_text: (a.textContent || '').trim().slice(0, 40), transport_type: 'beacon' });
    try { window.clarity('event', 'contact_' + method); } catch (e) {}
  }, true);
})();
