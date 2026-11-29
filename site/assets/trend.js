// 町ごとの火事の傾向（site/trend.py）の「地図で見る」。押したときだけ Leaflet と地図タイルを読み込む（ページを重くしない）
// 点は1町に1つ（町の代表点）。件数の区分（1〜3）だけを持ち、1件ずつの火事の位置は持たない
(function () {
  var btn = document.querySelector('[data-trend-map]');
  if (!btn) return;
  var wrap = btn.parentNode;
  var box = wrap.querySelector('[data-trend-box]');
  var note = wrap.querySelector('.tr-map-note');
  var COLORS = { 1: '#ee9f8c', 2: '#d9573c', 3: '#a32a14' };
  var LABEL = { 1: '2〜3件', 2: '4〜9件', 3: '10件以上' };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function css(href) { var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = href; document.head.appendChild(l); }
  function script(src) { return new Promise(function (ok, ng) { var s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = ng; document.head.appendChild(s); }); }
  btn.addEventListener('click', function () {
    btn.disabled = true;
    var pts = [];
    try { pts = JSON.parse(wrap.querySelector('[data-trend-pts]').textContent); } catch (e) {}
    box.hidden = false; note.hidden = false;
    box.innerHTML = '<p class="muted small">地図を読み込んでいます…</p>';
    css('assets/vendor/leaflet.css');
    (window.L ? Promise.resolve() : script('assets/vendor/leaflet.js')).then(function () {
      box.innerHTML = '';
      var map = L.map(box, { scrollWheelZoom: false, zoomSnap: 0.5 });
      L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png', {
        maxZoom: 16, minZoom: 5, attribution: '<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank" rel="noopener">国土地理院</a>'
      }).addTo(map);
      map.attributionControl.setPrefix('<a href="https://leafletjs.com" target="_blank" rel="noopener">Leaflet</a>');
      var b = [];
      pts.forEach(function (p) {
        var lv = p[3];
        L.circleMarker([p[0], p[1]], { radius: 5 + lv * 3, color: '#ffffff', weight: 1, fillColor: COLORS[lv], fillOpacity: 0.85 })
          .bindPopup('<b>' + esc(p[2]) + '</b><br><span class="small">直近1年：' + LABEL[lv] + '</span><br><a href="' + esc(p[4]) + '">この町のページへ</a>')
          .addTo(map);
        b.push([p[0], p[1]]);
      });
      if (b.length === 1) map.setView(b[0], 14); else map.fitBounds(b, { padding: [24, 24], maxZoom: 14 });
      btn.hidden = true;
    }, function () { box.innerHTML = '<p class="muted small">地図を読み込めませんでした。上の一覧をご覧ください。</p>'; btn.disabled = false; });
  });
})();
