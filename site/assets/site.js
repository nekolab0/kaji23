// 火事速: 町名検索・現在地・いまの火事・目撃報告（全国）・口コミ・火事のページ・共有
(function () {
  'use strict';
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };
  var meta = $('meta[name="kaji23-api"]');
  var API = meta && meta.content ? meta.content.replace(/\/$/, '') : '';
  // SNS の投稿（utm つきのリンク）から来た回数を数える（docs/growth.md の C5）。fire.html は受付サーバーが数えるので送らない。
  // 同じタブで開き直したときは数えない。送るのはページのパス・流入元・種類だけ
  (function () {
    try {
      var q = new URLSearchParams(location.search), src = q.get('utm_source');
      if (!API || !src || location.pathname === '/fire.html' || !navigator.sendBeacon) return;
      var key = 'kv:' + location.pathname + ':' + src;
      if (sessionStorage.getItem(key)) return;
      sessionStorage.setItem(key, '1');
      navigator.sendBeacon(API + '/api/visit?p=' + encodeURIComponent(location.pathname) + '&utm_source=' + encodeURIComponent(src) + '&utm_campaign=' + encodeURIComponent(q.get('utm_campaign') || ''));
    } catch (e) {}
  })();
  var FLAGGED = {};   // このページで通報した口コミ（id → true）
  var KIND = { siren: 'サイレン', smoke: '煙・におい', fire: '火' };
  var AREAS = window.KAJI_AREAS || { prefs: {}, codes: {} };   // 全国の都道府県・市区町村（assets/areas.js）
  var TOKYO23 = (AREAS.prefs['東京都'] || []).slice(0, 23);
  var KNUM = { 一: 1, 二: 2, 三: 3, 四: 4, 五: 5, 六: 6, 七: 7, 八: 8, 九: 9, 十: 10 };

  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) { if (attrs[k] != null) e.setAttribute(k, attrs[k]); });
    if (text != null) e.textContent = text;
    return e;
  }
  function z2h(s) { return String(s || '').replace(/[０-９]/g, function (c) { return String.fromCharCode(c.charCodeAt(0) - 0xFEE0); }); }
  function cleanTown(t) {
    var s = z2h(String(t || '').trim()).replace(/\s/g, '');
    s = s.replace(/([一二三四五六七八九十]+)丁目/, function (_, k) { return (k.length === 1 ? KNUM[k] : k === '十' ? 10 : (k[0] === '十' ? 10 + KNUM[k[1]] : k)) + '丁目'; });
    s = s.replace(/(\d+丁目).*$/, '$1').replace(/(\d{1,2})(?=条|線|軒)/g, function (_, d) { return kanjiNum(+d); }).replace(/\d+(番地?|号|-|－|ー).*$/, '');
    return s.slice(0, 20);
  }
  function kanjiNum(n) { var K = ['', '一', '二', '三', '四', '五', '六', '七', '八', '九']; return n <= 0 || n > 99 ? String(n) : (n >= 20 ? K[Math.floor(n / 10)] : '') + (n >= 10 ? '十' : '') + K[n % 10]; }
  function baseTown(t) { return cleanTown(t).replace(/\d+丁目$/, '').replace(/\d+$/, ''); }
  function ago(iso) {
    var m = Math.round((Date.now() - Date.parse(iso)) / 60000);
    if (m < 1) return 'たった今'; if (m < 60) return m + '分前';
    var h = Math.floor(m / 60); if (h < 24) return h + '時間前';
    return Math.floor(h / 24) + '日前';
  }
  function hm(iso) { var t = new Date(iso); return (t.getMonth() + 1) + '/' + t.getDate() + ' ' + t.getHours() + ':' + ('0' + t.getMinutes()).slice(-2); }
  function getJSON(path) {
    return fetch(API + path).then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || '読み込めませんでした'); return j; }); });
  }
  function postJSON(path, body) {
    return fetch(API + path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) throw new Error(j.error || '送信できませんでした'); return j; }); });
  }
  function msg(e) { return (e && e.message && /[ぁ-んァ-ン一-龥]/.test(e.message)) ? e.message : '通信できませんでした。電波の良いところで、もう一度お試しください。'; }
  function readJSON(id) { var n = document.getElementById(id); try { return n ? JSON.parse(n.textContent) : null; } catch (e) { return null; } }
  function placeOf(x) { return x.place || ((x.pref === '東京都' && TOKYO23.indexOf(x.city || x.ward) >= 0 ? '' : (x.pref || '')) + (x.city || x.ward) + (x.town || '')); }
  function countsText(c) { return ['fire', 'smoke', 'siren'].filter(function (k) { return c[k]; }).map(function (k) { return KIND[k] + ' ' + c[k]; }).join('・'); }
  var TOWN_INDEX = readJSON('town-index') || [];
  var TOWN_FILES = AREAS.towns23 || {};             // 23区の町ページ
  var WARD_FILES = AREAS.tokyo23 || {};             // 23区の区ページ
  function townFile(pref, city, town) { return pref === '東京都' && town ? TOWN_FILES[city + '|' + baseTown(town)] : null; }
  function is23(pref, city) { return pref === '東京都' && !!WARD_FILES[city]; }
  function prefHref(p) { return 'p-' + p + '.html'; }
  // 報道された火事は固定ページ（f-<ID>.html）、目撃報告の火事は fire.html?id=
  function fireHref(id) { return /^n-/.test(id) ? 'f-' + id + '.html' : 'fire.html?id=' + encodeURIComponent(id); }
  function cityHref(p, c) { return is23(p, c) ? WARD_FILES[c] + '.html' : 'c-' + p + '-' + c + '.html'; }
  function townHref(p, c, t) {
    var f = townFile(p, c, t); if (f) return f;
    var code = codeOf(p, c); return code ? 'town.html?c=' + code + '&t=' + encodeURIComponent(baseTown(t)) : cityHref(p, c);
  }
  var CODE_OF = {}; Object.keys(AREAS.codes || {}).forEach(function (k) { CODE_OF[AREAS.codes[k][0] + '|' + AREAS.codes[k][1]] = k; });
  function codeOf(p, c) { return CODE_OF[p + '|' + c]; }
  // 外部の .js データ（ファイルのままでも読めるよう script タグで）
  var loaded = {};
  function loadScript(src) {
    if (!loaded[src]) loaded[src] = new Promise(function (ok, ng) { var s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = function () { delete loaded[src]; ng(new Error('読み込めませんでした')); }; document.head.appendChild(s); });
    return loaded[src];
  }
  var shardWait = {}, shardData = {};
  window.__kajiShard = function (i, list) { shardData[i] = list; if (shardWait[i]) shardWait[i](list); };
  function loadShard(i) { return shardData[i] ? Promise.resolve(shardData[i]) : new Promise(function (ok, ng) { shardWait[i] = ok; loadScript('s/' + i + '.js').catch(ng); }); }
  var townsWait = {}, townsData = {};
  window.__kajiTowns = function (code, list) { townsData[code] = list; if (townsWait[code]) townsWait[code](list); };
  function loadTowns(code) { return townsData[code] ? Promise.resolve(townsData[code]) : new Promise(function (ok, ng) { townsWait[code] = ok; loadScript('t/' + code + '.js').catch(ng); }); }
  function loadNews() { return window.KAJI_NEWS ? Promise.resolve(window.KAJI_NEWS) : loadScript('data/news.js').then(function () { return window.KAJI_NEWS || {}; }, function () { return {}; }); }

  // ---------------- 共有ボタン・コピー ----------------
  function copyText(text, btn) {
    var done = function () { var t = btn.textContent; btn.textContent = 'コピーしました'; setTimeout(function () { btn.textContent = t; }, 1600); };
    try { navigator.clipboard.writeText(text).then(done, function () { fallback(text); done(); }); } catch (e) { fallback(text); done(); }
  }
  function fallback(text) {
    var ta = el('textarea'); ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'absolute'; ta.style.left = '-9999px';
    document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch (e) {} document.body.removeChild(ta);
  }
  $$('[data-copy]').forEach(function (b) { b.addEventListener('click', function () { copyText(b.getAttribute('data-copy'), b); }); });
  function shareButtons(box, text, url) {
    box.innerHTML = '';
    var x = el('a', { class: 'btn primary', href: 'https://twitter.com/intent/tweet?text=' + encodeURIComponent(text) + '&url=' + encodeURIComponent(url), target: '_blank', rel: 'noopener' }, 'Xで知らせる');
    var line = el('a', { class: 'btn', href: 'https://line.me/R/msg/text/?' + encodeURIComponent(text + '\n' + url), target: '_blank', rel: 'noopener' }, 'LINEで送る');
    var cp = el('button', { class: 'btn', type: 'button' }, 'リンクをコピー');
    cp.addEventListener('click', function () { copyText(text + ' ' + url, cp); });
    box.appendChild(x); box.appendChild(line); box.appendChild(cp);
    if (navigator.share) {
      var sh = el('button', { class: 'btn', type: 'button' }, 'その他で共有');
      sh.addEventListener('click', function () { navigator.share({ title: document.title, text: text, url: url }).catch(function () {}); });
      box.appendChild(sh);
    }
  }

  // ---------------- 表の並べ替え ----------------
  $$('table[data-sortable]').forEach(function (table) {
    var ths = table.querySelectorAll('thead th');
    Array.prototype.forEach.call(ths, function (th, idx) {
      var b = th.querySelector('button'); if (!b) return;
      b.addEventListener('click', function () {
        var dir = th.getAttribute('aria-sort') === 'descending' ? 'ascending' : 'descending';
        Array.prototype.forEach.call(ths, function (o) { o.removeAttribute('aria-sort'); });
        th.setAttribute('aria-sort', dir);
        var type = th.getAttribute('data-sort');
        var rows = Array.prototype.slice.call(table.tBodies[0].rows);
        rows.sort(function (a, b) {
          var x = a.cells[idx].getAttribute('data-v'), y = b.cells[idx].getAttribute('data-v');
          if (type === 'num') {
            var xn = x === '' ? null : Number(x), yn = y === '' ? null : Number(y);
            if (xn === null && yn === null) return 0; if (xn === null) return 1; if (yn === null) return -1;
            return dir === 'descending' ? yn - xn : xn - yn;
          }
          return dir === 'descending' ? String(y).localeCompare(String(x), 'ja') : String(x).localeCompare(String(y), 'ja');
        });
        rows.forEach(function (r) { table.tBodies[0].appendChild(r); });
      });
    });
  });

  // ---------------- 現在地 → 区・町（国土地理院の逆ジオコーダ） ----------------
  function locate() {
    return new Promise(function (resolve, reject) {
      if (!navigator.geolocation) return reject(new Error('この端末では現在地を使えません'));
      navigator.geolocation.getCurrentPosition(function (p) {
        fetch('https://mreversegeocoder.gsi.go.jp/reverse-geocoder/LonLatToAddress?lat=' + p.coords.latitude + '&lon=' + p.coords.longitude)
          .then(function (r) { return r.json(); })
          .then(function (j) {
            var r = j && j.results; var a = r && AREAS.codes[String(r.muniCd).slice(0, 5)];
            if (!a) return reject(new Error('現在地の市区町村がわかりませんでした'));
            var town = cleanTown(r.lv01Nm || '');
            resolve({ pref: a[0], city: a[1], town: town, base: baseTown(town) });
          }, function () { reject(new Error('現在地の町名を調べられませんでした')); });
      }, function () { reject(new Error('現在地を使う許可がありませんでした')); }, { timeout: 10000, maximumAge: 300000 });
    });
  }

  // ---------------- 町名検索 ----------------
  function norm(s) {
    return z2h(s).replace(/[ァ-ン]/g, function (c) { return String.fromCharCode(c.charCodeAt(0) - 0x60); })
      .replace(/[\s　]/g, '').replace(/ヶ|ケ|が/g, 'け').replace(/[0-9一二三四五六七八九十]+丁目.*$/, '').replace(/[0-9]+$/, '').toLowerCase();
  }
  $$('[data-search]').forEach(function (box) {
    var input = $('input[type=search]', box), out = $('.q-results', box), count = box.querySelector('[id$="-count"]');
    TOWN_INDEX.forEach(function (t) { t._k = norm(t.t); t._w = norm(t.w); });
    function render() {
      var q = norm(input.value); out.innerHTML = '';
      if (!q) { count.textContent = '町名を入れると候補が出ます。'; return []; }
      var hit = TOWN_INDEX.filter(function (t) { return t._k.indexOf(q) >= 0 || (q.length >= 2 && t._w.indexOf(q) === 0); });
      hit.sort(function (a, b) { return (b._k.indexOf(q) === 0) - (a._k.indexOf(q) === 0) || a._k.length - b._k.length; });
      hit = hit.slice(0, 40);
      count.textContent = hit.length ? hit.length + '件' + (hit.length === 40 ? '（上位40件）' : '') : '見つかりませんでした。丁目や番地を除いた町名で試してください。';
      hit.forEach(function (t) {
        var a = el('a', { class: 'result', href: t.f }); a.appendChild(el('b', null, t.t)); a.appendChild(el('span', { class: 'small muted' }, t.w));
        out.appendChild(a);
      });
      return hit;
    }
    input.addEventListener('input', render);
    input.addEventListener('keydown', function (e) { if (e.key === 'Enter') { var h = render(); if (h.length) location.href = h[0].f; } });
    try { var p = new URLSearchParams(location.search).get('q'); if (p) input.value = p; } catch (e) {}
    render();
    var geo = $('.geo-go', box);
    if (geo) {
      if (!navigator.geolocation) geo.hidden = true;
      geo.addEventListener('click', function () {
        count.textContent = '現在地を調べています…';
        locate().then(function (r) {
          var f = townFile(r.pref, r.city, r.base);
          if (f) { count.textContent = r.city + r.town + 'のページを開きます'; location.href = f; return; }
          if (r.pref === '東京都' && TOKYO23.indexOf(r.city) >= 0) { input.value = r.base || r.city; render(); count.textContent = r.city + (r.town || '') + '付近：候補から選んでください'; return; }
          // 23区の外: 町のページはまだないので、投稿欄に場所を入れる
          var panel = $('[data-post]'); if (panel && panel._setArea) { panel._setArea(r.pref, r.city, r.town); panel.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
          count.textContent = r.pref + r.city + (r.town || '') + '付近です。町ごとのページは東京23区から順に作っています。下の欄から報告・口コミを送れます。';
        }, function (e) { count.textContent = msg(e); });
      });
    }
  });

  // ---------------- いまの火事 ----------------
  var liveBoxes = [], tiles = [];
  // いまの火事のカード：左に「いつ」（時刻を大きく・何分前）、右に「どこ」（都道府県は小さく、市区町村・町を大きく）
  function fireCard(x) {
    var age = Date.now() - Date.parse(x.last), calm = age > 90 * 60000;
    var li = el('li', { class: 'fire-card' + (calm ? ' calm' : '') });
    var t = new Date(x.last), today = new Date().toDateString() === t.toDateString();
    var tm = el('div', { class: 'fc-time' });
    if (!today) tm.appendChild(el('span', { class: 'fc-day' }, (t.getMonth() + 1) + '/' + t.getDate()));
    tm.appendChild(el('b', null, t.getHours() + ':' + ('0' + t.getMinutes()).slice(-2)));
    tm.appendChild(el('span', { class: 'fc-ago' }, ago(x.last)));
    li.appendChild(tm);
    var body = el('div', { class: 'fc-body' });
    var a = el('a', { class: 'place', href: fireHref(x.id) });
    var pf = x.pref || '東京都', pl = x.place || ((x.city || x.ward) + (x.town || ''));
    if (pl.indexOf(pf) === 0) pl = pl.slice(pf.length);   // 受付サーバーの place は都道府県から始まる
    a.appendChild(el('span', { class: 'fc-pref' }, pf));
    a.appendChild(el('b', null, pl + '付近'));
    body.appendChild(a);
    var row = el('div', { class: 'row' });
    if (x.official) row.appendChild(el('span', { class: 'tag off' }, '消防の発表・' + (x.official.kind || '火災')));
    if (x.counts.total) row.appendChild(el('span', { class: 'tag warn' }, '報告 ' + x.counts.total + '件'));
    var ct = countsText(x.counts); if (ct) row.appendChild(el('span', { class: 'small muted' }, ct));
    if (x.comments) row.appendChild(el('span', { class: 'tag' }, '口コミ ' + x.comments));
    if (calm) row.appendChild(el('span', { class: 'small muted' }, '落ち着いている可能性'));
    body.appendChild(row);
    if (x.latest && x.latest[0]) body.appendChild(el('p', { class: 'quote' }, '「' + x.latest[0].body + '」'));
    li.appendChild(body);
    return li;
  }
  // 件数が多いときは最初の数件だけ出し、残りはボタンで開く（ページが縦に長くなりすぎないように）
  var LIVE_FIRST = 6;
  function fireList(box, list) {
    var ul = el('ul', { class: 'fires' });
    list.forEach(function (x, i) { var li = fireCard(x); if (i >= LIVE_FIRST) li.className += ' more'; ul.appendChild(li); });
    box.appendChild(ul);
    if (list.length > LIVE_FIRST) {
      var b = el('button', { type: 'button', class: 'fires-more', 'aria-expanded': 'false' }, '残り' + (list.length - LIVE_FIRST) + '件を表示');
      b.addEventListener('click', function () {
        var open = ul.classList.toggle('open'); b.setAttribute('aria-expanded', String(open));
        b.textContent = open ? '閉じる' : '残り' + (list.length - LIVE_FIRST) + '件を表示';
        if (!open) box.scrollIntoView({ block: 'nearest' });
      });
      box.appendChild(b);
    }
  }
  // 長い一覧（報道された火事など）は最初の数件だけ出し、残りはボタンで開く
  function initCollapse() {
    $$('[data-collapse]').forEach(function (ul) {
      var n = +ul.getAttribute('data-collapse'), items = ul.children;
      if (items.length <= n + 1) return;
      for (var i = n; i < items.length; i++) items[i].classList.add('more');
      var rest = items.length - n;
      var b = el('button', { type: 'button', class: 'fires-more', 'aria-expanded': 'false' }, '残り' + rest + '件を表示');
      b.addEventListener('click', function () {
        var open = ul.classList.toggle('open'); b.setAttribute('aria-expanded', String(open));
        b.textContent = open ? '閉じる' : '残り' + rest + '件を表示';
      });
      ul.parentNode.insertBefore(b, ul.nextSibling);
    });
  }
  function loadLive() {
    liveBoxes = $$('[data-live]'); tiles = $$('[data-ward-tile]');
    if (!liveBoxes.length && !tiles.length) return;
    if (!API) { liveBoxes.forEach(function (b) { b.innerHTML = ''; b.appendChild(el('p', { class: 'muted small' }, '目撃報告の受付を準備中です。')); }); return; }
    getJSON('/api/live?hours=24').then(function (j) {
      liveBoxes.forEach(function (box) {
        var pf = box.getAttribute('data-pref'), w = box.getAttribute('data-city'), t = box.getAttribute('data-town');
        var list = j.incidents.filter(function (x) { return (!pf || (x.pref || '東京都') === pf) && (!w || x.ward === w) && (!t || (x.town && baseTown(x.town) === t)); });
        box.innerHTML = '';
        if (!list.length) { box.appendChild(el('p', { class: 'muted live-empty' }, box.getAttribute('data-empty'))); }
        else fireList(box, list);
      });
      tiles.forEach(function (tile) {
        var n = j.incidents.filter(function (x) { return (x.pref || '東京都') === '東京都' && x.ward === tile.getAttribute('data-ward-tile'); }).reduce(function (a, x) { return a + x.counts.total; }, 0);
        $('.tile-n', tile).textContent = n ? '報告' + n : '';
        tile.className = tile.className.replace(/\bh[x1-4]\b/, n ? (n >= 10 ? 'h4' : n >= 5 ? 'h3' : n >= 2 ? 'h2' : 'h1') : 'hx');
      });
      $$('.live-updated').forEach(function (u) { u.textContent = hm(j.generatedAt) + ' 更新'; });
    }).catch(function () {
      liveBoxes.forEach(function (b) { b.innerHTML = ''; b.appendChild(el('p', { class: 'muted small' }, 'いまの報告を読み込めませんでした。少し待ってから再読み込みしてください。')); });
    });
  }
  initCollapse();
  loadLive(); if ($$('[data-live]').length || $$('[data-ward-tile]').length) setInterval(loadLive, 60000);

  // ---------------- 投稿欄（全国）: 場所＋「ボタンで報告」／「口コミを書く」 ----------------
  function fillCities(sel, pref, city) {
    sel.innerHTML = '';
    sel.appendChild(el('option', { value: '' }, pref ? '市区町村を選ぶ' : '先に都道府県を選ぶ'));
    (AREAS.prefs[pref] || []).forEach(function (c) { var o = el('option', null, c); if (c === city) o.selected = true; sel.appendChild(o); });
    sel.disabled = !pref;
  }
  function initPanel(box) {
    var inc = box.getAttribute('data-inc');
    var prefSel = $('[name=pref]', box), citySel = $('[name=city]', box), townIn = $('[name=town]', box);
    var status = $('.post-status', box), quick = $('form.quick', box), text = $('form.text', box);
    var say = function (t, link) { status.innerHTML = ''; status.appendChild(document.createTextNode(t)); if (link) { status.appendChild(document.createTextNode(' ')); status.appendChild(link); } };
    if (!API) { quick.hidden = true; text.hidden = true; var tb = $('.tabs', box); if (tb) tb.hidden = true; var ar = $('.area', box); if (ar) ar.hidden = true;
      say('目撃報告の受付を準備中です。いま出動中の災害は、東京消防庁の災害情報案内（03-3212-2119）で確かめられます。'); return; }
    if (prefSel) {
      fillCities(citySel, prefSel.value, box.getAttribute('data-city'));
      prefSel.addEventListener('change', function () { fillCities(citySel, prefSel.value, ''); });
    }
    box._setArea = function (pref, city, town) {
      if (!prefSel) return; prefSel.value = pref; fillCities(citySel, pref, city); if (townIn) townIn.value = town || '';
    };
    // タブ
    var tabs = $$('[role=tab]', box);
    var show = function (name) {
      tabs.forEach(function (t) { var on = t.getAttribute('data-tab') === name; t.setAttribute('aria-selected', on ? 'true' : 'false'); t.tabIndex = on ? 0 : -1; });
      quick.hidden = name !== 'quick'; text.hidden = name !== 'text'; say('');
    };
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { show(t.getAttribute('data-tab')); });
      t.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { var n = tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length]; n.focus(); n.click(); } });
    });
    // 現在地
    var geo = $('.geo-fill', box);
    if (geo && navigator.geolocation && prefSel) {
      geo.hidden = false;
      geo.addEventListener('click', function () {
        say('現在地を調べています…');
        locate().then(function (r) { box._setArea(r.pref, r.city, r.town); say(r.pref + r.city + (r.town || '') + 'を入れました。'); }, function (e) { say(msg(e)); });
      });
    }
    var area = function () {
      if (inc) return { pref: box.getAttribute('data-pref'), city: box.getAttribute('data-city'), town: box.getAttribute('data-town') || '' };
      var pref = prefSel.value, city = citySel.value;
      if (!pref) { say('都道府県を選んでください。'); return null; }
      if (!city) { say('市区町村を選んでください。'); return null; }
      var town = cleanTown(townIn.value);
      if (town && !/^[぀-ヿ㐀-鿿0-9・ー々ヶ]+$/.test(town)) { say('町名は漢字・かなで入れてください（番地は不要です）。'); return null; }
      return { pref: pref, city: city, town: town };
    };
    var busy = function (f, b) { $$('button', f).forEach(function (x) { x.disabled = b; }); };
    var fireLink = function (id) { return el('a', { href: 'fire.html?id=' + encodeURIComponent(id) }, 'この火事のページを見る・近所に知らせる →'); };
    quick.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var a = area(); if (!a) return;
      var kind = (ev.submitter && ev.submitter.value) || 'siren';
      busy(quick, true); say('送信しています…');
      var rec = { pref: a.pref, city: a.city, kind: kind }; if (a.town) rec.town = a.town;
      postJSON('/api/report', rec).then(function (j) {
        say('報告しました。ありがとうございます。' + (kind === 'fire' ? '火が見える場合は119番への通報もお願いします。' : ''), inc ? null : fireLink(j.incident));
        document.dispatchEvent(new CustomEvent('kaji:posted', { detail: j })); loadLive();
      }, function (e) { say(msg(e)); }).then(function () { busy(quick, false); });
    });
    text.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var a = area(); if (!a) return;
      var ta = $('textarea', text), body = ta.value.trim();
      if (body.length < 2) { say('口コミを入力してください。'); return; }
      busy(text, true); say('送信しています…');
      var rec = { pref: a.pref, city: a.city, body: body }; if (a.town) rec.town = a.town; if (inc) rec.inc = inc;
      postJSON('/api/comment', rec).then(function (j) {
        ta.value = '';
        var link = null;
        if (!inc && j.inc) link = fireLink(j.inc);
        else if (!inc) { var f = townFile(a.pref, a.city, a.town); if (f) link = el('a', { href: f + '#board' }, a.city + baseTown(a.town) + 'の口コミを見る →'); }
        say('口コミを投稿しました。' + (!inc && j.inc ? 'いま報告が上がっている火事のページにも表示されます。' : ''), link);
        document.dispatchEvent(new CustomEvent('kaji:posted', { detail: j }));
      }, function (e) { say(msg(e)); }).then(function () { busy(text, false); });
    });
  }
  $$('[data-post]').forEach(initPanel);

  // ---------------- 口コミの一覧 ----------------
  function initComments(box) {
    var pref = box.getAttribute('data-pref') || '東京都', city = box.getAttribute('data-city'), town = box.getAttribute('data-town'), inc = box.getAttribute('data-inc');
    var list = $('.com-list', box);
    if (!API) { list.innerHTML = ''; list.appendChild(el('li', { class: 'muted small' }, '口コミの受付を準備中です。')); return; }
    function render(items) {
      list.innerHTML = '';
      if (!items.length) { list.appendChild(el('li', { class: 'muted small com-empty' }, 'まだ口コミはありません。気づいたことがあれば、「口コミを書く」から最初の口コミを書いてください。')); return; }
      items.forEach(function (c) {
        var li = el('li', { class: 'com' });
        var head = el('div', { class: 'com-head small muted' });
        head.appendChild(el('span', null, hm(c.at) + '（' + ago(c.at) + '）' + (!inc && c.town && c.town !== town ? '　' + c.town : '')));
        if (!inc && c.inc && !/^n-/.test(c.inc)) head.appendChild(el('a', { href: 'fire.html?id=' + encodeURIComponent(c.inc) }, 'この火事のページ'));
        // 通報済みの口コミは、一覧を読み直しても「通報しました」のままにする（読み直しでボタンが作り直されるため）
        var flag = el('button', { type: 'button', class: 'flag', 'data-cid': String(c.id) }, FLAGGED[c.id] ? '通報しました' : '通報');
        if (FLAGGED[c.id]) flag.disabled = true;
        flag.addEventListener('click', function () {
          flag.disabled = true; FLAGGED[c.id] = 'sending';
          postJSON('/api/flag', { id: c.id }).then(function () { FLAGGED[c.id] = true; var b = $$('.flag').filter(function (x) { return x.getAttribute('data-cid') === String(c.id); }); (b.length ? b : [flag]).forEach(function (x) { x.textContent = '通報しました'; x.disabled = true; }); }, function () { delete FLAGGED[c.id]; flag.disabled = false; flag.textContent = '通報できませんでした'; });
        });
        head.appendChild(flag);
        li.appendChild(head); li.appendChild(el('p', null, c.body));
        list.appendChild(li);
      });
    }
    function load() {
      var p = inc ? getJSON('/api/incident?id=' + encodeURIComponent(inc) + '&soft=1').then(function (j) { return (j.comments || []).slice().reverse(); })
                  : getJSON('/api/town?pref=' + encodeURIComponent(pref) + '&city=' + encodeURIComponent(city) + '&town=' + encodeURIComponent(town || '')).then(function (j) { return j.comments; });
      return p.then(render, function () { list.innerHTML = ''; list.appendChild(el('li', { class: 'muted small' }, '口コミを読み込めませんでした。')); });
    }
    load();
    document.addEventListener('kaji:posted', function () { setTimeout(load, 200); });
    box._reload = load;
  }
  $$('[data-comments]').forEach(initComments);

  // ---------------- X の投稿（口コミ・未確認）: 受付サーバーが町名で見つけた投稿を、X の公式の埋め込みで表示 ----------------
  var xLoaded = false;
  function showSNS(anchor, posts) {
    if (!posts || !posts.length || !anchor) return;
    var old = anchor.parentNode.querySelector('.sns-posts');
    if (old && old.getAttribute('data-ids') === posts.map(function (p) { return p.id; }).join()) return;   // 変わっていなければ描き直さない
    if (old) old.remove();
    var box = el('div', { class: 'sns-posts', 'data-ids': posts.map(function (p) { return p.id; }).join() });
    box.appendChild(el('h3', { class: 'sns-h' }, 'Xの投稿（' + posts.length + '件・口コミ・未確認）'));
    box.appendChild(el('p', { class: 'small muted' }, '町名と「火事・煙・サイレン」などの言葉で自動で見つけた投稿です。内容は確かめていません。別の場所や過去の話のこともあります。'));
    posts.slice(0, 6).forEach(function (p) {
      var bq = el('blockquote', { class: 'twitter-tweet', 'data-dnt': 'true', 'data-conversation': 'none', 'data-lang': 'ja' });
      bq.appendChild(el('a', { href: 'https://x.com/i/status/' + encodeURIComponent(p.id), target: '_blank', rel: 'noopener' }, 'X の投稿を開く（' + hm(p.at) + '）'));
      box.appendChild(bq);
    });
    anchor.parentNode.insertBefore(box, anchor.nextSibling);
    if (!xLoaded) { xLoaded = true; var sc = document.createElement('script'); sc.async = true; sc.src = 'https://platform.twitter.com/widgets.js'; sc.charset = 'utf-8'; document.body.appendChild(sc); }
    else if (window.twttr && twttr.widgets) twttr.widgets.load(box);
  }
  function loadTownSNS(anchor, pref, city, town, since) {
    if (!API || !town) return;
    getJSON('/api/town?pref=' + encodeURIComponent(pref) + '&city=' + encodeURIComponent(city) + '&town=' + encodeURIComponent(town) + (since ? '&since=' + encodeURIComponent(since) : ''))
      .then(function (j) { showSNS(anchor, j.sns); }, function () {});
  }

  // ---------------- 全国の検索（都道府県・市区町村・町名を1つの欄で。kaji.news と同じ使い方） ----------------
  function kn(s) { return String(s || '').replace(/ヶ|ｹ/g, 'ケ').replace(/\s|　/g, ''); }
  function hira(s) { return String(s || '').replace(/[ァ-ン]/g, function (c) { return String.fromCharCode(c.charCodeAt(0) - 0x60); }); }
  function shardOf(a, b) { return (a.charCodeAt(0) * 31 + b.charCodeAt(0)) % 512; }
  var liveCounts = null;
  function countOf(key) { return ((AREAS.counts || {})[key] || 0) + ((liveCounts || {})[key] || 0); }
  function sumLive(prefix) { var n = 0; Object.keys(liveCounts || {}).forEach(function (k) { if (k === prefix || k.indexOf(prefix + '|') === 0) n += liveCounts[k]; }); return n; }
  function prefCount(p) { return ((AREAS.counts || {})[p] || 0) + sumLive(p); }
  function cityCount(p, c) { return ((AREAS.counts || {})[p + '|' + c] || 0) + sumLive(p + '|' + c); }
  function townCount(p, c, t) { return ((AREAS.counts || {})[p + '|' + c + '|' + t] || 0) + ((liveCounts || {})[p + '|' + c + '|' + t] || 0); }
  function getLiveCounts() {
    if (liveCounts || !API) return Promise.resolve();
    return getJSON('/api/counts').then(function (j) { liveCounts = j.counts || {}; }, function () { liveCounts = {}; });
  }
  function searchAll(q0, scopePref) {
    var q = kn(q0), qh = hira(q), out = [];
    if (!q) return Promise.resolve(out);
    var prefs = Object.keys(AREAS.prefs || {});
    var qPref = prefs.filter(function (p) { return q.indexOf(p) === 0; })[0];        // 「神奈川県横浜市…」のように都道府県から書いたとき
    var qRest = qPref ? q.slice(qPref.length) : q;
    prefs.forEach(function (p) {
      if (scopePref && p !== scopePref) return;
      var short = p === '北海道' ? p : p.replace(/[都府県]$/, '');
      if (!qRest || p.indexOf(q) >= 0 || (q.length >= 2 && short.indexOf(q) === 0) || (AREAS.pkana[p] || '').indexOf(qh) === 0 && qh.length >= 2)
        if (!qPref || qPref === p) out.push({ type: 0, label: p, sub: '', href: prefHref(p), n: prefCount(p) });
    });
    if (qRest) {
      prefs.forEach(function (p) {
        if (scopePref && p !== scopePref) return;
        if (qPref && p !== qPref) return;
        var names = AREAS.prefs[p].slice(); (AREAS.parents[p] || []).forEach(function (x) { names.push(x[0]); });
        names.forEach(function (c) {
          var code = codeOf(p, c), kana = code ? (AREAS.kana[code] || '') : '';
          if (kn(c).indexOf(qRest) >= 0 || (qh.length >= 2 && kana.indexOf(hira(qRest)) === 0))
            out.push({ type: 1, label: c, sub: p, href: cityHref(p, c), n: cityCount(p, c) });
        });
      });
    }
    if (qRest.length < 2) return Promise.resolve(out);
    // 町名: 2文字ずつの索引のうち、いちばん小さいファイルだけを読む
    var best = null;
    for (var i = 0; i < qRest.length - 1; i++) { var k = shardOf(qRest[i], qRest[i + 1]); if (best === null || AREAS.shards[k] < AREAS.shards[best]) best = k; }
    return loadShard(best).then(function (list) {
      var seen = 0;
      for (var j = 0; j < list.length && seen < 400; j++) {
        var e = list[j], ix = e.indexOf(':'), code = e.slice(0, ix), t = e.slice(ix + 1), a = AREAS.codes[code];
        if (!a || (scopePref && a[0] !== scopePref) || (qPref && a[0] !== qPref)) continue;
        if (kn(a[1].replace(/（.*）$/, '') + t).indexOf(qRest) < 0) continue;
        seen++;
        out.push({ type: 2, label: a[1].replace(/（.*）$/, '') + t, sub: a[0], href: townHref(a[0], a[1], t), n: townCount(a[0], a[1], t) });
      }
      return out;
    }, function () { return out; });
  }
  $$('[data-nsearch]').forEach(function (box) {
    var input = $('input', box), list = $('.nq-list', box), status = $('.nq-status', box), cur = -1, items = [], seq = 0, timer = null;
    var scope = box.getAttribute('data-pref') || '';
    function close() { list.hidden = true; input.setAttribute('aria-expanded', 'false'); cur = -1; }
    function render(res) {
      res.sort(function (a, b) { return (b.n - a.n) || (a.type - b.type) || (a.label.length - b.label.length); });
      items = res.slice(0, 60); list.innerHTML = '';
      if (!items.length) { list.hidden = false; list.appendChild(el('li', { class: 'nq-empty' }, '見つかりませんでした。丁目や番地を除いた地名で試してください。')); return; }
      items.forEach(function (it, i) {
        var li = el('li', { role: 'option', id: 'nq-o' + i, class: 'nq-item t' + it.type });
        var a = el('a', { href: it.href, tabindex: '-1' });
        var nm = el('span', { class: 'nq-name' }, it.label); if (it.sub) nm.appendChild(el('small', null, ' ' + it.sub));
        a.appendChild(nm); a.appendChild(el('span', { class: 'nq-n' }, it.n ? it.n + '件' : ''));
        li.appendChild(a); list.appendChild(li);
      });
      list.hidden = false; input.setAttribute('aria-expanded', 'true');
    }
    function run() {
      var my = ++seq, q = input.value.trim();
      if (!q) { close(); return; }
      getLiveCounts().then(function () { return searchAll(q, scope); }).then(function (res) { if (my === seq) render(res); });
    }
    input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(run, 120); });
    input.addEventListener('focus', function () { if (input.value.trim()) run(); });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault(); if (!items.length) return;
        cur = (cur + (e.key === 'ArrowDown' ? 1 : items.length - 1)) % items.length;
        $$('.nq-item', list).forEach(function (li, i) { li.setAttribute('aria-selected', i === cur ? 'true' : 'false'); });
        input.setAttribute('aria-activedescendant', 'nq-o' + cur);
        var on = $('#nq-o' + cur); if (on) on.scrollIntoView({ block: 'nearest' });
      } else if (e.key === 'Enter') {
        e.preventDefault();
        var go = function () { var it = items[cur >= 0 ? cur : 0]; if (it) location.href = it.href; };
        if (!items.length) { getLiveCounts().then(function () { return searchAll(input.value.trim(), scope); }).then(function (r) { render(r); go(); }); } else go();
      } else if (e.key === 'Escape') close();
    });
    document.addEventListener('click', function (e) { if (!box.contains(e.target)) close(); });
    var geo = $('.geo-go', box);
    if (geo) {
      if (!navigator.geolocation) geo.hidden = true;
      geo.addEventListener('click', function () {
        status.textContent = '現在地を調べています…';
        locate().then(function (r) {
          status.textContent = r.pref + r.city + (r.town || '') + 'のページを開きます';
          location.href = r.base ? townHref(r.pref, r.city, r.base) : cityHref(r.pref, r.city);
        }, function (e) { status.textContent = msg(e); });
      });
    }
  });

  // ---------------- 町のページ（23区以外。town.html?c=市区町村コード&t=町名） ----------------
  function panelHTML(uid, title) {
    return '<h3>' + title + '</h3><p class="small muted">同じ場所の近くの人の報告とまとめて「火事のページ」ができ、近所の人と共有できます。消防への通報にはなりません。<strong>火や煙が見えたら119番へ。</strong></p>' +
      '<fieldset class="area"><legend class="sr">場所</legend><label class="small" for="pf-' + uid + '">都道府県</label><select id="pf-' + uid + '" name="pref"><option value="">都道府県を選ぶ</option>' +
      Object.keys(AREAS.prefs).map(function (p) { return '<option>' + p + '</option>'; }).join('') + '</select>' +
      '<label class="small" for="ct-' + uid + '">市区町村</label><select id="ct-' + uid + '" name="city"></select>' +
      '<label class="small" for="tw-' + uid + '">町名（丁目まで・任意）</label><input id="tw-' + uid + '" name="town" maxlength="20" autocomplete="off" placeholder="例：本町2丁目">' +
      '<button type="button" class="btn ghost geo-fill" hidden>現在地の場所を入れる</button></fieldset>' +
      '<div class="tabs" role="tablist" aria-label="送り方"><button type="button" role="tab" id="tq-' + uid + '" aria-controls="pq-' + uid + '" aria-selected="true" data-tab="quick">ボタンで報告</button>' +
      '<button type="button" role="tab" id="tt-' + uid + '" aria-controls="pt-' + uid + '" aria-selected="false" data-tab="text" tabindex="-1">口コミを書く</button></div>' +
      '<form class="quick" id="pq-' + uid + '" role="tabpanel" aria-labelledby="tq-' + uid + '" data-pane="quick"><p class="small muted">いちばん近いものを押すだけで送れます。</p>' +
      '<div class="btn-row kinds"><button type="submit" class="btn" name="kind" value="siren">サイレンが聞こえた</button><button type="submit" class="btn" name="kind" value="smoke">煙・においがする</button><button type="submit" class="btn primary" name="kind" value="fire">火が見える</button></div></form>' +
      '<form class="text" id="pt-' + uid + '" role="tabpanel" aria-labelledby="tt-' + uid + '" data-pane="text" hidden><label class="sr" for="tx-' + uid + '">口コミ</label>' +
      '<textarea id="tx-' + uid + '" name="body" maxlength="200" rows="3" placeholder="例：黒い煙が北の方に見えます。消防車が5台ほど来ています。"></textarea>' +
      '<p class="small muted">見えたこと・聞こえたことを200文字まで。番地や人の名前、原因や被害者についての憶測は書かないでください。<a href="rules.html">投稿のルール</a></p>' +
      '<button class="btn primary" type="submit">口コミを投稿する</button></form><p class="post-status small" aria-live="polite"></p>';
  }
  // ---------- わたしの町（2026-12-20）：この端末で見た町・市区町村を、端末の中（localStorage）だけに5か所まで覚える。サーバーには送らない ----------
  var MINE_KEY = 'kaji_mine', MINE_MAX = 5;
  function mineRead() {
    try { var a = JSON.parse(localStorage.getItem(MINE_KEY) || '[]'); return Array.isArray(a) ? a.filter(function (x) { return x && typeof x.pref === 'string' && typeof x.city === 'string' && x.pref && x.city; }) : []; } catch (e) { return []; }
  }
  function mineKey(x) { return x.pref + '|' + x.city + '|' + (x.town || ''); }
  function mineSave(pref, city, town) {
    if (!pref || !city) return;
    try {
      var me = { pref: pref, city: city, town: town || '' };
      var a = mineRead().filter(function (x) { return mineKey(x) !== mineKey(me); });
      a.unshift(me); localStorage.setItem(MINE_KEY, JSON.stringify(a.slice(0, MINE_MAX)));
    } catch (e) {}
  }
  // 行は .news-item にしない（検査 R10 がトップの報道の行を数えるため。見た目は site.css で同じにする）
  function initMine(box) {
    var ul = $('.mine-list', box), seen = mineRead(), pushed = [], N = null;
    function draw() {
      var has = {}, list = [];
      pushed.concat(seen).forEach(function (x) { var k = mineKey(x); if (has[k]) return; has[k] = 1; list.push({ pref: x.pref, city: x.city, town: x.town || '', push: pushed.indexOf(x) >= 0 }); });
      list = list.slice(0, 10);
      box.hidden = !list.length; ul.innerHTML = '';
      list.forEach(function (x) {
        var li = el('li', { class: 'mine-item' }), a = el('a', { class: 'place', href: x.town ? townHref(x.pref, x.city, x.town) : cityHref(x.pref, x.city) });
        a.appendChild(el('b', null, (is23(x.pref, x.city) ? '' : x.pref) + x.city + (x.town || ''))); li.appendChild(a);
        var info = x.push ? '通知中' : 'この端末で見た' + (x.town ? '町' : '市区町村');
        if (N) {
          var hit = Object.keys(N).filter(function (id) { var y = N[id]; return y.pref === x.pref && y.city === x.city && (!x.town || (y.town && baseTown(y.town) === x.town)); });
          hit.sort(function (p, q) { return String(N[q].last || N[q].first).localeCompare(String(N[p].last || N[p].first)); });
          info += hit.length ? '　直近30日の報道 ' + hit.length + '件' : '　直近30日の報道はありません';
          li.appendChild(el('span', { class: 'small muted' }, info));
          if (hit.length) { var y = N[hit[0]]; li.appendChild(el('a', { class: 'small', href: fireHref(hit[0]) }, '最新：' + hm(y.first) + ' ' + y.city + (y.town || '') + (y.chome ? y.chome + '丁目' : ''))); }
        } else li.appendChild(el('span', { class: 'small muted' }, info));
        ul.appendChild(li);
      });
    }
    draw();
    if (seen.length) loadNews().then(function (n) { N = n || {}; draw(); });
    if (PUSH_OK && Notification.permission === 'granted') {
      navigator.serviceWorker.getRegistration('/').then(function (r) { return r && r.pushManager.getSubscription(); }).then(function (sub) {
        if (!sub) return;
        return postJSON('/api/push/areas', { endpoint: sub.endpoint }).then(function (j) {
          pushed = (j.areas || []).filter(function (a) { return a && a.pref && a.city; });
          if (pushed.length && !N) return loadNews().then(function (n) { N = n || {}; draw(); });
          draw();
        });
      }).catch(function () {});
    }
    var clr = $('.mine-clear', box);
    if (clr) clr.addEventListener('click', function () {
      try { localStorage.removeItem(MINE_KEY); } catch (e) {}
      seen = []; draw();
      if (!box.hidden) $('.mine-note', box).textContent = '見た町の記録を消しました。通知中の町は、その町のページで解除できます。';
    });
  }
  // ---------- Web プッシュ通知（町・市区町村の火事を知らせる） ----------
  var PUSH_OK = 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;
  function b64uToBytes(s) { s = s.replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '='; var b = atob(s), a = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a; }
  function pushReg() { return navigator.serviceWorker.register('/sw.js').then(function () { return navigator.serviceWorker.ready; }); }
  function initPush(box) {
    var pref = box.getAttribute('data-pref'), city = box.getAttribute('data-city'), town = box.getAttribute('data-town') || '';
    var btn = $('.push-btn', box), note = $('.push-note', box), where = town || city;
    if (!$('[data-fire]')) mineSave(pref, city, town);   // 町・市区町村のページを開いたら「わたしの町」に覚える（火事のページは数えない）
    if (!btn) return;
    if (!PUSH_OK) {
      var ios = /iPhone|iPad/.test(navigator.userAgent);
      btn.disabled = true;
      note.textContent = ios ? 'iPhone では、共有ボタンから「ホーム画面に追加」した火事速を開くと通知を受け取れます。' : 'このブラウザは通知に対応していません。';
      return;
    }
    // 1台で複数の町を登録できることの案内（実家・家族の町。2026-12-08・E029。HTML は変えず、通知が使えるブラウザだけに出す）
    if (!$('.push-family', box)) {
      var fam = el('p', { class: 'small muted push-family' }, '実家や家族の住む町も、その町のページで同じボタンを押すと通知できます（1台で10か所まで）。');
      fam.appendChild(el('a', { href: 'index.html#nq' }, '町名で探す'));
      box.appendChild(fam);
    }
    var on = false;
    function show(v) { on = v; btn.setAttribute('aria-pressed', v ? 'true' : 'false'); btn.textContent = v ? where + 'の火事を通知中（押すと解除）' : where + 'の火事を通知で受け取る'; }
    show(false);
    // すでに登録しているか
    if (Notification.permission === 'granted') {
      navigator.serviceWorker.getRegistration('/').then(function (r) { return r && r.pushManager.getSubscription(); }).then(function (sub) {
        if (!sub) return;
        return postJSON('/api/push/areas', { endpoint: sub.endpoint }).then(function (j) {
          show((j.areas || []).some(function (a) { return a.pref === pref && a.city === city && (a.town || '') === town; }));
        });
      }).catch(function () {});
    }
    btn.addEventListener('click', function () {
      btn.disabled = true;
      var area = { pref: pref, city: city, town: town };
      (on ? navigator.serviceWorker.getRegistration('/').then(function (r) { return r && r.pushManager.getSubscription(); }).then(function (sub) {
        if (!sub) { show(false); return; }
        return postJSON('/api/push/unsubscribe', { endpoint: sub.endpoint, area: area }).then(function (j) {
          if (!(j.areas || []).length) sub.unsubscribe();
          show(false); note.textContent = where + 'の通知を解除しました。';
        });
      }) : Notification.requestPermission().then(function (perm) {
        if (perm !== 'granted') throw new Error('通知が許可されませんでした。ブラウザの設定で火事速の通知を許可してください。');
        return Promise.all([pushReg(), getJSON('/api/push/key')]);
      }).then(function (x) {
        var reg = x[0], key = x[1].key;
        return reg.pushManager.getSubscription().then(function (s) { return s || reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: b64uToBytes(key) }); });
      }).then(function (sub) {
        return postJSON('/api/push/subscribe', { subscription: sub.toJSON(), area: area });
      }).then(function (j) {
        show(true); note.textContent = where + 'で火事の発表・報道・報告があったら通知します（1日10件まで）。ほかの町も同じように追加できます（10か所まで）。';
      })).catch(function (e) { note.textContent = msg(e); }).then(function () { btn.disabled = false; });
    });
  }
  $$('[data-push]').forEach(initPush);
  $$('[data-mine]').forEach(initMine);

  var tp = $('[data-town-page]');
  if (tp) {
    var prm = new URLSearchParams(location.search), code = prm.get('c') || tp.getAttribute('data-c') || '', tname = baseTown(prm.get('t') || tp.getAttribute('data-t') || '');
    var ar = AREAS.codes[code];
    var T = function (sel, t) { $(sel, tp).textContent = t; };
    if (!ar || !tname) { T('.t-title', 'ページが見つかりません'); T('.t-lead', '地名で探し直してください。'); }
    else {
      var pref = ar[0], city = ar[1];
      var f23 = townFile(pref, city, tname); if (f23) { location.replace(f23); }
      var place = (is23(pref, city) ? '' : pref) + city + tname;
      document.title = tname + '（' + pref + city + '）の火事どこ？今日のサイレン・火事情報｜火事速';
      T('.t-eyebrow', pref + city + tname + 'の火事情報');
      T('.t-title', tname + '（' + city + '）の火事はどこ？');
      T('.t-lead', place + '付近の目撃報告・口コミと、報道された火事をまとめています。サイレンや煙に気づいたら、ここから近所の人と共有できます。');
      T('.t-now', 'いまの' + tname); T('.t-board', tname + 'の口コミ'); T('.t-newsh', tname + 'で報道された火事');
      var cr = $('.t-crumbs', tp); cr.innerHTML = '';
      [['トップ', 'index.html'], [pref, prefHref(pref)]].concat(WARD_PARENT_OF(pref, city) ? [[WARD_PARENT_OF(pref, city), cityHref(pref, WARD_PARENT_OF(pref, city))]] : [])
        .concat([[WARD_PARENT_OF(pref, city) ? city.slice(WARD_PARENT_OF(pref, city).length) : city, cityHref(pref, city)]]).forEach(function (x) { cr.appendChild(el('a', { href: x[1] }, x[0])); cr.appendChild(document.createTextNode(' ／ ')); });
      cr.appendChild(document.createTextNode(tname));
      $$('.t-sec', tp).forEach(function (s) { s.hidden = false; });
      var tpush = $('.t-push', tp);
      if (tpush && !tpush.hasAttribute('data-push')) {
        tpush.className = 'push-box'; tpush.setAttribute('data-push', ''); tpush.setAttribute('data-pref', pref); tpush.setAttribute('data-city', city); tpush.setAttribute('data-town', tname);
        tpush.innerHTML = '<button type="button" class="btn push-btn"></button><p class="small muted push-note">消防の発表・報道・近所の人の報告2件以上で、スマホやパソコンに知らせます（無料・登録不要・いつでも解除できます）。</p>';
        initPush(tpush);
      }
      var lv = el('div', { class: 'live', 'data-live': '', 'data-pref': pref, 'data-city': city, 'data-town': tname, 'data-empty': 'いま、' + tname + 'で上がっている報告はありません。' });
      $('.t-live', tp).appendChild(lv); loadLive();
      var pn = el('div', { class: 'panel post', 'data-post': '', 'data-pref': pref, 'data-city': city, 'data-town': tname });
      pn.innerHTML = panelHTML('tp', tname + 'で気づいたことを知らせる');
      $('.t-post', tp).appendChild(pn); $('[name=pref]', pn).value = pref; $('[name=town]', pn).value = tname; initPanel(pn);
      var cb = el('div', { class: 'comments', 'data-comments': '', 'data-pref': pref, 'data-city': city, 'data-town': tname });
      cb.innerHTML = '<ul class="com-list" aria-live="polite"><li class="muted small">口コミを読み込んでいます…</li></ul>';
      $('.t-comments', tp).appendChild(cb); initComments(cb);
      var q = tname + ' 火事', sns = $('.t-sns', tp);
      [['Xで「' + q + '」を見る', 'https://x.com/search?q=' + encodeURIComponent(q) + '&f=live'], ['Yahoo!リアルタイム検索', 'https://search.yahoo.co.jp/realtime/search?p=' + encodeURIComponent(q)],
       ['ニュースを探す', 'https://news.google.com/search?q=' + encodeURIComponent(city + ' ' + q) + '&hl=ja&gl=JP&ceid=JP:ja']].forEach(function (l) { sns.appendChild(el('a', { class: 'btn', href: l[1], target: '_blank', rel: 'noopener' }, l[0])); });
      loadTownSNS(sns, pref, city, tname);
      loadNews().then(function (N) {
        var box = $('.t-news', tp), ul = el('ul', { class: 'news' }), n = 0;
        Object.keys(N).forEach(function (id) {
          var x = N[id]; if (x.pref !== pref || x.city !== city || !x.town || baseTown(x.town) !== tname) return;
          var li = el('li', { class: 'news-item' }); var a = el('a', { class: 'place', href: fireHref(id) }); a.appendChild(el('b', null, x.city + x.town + (x.chome ? x.chome + '丁目' : '')));
          li.appendChild(a); li.appendChild(el('span', { class: 'small muted' }, '最初の報道 ' + hm(x.first) + '　' + x.sources.map(function (s) { return s.name; }).join('・'))); ul.appendChild(li); n++;
        });
        if (n) box.appendChild(ul); else box.appendChild(el('p', { class: 'muted small' }, '直近30日に、' + tname + 'の火事の報道は見つかっていません。'));
      });
      loadTowns(code).then(function (list) {
        var me = list.filter(function (x) { return x[0] === tname; })[0];
        if (!me) { T('.t-lead', place + 'は町名の一覧にありませんでした。報告や口コミは送れます。'); }
        var grid = $('.t-near', tp);
        var near = list.filter(function (x) { return x[0] !== tname && x[1] != null; });
        if (me && me[1] != null) near.sort(function (a, b) { return Math.hypot(a[1] - me[1], (a[2] - me[2]) * 0.81) - Math.hypot(b[1] - me[1], (b[2] - me[2]) * 0.81); });
        near.slice(0, 24).forEach(function (x) { grid.appendChild(el('a', { href: townHref(pref, city, x[0]) }, x[0])); });
      }, function () {});
    }
  }
  function WARD_PARENT_OF(pref, city) { var r = null; (AREAS.parents[pref] || []).forEach(function (x) { if (x[1].indexOf(city) >= 0) r = x[0]; }); return r; }

  // ---------------- 問い合わせ・削除依頼 ----------------
  var ct = $('.contact-form');
  if (ct) {
    ct.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var st = $('.ct-status', ct), ta = $('textarea', ct);
      if (!API) { st.textContent = '受付を準備中です。'; return; }
      st.textContent = '送信しています…';
      postJSON('/api/contact', { body: ta.value }).then(function () { ta.value = ''; st.textContent = '送信しました。確認して対応します。'; }, function (e) { st.textContent = msg(e); });
    });
  }

  // ---------------- 火事のページ ----------------
  var fire = $('[data-fire]');
  if (fire) {
    var id = ''; try { id = new URLSearchParams(location.search).get('id') || ''; } catch (e) {}
    if (!id) id = fire.getAttribute('data-id') || '';   // 報道された火事の固定ページ（f-*.html）
    var NEWS = {};
    var isNews = /^n-/.test(id);
    var shown = false;
    var stat = function (k, v, d, hot) {
      var s = el('div', { class: 'stat' + (hot ? ' hot' : '') }); s.appendChild(el('span', { class: 'k' }, k));
      var vv = el('span', { class: 'v' }, v); s.appendChild(vv); if (d) s.appendChild(el('span', { class: 'd' }, d)); return s;
    };
    var setText = function (sel, t) { $(sel, fire).textContent = t; };
    // 地図の吹き出しから来た人（#rep）を報告の欄へ送る。欄はあとから開き、上に地図や経過も入るので、人が触るまで2回だけ合わせ直す（E042）
    var jumpToReport = function () {
      var moved = false, stop = function () { moved = true; }, go = function () { if (!moved) $('#rep', fire).scrollIntoView(); };
      ['wheel', 'touchstart', 'keydown', 'mousedown'].forEach(function (e) { window.addEventListener(e, stop, { passive: true, once: true }); });
      go(); setTimeout(go, 800); setTimeout(go, 2000);
    };
    // 火事のページの投稿欄（場所はこの火事に固定。ボタンで報告／口コミを書く）
    var makePanel = function (pref, city, town) {
      var r = el('div', { class: 'panel post', 'data-post': '', 'data-inc': id, 'data-pref': pref, 'data-city': city, 'data-town': town || '' });
      r.innerHTML = '<p class="small muted">この火事の場所（<b class="f-place"></b>）に送ります。<strong>火や煙が見えたら119番へ。</strong></p>' +
        '<div class="tabs" role="tablist" aria-label="送り方"><button type="button" role="tab" id="ftq" aria-controls="fpq" aria-selected="true" data-tab="quick">ボタンで報告</button>' +
        '<button type="button" role="tab" id="ftt" aria-controls="fpt" aria-selected="false" data-tab="text" tabindex="-1">口コミを書く</button></div>' +
        '<form class="quick" id="fpq" role="tabpanel" aria-labelledby="ftq" data-pane="quick"><p class="small muted">いちばん近いものを押すだけで送れます。</p>' +
        '<div class="btn-row kinds"><button type="submit" class="btn" name="kind" value="siren">サイレンが聞こえた</button><button type="submit" class="btn" name="kind" value="smoke">煙・においがする</button><button type="submit" class="btn primary" name="kind" value="fire">火が見える</button></div></form>' +
        '<form class="text" id="fpt" role="tabpanel" aria-labelledby="ftt" data-pane="text" hidden><label class="sr" for="f-com">口コミ</label>' +
        '<textarea id="f-com" name="body" maxlength="200" rows="3" placeholder="例：黒い煙が北の方に見えます。消防車が5台ほど来ています。"></textarea>' +
        '<p class="small muted">見えたこと・聞こえたことを200文字まで。番地や人の名前、原因や被害者についての憶測は書かないでください。<a href="rules.html">投稿のルール</a></p>' +
        '<button class="btn primary" type="submit">口コミを投稿する</button></form><p class="post-status small" aria-live="polite"></p>';
      $('.f-place', r).textContent = placeOf({ pref: pref, city: city, town: town });
      return r;
    };
    // ---- 火事のページに来た人がすぐ帰る対策（2026-12-02 運営者の依頼）----
    // ①場所の地図 ②これまでの経過 ③この場所の火事の記録 ④今日の火事に関わる気象 ⑤次に見る
    var fireAt = '', fireHurt = false;
    var liveP = null;
    var liveOnce = function () {   // 直近24時間の報告（showNear と地図で1回だけ読む）
      if (!liveP) liveP = API ? getJSON('/api/live?hours=24').then(function (j) { return j.incidents || []; }, function () { return []; }) : Promise.resolve([]);
      return liveP;
    };
    var prefNo = function (pref) { var i = Object.keys(AREAS.prefs).indexOf(pref); return i < 0 ? 0 : i + 1; };
    var pad2 = function (n) { return ('0' + n).slice(-2); };
    var loadGeo = function (pref) {
      var i = prefNo(pref); if (!i) return Promise.resolve(null);
      return loadScript('data/geo/' + pad2(i) + '.js').then(function () { return (window.KAJI_GEO || {})[i] || null; }, function () { return null; });
    };
    var loadTrend = function (pref) {
      var i = prefNo(pref); if (!i) return Promise.resolve(null);
      return loadScript('data/trend/' + pad2(i) + '.js').then(function () { return (window.KAJI_TREND || {})[i] || null; }, function () { return null; });
    };
    var loadRisk = function () { return loadScript('data/risk.js').then(function () { return window.KAJI_RISK || null; }, function () { return null; }); };
    var addCss = function (href) { if (document.querySelector('link[href="' + href + '"]')) return; var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = href; document.head.appendChild(l); };
    var ptOf = function (g, ward, town) {
      var c = g && g[ward]; if (!c) return null;
      var t = town ? baseTown(town) : '';
      if (t && c[t]) return { pt: c[t], exact: true };
      return c._ ? { pt: c._, exact: false } : null;
    };

    // ① 場所の地図：この火事（町の代表点の周り）と、同じ都道府県の直近の火事
    // 中心は、固定ページなら HTML の data-lat/lng（座標のファイルを読まない）、fire.html?id= なら data/geo/NN.js。
    // 周りの火事は data/map.js（消防の発表・報道。座標つき）と、fire.html?id= では直近24時間の報告
    var loadMapData = function () { return loadScript('data/map.js').then(function () { return (window.KAJI_MAP || {}).fires || []; }, function () { return []; }); };
    var showMap = function (pref, ward, town) {
      var sec = $('.f-map-sec', fire); if (!sec) return;
      var lat = parseFloat(fire.getAttribute('data-lat')), lng = parseFloat(fire.getAttribute('data-lng'));
      var geoP = isNaN(lat) ? loadGeo(pref) : Promise.resolve(null);
      geoP.then(function (g) {
        var me = !isNaN(lat) ? { pt: [lat, lng], exact: fire.getAttribute('data-exact') === '1' } : ptOf(g, ward, town);
        if (!me) return;
        sec.hidden = false;
        var box = $('.f-map', fire), note = $('.f-map-note', fire);
        note.innerHTML = '';
        note.appendChild(document.createTextNode((me.exact ? '赤い円は' + baseTown(town) + 'のおおよその位置' : '赤い円は' + ward + 'の中心付近') + 'で、火事の正確な場所ではありません。ほかの丸は、' + pref + 'で直近3日に起きた火事です（押すとその火事のページへ）。'));
        note.appendChild(el('br'));
        note.appendChild(el('a', { href: 'map.html#p=' + encodeURIComponent(pref) }, '火事マップで広く見る →'));
        addCss('assets/vendor/leaflet.css');
        var here = decodeURIComponent(location.pathname.split('/').pop() || '');
        var others = Promise.all([g ? liveOnce() : Promise.resolve([]), loadMapData()]).then(function (r) {
          var list = [];
          r[0].forEach(function (x) {
            if (x.id === id || (x.pref || '東京都') !== pref || x.official) return;
            var p = ptOf(g, x.ward, x.town); if (p) list.push({ pt: p.pt, href: fireHref(x.id), place: (x.ward || '') + (x.town || ''), at: x.last, tag: '目撃報告', c: '#2f6fb3' });
          });
          r[1].forEach(function (f) {   // [緯度, 経度, o|n, 日時, 都道府県, 市区町村, 町, 種別, 火事のページ, 地域のページ, 町まで分かるか]
            if (f[4] !== pref || !f[8] || f[8] === here || f[8] === fireHref(id) || Date.now() - Date.parse(f[3]) > 3 * 864e5) return;
            list.push({ pt: [f[0], f[1]], href: f[8], place: f[5] + (f[6] || ''), at: f[3], tag: f[2] === 'o' ? '消防の発表' : '報道', c: f[2] === 'o' ? '#c2341b' : '#e8891c' });
          });
          return list.slice(0, 40);
        });
        (window.L ? Promise.resolve() : loadScript('assets/vendor/leaflet.js')).then(function () {
          var mobile = 'ontouchstart' in window;
          // スマホでは1本指のドラッグで地図が動くとページを下に読み進められないので、地図は動かさない（拡大・縮小はボタン）
          var map = L.map(box, { scrollWheelZoom: false, dragging: !mobile, tap: false, zoomSnap: 0.5 });
          L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png', {
            maxZoom: 16, minZoom: 5, attribution: '<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank" rel="noopener">国土地理院</a>'
          }).addTo(map);
          map.attributionControl.setPrefix('<a href="https://leafletjs.com" target="_blank" rel="noopener">Leaflet</a>');
          map.setView(me.pt, me.exact ? 14 : 12);
          L.circle(me.pt, { radius: me.exact ? 350 : 1200, color: '#c2341b', weight: 2, fillColor: '#c2341b', fillOpacity: 0.18 })
            .bindTooltip('この火事（おおよその場所）', { permanent: true, direction: 'top', className: 'f-map-tip' }).addTo(map);
          others.then(function (list) {
            var pts = [me.pt];
            list.forEach(function (x) {
              var pop = el('div', { class: 'map-pop' }); pop.appendChild(el('b', null, x.place));
              pop.appendChild(el('br')); pop.appendChild(el('span', { class: 'small' }, x.tag + '・' + hm(x.at) + 'ごろ')); pop.appendChild(el('br'));
              pop.appendChild(el('a', { href: x.href }, '火事のページ →'));
              L.circleMarker(x.pt, { radius: 7, color: '#fff', weight: 1.5, fillColor: x.c, fillOpacity: 0.9 }).bindPopup(pop).addTo(map);
              if (Math.abs(x.pt[0] - me.pt[0]) < 0.25 && Math.abs(x.pt[1] - me.pt[1]) < 0.3) pts.push(x.pt);   // 近くの火事だけ表示範囲に入れる
            });
            if (pts.length > 1) map.fitBounds(pts, { padding: [28, 28], maxZoom: me.exact ? 14 : 12 });
          });
        }, function () { sec.hidden = true; });
      });
    };

    // ② これまでの経過（消防の発表・近所の人の報告・口コミ・報道の時刻を古い順に）
    var showTimeline = function (ev, state, note) {
      var sec = $('.f-tl-sec', fire); if (!sec) return;
      ev = ev.filter(function (e) { return e.at && !isNaN(Date.parse(e.at)); }).sort(function (a, b) { return Date.parse(a.at) - Date.parse(b.at); });
      if (ev.length < 2 && !state) return;
      var ol = $('.f-tl', fire); ol.innerHTML = '';
      var shown = ev.length > 10 ? ev.slice(0, 3).concat([null], ev.slice(-6)) : ev;
      shown.forEach(function (e) {
        if (!e) { ol.appendChild(el('li', { class: 'tl-gap small muted' }, '（途中 ' + (ev.length - 9) + '件を省略）')); return; }
        var li = el('li', { class: 'tl-' + e.k });
        li.appendChild(el('time', { datetime: e.at }, hm(e.at)));
        li.appendChild(el('span', null, e.t));
        ol.appendChild(li);
      });
      var st = $('.f-tl-state', fire); st.innerHTML = '';
      if (state) { st.appendChild(el('span', { class: 'tl-pill ' + state[0] }, state[1])); if (state[2]) st.appendChild(el('span', { class: 'small muted' }, '　' + state[2])); }
      $('.f-tl-note', fire).textContent = note || '';
      sec.hidden = false;
    };
    var timelineUGC = function (j) {
      var x = j.incident, ev = [], off = j.official || [];
      off.forEach(function (o) { ev.push({ at: o.at, k: 'o', t: (o.name || '消防本部').replace(/（.*$/, '') + 'が' + (o.kind || '火災') + 'で出動と発表' + (o.status ? '（' + o.status + '）' : '') }); });
      var rows = (j.timeline || []).slice().sort(function (a, b) { return a.m < b.m ? -1 : 1; }), sum = 0, marks = [3, 5, 10, 20, 50], mi = 0;
      rows.forEach(function (r, i) {
        var before = sum; sum += r.n;
        if (i === 0) ev.push({ at: r.m, k: 'r', t: '近所の人から最初の報告（' + (KIND[r.kind] || r.kind) + '）' });
        while (mi < marks.length && before < marks[mi] && sum >= marks[mi]) { if (i) ev.push({ at: r.m, k: 'r', t: '報告が' + marks[mi] + '件をこえる' }); mi++; }
      });
      if (rows.length > 1) { var lr = rows[rows.length - 1]; ev.push({ at: lr.m, k: 'r', t: '最新の報告（' + (KIND[lr.kind] || lr.kind) + '）' }); }
      var cs = j.comments || [];
      if (cs.length) ev.push({ at: cs[0].at, k: 'c', t: '最初の口コミ' + (cs.length > 1 ? '（ぜんぶで' + cs.length + '件）' : '') });
      var calm = Date.now() - Date.parse(x.last) > 90 * 60000;
      var out = off.some(function (o) { return o.status === '鎮火'; });
      var state = out ? ['done', '鎮火（消防の発表）', ''] : calm ? ['calm', '落ち着いている可能性', '最後の情報から' + ago(x.last).replace('前', '') + 'たっています'] : ['live', '進行中の可能性', '最後の情報は' + ago(x.last)];
      showTimeline(ev, state, '1分ごとに自動で更新しています（' + hm(new Date().toISOString()) + '時点）。消防の発表・近所の人の報告をまとめたもので、公式の発表ではないものを含みます。');
    };
    var timelineNews = function (x) {
      var ev = [], src = (x.sources || []).slice().sort(function (a, b) { return Date.parse(a.pub) - Date.parse(b.pub); });
      src.slice(0, 8).forEach(function (s, i) { ev.push({ at: s.pub, k: 'n', t: (i ? '' : '最初の報道：') + s.name + 'が報道' }); });
      if (src.length > 8) ev.push({ at: src[src.length - 1].pub, k: 'n', t: 'ほか' + (src.length - 8) + '件の報道' });
      var state = src.length > 1 ? ['news', src.length + '件の報道', '最新は' + ago(src[src.length - 1].pub)] : ['news', '報道あり', ''];
      showTimeline(ev, ev.length ? state : null, '報道各社の記事の配信時刻です。火事の発生時刻とは違うことがあります。');
    };

    // ③ この場所の火事の記録（市区町村ページの「火事の傾向」と同じ数字。なければ直近30日の報道の件数）
    var BANDS = ['0〜6時', '6〜12時', '12〜18時', '18〜24時'];
    var showContext = function (pref, ward, town) {
      var sec = $('.f-ctx-sec', fire); if (!sec) return;
      var box = $('.f-ctx', fire), tn = town ? baseTown(town) : '';
      Promise.all([loadTrend(pref), loadMapData()]).then(function (r) {
        var T = r[0], d = T && T.d && T.d[ward], cityName = ward;
        if (d && d.p) { cityName = d.p; d = T.d[d.p]; }
        box.innerHTML = '';
        var link = el('p', { class: 'small' });
        if (d) {
          var n = tn ? d.c[ward + '|' + tn] || 0 : 0, p1 = el('p');
          if (n) {
            var vals = Object.keys(d.c).map(function (k) { return d.c[k]; });
            var rank = 1 + vals.filter(function (v) { return v > n; }).length;
            p1.appendChild(document.createTextNode(tn + 'で火事速が直近1年に記録した火事は'));
            p1.appendChild(el('strong', null, n + '件'));
            p1.appendChild(document.createTextNode('。' + cityName + 'で記録がある町のうち' + rank + '番目に多い町です。'));
          } else {
            var top = Object.keys(d.c).sort(function (a, b) { return d.c[b] - d.c[a]; }).slice(0, 3)
              .map(function (k) { var t = k.split('|'); return (t[0] !== cityName && t[0].indexOf(cityName) === 0 ? t[0].slice(cityName.length) : '') + t[1] + '（' + d.c[k] + '件）'; });
            p1.appendChild(document.createTextNode(cityName + 'で火事速が直近1年に記録した火事は'));
            p1.appendChild(el('strong', null, d.a + '件'));
            p1.appendChild(document.createTextNode('。' + (top.length ? '記録が多い町は' + top.join('・') + 'です。' : '')));
          }
          box.appendChild(p1);
          var hr = fireAt ? new Date(fireAt).getHours() : -1;
          if (d.h && hr >= 0) {
            var bi = Math.floor(hr / 6), all = d.h.reduce(function (a, b) { return a + b; }, 0);
            if (all) box.appendChild(el('p', null, 'この火事と同じ' + BANDS[bi] + 'の火事は、' + cityName + 'の記録（消防の発表の出動時刻）のうち' + Math.round(d.h[bi] / all * 100) + '%です。'));
          }
          box.appendChild(el('p', { class: 'small muted' }, '件数は火事速の収録分だけです（' + (T.m && T.m.asof || '') + '時点）。'));
          link.appendChild(el('a', { href: cityHref(pref, cityName) + '#trend' }, cityName + 'の火事の傾向を地図で見る →'));
        } else {
          var c30 = r[1].filter(function (f) { return f[4] === pref && f[5] === ward && Date.now() - Date.parse(f[3]) < 30 * 864e5; }).length;
          if (c30 < 2) return;   // 数字が少ないと定型文だけになるので欄を出さない
          var p2 = el('p'); p2.appendChild(document.createTextNode(ward + 'では、直近30日に火事速が'));
          p2.appendChild(el('strong', null, c30 + '件')); p2.appendChild(document.createTextNode('の火事を記録しています（消防の発表・報道。この火事を含む）。'));
          box.appendChild(p2);
          if (codeOf(pref, ward) || is23(pref, ward)) link.appendChild(el('a', { href: cityHref(pref, ward) }, ward + 'の火事の記録を見る →'));
        }
        box.appendChild(link);
        sec.hidden = false;
      });
    };

    // ④ 今日の火事に関わる気象（気象庁の乾燥・強風・暴風などの注意報・警報。collector/jma_warn.mjs → data/risk.js）
    var showRisk = function (pref, ward) {
      var sec = $('.f-risk-sec', fire), code = codeOf(pref, ward); if (!sec || !code) return Promise.resolve([]);
      return loadRisk().then(function (R) {
        if (!R || !R.ok) return [];
        var w = (R.a || {})[code] || [], box = $('.f-risk', fire); box.innerHTML = '';
        var p1 = el('p', { class: 'risk-box' + (w.length ? ' hot' : '') });
        if (w.length) {
          p1.appendChild(el('strong', null, ward + 'に' + w.join('・') + 'が出ています。'));
          p1.appendChild(document.createTextNode(/乾燥/.test(w.join()) && /風/.test(w.join()) ? '空気が乾き風も強いため、火が燃え広がりやすい状態です。' : /乾燥/.test(w.join()) ? '空気が乾いていて、火が付きやすい状態です。' : '風が強く、火の粉が飛んで燃え広がりやすい状態です。'));
        } else p1.appendChild(document.createTextNode(ward + 'には、火事に関わる注意報・警報（乾燥・強風など）は出ていません。'));
        box.appendChild(p1);
        var mo = new Date().getMonth() + 1;
        if (mo >= 11 || mo <= 4) box.appendChild(el('p', { class: 'small' }, '冬から春は空気が乾き、1年でいちばん火事が多い時期です。ストーブの近くに燃えやすい物を置かない、寝る前に火の元を確かめる、を心がけてください。'));
        var src = el('p', { class: 'small muted' }, '気象庁の注意報・警報（' + R.asof + '取得）による。最新は ');
        src.appendChild(el('a', { href: 'https://www.jma.go.jp/bosai/warning/#area_type=class20s&area_code=' + code + '00', target: '_blank', rel: 'noopener' }, '気象庁のページ'));
        src.appendChild(document.createTextNode(' でご確認ください。')); box.appendChild(src);
        sec.hidden = false;
        return w;
      });
    };

    // ⑤ 次に見る（この火事に関係する移動先）
    var showNext = function (pref, ward, warn) {
      var sec = $('.f-next-sec', fire); if (!sec) return;
      var box = $('.f-next', fire); box.innerHTML = '';
      var mo = new Date().getMonth() + 1, dry = /乾燥|風/.test((warn || []).join()) || mo >= 11 || mo <= 4;
      var items = [];
      if (codeOf(pref, ward) || is23(pref, ward)) items.push([cityHref(pref, ward), ward + 'の火事情報', '直近の火事と、町ごとの火事の傾向']);
      items.push(['map.html#p=' + encodeURIComponent(pref), '火事マップ', pref + 'で起きている火事を地図で']);
      items.push(fireHurt ? ['g-kasai-hoken.html', '火事にあったら', '火災保険の請求のしかた・近所の家が燃えたとき']
                 : dry ? ['g-jukeiki.html', '住宅用火災警報器', '10年たっていませんか？乾燥する時期の点検に']
                 : ['g-shokaki.html', '家に消火器、ありますか？', '住宅用消火器の選び方']);
      items.push(['g-cause.html', '火事の原因ランキング', '消防白書から、多い原因と防ぎ方']);
      items.push(['quiz.html', '火事・防災クイズ', '1分でできる、もしものときの確認']);
      items.forEach(function (x) {
        var a = el('a', { class: 'next-card', href: x[0] });
        a.appendChild(el('b', null, x[1])); a.appendChild(el('span', { class: 'small muted' }, x[2])); box.appendChild(a);
      });
      sec.hidden = false;
    };
    var extrasDone = false;
    var fireExtras = function (pref, ward, town) {
      if (extrasDone || !pref || !ward) return; extrasDone = true;
      showRisk(pref, ward).then(function (w) { showNext(pref, ward, w); }, function () { showNext(pref, ward, []); });
      // 地図と記録は重いファイル（Leaflet・座標・data/map.js）を読むので、ページの表示が終わってから
      var heavy = function () { showMap(pref, ward, town); showContext(pref, ward, town); };
      var idle = function () { (window.requestIdleCallback || function (f) { setTimeout(f, 50); })(heavy); };
      if (document.readyState === 'complete') idle(); else window.addEventListener('load', idle);
    };
    // 目撃報告の火事（fire.html?id=）だけ：その町の通知と、同じ都道府県のほかの火事（直近24時間の報告・3日以内の報道）。
    // X から来た人の多くが1ページで帰るため（2026-11-24・E015）。固定ページ（data-pref あり）は HTML に同じ役の欄がある
    var showNear = function (pref, ward, town) {
      if (fire.hasAttribute('data-pref')) return;
      var known = AREAS.prefs[pref] && AREAS.prefs[pref].indexOf(ward) >= 0;
      var ps = $('.f-push-sec', fire), tn = town ? baseTown(town) : '';
      if (ps && API && known) {
        $('.f-push-h', fire).textContent = (tn || ward) + 'の次の火事を知らせる';
        var pb = el('div', { class: 'push-box', 'data-push': '', 'data-pref': pref, 'data-city': ward, 'data-town': tn });
        pb.innerHTML = '<button type="button" class="btn push-btn"></button><p class="small muted push-note">消防の発表・報道・近所の人の報告2件以上で、スマホやパソコンに知らせます（無料・登録不要・いつでも解除できます）。</p>';
        $('.f-push', fire).appendChild(pb); initPush(pb); ps.hidden = false;
      }
      var ns = $('.f-near-sec', fire); if (!ns || !AREAS.prefs[pref]) return;
      $('.f-near-h', fire).textContent = pref + 'のほかの火事';
      var box = $('.f-near', fire);
      Promise.all([liveOnce(), loadNews()]).then(function (r) {
        var list = [];
        r[0].forEach(function (x) {
          if (x.id === id || (x.pref || '東京都') !== pref) return;
          list.push({ href: fireHref(x.id), place: (x.ward || '') + (x.town || ''), at: x.last, city: x.ward, tag: x.official ? '消防の発表' : '目撃報告' });
        });
        Object.keys(r[1]).forEach(function (k) {
          var x = r[1][k], at = x.first || x.last;   // 報道は最初の報道の時刻
          if (k === id || x.pref !== pref || !at || Date.now() - Date.parse(at) > 3 * 864e5) return;
          list.push({ href: fireHref(k), place: (x.city || '') + (x.town || '') + (x.chome ? x.chome + '丁目' : ''), at: at, city: x.city, tag: '報道' });
        });
        // 同じ市区町村を先に、あとは新しい順。5件まで
        list.sort(function (a, b) { return ((b.city === ward) - (a.city === ward)) || (Date.parse(b.at) - Date.parse(a.at)); });
        list = list.slice(0, 5);
        box.innerHTML = '';
        if (list.length) {
          var ul = el('ul', { class: 'plain' });
          list.forEach(function (x) {
            var li = el('li'); li.appendChild(el('a', { href: x.href }, x.place + 'の火事'));
            li.appendChild(el('span', { class: 'small muted' }, '　' + x.tag + '・' + hm(x.at) + 'ごろ')); ul.appendChild(li);
          });
          box.appendChild(ul);
        } else box.appendChild(el('p', { class: 'small muted' }, '直近の' + pref + 'で、ほかの火事の情報はありません。'));
        var more = el('p', { class: 'small' });
        if (codeOf(pref, ward) || is23(pref, ward)) { more.appendChild(el('a', { href: cityHref(pref, ward) }, ward + 'の火事情報を見る →')); more.appendChild(document.createTextNode('　')); }
        more.appendChild(el('a', { href: prefHref(pref) }, pref + 'の火事情報を見る →'));
        box.appendChild(more); ns.hidden = false;
      });
    };
    var setup = function (pref, ward, town, title) {
      if (shown) return; shown = true;
      showNear(pref, ward, town);
      fireExtras(pref, ward, town);
      document.title = title + '｜火事速';
      var crumb = $('.f-crumb');
      if (crumb) {
        crumb.innerHTML = '';
        crumb.appendChild(el('a', { href: prefHref(pref) }, pref)); crumb.appendChild(document.createTextNode(' ／ '));
        if (codeOf(pref, ward) || is23(pref, ward)) { crumb.appendChild(el('a', { href: cityHref(pref, ward) }, ward)); crumb.appendChild(document.createTextNode(' ／ ')); }
        if (town && codeOf(pref, ward)) { crumb.appendChild(el('a', { href: townHref(pref, ward, town) }, baseTown(town))); crumb.appendChild(document.createTextNode(' ／ ')); }
        crumb.appendChild(document.createTextNode('火事のページ'));
      }
      var past = !id && fire.hasAttribute('data-pref');   // さかのぼって記録した過去の火事（報告・口コミは町・市区町村のページで）
      if (past) {
        var pc = $('.f-comments', fire); pc.innerHTML = '';
        var pp = el('p', { class: 'small muted' }, '過去の火事のため、この火事への報告・口コミは受け付けていません。近くで気づいたことは ');
        var pl = el('a', { href: town && codeOf(pref, ward) ? townHref(pref, ward, town) : cityHref(pref, ward) }, (town ? baseTown(town) : ward) + 'のページ');
        pp.appendChild(pl); pp.appendChild(document.createTextNode(' から共有できます。')); pc.appendChild(pp);
      }
      if (!past && API && AREAS.prefs[pref] && AREAS.prefs[pref].indexOf(ward) >= 0) {
        $('.f-rep-sec', fire).hidden = false;
        var r = makePanel(pref, ward, town); $('.f-report', fire).appendChild(r); initPanel(r);
        if (location.hash === '#rep') jumpToReport();
      }
      // 口コミの一覧
      if (past) { /* 上で案内済み */ } else {
      var cb = el('div', { class: 'comments', 'data-comments': '', 'data-pref': pref, 'data-city': ward, 'data-inc': id });
      if (town) cb.setAttribute('data-town', town);
      cb.innerHTML = '<ul class="com-list" aria-live="polite"><li class="muted small">口コミを読み込んでいます…</li></ul>';
      $('.f-comments', fire).appendChild(cb); initComments(cb);
      }
      // SNS
      var q = (town ? baseTown(town) : ward) + ' 火事', sns = $('.f-sns', fire);
      if (fire.hasAttribute('data-pref') && !/^[0-9a-z]{6,}$/i.test(id || '') && town) {   // 報道・過去の火事の固定ページ: その日の町の投稿
        var dd = (document.querySelector('h1.f-title') || {}).textContent || '', mm = dd.match(/（(\d+)月(\d+)日）/);
        var sinceDay = mm ? new Date(new Date().getFullYear(), +mm[1] - 1, +mm[2] - 1) : null;
        if (sinceDay && sinceDay > Date.now()) sinceDay.setFullYear(sinceDay.getFullYear() - 1);
        if (sinceDay && Date.now() - sinceDay < 7 * 864e5) setTimeout(function () { loadTownSNS(sns, pref, ward, baseTown(town), sinceDay.toISOString()); }, 0);
      }
      [['Xで「' + q + '」を見る', 'https://x.com/search?q=' + encodeURIComponent(q) + '&f=live'],
       ['Yahoo!リアルタイム検索', 'https://search.yahoo.co.jp/realtime/search?p=' + encodeURIComponent(q)],
       ['ニュースを探す', 'https://news.google.com/search?q=' + encodeURIComponent(q) + '&hl=ja&gl=JP&ceid=JP:ja']].forEach(function (l) {
        sns.appendChild(el('a', { class: 'btn', href: l[1], target: '_blank', rel: 'noopener' }, l[0]));
      });
      sns.className += ' btn-row';
    };
    var renderUGC = function (j) {
      setTimeout(function () { showSNS($('.f-sns', fire), j.sns); }, 0);
      var x = j.incident, place = placeOf(x), calm = Date.now() - Date.parse(x.last) > 90 * 60000;
      var off = j.official || [], o0 = off[0];
      setText('.f-kind', (x.official ? '消防の発表あり' : '火事の目撃情報') + (calm ? '（落ち着いている可能性）' : ''));
      var fixedU = fire.hasAttribute('data-pref');   // 固定ページ（消防の発表）は見出しをHTMLのまま
      if (!fixedU) setText('.f-title', place + '付近で火事' + (x.official ? '' : '？'));
      setText('.f-lead', (o0 ? o0.name.replace(/（.*$/, '') + 'が' + hm(o0.at) + 'に' + o0.kind + 'で出動したと発表しています' + (o0.status === '鎮火' ? '（鎮火）' : '') + '。' : '') +
        (x.counts.total ? '近所の人から' + x.counts.total + '件の報告がありました（最新 ' + ago(x.last) + '）。' : (o0 ? '近所の人からの報告はまだありません。' : '')) +
        (calm ? '時間がたっているため、落ち着いている可能性があります。' : ''));
      var st = $('.f-stats', fire); st.innerHTML = '';
      if (o0) st.appendChild(stat('消防の発表', o0.kind, hm(o0.at) + (o0.status ? '・' + o0.status : ''), true));
      st.appendChild(stat('報告', String(x.counts.total), x.counts.total ? countsText(x.counts) : 'まだありません', !o0));
      st.appendChild(stat('最新', ago(x.last), hm(x.last)));
      var os = $('.f-off-sec', fire);
      if (os && off.length) {
        os.hidden = false; var ul = $('.f-off', fire); ul.innerHTML = '';
        off.forEach(function (o) {
          var li = el('li'); li.appendChild(el('b', null, hm(o.at) + ' ' + o.kind + (o.status ? '（' + o.status + '）' : '')));
          li.appendChild(document.createTextNode('　' + (o.town || '') + '　'));
          var a = el('a', { href: o.url, target: '_blank', rel: 'noopener' }, '出典：' + o.name); li.appendChild(a); ul.appendChild(li);
        });
      }
      st.appendChild(stat('口コミ', String(j.comments.length), '下に表示'));
      fireAt = (o0 && o0.at) || x.first || ''; timelineUGC(j);
      setup(x.pref || '東京都', x.ward, x.town, fixedU ? document.title.replace(/｜火事速$/, '') : place + '付近の火事の目撃情報');
      var ss = $('.f-share-sec', fire); ss.hidden = false;
      var tags = ' #' + x.ward + (x.town ? ' #' + baseTown(x.town) : '') + ' #火事';
      var text = (x.official ? '【消防出動】' + place + '付近で' + (x.official.kind || '火災') + (x.counts.total ? '　目撃報告' + x.counts.total + '件' : '') : '【火事の目撃情報】' + place + '付近　報告' + x.counts.total + '件（' + countsText(x.counts) + '）') + '　' + hm(x.last) + '時点' + tags;
      shareButtons($('.f-share', fire), text, API + '/f/' + encodeURIComponent(x.id));
    };
    var renderNews = function (x) {
      var place = placeOf({ pref: x.pref, city: x.city || x.ward, town: x.town ? x.town + (x.chome ? x.chome + '丁目' : '') : '' });
      var fixed = fire.hasAttribute('data-pref');   // 固定ページは見出し・タイトルをHTMLのまま使う
      setText('.f-kind', '報道された火事');
      if (!fixed) setText('.f-title', place + 'の火事');
      setText('.f-lead', hm(x.first) + 'ごろから報道されている火事です。' + (x.building !== '建物不明' ? '建物：' + x.building + '。' : '') + '詳しくは報道各社の記事をご覧ください。');
      var st = $('.f-stats', fire); st.innerHTML = '';
      st.appendChild(stat('最初の報道', hm(x.first), ago(x.first), true));
      if (!x.sensitive && (x.dead || x.injured)) st.appendChild(stat('けが人など', x.dead ? '亡くなった方あり' : 'けが人あり', '報道による'));
      fireAt = x.first || ''; fireHurt = !x.sensitive && !!(x.dead || x.injured); timelineNews(x);
      var ns = $('.f-news-sec', fire); ns.hidden = false;
      var ul = el('ul', { class: 'plain' });
      x.sources.forEach(function (s) { var li = el('li'); li.appendChild(el('a', { href: s.link, target: '_blank', rel: 'noopener nofollow' }, s.name + ' の記事')); li.appendChild(el('span', { class: 'small muted' }, '　' + hm(s.pub))); ul.appendChild(li); });
      $('.f-news', fire).innerHTML = ''; $('.f-news', fire).appendChild(ul);
      setup(x.pref || '東京都', x.city || x.ward, x.town, fixed ? document.title.replace(/｜火事速$/, '') : place + 'の火事');
      var ss = $('.f-share-sec', fire); ss.hidden = false;
      shareButtons($('.f-share', fire), '【報道】' + place + 'の火事（' + hm(x.first) + '〜）' + ' #' + (x.city || x.ward) + ' #火事', location.href);
    };
    var notFound = function (t) {
      if (fire.hasAttribute('data-pref')) {   // 固定ページは書き込み済みの中身を残し、口コミ欄などだけ足す
        setup(fire.getAttribute('data-pref'), fire.getAttribute('data-city'), fire.getAttribute('data-town') || '', document.title.replace(/｜火事速$/, ''));
        return;
      }
      $$('.section', fire).forEach(function (s) { s.hidden = true; });
      setText('.f-title', '火事のページが見つかりません'); setText('.f-lead', t || 'URLが正しいか確かめてください。古い報告は表示されなくなることがあります。');
      var a = el('a', { class: 'btn', href: 'index.html' }, 'いまの火事を見る'); $('.f-stats', fire).appendChild(a);
    };
    if (isNews) loadNews().then(function (N) {
      if (N[id]) renderNews(N[id]);
      else if (fire.hasAttribute('data-pref')) {   // 固定ページは書き込み済みの中身を残し、口コミ欄などだけ足す
        var c0 = fire.getAttribute('data-city'), t0 = fire.getAttribute('data-town') || '';
        setup(fire.getAttribute('data-pref'), c0, t0, document.title.replace(/｜火事速$/, ''));
      }
      else notFound('この報道は表示期間（30日）を過ぎました。');
    });
    else if (!id) notFound();
    else if (!API) notFound('目撃報告の受付を準備中です。');
    else {
      var refresh = function () {
        return getJSON('/api/incident?id=' + encodeURIComponent(id) + (fire.hasAttribute('data-pref') ? '&soft=1' : '')).then(function (j) {
          if (!j.incident) return notFound();
          renderUGC(j);
          var cb = $('[data-comments]', fire); if (cb && cb._reload && refresh.n++) cb._reload();
        }, function (e) { if (!shown) notFound(msg(e)); });
      };
      refresh.n = 0;
      refresh(); setInterval(refresh, 60000);
      document.addEventListener('kaji:posted', function () { setTimeout(refresh, 300); });
    }
  }
})();
