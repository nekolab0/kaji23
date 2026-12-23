# 火事発生マップ（町ごとの火事の傾向）。ロードマップの①（docs/decisions.md 2026-11-29）
# build.py の名前空間で exec される（RECORDS・CODE_OF・TOWNS_JP・TOWN_NAMES・WARD_PARENT・records_in・page・esc などを使う）
#
# 決まり（運営者の依頼 2026-11-29）
# - 火事速が集めた記録を町ごとに数えて出す。1件ずつのピンは出さない（被災した家が特定されないように）
# - 市区町村ページの「この町の火事の傾向」欄として入れる。単体のページは説明ページ（trend-method.html）だけ
# - 色分けの対象は noindex の基準と揃える：町ページの noindex の線は「記録1件だけ」（build.py の thin_pages）。
#   期間内に TREND_MIN_TOWN 件以上の町だけを色分けし、それより少ない町は「データ不足」として町名も件数も出さない。
#   色分けした町の町ページが noindex になっていないことは、生成のたびに trend_check が確かめる
# - index／noindex の判定そのものは、ここでは変えない
import collections

TREND_DAYS = 365          # 対象期間（発生日。今日を含めて365日）
TREND_MIN_TOWN = 2        # 色分けする町の下限（= thin_pages で「1件だけの町」が noindex になる線）
TREND_MIN_CITY = 10       # 傾向の欄を出す市区町村の下限（町名まで分かった記録の件数）
TREND_MIN_HOURS = 20      # 時間帯の棒を出す下限（消防の発表の出動時刻がある記録）
TREND_BINS = ((10, '10件以上', 3), (4, '4〜9件', 2), (TREND_MIN_TOWN, f'{TREND_MIN_TOWN}〜3件', 1))   # (下限, 名前, 色の段階)
TREND_HOURS = ((0, 6, '0〜6時'), (6, 12, '6〜12時'), (12, 18, '12〜18時'), (18, 24, '18〜24時'))
TREND_METHOD = 'trend-method.html'
TREND_METHOD_UPDATED = '2026-11-29'   # 説明ページの本文を直したら変える（データの取得日時とは別）

_TREND_NOW = datetime.datetime.now(JST)
TREND_UNTIL = _TREND_NOW.date()
TREND_SINCE = TREND_UNTIL - datetime.timedelta(days=TREND_DAYS - 1)
TREND_ASOF = f'{_TREND_NOW.month}月{_TREND_NOW.day}日 {_TREND_NOW.hour}:{_TREND_NOW.minute:02d}'

def trend_bin(n):
    for lo, name, lv in TREND_BINS:
        if n >= lo: return lo, name, lv
    return None

def _jdate(d):
    return f'{d.year}年{d.month}月{d.day}日'

def _trend_town_ok(p, city, town):
    """町名が町名一覧と一致する記録だけを町に数える（町の固定ページを作る条件 STATIC_TOWNS と同じ）"""
    code = CODE_OF.get((p, city))
    return bool(town) and bool(code) and town in TOWN_NAMES.get(code, ())

def _official_hour(r):
    a = (r.get('official') or {}).get('at')
    if not a: return None
    try: t = datetime.datetime.fromisoformat(a.replace('Z', '+00:00'))
    except ValueError: return None
    if t.tzinfo is None: t = t.replace(tzinfo=JST)
    return t.astimezone(JST).hour

