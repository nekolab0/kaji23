// 町ごとの火事の傾向（site/trend.py）の地図。ページを開いたら表示する。
// Leaflet と地図タイルは、地図が画面に近づいたときに読み込む（ページの最初の表示を重くしない）
// 点は1町に1つ（町の代表点）。件数の区分（1〜3）だけを持ち、1件ずつの火事の位置は持たない
(function () {
  var box = document.querySelector('[data-trend-box]');
  if (!box) return;
  var fig = box.parentNode;
  var COLORS = { 1: '#ee9f8c', 2: '#d9573c', 3: '#a32a14' };
  var LABEL = { 1: '2〜3件', 2: '4〜9件', 3: '10件以上' };
  var started = false;
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function css(href) { var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = href; document.head.appendChild(l); }
  function script(src) { return new Promise(function (ok, ng) { var s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = ng; document.head.appendChild(s); }); }
  function start() {
    if (started) return; started = true;
    var pts = [];
    try { pts = JSON.parse(fig.querySelector('[data-trend-pts]').textContent); } catch (e) {}
    css('assets/vendor/leaflet.css');
    (window.L ? Promise.resolve() : script('assets/vendor/leaflet.js')).then(function () {
      box.innerHTML = '';
      var map = L.map(box, { scrollWheelZoom: false, zoomSnap: 0.5 });
      L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png', {
        maxZoom: 16, minZoom: 5, attribution: '<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank" rel="noopener">国土地理院</a>'
      }).addTo(map);
      map.attributionControl.setPrefix('<a href="https://leafletjs.com" target="_blank" rel="noopener">Leaflet</a>');
      var b = [];
      // 小さい区分から置き、件数の多い町の丸が上に来るようにする
      pts.slice().sort(function (a, c) { return a[3] - c[3]; }).forEach(function (p) {
        var lv = p[3];
        L.circleMarker([p[0], p[1]], { radius: 5 + lv * 3, color: '#ffffff', weight: 1, fillColor: COLORS[lv], fillOpacity: 0.85 })
          .bindTooltip(esc(p[2]), { direction: 'top' })
          .bindPopup('<b>' + esc(p[2]) + '</b><br><span class="small">直近1年：' + LABEL[lv] + '</span><br><a href="' + esc(p[4]) + '">この町のページへ</a>')
          .addTo(map);
        b.push([p[0], p[1]]);
      });
      if (b.length === 1) map.setView(b[0], 14); else map.fitBounds(b, { padding: [24, 24], maxZoom: 14 });
    }, function () { box.innerHTML = '<p class="muted small">地図を読み込めませんでした。下の一覧をご覧ください。</p>'; });
  }
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { io.disconnect(); start(); } }, { rootMargin: '600px 0px' });
    io.observe(box);
  } else start();
})();