_TREND_CACHE = {}
def trend_of(p, c):
    """市区町村（政令市はその市全体、区はその区）の、直近 TREND_DAYS 日の町ごとの件数"""
    k = (p, c)
    if k in _TREND_CACHE: return _TREND_CACHE[k]
    since = TREND_SINCE.isoformat()
    rs = [r for r in records_in(p, c) if since <= r['day'] <= TREND_UNTIL.isoformat()]
    towns = collections.Counter((r['city'], r['town']) for r in rs if _trend_town_ok(p, r['city'], r['town']))
    colored = {tk: n for tk, n in towns.items() if trend_bin(n)}
    hours = [h for h in (_official_hour(r) for r in rs) if h is not None]
    t = {'p': p, 'c': c, 'all': len(rs), 'town_total': sum(towns.values()), 'towns': towns, 'colored': colored,
         'short_towns': sum(1 for n in towns.values() if not trend_bin(n)), 'short_recs': sum(n for n in towns.values() if not trend_bin(n)),
         'n_official': sum(1 for r in rs if r.get('official')), 'n_news': sum(1 for r in rs if from_news(r)),
         'first': min((r['day'] for r in rs), default=None), 'hours': hours}
    t['show'] = t['town_total'] >= TREND_MIN_CITY
    _TREND_CACHE[k] = t
    return t

def _town_label(c, city, town):
    return (city[len(c):] if city != c and city.startswith(c) else '') + town

def _trend_hours(t):
    hs = t['hours']
    if len(hs) < TREND_MIN_HOURS: return ''
    cnt = [sum(1 for h in hs if a <= h < b) for a, b, _ in TREND_HOURS]
    mx = max(cnt) or 1
    rows = ''.join(f'<li{" class=tr-max" if n == mx else ""}><span class="tr-hl">{lab}</span><span class="tr-bar"><i style="width:{round(n / mx * 100)}%"></i></span>'
                   f'<span class="tr-hn">{n}件（{round(n / len(hs) * 100)}%）</span></li>'
                   for (_, _, lab), n in zip(TREND_HOURS, cnt))
    return (f'<h3 class="tr-h3">時間帯（消防の発表の出動時刻 {len(hs)}件）</h3><ul class="tr-hours">{rows}</ul>'
            '<p class="small muted">報道だけの火事は、発生の時刻ではなく配信の時刻しかわからないので数えていません。</p>')

def _trend_points(t, prefix=''):
    """地図に置く点（色分けした町だけ。1町に1つ、町の代表点。件数は区分だけを渡す）"""
    pts = []
    for (city, town), n in sorted(t['colored'].items(), key=lambda x: -x[1]):
        pt = town_pt(t['p'], city, town)
        if not pt: continue
        pts.append([pt[0], pt[1], prefix + _town_label(t['c'], city, town), trend_bin(n)[2], town_href(t['p'], city, town)])
    return pts

TREND_COLORS = {1: '#ee9f8c', 2: '#d9573c', 3: '#a32a14'}   # assets/trend.js と同じ色（site.css の --heat-2〜4）

def _trend_svg(pts):
    """地図の読み込みを待たずに見せる、丸の配置だけの絵（HTML に直接書く。JS なしでも見える）。
    経度は緯度の cos で縮め、Leaflet の地図とおおよそ同じ並びにする。地図が読み込めたら置き換わる"""
    import math
    W, H, PAD = 800, 380, 28
    lats = [p[0] for p in pts]; lngs = [p[1] for p in pts]
    k = math.cos(math.radians(sum(lats) / len(lats)))
    x0, x1 = min(lngs) * k, max(lngs) * k
    y0, y1 = min(lats), max(lats)
    sx = (W - 2 * PAD) / (x1 - x0) if x1 > x0 else 0
    sy = (H - 2 * PAD) / (y1 - y0) if y1 > y0 else 0
    sc = min(v for v in (sx, sy) if v) if (sx or sy) else 0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    dots = []
    for lat, lng, name, lv, _ in sorted(pts, key=lambda p: p[3]):
        x = W / 2 + (lng * k - cx) * sc
        y = H / 2 - (lat - cy) * sc
        dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{(5 + lv * 3) * 1.3:.0f}" fill="{TREND_COLORS[lv]}" fill-opacity=".85" stroke="#fff"><title>{esc(name)}</title></circle>')
    return (f'<svg class="tr-svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid meet" role="img" aria-hidden="true" focusable="false">'
            + ''.join(dots) + '</svg>')

def _trend_map(pts, caption):
    """欄の地図。ページを開いた瞬間は丸の配置の絵（_trend_svg）を出し、Leaflet と地図タイルが届いたら本物の地図に置き換える。
    Leaflet はページの読み込みと並行して取りに行き（preload＋defer）、地図タイルのサーバーには先に接続しておく（preconnect）。
    地図のすぐ下に凡例を置き、何の地図かを見出しで示す（2026-11-29 運営者の依頼）"""
    if not pts: return ''
    data = json.dumps(pts, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    legend = ''.join(f'<li><i class="tr-sw tr-b{lv}"></i>{name}</li>' for _, name, lv in TREND_BINS)
    return ('<link rel="preconnect" href="https://cyberjapandata.gsi.go.jp" crossorigin>'
            '<link rel="preload" href="assets/vendor/leaflet.js" as="script">'
            '<link rel="preload" href="assets/vendor/leaflet.css" as="style">'
            f'<figure class="tr-fig"><figcaption class="tr-cap">{caption}</figcaption>'
            f'<div class="tr-map" data-trend-box role="region" aria-label="{esc(caption)}">{_trend_svg(pts)}</div>'
            f'<ul class="tr-legend-row">{legend}<li class="muted">色なし＝データ不足（地図に出さない）</li></ul>'
            f'<p class="small muted tr-map-note">丸は町の代表点（町のおよその中心）で、火事が起きた建物の場所ではありません。1つの町に丸は1つです。丸を押すと町のページへ進めます。</p>'
            f'<script type="application/json" data-trend-pts>{data}</script></figure>'
            '<script src="assets/vendor/leaflet.js" defer></script><script src="assets/trend.js" defer></script>')

def trend_section(p, c):
    """市区町村ページ（と23区の区ページ）の「この町の火事の傾向」欄"""
    t = trend_of(p, c)
    head = f'<section class="section trend" id="trend" aria-labelledby="trendh"><h2 id="trendh">{esc(c)}の火事の傾向（直近1年）</h2>'
    method = f'<p class="small tr-method"><a href="{TREND_METHOD}">集計の方法・対象期間・更新日について →</a>（{TREND_ASOF}取得）</p>'
    if not t['show']:   # 傾向を出せない市区町村には欄ごと出さない（定型文の水増しを避ける。SEO 担当の条件 2026-11-29）
        return ''
    top = sorted(t['colored'].items(), key=lambda x: (-x[1], x[0]))[:3]
    first = datetime.date.fromisoformat(t['first']) if t['first'] else None
    late = (f'{esc(c)}の記録は{first.year}年{first.month}月以降の分しかないため、実際の対象は1年より短い期間です。'
            if first and (first - TREND_SINCE).days > 31 else '')
    top_s = '・'.join(f'{esc(_town_label(c, city, town))}（{n}件）' for (city, town), n in top)
    lead = (f'<p>直近1年（今日を含む{TREND_DAYS}日・{TREND_ASOF}時点）に{SITE_NAME}が記録した{esc(c)}の火事は<strong>{t["all"]}件</strong>'
            f'（町名まで分かったもの{t["town_total"]}件）。' + (f'記録が多い町は{top_s}です。' if top else f'記録が{TREND_MIN_TOWN}件以上の町はありません。') + '</p>'
            + (f'<p class="small"><strong>{late}</strong></p>' if late else '') +
            '<p class="small muted">火事速の収録分だけの件数です。収録している情報源が地域・時期で違うため、ほかの市区町村や前の年との件数の比較には使えません。</p>')
    groups = ''
    for lo, name, lv in TREND_BINS:
        items = sorted(((tk, n) for tk, n in t['colored'].items() if trend_bin(n)[0] == lo), key=lambda x: (-x[1], x[0]))
        if not items: continue
        links = ''.join(f'<a class="tr-b{lv}" href="{esc(town_href(p, city, town))}">{esc(_town_label(c, city, town))}<span class="cnt">{n}</span></a>' for (city, town), n in items)
        grid = f'<div class="town-grid">{links}</div>'
        if len(items) > 30:   # 町が多い区分は閉じておく（中身は HTML にあるので JS なしでも読める）
            grid = f'<details class="towns"><summary>{len(items)}町を表示</summary>{grid}</details>'
        groups += f'<div class="tr-group"><h3 class="tr-h3"><i class="tr-sw tr-b{lv}"></i>{name}（{len(items)}町）</h3>{grid}</div>'
    short = (f'<p class="small tr-short"><i class="tr-sw tr-b0"></i>データ不足の町：{t["short_towns"]}町（記録が{TREND_MIN_TOWN - 1}件の町。町名と件数は出していません）</p>' if t['short_towns'] else '')
    src = (f'<p class="small">出どころ：消防の発表 {t["n_official"]}件・報道 {t["n_news"]}件'
           + (f'（両方ある火事は両方に数えています）' if t['n_official'] + t['n_news'] > t['all'] else '')
           + (f'／この期間でいちばん古い記録 {first.year}年{first.month}月' if first else '') + '</p>')
    mapbox = _trend_map(_trend_points(t), f'{esc(c)}の町ごとの火事の件数（直近1年・色は件数の区分）')
    return (head + lead + mapbox + groups + short + _trend_hours(t) + src + method + '</section>')

def trend_town_line(p, city, town):
    """町ページの1行（「この町の火事の傾向」）。政令市の区の町は、区のページの欄へつなぐ"""
    par = WARD_PARENT.get((p, city))
    t = trend_of(p, city)
    link_c = city if t['show'] or not par else par
    if not t['show'] and par: t = trend_of(p, par)
    n = t['towns'].get((city, town), 0)
    b = trend_bin(n)
    if not b or not t['show']:   # データ不足の町には行を出さない（SEO 担当の条件 2026-11-29）
        return ''
    rank = 1 + sum(1 for v in t['colored'].values() if v > n)
    same = sum(1 for v in t['colored'].values() if v == n) > 1
    msg = (f'直近1年に{SITE_NAME}が記録した火事は<strong>{n}件</strong>（{b[1]}の区分）で、{esc(t["c"])}で記録がある町のうち'
           f'{rank}番目{"（同数の町あり）" if same else ""}に多い町です。件数は火事速の収録分だけです。')
    more = f'<a href="{esc(city_file(p, link_c))}#trend">{esc(link_c)}の火事の傾向を見る →</a>'
    return (f'<section class="section trend" aria-labelledby="trendt"><h2 id="trendt">{esc(town)}の火事の傾向</h2><p>{msg}</p>'
            f'<p class="small">{more}　<a href="{TREND_METHOD}">集計の方法 →</a></p></section>')

def trend_pref_section(p):
    """都道府県ページ：傾向の欄がある市区町村の一覧（市区町村ページの欄へ）"""
    rows = []
    for c, _ in AREAS_RAW['prefs'][p]:
        if WARD_PARENT.get((p, c)) or is23(p, c): continue
        t = trend_of(p, c)
        if t['show']: rows.append((c, t))
    for name, _ in PARENTS.get(p, []):
        t = trend_of(p, name)
        if t['show']: rows.append((name, t))
    head = f'<section class="section trend" id="trend" aria-labelledby="trendp"><h2 id="trendp">{esc(p)}の市区町村ごとの火事の傾向</h2>'
    tail = f'<p class="small"><a href="{TREND_METHOD}">集計の方法・対象期間・更新日について →</a>（{TREND_ASOF}取得）</p></section>'
    if not rows: return ''
    rows.sort(key=lambda x: (-x[1]['all'], x[0]))
    links = ''.join(f'<a href="{esc(city_file(p, c))}#trend">{esc(c)}<span class="cnt">{t["all"]}</span></a>' for c, t in rows)
    pts = [x for c, t in rows for x in _trend_points(t, prefix=c)]
    n_towns = sum(len(t['colored']) for _, t in rows)
    mapbox = _trend_map(pts, f'{esc(p)}の町ごとの火事の件数（直近1年・色は件数の区分。傾向の欄がある{len(rows)}市区町村の{n_towns}町）')
    return (head + f'<p>直近1年の記録から、町ごとの火事の件数を出している市区町村は{len(rows)}です。町名まで分かった記録が直近1年に{TREND_MIN_CITY}件に届かない市区町村の町は、地図にも一覧にも出していません。</p>'
            + mapbox + f'<h3 class="tr-h3">市区町村から見る（数字は直近1年の件数・{SITE_NAME}の収録分）</h3><div class="town-grid">{links}</div>' + tail)

def trend_check(thin):
    """生成のたびの検査（check で落ちる）：件数の合計が合うこと・色分けした町の町ページが noindex でないこと・データ不足の町に色がないこと"""
    errs = []
    for (p, c), t in list(_TREND_CACHE.items()):
        s = sum(t['colored'].values()) + t['short_recs']
        if s != t['town_total']: errs.append(f'{p}{c}: 区分の合計 {s} ≠ 町名つき {t["town_total"]}')
        for (city, town), n in t['colored'].items():
            if n < TREND_MIN_TOWN: errs.append(f'{p}{city}{town}: {n}件なのに色分けしている')
            if not is23(p, city) and static_town_file(p, city, town) in thin:
                errs.append(f'{p}{city}{town}: 色分けしているが町ページが noindex（{static_town_file(p, city, town)}）')
        if t['show'] and city_file(p, c) in thin: errs.append(f'{p}{c}: 傾向の欄があるのに市区町村ページが noindex')
    return errs

def trend_summary():
    shown = [t for t in _TREND_CACHE.values() if t['show']]
    return {'since': TREND_SINCE.isoformat(), 'until': TREND_UNTIL.isoformat(), 'min_town': TREND_MIN_TOWN, 'min_city': TREND_MIN_CITY,
            'cities_shown': len(shown), 'towns_colored': len({(t['p'], k) for t in shown for k in t['colored']}),
            'checked': len(_TREND_CACHE)}

def trend_method_page():
    bins = ''.join(f'<li><i class="tr-sw tr-b{lv}"></i>{name}</li>' for _, name, lv in TREND_BINS)
    u = datetime.date.fromisoformat(TREND_METHOD_UPDATED)
    body = f'''<div class="wrap">
<section class="hero"><p class="crumb"><a href="index.html">トップ</a> ／ 町ごとの火事の傾向の集計方法</p>
<h1>町ごとの火事の傾向：集計の方法と対象期間</h1>
<p class="lead">市区町村ページの「火事の傾向（直近1年）」と、町ページの「この町の火事の傾向」の数え方を説明します。数字は{SITE_NAME}が自分で記録した火事から作っています。</p>
<p class="small muted">この説明の更新日：{_jdate(u)}　／　各ページの件数は約30分ごとに作り直しています（取得の日時は各ページの欄に書いています）。</p></section>
<section class="section" aria-labelledby="what"><h2 id="what">数えているもの</h2>
<ul>
<li>{SITE_NAME}が記録した火事です。情報源は、消防本部の出動情報・火災メールでの発表と、報道（場所と日付だけを使っています）です。近所の人の目撃報告・口コミは、内容を確かめていないので数えていません。</li>
<li>同じ日・同じ町で、消防の発表と報道の両方がある火事は1件として数えます。</li>
<li>火事ではないのに取り込んでしまった発表、誤報と発表されたものは数えていません。</li>
<li>町ごとの件数に入れるのは、町名が町名の一覧（Geolonia 住所データ）と一致した記録だけです。町名がわからない記録は市区町村の件数にだけ入ります。</li>
</ul></section>
<section class="section" aria-labelledby="span"><h2 id="span">対象期間</h2>
<p>今日を含めた直近{TREND_DAYS}日の発生日の記録です。毎回の作り直しで期間も1日ずつ進みます。地域によっては{SITE_NAME}が記録を始めた時期がもっと新しいため、各ページに「この期間でいちばん古い記録」の年月を出しています。</p></section>
<section class="section" aria-labelledby="bins"><h2 id="bins">件数の区分と「データ不足」</h2>
<ul class="plain tr-legend">{bins}<li><i class="tr-sw tr-b0"></i>データ不足（記録が{TREND_MIN_TOWN - 1}件の町）</li></ul>
<ul>
<li>区分は全国共通の固定の線です。市区町村ごとの多い・少ないの順位ではありません。</li>
<li>直近1年の記録が{TREND_MIN_TOWN - 1}件の町は「データ不足」とし、色を付けず、町名と件数も出しません。1件の火事から、被災したお宅が推測されるのを避けるためです。この線は、{SITE_NAME}が町のページを検索エンジンに登録するかどうかの基準と同じです。</li>
<li>町名まで分かった記録が直近1年に{TREND_MIN_CITY}件に届かない市区町村には、町ごとの傾向の欄を出していません。同じく「データ不足」の町のページには、傾向の行を出していません。傾向の欄がある市区町村は、各都道府県のページに一覧があります。</li>
<li>時間帯は、消防の発表の出動時刻がある記録が{TREND_MIN_HOURS}件以上あるときだけ出します。報道だけの火事は発生の時刻がわからないので入れていません。</li>
</ul></section>
<section class="section" aria-labelledby="pos"><h2 id="pos">地図の丸の位置</h2>
<p>丸は1つの町に1つで、町のおよその中心（町の代表点）に置いています。火事が起きた建物の場所ではありません。火事の1件ずつの位置は表示しません。いま起きている火事を1件ずつ見るときは<a href="map.html">火事マップ</a>をお使いください。</p>
<p class="small muted">地図：国土地理院の地図（淡色地図）。町の代表点：Geolonia 住所データ（CC BY 4.0）。</p></section>
<section class="section" aria-labelledby="limit"><h2 id="limit">読むときの注意</h2>
<ul>
<li>件数は{SITE_NAME}が集められた分だけで、その地域で起きたすべての火事ではありません。消防の発表を読み取れている地域と、報道だけの地域では件数が大きく違います。ほかの市区町村や前の年との比較には使わないでください。</li>
<li>件数が多い町が、火事の起きやすい町とは限りません（人口・建物の数・情報源の違いで変わります）。地域の火災の危険度は、自治体や消防が公表している資料をご確認ください。</li>
<li>火や煙が見えたら、まず119番に通報してください。</li>
</ul></section>
<section class="section" aria-labelledby="fix"><h2 id="fix">訂正のご連絡</h2>
<p>誤りや、載せないでほしい内容があれば、<a href="mailto:contact@kajisoku.jp">contact@kajisoku.jp</a> までご連絡ください。編集の方針は<a href="about.html">サイトについて</a>にあります。</p></section>
</div>'''
    title = f'町ごとの火事の傾向の集計方法・対象期間｜{SITE_NAME}'
    desc = f'{SITE_NAME}の「町ごとの火事の傾向」の数え方。対象は直近{TREND_DAYS}日の消防の発表・報道の記録、記録1件の町はデータ不足として出さない、地図の丸は町の代表点。'
    return page('trend-method', title, desc, body, ld_extra=[bc_ld([('町ごとの火事の傾向の集計方法', None)])])

def trend_files(out_dir):
    """火事のページ（assets/site.js の「この場所の火事の記録」欄）が読む、都道府県ごとの傾向の数字（data/trend/NN.js）。
    2026-12-02 運営者の依頼（火事のページに来た人がすぐ帰る対策の③）。市区町村ページの欄と同じ決まりで、
    欄を出している市区町村（show）だけを書き、町は色分けした町（記録 TREND_MIN_TOWN 件以上）だけ書く。データ不足の町の件数は書かない。
    {市区町村: {a: 件数, t: 町名つき件数, c: {"区|町": 件数}, h: [0-6時, 6-12時, 12-18時, 18-24時] or null}} と、
    欄のない政令市の区には {p: 親の市}（親の欄を使う）"""
    d = out_dir / 'data' / 'trend'
    d.mkdir(parents=True, exist_ok=True)
    for (p, c) in list(CODE_OF):
        trend_of(p, c)
    for p, lst in PARENTS.items():
        for name, _ in lst: trend_of(p, name)
    by_pref = {p: {} for p in PREFS}
    for (p, c), t in list(_TREND_CACHE.items()):
        if not t['show']: continue
        hs = t['hours']
        h = [sum(1 for x in hs if a <= x < b) for a, b, _ in TREND_HOURS] if len(hs) >= TREND_MIN_HOURS else None
        by_pref[p][c] = {'a': t['all'], 't': t['town_total'], 'c': {f'{city}|{town}': n for (city, town), n in t['colored'].items()}, 'h': h}
    for (p, w), par in WARD_PARENT.items():
        if w not in by_pref[p] and par in by_pref[p]: by_pref[p][w] = {'p': par}
    meta = {'since': TREND_SINCE.isoformat(), 'asof': TREND_ASOF}
    for i, p in enumerate(PREFS, 1):
        body = json.dumps({'m': meta, 'd': by_pref[p]}, ensure_ascii=False, separators=(',', ':'))
        (d / f'{i:02d}.js').write_text(f'(window.KAJI_TREND = window.KAJI_TREND || {{}})[{i}] = {body};\n', encoding='utf-8')

RISK_MAX_AGE_H = 6   # 気象庁の注意報・警報の取得からこれ以上たっていたら欄を出さない（古い「発表中」を見せない）

def risk_js():
    """火事のページの「今日の火事に関わる気象」欄（assets/site.js）が読む data/risk.js。
    collector/jma_warn.mjs が書いた data/raw/jma_warn.json を、サイトの市区町村コード（5桁）ごとにする。
    気象庁の区域は「市区町村コード5桁＋00」。政令市の区が区域にないときは、市（コードの下1桁を0にしたもの）の区域を使う。
    ファイルがない・古いときは ok: false を書き、欄は出さない"""
    f = RAW / 'jma_warn.json'
    empty = 'window.KAJI_RISK = {"ok":false};\n'
    if not f.exists(): return empty
    try: j = json.loads(f.read_text(encoding='utf-8'))
    except ValueError: return empty
    try: got = datetime.datetime.fromisoformat(j['fetchedAt'].replace('Z', '+00:00'))
    except (KeyError, ValueError): return empty
    if datetime.datetime.now(datetime.timezone.utc) - got > datetime.timedelta(hours=RISK_MAX_AGE_H): return empty
    jma = j.get('areas', {})
    by_name = {}
    for k, nm in (j.get('names') or {}).items(): by_name[(k[:2], nm)] = k
    out = {}
    for (p, c), code in CODE_OF.items():
        w = jma.get(code + '00')
        par = WARD_PARENT.get((p, c))
        if w is None and par:   # 政令市の区：区の区域がなければ、市の区域（同じ都道府県・同じ名前）
            k = by_name.get((code[:2], par))
            w = jma.get(k) if k else jma.get(f'{int(code) // 10 * 10:05d}00')
        if w: out[code] = w
    asof = got.astimezone(JST)
    data = {'ok': True, 'asof': f'{asof.month}月{asof.day}日 {asof.hour}:{asof.minute:02d}', 'a': out}
    return 'window.KAJI_RISK = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
