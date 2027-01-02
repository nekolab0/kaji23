# 全国版: 都道府県・市区町村・町のページ、検索索引、件数
# build.py から読み込む（build.py の関数・変数をそのまま使う）
import collections

AREAS_RAW = json.load(open(RAW / 'areas.json', encoding='utf-8'))
PREFS = list(AREAS_RAW['prefs'])
PARENTS = AREAS_RAW.get('parents', {})                       # 政令市 {都道府県: [[市名, [区...]], ...]}
CODE_OF = {(p, c): code for p, v in AREAS_RAW['prefs'].items() for c, code in v}
AREA_OF_CODE = {code: (p, c) for (p, c), code in CODE_OF.items()}
WARD_PARENT = {(p, w): name for p, lst in PARENTS.items() for name, wards in lst for w in wards}
TOWNS_JP = json.load(open(RAW / 'towns_jp.json', encoding='utf-8'))['towns']
TOKYO23 = [w['name'] for w in sorted(wards, key=lambda w: w['code'])]
REGIONS = [('北海道・東北', PREFS[0:7]), ('関東', PREFS[7:14]), ('中部', PREFS[14:23]), ('近畿', PREFS[23:30]),
           ('中国', PREFS[30:35]), ('四国', PREFS[35:39]), ('九州・沖縄', PREFS[39:47])]

# ---------- 件数（報道の記録。報告の件数はページを開いたときに受付サーバーから足す） ----------
_ap = RAW / 'news_archive.json'
ARCHIVE = json.load(open(_ap, encoding='utf-8'))['fires'] if _ap.exists() else {}
COUNTS = collections.Counter()
for pref, city, town, day in ARCHIVE.values():
    COUNTS[pref] += 1; COUNTS[f'{pref}|{city}'] += 1
    if town: COUNTS[f'{pref}|{city}|{town}'] += 1
    par = WARD_PARENT.get((pref, city))
    if par: COUNTS[f'{pref}|{par}'] += 1

# ---------- 記録（報道の全期間）: 火事の固定ページ・町の固定ページ・説明文に使う ----------
NEWS_BY_ID = {x['id']: x for x in news['incidents']}
def _rec(aid, v):
    x = NEWS_BY_ID.get(aid)
    pref, city, town, day = v
    return {'aid': aid, 'fid': 'n-' + aid, 'pref': pref, 'city': city, 'town': town or '', 'day': day, 'x': x}
RECORDS = [_rec(aid, v) for aid, v in ARCHIVE.items()]
for aid, x in NEWS_BY_ID.items():   # 保存前の最新分も
    if aid not in ARCHIVE:
        RECORDS.append({'aid': aid, 'fid': 'n-' + aid, 'pref': x.get('pref') or '東京都', 'city': x.get('city') or x['ward'],
                        'town': base_of(x['town']) if x.get('town') else '', 'day': x['first'][:10], 'x': x})
# 消防本部の発表（受付サーバーが集めたもの）。同じ日・同じ町の報道があれば、報道のページに発表を添える
_op = RAW / 'official_archive.json'
OFFICIAL = json.load(open(_op, encoding='utf-8'))['fires'] if _op.exists() else {}
# 火事ではない取り込みと、隣の都府県へ応援に出た発表（市川市の「東京都江戸川区…」）。記録は消さず、ページ・件数・統計に使わない
from outside import unusable, in_other_pref   # 見分け方（outside_test.py で確かめる）
_news_key = {(r['pref'], r['city'], r['town'], r['day']): r for r in RECORDS}
_news_city_day = {}
for r in RECORDS: _news_city_day.setdefault((r['pref'], r['city'], r['day']), []).append(r)
TOWN_NAMES = {code: {t[0] for t in ts} for code, ts in TOWNS_JP.items()}
_TOWN_SORTED = {}
def norm_town(pref, city, t):
    """発表の町名を、全国の町名一覧にある町名に合わせる（「丸谷町○○工場」→「丸谷町」）。合わなければ空（市区町村まで）"""
    if not t: return ''
    code = CODE_OF.get((pref, city))
    if not code: return ''
    names = TOWN_NAMES.get(code, ())
    if t in names: return t
    if code not in _TOWN_SORTED: _TOWN_SORTED[code] = sorted(names, key=len, reverse=True)
    t2 = t.replace('ヶ', 'ケ')
    for n in _TOWN_SORTED[code]:
        if t.startswith(n) or t2.startswith(n.replace('ヶ', 'ケ')): return n
    if t.startswith(city) and t != city: return norm_town(pref, city, t[len(city):])   # 「千歳市富士」→「富士」（2027-01-01）
    return ''
_off_seen = set()
# 先に公開した URL を残す（2026-12-07・seo/decisions.md の改修 B の PR3）。
# 消防の発表のページ f-o-{id} をすでに公開していて、同じ火事の報道のページ f-n- をまだ公開していないときは、報道を発表のページに添える
# （今までは発表のページが報道のページにまとまって移動ページになり、X に送った f-o- の URL が別の火事へ飛ぶことがあった）。
# 報道の f-n- の URL は発表のページへの移動ページにする（build.py の moved_target・moved_pages）。添えた組は data/raw/news_absorbed.json に残し、
# fire_first_seen.json から消えたあとも同じ扱いを続ける。すでにまとまった分（報道のページを公開済み）は戻さない
_fs_path = RAW / 'fire_first_seen.json'
_FIRST_SEEN = json.load(open(_fs_path, encoding='utf-8')) if _fs_path.exists() else {}
_ab_path = RAW / 'news_absorbed.json'
NEWS_ABSORBED = json.load(open(_ab_path, encoding='utf-8')).get('absorbed', {}) if _ab_path.exists() else {}
from absorb import should_absorb, prune_absorbed   # 添えるかの判定（absorb_test.py で確かめる）
NEWS_ALIAS = {}   # この回に実際に添えた分（報道の id → 発表の id）。build.py の fire_href がリンク先に使う
OFFICIAL_PAGE = {}   # 発表の id → その火事が載るページの fid（build.py の live_pages。受付サーバーの /api/live が url・urlReady に使う。改修 B の PR4）
for oid, v in sorted(OFFICIAL.items(), key=lambda kv: (kv[0].startswith('o-b-'), kv[0])):   # 受付サーバーの分（火事のページがある）を先に
    pref, city, town, day, kind, at, sname, surl, status = (list(v) + [''] * 9)[:9]
    if status == '誤報' or unusable(v): continue
    town = norm_town(pref, city, town)
    dk = (pref, city, town, day) if town else (pref, city, (at or day)[:16])
    if dk in _off_seen: continue   # さかのぼって取り込んだ分と、受付サーバーの分の重なり
    _off_seen.add(dk)
    o = {'kind': kind, 'at': at, 'name': sname, 'url': surl, 'status': status}
    hit = _news_key.get((pref, city, town, day))
    if hit is None:   # 町名のない報道と同じ日・同じ市区町村
        hit = next((r for r in _news_city_day.get((pref, city, day), []) if not r['town'] or not town), None)
    if hit is not None:
        if hit.get('absorbed'): OFFICIAL_PAGE[oid] = hit['absorbed']; continue   # 別の発表のページに添えた報道
        if 'official' not in hit and (pref, city) in CODE_OF and should_absorb(hit['aid'], oid, NEWS_ABSORBED, _FIRST_SEEN):   # site/absorb.py
            hit['absorbed'] = oid; NEWS_ABSORBED[hit['aid']] = oid; NEWS_ALIAS[hit['aid']] = oid; OFFICIAL_PAGE[oid] = oid
            RECORDS.append({'aid': oid, 'fid': oid, 'pref': pref, 'city': city, 'town': hit['town'] or town, 'day': day, 'x': hit['x'], 'official': o})
            continue
        hit.setdefault('official', o); OFFICIAL_PAGE[oid] = hit['fid']
        if not hit['town'] and town: hit['town'] = town
        continue
    if (pref, city) not in CODE_OF: continue
    RECORDS.append({'aid': oid, 'fid': oid, 'pref': pref, 'city': city, 'town': town, 'day': day, 'x': None, 'official': o})
    OFFICIAL_PAGE[oid] = oid
_n_drop = prune_absorbed(NEWS_ABSORBED, {r['aid'] for r in RECORDS if r['fid'].startswith('n-')}, NEWS_ALIAS)   # site/absorb.py
print(f'報道を発表のページに添えた：{len(NEWS_ALIAS)}件（記録 {len(NEWS_ABSORBED)}組・この回に外した組 {len(_n_drop)}）')
RECORDS[:] = [r for r in RECORDS if not r.get('absorbed')]
_ab_path.write_text(json.dumps({'note': '消防の発表のページ（f-o-）に添えた報道（報道の id → 発表の id）。site/nation.py・build.py の moved_target', 'absorbed': dict(sorted(NEWS_ABSORBED.items()))}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
RECORDS.sort(key=lambda r: (r['day'], (r['x'] or {}).get('first', '') or (r.get('official') or {}).get('at', '')), reverse=True)
# 件数（報道の記録＋消防の発表）
COUNTS = collections.Counter()
for r in RECORDS:
    pref, city, town = r['pref'], r['city'], r['town']
    COUNTS[pref] += 1; COUNTS[f'{pref}|{city}'] += 1
    if town: COUNTS[f'{pref}|{city}|{town}'] += 1
    par = WARD_PARENT.get((pref, city))
    if par: COUNTS[f'{pref}|{par}'] += 1
_rec_days = [r['day'] for r in RECORDS if r.get('day')]
COUNT_SINCE = min(_rec_days) if _rec_days else ''
# 市区町村の名前の横の数字の意味（都道府県ページの一覧の下に出す）。リンク先の「火事の記録（N件）」と同じ数（count_check で確かめる）
COUNT_NOTE = (f'<p class="small muted">名前の横の数字は、{SITE_NAME}がこれまでに記録した火事の件数です（報道・消防本部の発表・自治体のオープンデータ。'
              + (f'{int(COUNT_SINCE[:4])}年{int(COUNT_SINCE[5:7])}月{int(COUNT_SINCE[8:10])}日以降・' if COUNT_SINCE else '')
              + '同じ日・同じ町の報道と発表は1件にまとめています）。各ページの「火事の記録」に、同じ件数の一覧があります。</p>')
def static_town_file(p, c, t): return f'm-{p}-{c}-{t}.html'
STATIC_TOWNS = set()
for r in RECORDS:
    p_, c_, t_ = r['pref'], r['city'], r['town']
    if not t_ or p_ == '東京都' and c_ in by_name: continue
    code = CODE_OF.get((p_, c_))
    if code and t_ in TOWN_NAMES.get(code, ()): STATIC_TOWNS.add((p_, c_, t_))

def is23(pref, city): return pref == '東京都' and city in by_name
def pref_file(p): return f'p-{p}.html'
def city_file(p, c):
    if is23(p, c): return by_name[c]['slug'] + '.html'
    return f'c-{p}-{c}.html'
def town_href(p, c, t):
    if is23(p, c):
        x = TOWNS.get((c, t))
        if x: return x['file']
    if (p, c, t) in STATIC_TOWNS: return static_town_file(p, c, t)
    code = CODE_OF.get((p, c))
    return f'town.html?c={code}&t={quote(t)}' if code else city_file(p, c)
def cnt_badge(key):
    n = COUNTS.get(key, 0)
    return f'<span class="cnt">{n}</span>' if n else ''

def news_in(pref=None, city=None, town=None):
    out = []
    for x in news['incidents']:
        xp = x.get('pref', '東京都'); xc = x.get('city', x['ward'])
        if pref and xp != pref: continue
        if city and xc != city and WARD_PARENT.get((xp, xc)) != city: continue
        if town and (not x['town'] or base_of(x['town']) != town): continue
        out.append(x)
    return out

ALERT_JP = '''<div class="alert" role="note"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#9e2914" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 9v4"/><path d="M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/></svg>
<p><strong>火や煙が見えたらすぐ119番。</strong>火事かどうかの確認だけで119番にかけないでください。現場には近づかないでください。</p></div>'''

def fire_alert(p, c):
    """火事のページの注意文。確かめる先は、その市区町村の案内ダイヤルか消防の出動情報ページにする
    （2026-12-23：全国のページに東京消防庁の番号が出ていた）。どちらもなければ番号を出さない"""
    if is23(p, c): return ALERT
    par = WARD_PARENT.get((p, c)); name = par or c
    d = DIAL.get(f'{p}|{c}') or (DIAL.get(f'{p}|{par}') if par else None) or {}
    if d.get('tel'):
        nums = ' または '.join(f'<a class="num" href="tel:{esc(t.replace("-", ""))}">{esc(t)}</a>' for t in d['tel'])   # 番号が2つの市は両方出す
        how = f'{esc(name)}の案内ダイヤル {nums} へ'
    elif d.get('web'):
        how = f'<a href="{esc(d["web"][0])}" target="_blank" rel="noopener">{esc(name)}の消防の出動情報（公式）</a>へ'
    else: return ALERT_JP
    old = '火事かどうかの確認だけで119番にかけないでください。'
    if old not in ALERT_JP: raise SystemExit('fire_alert: ALERT_JP の文が変わり、案内先を差し込めません')
    return ALERT_JP.replace(old, f'出動中の火事を確かめたいときは、{how}（119番は使わないでください）。')

# ---------- 検索索引（町名12万件を、2文字ごとの分割ファイルに） ----------
N_SHARDS = 512
def knorm(s): return s.replace('ヶ', 'ケ').replace('ｹ', 'ケ')
def shard_of(a, b): return (ord(a) * 31 + ord(b)) % N_SHARDS
def build_search_index(out_dir):
    shards = [[] for _ in range(N_SHARDS)]
    for code, towns_ in TOWNS_JP.items():
        if code not in AREA_OF_CODE: continue
        p, c = AREA_OF_CODE[code]
        cname = re.sub(r'（.*）$', '', c)
        for t in towns_:
            s = knorm(cname + t[0]); entry = f'{code}:{t[0]}'
            for k in {shard_of(s[i], s[i + 1]) for i in range(len(s) - 1)}: shards[k].append(entry)
    (out_dir / 's').mkdir(parents=True, exist_ok=True)
    sizes = []
    for i, lst in enumerate(shards):
        (out_dir / 's' / f'{i}.js').write_text(f'__kajiShard({i},{json.dumps(lst, ensure_ascii=False, separators=(",", ":"))});', encoding='utf-8')
        sizes.append(len(lst))
    return sizes

def areas_js(sizes):
    data = {'prefs': {p: [c for c, _ in v] for p, v in AREAS_RAW['prefs'].items()},
            'codes': {code: [p, c] for (p, c), code in CODE_OF.items()},
            'parents': PARENTS, 'kana': AREAS_RAW.get('kana', {}), 'pkana': AREAS_RAW.get('pref_kana', {}),
            'shards': sizes, 'counts': {k: v for k, v in COUNTS.items()},
            'tokyo23': {w['name']: w['slug'] for w in wards},
            'towns23': {f'{t["ward"]}|{t["base"]}': t['file'] for t in TOWN_LIST}}
    return ('// 全国の都道府県・市区町村（総務省 全国地方公共団体コード）、検索索引の大きさ、報道の件数\n'
            'window.KAJI_AREAS = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')

def town_files(out_dir):
    """市区町村ごとの町名と位置（町のページで「近くの町」を出すのに使う）"""
    (out_dir / 't').mkdir(parents=True, exist_ok=True)
    for code, towns_ in TOWNS_JP.items():
        (out_dir / 't' / f'{code}.js').write_text(f'__kajiTowns("{code}",{json.dumps(towns_, ensure_ascii=False, separators=(",", ":"))});', encoding='utf-8')

def national_search(placeholder='市区町村・町名（例：中区栄）', autofocus=False):
    return (f'<div class="nsearch" data-nsearch><label for="nq" class="sr">都道府県・市区町村・町名で検索</label>'
            f'<input id="nq" type="search" inputmode="search" autocomplete="off" role="combobox" aria-expanded="false" aria-controls="nq-list" aria-autocomplete="list" placeholder="{esc(placeholder)}"{" autofocus" if autofocus else ""}>'
            '<ul id="nq-list" class="nq-list" role="listbox" hidden></ul>'
            '<div class="btn-row nq-actions"><button type="button" class="btn primary geo-go">現在地から調べる</button><a class="btn" href="index.html#now">いまの火事を見る</a></div>'
            '<p class="small muted nq-status" aria-live="polite"></p></div>')

def news_list_jp(items, empty='報道は見つかっていません。', show_pref=True):
    if not items: return f'<p class="muted small news-empty">{empty}</p>'
    lis = []
    for x in items:
        xp = x.get('pref', '東京都'); xc = x.get('city', x['ward'])
        place = (esc(xp) if show_pref and not is23(xp, xc) else '') + esc(xc) + (esc(x['town']) + (f'{x["chome"]}丁目' if x.get('chome') else '') if x['town'] else '')
        tags = [f'<span class="tag">{esc(x["building"])}</span>'] if x['building'] != '建物不明' else []
        if not x.get('sensitive'):
            if x['dead']: tags.append('<span class="tag dark">亡くなった方あり</span>')
            elif x['injured']: tags.append('<span class="tag warn">けが人あり</span>')
        srcs = '・'.join(f'<a href="{esc(s["link"])}" target="_blank" rel="noopener nofollow">{esc(s["name"])}</a>' for s in x['sources'])
        lis.append(f'<li class="news-item" data-pref="{esc(xp)}" data-ward="{esc(xc)}"><div class="row"><a class="place" href="{esc(fire_href(news_fire_id(x)))}"><b>{place}</b></a>{"".join(tags)}</div>'
                   f'<span class="small muted">最初の報道 {jtime(x["first"])}　報道：{srcs}</span></li>')
    return f'<ul class="news" data-collapse="5">{"".join(lis)}</ul>'   # 6件目からは「残りを表示」で開く（site.js）

NEWS_NOTE_JP = ('<p class="small muted">報道各社のニュースから、火事の場所（町名まで）・建物の種類・けが人の有無だけを自動で取り出しています。'
                '詳しい内容はリンク先の記事でご確認ください。報道されない小さな火事は載りません。' +
                (f'最終確認：{jtime(news["collectedAt"])}' if news['collectedAt'] else '') + '</p>')

def live_jp(pref=None, city=None, town=None, empty=None):
    attrs = (f' data-pref="{esc(pref)}"' if pref else '') + (f' data-city="{esc(city)}"' if city else '') + (f' data-town="{esc(town)}"' if town else '')
    where = (town or city or pref or '全国')
    empty = empty or f'いま、{where}で上がっている報告はありません。'
    return live_box(attrs, empty, pref, city, town)

def crumbs(*items):
    parts = ['<a href="index.html">トップ</a>'] + [f'<a href="{h}">{esc(t)}</a>' if h else esc(t) for t, h in items]
    return f'<nav class="crumbs" aria-label="パンくず">{" ／ ".join(parts)}</nav>'

# ---------- トップ（全国） ----------
def now_summary(now=None, hours=24):
    """トップの「いま」の欄の要約（生成した時点の件数。検索エンジン・AI 検索が本文だけで答えを読めるように。2026-12-23）
    数えるのは報道と消防の発表の記録だけ（利用者の報告は含めない）。毎回変わるので、サイトマップの lastmod の比較から外す印（live）で囲む"""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    since = now - datetime.timedelta(hours=hours)
    prefs = collections.Counter()
    for r in RECORDS:
        try: t = datetime.datetime.fromisoformat(((r['x'] or {}).get('first') or (r.get('official') or {}).get('at') or '').replace('Z', '+00:00'))
        except ValueError: continue
        if t.tzinfo is None: t = t.replace(tzinfo=JST)
        if since <= t <= now + datetime.timedelta(minutes=10): prefs[r['pref']] += 1
    if not prefs: return ''
    n = sum(prefs.values())
    top = [(p, k) for p, k in sorted(prefs.items(), key=lambda v: (-v[1], v[0]))[:3] if k > 1]
    many = '記録が多いのは' + '、'.join(f'<a href="{esc(pref_file(p))}">{esc(p)}</a>（{k}件）' for p, k in top) + 'です。' if top else ''
    return (f'<!--live--><p class="now-sum">{jtime(now.isoformat())}時点で、直近{hours}時間に報道・消防の発表から集めた火事の記録は、全国で<b>{n}件</b>です。{many}'
            '<span class="small muted">火事速が集めた分だけで、すべての火事ではありません。同じ火事の記録が重なることもあります。記録の多さは、情報を公開している消防の多さにも左右されます（<a href="g-coverage.html">記録の読み方</a>）。</span></p><!--/live-->')

def index_page(full=True):
    regions = ''.join(
        f'<div class="region"><h3>{esc(r)}</h3><div class="town-grid">'
        + ''.join(f'<a href="{pref_file(p)}">{esc(p)}{cnt_badge(p)}</a>' for p in ps) + '</div></div>' for r, ps in REGIONS)
    recent = news['incidents'][:12]
    body = f'''<div class="wrap">
<section class="hero hero-search">
  <span class="eyebrow">全国の火事を、町名でリアルタイムに</span>
  <h1><span class="nb">今、どこで</span><span class="nb">火事が起きている？</span></h1>
  <p class="lead">サイレンや煙に気づいたら、地名を入れてください。近所の人の目撃報告・口コミと、報道された火事を、都道府県・市区町村・町ごとにまとめています。</p>
  {national_search()}
  {ALERT_JP}
</section>
<section class="section mine" aria-labelledby="mine" data-mine hidden>
  <h2 id="mine">わたしの町</h2>
  <p class="small muted mine-note">この端末で見た町・市区町村と、通知を受け取っている町です。見た町の記録はこの端末の中だけにあり、どこにも送りません。</p>
  <ul class="news mine-list"></ul>
  <p class="small"><button type="button" class="btn mine-clear">見た町の記録を消す</button></p>
</section>
{featured_block()}
<section class="section" aria-labelledby="now">
  <div class="sec-head"><h2 id="now">いま・直近24時間の火事</h2><span class="small muted live-updated"></span><a class="map-link" href="map.html">地図で見る →</a></div>
  {now_summary()}
  <div class="two-col">
    {live_jp(empty='いま上がっている報告はありません。サイレンや煙に気づいたら、右の欄から知らせてください。')}
    {post_panel(title='サイレン・煙・火に気づいたら', note='全国どこからでも送れます。同じ場所の近くの人の報告とまとめて「火事のページ」ができ、近所の人と共有できます。消防への通報にはなりません。')}
  </div>
</section>
<section class="section" aria-labelledby="recent">
  <h2 id="recent">最近報道された火事</h2>
  {news_list_jp(recent, empty='直近30日の火事の報道は見つかっていません。')}
  {NEWS_NOTE_JP}
</section>
<section class="section" aria-labelledby="ab">
  <h2 id="ab">{SITE_NAME}でできること</h2>
  <div class="next-grid">
    <a class="next-card" href="map.html"><b>近くの火事を調べる</b><span class="small muted">報道、全国{len(OFFICIAL_SOURCES)}か所の消防本部・自治体の出動情報、近所の人の報告を、町ごとにまとめています。</span></a>
    <a class="next-card" href="trend-method.html"><b>町の火事の傾向を知る</b><span class="small muted">これまでの記録から、市区町村ごとに火事の多い町や時期を見られます。数え方も公開しています。</span></a>
    <a class="next-card" href="guide.html"><b>火事に備える</b><span class="small muted">調べ方・119番・火災警報器・消火器・火災保険など。出典を確かめて書いた読み物です。</span></a>
  </div>
  <p class="small muted"><a href="about.html">運営者情報</a>　<a href="editorial.html">編集方針とデータの集め方</a>　<a href="contact.html">お問い合わせ</a></p>
</section>
<section class="section" id="regions" aria-labelledby="rg">
  <h2 id="rg">地域から探す</h2>
  <p class="small muted">数字は、このサイトに記録された火事の件数です。</p>
  <div class="regions">{regions}</div>
</section>
<section class="section" aria-labelledby="t23">
  <h2 id="t23">東京23区はもっと詳しく</h2>
  <p>東京23区は、58の消防署が公表している火災件数と、926町ごとのページがあります。</p>
  <div class="btn-row"><a class="btn" href="{pref_file("東京都")}#t23">東京23区の区から探す</a><a class="btn" href="ranking.html">区・消防署の火災件数</a><a class="btn" href="towns.html">23区の町名一覧</a></div>
</section>
<section class="section" aria-labelledby="gd">
  <h2 id="gd">火事の調べ方・備え（読み物）</h2>
  <!--GUIDE_CARDS-->
  <p><a class="btn" href="guide.html">読み物をすべて見る</a></p>
  <ul class="plain"><li><a href="g-kajidoko.html">近くで火事？今どこで火事か調べる方法5つ</a></li><li><a href="g-siren.html">消防車のサイレン「ウーウーカンカン」の意味</a></li><li><a href="g-119.html">火事を見つけたら：119番通報の伝え方</a></li><li><a href="g-taika-itoigawa.html">糸魚川大火（2016年）とは？原因・被害とその後</a></li><li><a href="weekly.html">週の火事まとめ（全国の件数・都道府県別）</a></li><li><a href="map.html">火事マップ（全国）</a></li><li><a href="dial-list.html">都道府県別 火災の案内ダイヤル一覧</a></li><li><a href="quiz.html">火事・防災クイズ</a></li></ul>
</section>
</div>'''
    title = f'{SITE_NAME}｜今どこで火事？全国の火事の目撃情報・速報を町名でリアルタイムに'
    desc = '今どこで火事？サイレンや煙に気づいたら地名で検索。全国の火事の目撃報告・口コミ・報道を、都道府県・市区町村・町ごとにリアルタイムでまとめています。'
    return page('index', title, desc, body, full=full, ld_extra=[org_ld(), site_ld()])

# ---------- 直近24時間の主な火事と、X 用の投稿文（自動改善 E014） ----------
# PV の多くは X で共有された火事のページから来る（2026-11-18 の top_paths）。目立つ火事をトップの上に出し、
# 投稿の下書きを毎回の生成で ops/x_drafts/latest.md に書き出して、投稿の手間を減らす。
# 見出し文は使わない（CLAUDE.md の情報源の方針）。自殺などに関わる記事（sensitive）は出さない。
def featured_fires(n=3, hours=24, now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    since = now - datetime.timedelta(hours=hours)
    cand = []
    for x in news['incidents']:
        if x.get('sensitive'): continue
        try: t = datetime.datetime.fromisoformat(x['first'].replace('Z', '+00:00'))
        except (KeyError, TypeError, ValueError): continue
        if t.tzinfo is None: t = t.replace(tzinfo=datetime.timezone.utc)   # 時刻帯のない値で生成全体が止まらないように
        if t < since or t > now + datetime.timedelta(minutes=10): continue
        score = 4 * bool(x.get('dead')) + 2 * bool(x.get('injured')) + min(len(x['sources']), 3)
        if score >= 4: cand.append((score, x['first'], x))
    cand.sort(key=lambda c: (c[0], c[1]), reverse=True)
    return [x for _, _, x in cand[:n]]
def featured_block():
    xs = featured_fires()
    if not xs: return ''
    return ('<section class="section" aria-labelledby="feat"><h2 id="feat">直近24時間の主な火事</h2>'
            + news_list_jp(xs)
            + '<p class="small muted">けが人・亡くなった方がいると報じられた火事と、複数の報道があった火事から、新しい順ではなく目立つ順に3件まで出しています。</p></section>')
# 投稿のハッシュタグにする市区町村名。「市・区・町・村」を外すが、外すと別の意味の語になりやすいもの
# （ひらがな・カタカナだけ＝さくら・つくば・いわき、1文字＝津・府中の「府」は含まない）は外さない（2026-11-29：#さくら が桜の話題と混ざる）
_KANA_ONLY = re.compile(r'^[\u3041-\u309f\u30a0-\u30ffー]+$')
def city_tag(xp, xc):
    name = WARD_PARENT.get((xp, xc)) or xc
    short = re.sub(r'[市区町村]$', '', name)
    if len(short) <= 1 or _KANA_ONLY.match(short): return name
    return short
def x_post_text(x, form='one'):
    """X 用の投稿文（煽らない・けが人の有無や見出しは書かない。場所・時刻・ページの URL だけ）
    form: 'one'＝リンクつきの1投稿（A）／'body'＝リンクなしの本文（B の1つ目）／'reply'＝B の返信（URL だけ）"""
    xp = x.get('pref', '東京都'); xc = x.get('city', x['ward'])
    place = ('' if is23(xp, xc) else xp) + xc + ((x['town'] + (f'{x["chome"]}丁目' if x.get('chome') else '')) if x.get('town') else '')
    b = '' if x.get('building') in (None, '', '建物不明') else f'（{x["building"]}）'
    url = f'{SITE_URL}/{quote(fire_href(news_fire_id(x)))}'
    tag = city_tag(xp, xc)   # 名古屋市中村区 → 名古屋、四日市市 → 四日市、さくら市 → さくら市
    head = f'【火事】{jtime(x["first"])}ごろ、{place}で火事{b}が報道されました。近くの方は煙や通行止めにご注意ください。'
    if form == 'reply': return f'町名ごとの情報・目撃の共有はこちら\n{url}'
    if form == 'body': return f'{head}町名ごとの情報は返信のリンクから\n#火事 #{tag}'
    return f'{head}町名ごとの情報・目撃の共有はこちら\n{url}\n#火事 #{tag}'
# X 用の投稿文はリンクつきの1投稿（A）だけにする。
# 2026-11-25〜12-06 に A と「本文はリンクなし・URL は返信」（B）を1週ずつ交互に試した（E016）が、
# t.co からの PV は A の週 513・B の週 514 で差がなく（基準は1.2倍）、Muse は x_drafts を使っていない見込みのため（2026-12-07 判定）。
def x_drafts_md(now=None):
    xs = featured_fires(n=5, now=now)
    lines = ['# X 用の投稿文（自動で毎回作り直す・直近24時間の主な火事）', '',
             '`site/nation.py` の `x_post_text` が作る。投稿する前に、リンク先のページと報道で場所を確かめる。',
             'けが人・亡くなった方のことは書かない（煽らない・二次被害を避ける）。', '',
             '形：リンクつきの1投稿（2026-12-07 に「本文はリンクなし・URL は返信」との交互の試しを終えた・E016）。', '']
    if not xs: lines.append('いま出す火事はありません。')
    for x in xs:
        lines += [f'## {x.get("pref", "")}{x.get("city", x["ward"])}{x.get("town") or ""}（{jtime(x["first"])}）', '']
        lines += ['```', x_post_text(x), '```', '']
    return '\n'.join(lines)

# ---------- X 以外の SNS への投稿キュー（docs/growth.md の C1・backlog G1） ----------
# 毎回の生成で ops/social/queue.json（受付サーバーが API で投稿する元）と ops/social/drafts.md（人が見て確かめる版）を書く。
# 文のきまりは X と同じ（場所・時刻・情報源の種類・URL だけ。けが人・見出し・番地・店名は書かない。煽らない）。
# 町名まで分かった火事だけを入れる（市までの火事は同じ文の連投に見え、スパム判定の原因になる）。
# 同じ火事を同じ先に二度出さない・上限・間隔・古い速報を出さないのは受付サーバー側（C2）で守る。ここでは期限 expires を付ける。
SOCIAL_DESTS = ('bsky', 'misskey', 'mastodon', 'threads', 'instagram', 'facebook')
SOCIAL_LIMITS = {'bsky': 300, 'misskey': 3000, 'mastodon': 500, 'threads': 500, 'instagram': 2200, 'facebook': 5000}   # 本文の上限（字）
SOCIAL_EXPIRE_HOURS = 12   # 発生（最初の報道）からこの時間を過ぎた火事は投稿しない（古い速報は出さない。報道は掲載まで中央値86分かかるので短くしすぎない）
def social_utm(url, dest, kind='fire_post'):
    return f'{url}{"&" if "?" in url else "?"}utm_source={dest}&utm_medium=social&utm_campaign={kind}'
def social_fire_item(x, now=None):
    """1件の火事を、配信先ごとの文にする。町名が分からない火事は None"""
    if not x.get('town') or x.get('sensitive'): return None
    xp = x.get('pref', '東京都'); xc = x.get('city', x['ward'])
    place = ('' if is23(xp, xc) else xp) + xc + x['town'] + (f'{x["chome"]}丁目' if x.get('chome') else '')
    b = '' if x.get('building') in (None, '', '建物不明') else f'（{x["building"]}）'
    href = fire_href(news_fire_id(x))
    url = f'{SITE_URL}/{quote(href)}'
    tag = city_tag(xp, xc)
    head = f'【火事】{jtime(x["first"])}ごろ、{place}で火事{b}が報道されました。近くの方は煙や通行止めにご注意ください。'
    try: first = datetime.datetime.fromisoformat(x['first'].replace('Z', '+00:00'))
    except (KeyError, TypeError, ValueError): return None
    if first.tzinfo is None: first = first.replace(tzinfo=datetime.timezone.utc)
    image = f'{SITE_URL}/og/f/{quote(href[:-5])}.png'   # 直近 FIRE_OG_DAYS 日の固定ページは og.js が件別の画像を作る
    u = lambda d: social_utm(url, d)
    posts = {
        # Bluesky：URL は本文に入れず、受付サーバーがリンクカード（embed）にする。ハッシュタグは受付サーバーが facet を付ける
        'bsky': {'text': f'{head}\n#火事 #{tag}', 'url': u('bsky'), 'image': image,
                 'title': f'{place}の火事｜{SITE_NAME}', 'desc': f'{jtime(x["first"])}ごろ発生、報道されました。町名ごとの情報・目撃の共有は{SITE_NAME}で。'},
        'misskey': {'text': f'{head}町名ごとの情報・目撃の共有はこちら\n{u("misskey")}\n#火事 #{tag}'},
        'mastodon': {'text': f'{head}町名ごとの情報・目撃の共有はこちら\n{u("mastodon")}\n#火事 #{tag}'},
        # Threads：ハッシュタグは1つだけ。URL は link_attachment で付ける
        'threads': {'text': f'{head}町名ごとの情報はリンクから #火事', 'url': u('threads')},
        # Instagram：本文のリンクは押せないので、プロフィールのリンクへ案内する。画像は必須（JPEG への変換は G9 で）
        'instagram': {'text': f'{head}町名ごとの情報は、プロフィールのリンクから町名で検索できます。\n#火事 #{tag}', 'image': image},
        'facebook': {'text': f'{head}町名ごとの情報・目撃の共有はこちら', 'url': u('facebook')},
    }
    for d, p in posts.items():
        if len(p['text']) > SOCIAL_LIMITS[d]: p['text'] = p['text'][:SOCIAL_LIMITS[d] - 1] + '…'
    return {'id': news_fire_id(x), 'kind': 'fire_post', 'first': first.isoformat(),
            'expires': (first + datetime.timedelta(hours=SOCIAL_EXPIRE_HOURS)).isoformat(),
            'page': f'{SITE_URL}/{quote(href)}', 'place': place, 'posts': posts}
def social_queue(now=None):
    now = now or datetime.datetime.now(datetime.timezone.utc)
    items = [it for it in (social_fire_item(x, now) for x in featured_fires(n=8, now=now)) if it]
    items = [it for it in items if datetime.datetime.fromisoformat(it['expires']) > now]
    return {'generatedAt': now.isoformat(timespec='seconds'), 'version': 1, 'dests': list(SOCIAL_DESTS), 'items': items}
def social_drafts_md(q):
    lines = ['# X 以外の SNS への投稿キュー（自動で毎回作り直す）', '',
             '`site/nation.py` の `social_queue` が作る。中身は `ops/social/queue.json` と同じで、受付サーバーが API で投稿する（`docs/growth.md`）。',
             '受付サーバーの投稿の仕組み（G2）と各配信先の Secret が入るまで、ここに出ても**投稿はされない**。',
             f'町名まで分かった「目立つ火事」だけ。発生から{SOCIAL_EXPIRE_HOURS}時間を過ぎた火事は外す。X の文は `ops/x_drafts/latest.md`。', '',
             'Muse の手で投稿する TikTok・YouTube ショート・note・はてなブログの週の素材は、週のまとめ（G8）ができたら `ops/social/weekly/` に出る。', '']
    if not q['items']: lines.append('いま出す火事はありません。')
    for it in q['items']:
        lines += [f'## {it["place"]}（{jtime(it["first"])}・期限 {jtime(it["expires"])}）', '']
        for d in q['dests']:
            p = it['posts'][d]
            lines += [f'**{d}**' + (f'（リンク：{p["url"]}）' if p.get('url') else '') + ('（画像あり）' if p.get('image') else ''), '```', p['text'], '```', '']
    return '\n'.join(lines)

# ---------- 都道府県 ----------
def pref_page(p):
    par = {name: wards_ for name, wards_ in PARENTS.get(p, [])}
    in_parent = {w for ws in par.values() for w in ws}
    items = []
    for c, code in AREAS_RAW['prefs'][p]:
        if c in in_parent: continue
        items.append(f'<a href="{city_file(p, c)}">{esc(c)}{cnt_badge(f"{p}|{c}")}</a>')
    groups = ''.join(f'<div class="region"><h3><a href="{city_file(p, name)}">{esc(name)}</a>{cnt_badge(f"{p}|{name}")}</h3><div class="town-grid">'
                     + ''.join(f'<a href="{city_file(p, w)}">{esc(w[len(name):])}{cnt_badge(f"{p}|{w}")}</a>' for w in ws) + '</div></div>' for name, ws in par.items())
    extra = ''
    if p == '東京都':
        tiles = []
        for w in wards:
            r, c = w['pos']
            tiles.append(f'<a class="tile hx" style="grid-row:{r};grid-column:{c}" href="{w["slug"]}.html" data-ward-tile="{esc(w["name"])}">{esc(w["name"].replace("区", ""))}<span class="small tile-n"></span></a>')
        f_day = fire_d.get('day')
        extra = f'''<section class="section" id="t23" aria-labelledby="t23h">
  <h2 id="t23h">東京23区</h2>
  <p class="small muted">23区は、消防署ごとの火災件数と町ごとのページがあります。数字はいま上がっている報告の件数です。</p>
  <div class="tilemap">{"".join(tiles)}</div>
  <p class="small">{esc(re.sub(r"^令和\d+年|計$", "", daily["label"]))}の東京消防庁管内の火災は<strong class="num">{fmt(f_day)}</strong>件（速報値）。<a href="ranking.html">区・消防署ごとの火災件数</a>　<a href="towns.html">23区の町名一覧</a></p>
</section>'''
    body = f'''<div class="wrap">
{crumbs((p, None))}
<section class="hero">
  <span class="eyebrow">{esc(p)}の火事情報</span>
  <h1>{esc(p)}の火事はどこ？いまの目撃情報・火事速報</h1>
  <p class="lead">{esc(p)}の目撃報告・口コミと、報道された火事をまとめています。市区町村を選ぶと、町ごとに見られます。</p>
  {national_search(placeholder=f'{p}の市区町村・町名で検索')}
  {ALERT_JP if p != '東京都' else ALERT}
</section>
<section class="section" aria-labelledby="now">
  <div class="sec-head"><h2 id="now">いまの{esc(p)}</h2><a class="map-link" href="map.html#p={quote(p)}">{esc(p)}の火事を地図で見る →</a></div>
  <div class="two-col">{live_jp(pref=p)}{post_panel(p, title=f'{p}で気づいたことを知らせる')}</div>
</section>
<section class="section" aria-labelledby="news">
  <h2 id="news">{esc(p)}で報道された火事</h2>
  {news_list_jp(news_in(pref=p), empty=f'直近30日に、{p}の火事の報道は見つかっていません。', show_pref=False)}
</section>
{pref_official_recent(p)}
{extra}{trend_pref_section(p)}
<section class="section" aria-labelledby="cities">
  <h2 id="cities">{esc(p)}の市区町村</h2>
  {groups}
  <div class="town-grid">{"".join(items)}</div>
  {COUNT_NOTE}
</section>
<section class="section" aria-labelledby="sns">
  <h2 id="sns">SNS・ニュースで確かめる</h2>
  {sns_links([p.replace("北海道", "北海道").rstrip("都府県") if p != "北海道" else p])}
</section>
</div>'''
    title = f'【速報】{p}の火事どこ？今日のサイレン・火事情報｜{SITE_NAME}'
    desc = area_desc(p)
    return page(pref_file(p)[:-5], title, desc, body, og_image='og/live.png')

# ---------- 地域の過去の大きな火事（読み物へのリンク。SEO 担当の決定 2026-11-07：被災した市と記事を相互リンク） ----------
TAIKA = {('新潟県', '糸魚川市'): ('g-taika-itoigawa.html', '糸魚川大火（2016年）', '2016年12月22日、糸魚川駅の北側で147棟が焼けた火事。原因・燃え広がった理由と、その後の10年で変わったことをまとめています。')}
def taika_block(p, c):
    x = TAIKA.get((p, c))
    if not x: return ''
    return (f'<section class="section" aria-labelledby="taika"><h2 id="taika">{esc(c)}の過去の大きな火事</h2>'
            f'<p><a href="{x[0]}"><b>{esc(x[1])}</b></a>　{esc(x[2])}</p></section>')

# ---------- 市区町村（23区以外） ----------
def city_news_empty(p, c):
    """直近30日の報道が0件のときの文。消防の発表の記録があれば、いちばん新しいものと記録の欄へ案内する
    （2026-12-23・SEO 担当の条件：直近30日の件数は書かない。「最後の火事」と読める言い方をしない。年を必ず書く）"""
    base = f'直近30日に、{esc(c)}の火事の報道は見つかっていません。'
    rs = records_in(p, c)
    r = next((q for q in rs if q.get('official')), None)
    if not r: return base
    k = rec_kind(r)
    what = '火事' if k in ('', 'その他火災') else k if k.endswith('火災') else f'{k}の火事'
    place = (r['city'][len(c):] if r['city'] != c and r['city'].startswith(c) else '') + r['town']
    return (f'{base}{SITE_NAME}にある消防の発表でいちばん新しいのは、{jday(r["day"])}の{esc(place) + "の" if place else ""}{esc(what)}です'
            f'（収録分だけで、すべての火事ではありません）。<a href="#rec">{esc(c)}の火事の記録（{len(rs)}件）を見る →</a>')

def city_page(p, c):
    code = CODE_OF.get((p, c))
    par = WARD_PARENT.get((p, c))
    if code is None:   # 政令市（区の一覧）
        wards_ = dict(PARENTS[p])[c]
        main = (f'<section class="section" aria-labelledby="wl"><h2 id="wl">{esc(c)}の区</h2><div class="town-grid">'
                + ''.join(f'<a href="{city_file(p, w)}">{esc(w[len(c):])}{cnt_badge(f"{p}|{w}")}</a>' for w in wards_) + '</div></section>')
        post = post_panel(p, title=f'{c}で気づいたことを知らせる')
    else:
        towns_ = TOWNS_JP.get(code, [])
        main = (f'<section class="section" aria-labelledby="tl"><h2 id="tl">{esc(c)}の町から探す（{len(towns_)}町）</h2>'
                + (f'<div class="town-grid">' + ''.join(f'<a href="{esc(town_href(p, c, t[0]))}">{esc(t[0])}{cnt_badge(f"{p}|{c}|{t[0]}")}</a>' for t in towns_) + '</div>' if towns_ else '<p class="muted">町名のデータがありません。</p>')
                + '<p class="small muted">町名：Geolonia 住所データ（CC BY 4.0）</p></section>')
        post = post_panel(p, c, title=f'{c}で気づいたことを知らせる')
    cr = [(p, pref_file(p))] + ([(par, city_file(p, par))] if par else []) + [(c[len(par):] if par else c, None)]
    body = f'''<div class="wrap">
{crumbs(*cr)}
<section class="hero">
  <span class="eyebrow">{esc(p)}{esc(c)}の火事情報</span>
  <h1>{esc(c)}の火事はどこ？いまの目撃情報・火事速報</h1>
  <p class="lead">{esc(p)}{esc(c)}の目撃報告・口コミと、報道された火事をまとめています。サイレンや煙に気づいたら、ここから近所の人と共有できます。</p>
  {ALERT_JP}
  {push_box(p, c) if code else ''}
</section>
<section class="section" aria-labelledby="now">
  <h2 id="now">いまの{esc(c)}</h2>
  <div class="two-col">{live_jp(pref=p, city=c) if code else live_jp(pref=p, empty=f'いま、{p}で上がっている報告はありません。')}{post}</div>
</section>
<section class="section" aria-labelledby="news">
  <h2 id="news">{esc(c)}で報道された火事</h2>
  {news_list_jp(news_in(pref=p, city=c), empty=city_news_empty(p, c), show_pref=False)}
</section>
{dial_block(p, c)}
{trend_section(p, c)}{city_records(p, c)}
{taika_block(p, c)}
{main}
<section class="section" aria-labelledby="sns">
  <h2 id="sns">SNS・ニュースで確かめる</h2>
  {sns_links([c])}
</section>
</div>'''
    title = f'【速報】{c}（{p}）の火事どこ？今日のサイレン・火事情報｜{SITE_NAME}'
    desc = area_desc(p, c)
    return page(city_file(p, c)[:-5], title, desc, body, og_image='og/live.png')

# ---------- 町（23区以外は1つのページで町名ごとに表示を切り替え） ----------
def town_page(pre=None):
    """pre を渡すと、記録のある町の固定ページ（m-都道府県-市区町村-町.html）"""
    pre = pre or {}
    attrs = ''.join(f' data-{k}="{esc(pre[k])}"' for k in ('c', 't') if pre.get(k))
    body = f'''<div class="wrap" data-town-page{attrs}>
<nav class="crumbs t-crumbs" aria-label="パンくず">{pre.get('crumbs_inner', '<a href="index.html">トップ</a>')}</nav>
<section class="hero">
  <span class="eyebrow t-eyebrow">{esc(pre.get('eyebrow', '町の火事情報'))}</span>
  <h1 class="t-title">{esc(pre.get('h1', '町の火事情報'))}</h1>
  <p class="lead t-lead">{esc(pre.get('lead', '読み込んでいます…'))}</p>
  {ALERT_JP}
  <div class="t-push"></div>
</section>
<section class="section t-sec" aria-labelledby="now" hidden>
  <h2 id="now" class="t-now">いまの報告</h2>
  <div class="two-col"><div class="t-live"></div><div class="t-post"></div></div>
</section>
<section class="section t-sec" aria-labelledby="board" hidden>
  <h2 id="board" class="t-board">口コミ</h2>
  <div class="t-comments"></div>
  <p class="small muted">口コミは上の欄の「口コミを書く」から投稿できます。</p>
</section>
<section class="section t-sec" aria-labelledby="news" hidden>
  <h2 id="news" class="t-newsh">報道された火事</h2>
  <div class="t-news"></div>
</section>
{pre.get('records', '')}
<section class="section t-sec" aria-labelledby="near" hidden>
  <h2 id="near">近くの町</h2>
  <div class="town-grid t-near"></div>
  <p class="small muted">町名と位置：Geolonia 住所データ（CC BY 4.0）</p>
</section>
<section class="section t-sec" aria-labelledby="sns" hidden>
  <h2 id="sns">SNS・ニュースで確かめる</h2>
  <div class="btn-row sns t-sns"></div>
</section>
</div>'''
    if pre:
        return page(pre['name'], pre['title'], pre['desc'], body, og_image='og/live.png', ld_extra=pre.get('ld'))
    return page('town', f'町の火事情報｜{SITE_NAME}', '町ごとの火事の目撃報告・口コミ・報道。', body, og_image='og/live.png')

def news_js():
    data = {news_fire_id(x): {k: x.get(k) for k in ('pref', 'city', 'ward', 'town', 'chome', 'building', 'injured', 'dead', 'sensitive', 'first', 'last', 'sources')}
            for x in news['incidents']}
    for v in data.values():
        v['pref'] = v['pref'] or '東京都'; v['city'] = v['city'] or v['ward']
    return '// 直近30日に報道された火事（場所・建物・けが人の有無・報道元）\nwindow.KAJI_NEWS = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'

# ---------- 固定ページ（検索エンジンに載せる）: 報道された火事・記録のある町 ----------
def jday(d):
    y, m, dd = d.split('-'); return f'{int(y)}年{int(m)}月{int(dd)}日'
def jmd(d):
    _, m, dd = d.split('-'); return f'{int(m)}月{int(dd)}日'
def place_of(p, c, t=''):
    return ('' if is23(p, c) else p) + c + (t or '')
def bc_ld(items):
    """パンくずの構造化データ。items = [(名前, ファイル名 or None), ...]"""
    lst = [{"@type": "ListItem", "position": i + 1, "name": n, **({"item": f'{SITE_URL}/{quote(h)}' if h != 'index.html' else f'{SITE_URL}/'} if h else {})}
           for i, (n, h) in enumerate([('トップ', 'index.html')] + items)]
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": lst}
def records_in(p, c=None, t=None):
    return [r for r in RECORDS if r['pref'] == p and (c is None or r['city'] == c or WARD_PARENT.get((p, r['city'])) == c) and (t is None or r['town'] == t)]
def rec_kind(r):
    x = r['x'] or {}; o = r.get('official') or {}
    b = x.get('building')
    if b and b != '建物不明': return b
    k = o.get('kind') or r.get('kind') or ''
    return '' if k in ('', '火災') else k
_ABSORBED_INTO = set(NEWS_ABSORBED.values())   # 報道を添えた消防の発表のページ（site/absorb.py）
def from_news(r):
    """報道で知った火事か。r['x']（報道のくわしい情報）は news.json にある間しか付かないので、古い火事は番号（n-）で見分ける（2026-12-23）"""
    return bool(r['x']) or r['fid'].startswith('n-') or r['fid'] in _ABSORBED_INTO
def rec_src(r):
    return '報道' if r['x'] else '消防の発表' if r.get('official') else '報道'
def inc_id(r):
    """受付サーバーに口コミ・報告を聞くときの番号。報道は n- つきのまま、消防の発表は o- を外す。さかのぼった分（o-b-）はサーバーにない"""
    f = r['fid']
    return f if f.startswith('n-') else '' if f.startswith('o-b-') else f[2:]
def has_page(r): return r['fid'].startswith(('n-', 'o-'))
def record_list(rs, show_city=True, cls='news-item'):
    lis = []
    for r in rs:
        place = (r['city'] if show_city else '') + (r['town'] or ('' if show_city else '町名は不明'))
        k = rec_kind(r)
        tag = f'<span class="tag">{esc(k)}</span>' if k else ''
        name = f'<a class="place" href="{esc(fire_href(r["fid"]))}"><b>{esc(place)}</b></a>' if has_page(r) else f'<b class="place">{esc(place)}</b>'
        lis.append(f'<li class="{cls}"><div class="row">{name}{tag}</div>'
                   f'<span class="small muted">{jday(r["day"])}（{rec_src(r)}）</span></li>')
    return f'<ul class="news">{"".join(lis)}</ul>'
def pref_official_recent(p, days=7):
    """都道府県ページ：直近7日の、消防の発表だけでわかった火事（報道された火事は上の一覧にある）。
    新しい火事のページへ、トップから2クリックで届くようにする（自動改善 E004）"""
    since = (datetime.datetime.now(JST) - datetime.timedelta(days=days)).date().isoformat()
    rs = [r for r in records_in(p) if r['day'] >= since and has_page(r) and r.get('official') and not r['x']]
    if not rs: return ''
    return (f'<section class="section" aria-labelledby="ofc"><h2 id="ofc">{esc(p)}で消防の発表があった火事（直近{days}日・{len(rs)}件）</h2>'
            + record_list(rs).replace('<ul class="news">', '<ul class="news" data-collapse="5">', 1)
            + '<p class="small muted">各消防本部の出動情報・火災メールで発表された火事です。報道されない小さな火事も含みます。</p></section>')
def older_records(rs):
    """市区町村ページ：「最近の火事」20件より前の火事のページへのリンク（閉じた状態で置く）。
    記録の多い市で、古い火事のページがどこからもリンクされなくなるのを防ぐ（自動改善 E004）"""
    rs = [r for r in rs if has_page(r)][:300]   # ページを重くしすぎないための上限
    if not rs: return ''
    links = ''.join(f'<a href="{esc(fire_href(r["fid"]))}">{esc(r["town"] or r["city"])}<span class="cnt">{jmd(r["day"])}</span></a>' for r in rs)
    return f'<details class="towns"><summary>それより前の火事（{len(rs)}件）</summary><div class="town-grid">{links}</div></details>'
def area_crumbs(p, c, t=None):
    par = WARD_PARENT.get((p, c))
    items = [(p, pref_file(p))] + ([(par, city_file(p, par))] if par else []) + [(c[len(par):] if par else c, city_file(p, c))]
    if t:
        tf = town_href(p, c, t)
        items.append((t, tf if not tf.startswith('town.html') else None))
    return items

# ---------- 火事のページの SNS カード（OGP）を件別にする（2026-11-23・運営者の依頼） ----------
# <title>・description・canonical は変えず、og:title・og:description・og:image だけを件別にする。
# 件別の OG 画像は直近 FIRE_OG_DAYS 日の火事だけ og.js で作る（X で共有されるのは新しい火事。全件作ると生成が重い）
FIRE_OG_DAYS = 7
FIRE_OG = []   # og.js に渡す（dist/data/_fires_og.json）
def fire_og(r, place, k, hurt=''):
    o = r.get('official') or {}
    when = jtime(o['at']).split(' ') if o.get('at') else None
    if when:
        hh, mm = when[1].split(':')
        at = f'{when[0]} {int(hh)}時{int(mm)}分ごろ'
    else:
        at = jmd(r['day'])
    # 種別は「○○火災」の形にそろえる（報道の建物の種類「住宅」「車両」などをそのまま使うと「車両が発生」になる）
    what = '火災' if not k or k == 'その他火災' else k if k.endswith(('火災', '火事')) else f'{k}の火災' if '・' in k else f'{k}火災'
    title = f'{place}で{what}が発生｜{SITE_NAME}'
    if o:
        tail = '鎮火しました。' if o.get('status') == '鎮火' else '消防車が出動しました。'   # 固定ページは数日残るので「出動中」とは書かない
        desc = f'{at}発生（消防の発表）。{tail}詳細は{SITE_NAME}で。'
    else:
        desc = f'{at}に発生、報道されました。{hurt}詳細は{SITE_NAME}で。'
    name = fire_href(r['fid'])[:-5]
    image = 'og/live.png'
    try:
        recent = (datetime.date.fromisoformat(TODAY_JST) - datetime.date.fromisoformat(r['day'])).days < FIRE_OG_DAYS
    except Exception:
        recent = False
    if recent:
        image = f'og/f/{name}.png'
        if not any(f['name'] == name for f in FIRE_OG): FIRE_OG.append({'name': name, 'place': place, 'what': what, 'at': at, 'src': rec_src(r),
                        'status': o.get('status') or '', 'hurt': hurt})
    return {'title': title, 'desc': desc, 'image': image}

def _fire_pt(p, c, t):
    """火事のページの地図の中心（町の代表点、なければ市区町村の代表点）。HTML に書いておき、ページで町の座標のファイルを読まずに済ませる（2026-12-02）"""
    pt = town_pt(p, c, t) if t else None
    exact = bool(pt)
    if not pt:
        try: pt = city_pt(p, c)
        except Exception: pt = None
    return {'lat': f'{pt[0]:.5f}', 'lng': f'{pt[1]:.5f}', 'exact': '1' if exact else '0'} if pt else {}

def static_fire_page(r):
    p, c, t, day, x, o = r['pref'], r['city'], r['town'], r['day'], r['x'], r.get('official')
    chome = (x or {}).get('chome')
    place = place_of(p, c, t + (f'{chome}丁目' if t and chome else ''))
    k = rec_kind(r)
    hurt = ''
    if x and not x.get('sensitive'):
        hurt = '亡くなった方がいると報じられています。' if x.get('dead') else 'けが人がいると報じられています。' if x.get('injured') else ''
    off_line = ''
    if o:
        hm = jtime(o['at']).split(' ')[1] if o.get('at') else ''
        org = re.sub(r'（.*$', '', o.get('name') or '消防本部')
        off_line = f'{org}が{hm}ごろの{o.get("kind") or "火災"}の出動を発表しました' + ('（鎮火）' if o.get('status') == '鎮火' else '') + '。'
    if x:
        lead = f'{jday(day)}、{place}で{(k + "の") if k else ""}火事が報道されました。{hurt}{off_line}詳しくは報道各社の記事をご覧ください。'
        kind_label = '報道された火事'
    elif not o:   # 報道のくわしい情報（記事へのリンクなど）が残っていない火事。多くは保存期間（30日）が過ぎたもの。消防の発表はないので、消防のページへは案内しない
        lead = f'{jday(day)}、{place}で火事が報道されました。記事へのリンクはのせていません。'
        kind_label = '報道された火事'
    else:
        lead = f'{jday(day)}、{place}付近で{k or "火災"}が発生しました。{off_line}最新の状況は出典の消防本部のページでご確認ください。'
        kind_label = '消防の発表'
    lead += '近くで見た・聞いたことがあれば、下から口コミで共有できます。'
    news_html = ''
    if x:
        news_html = '<ul class="plain">' + ''.join(
            f'<li><a href="{esc(s_["link"])}" target="_blank" rel="noopener nofollow">{esc(s_["name"])} の記事</a><span class="small muted">　{jtime(s_["pub"])}</span></li>'
            for s_ in x['sources']) + '</ul>'
    off_html = ''
    if o and o.get('url'):
        off_html = (f'<section class="section" aria-labelledby="offs"><h2 id="offs">消防本部の発表（出典）</h2><ul class="plain"><li><b>{esc(jtime(o["at"]) if o.get("at") else jday(day))} {esc(o.get("kind") or "火災")}'
                    + (f'（{esc(o["status"])}）' if o.get('status') else '') + f'</b>　<a href="{esc(o["url"])}" target="_blank" rel="noopener">{esc(o.get("name") or "出典")}</a></li></ul>'
                    '<p class="small muted">各消防本部が公開している出動情報から、火災の出動だけを自動で取り出しています。</p></section>')
    cr = area_crumbs(p, c, t or None)
    crumb_html = ' ／ '.join((f'<a href="{esc(h)}">{esc(n)}</a>' if h else esc(n)) for n, h in cr) + ' ／ 火事のページ'
    rel = [q for q in records_in(p, c) if q['fid'] != r['fid']][:10]
    push_sec = (f'<section class="section" aria-labelledby="psh"><h2 id="psh">{esc(c)}の次の火事を知らせる</h2>{push_box(p, c)}</section>') if (p, c) in CODE_OF else ''
    after = off_html + push_sec + ((f'<section class="section" aria-labelledby="rel"><h2 id="rel">{esc(c)}のほかの火事</h2>{record_list(rel)}'
             f'<p class="small"><a href="{esc(city_file(p, c))}">{esc(c)}の火事情報を見る →</a>'
             + (f'　<a href="{esc(town_href(p, c, t))}">{esc(t)}の火事情報を見る →</a>' if t else '') + '</p></section>') if rel or t else '')
    title = f'{place}の火事（{jmd(day)}）{"・" + k if k else ""}｜{SITE_NAME}'
    desc = (f'{jday(day)}、{place}の火事。' + (f'種別：{k}。' if k else '') + hurt + ('報道元' if x else '消防本部の発表' if o else '報道の記録') + 'と、近所の人の目撃報告・口コミをまとめています。')
    ld = [bc_ld(cr + [(f'{jmd(day)}の火事', None)])]
    og = fire_og(r, place, k, hurt)
    return fire_page({'alert': fire_alert(p, c), 'name': fire_href(r['fid'])[:-5], 'title': title, 'desc': desc, 'kind': kind_label, 'h1': f'{place}の火事（{jmd(day)}）',
                      'og_title': og['title'], 'og_desc': og['desc'], 'og_image': og['image'],
                      'lead': lead, 'news': news_html, 'crumb': crumb_html, 'after': after, 'ld': ld,
                      'id': inc_id(r), 'pref': p, 'city': c, 'town': t,
                      **_fire_pt(p, c, t)})   # さかのぼった分は受付サーバーに火事がない

def static_town_page(p, c, t):
    code = CODE_OF[(p, c)]
    rs = records_in(p, c, t)
    cr = area_crumbs(p, c, t)
    crumbs_inner = '<a href="index.html">トップ</a> ／ ' + ' ／ '.join((f'<a href="{esc(h)}">{esc(n)}</a>' if h else esc(n)) for n, h in cr[:-1]) + f' ／ {esc(t)}'
    last = rs[0]['day'] if rs else None
    records = (f'<section class="section" aria-labelledby="rec"><h2 id="rec">{esc(t)}の火事の記録（{len(rs)}件）</h2>'
               f'{record_list(rs, show_city=False)}<p class="small muted">当サイトが報道・消防本部の発表・自治体のオープンデータから記録した火事です（{SITE_NAME}の収録分）。</p></section>')
    # 同じ市区町村で火事の記録がある町（固定ページどうしを静的なリンクでつなぐ。検索エンジンが町のページをたどれるように）
    cnt = collections.Counter(r['town'] for r in records_in(p, c) if r['town'] and r['town'] != t and (p, c, r['town']) in STATIC_TOWNS)
    if cnt:
        sib = ''.join(f'<a href="{esc(static_town_file(p, c, tt))}">{esc(tt)}<span class="cnt">{n}</span></a>' for tt, n in sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[:30])
        records += (f'<section class="section" aria-labelledby="sib"><h2 id="sib">{esc(c)}のほかの町の火事</h2><div class="town-grid">{sib}</div>'
                    f'<p class="small"><a href="{esc(city_file(p, c))}">{esc(c)}の火事情報をすべて見る</a></p></section>')
    records += trend_town_line(p, c, t)   # 町ごとの火事の傾向（ロードマップ①・site/trend.py）
    records += dial_block(p, c)
    title = f'【速報】{t}（{c}）の火事どこ？今日のサイレン・火事情報｜{SITE_NAME}'
    desc = (f'{p}{c}{t}で火事？' + (f'最新は{jday(last)}の火事。' if last else '') + f'記録{len(rs)}件。サイレン・煙の目撃報告、近所の口コミ、報道された火事を町ごとにまとめています。')
    return town_page({'name': static_town_file(p, c, t)[:-5], 'title': title, 'desc': desc, 'c': code, 't': t,
                      'crumbs_inner': crumbs_inner, 'eyebrow': f'{p}{c}{t}の火事情報', 'h1': f'{t}（{c}）の火事はどこ？',
                      'lead': f'{place_of(p, c, t)}付近の目撃報告・口コミと、報道された火事をまとめています。サイレンや煙に気づいたら、ここから近所の人と共有できます。',
                      'records': records, 'ld': [bc_ld(cr[:-1] + [(t, None)])]})

def area_desc(p, c=None):
    """市区町村・都道府県ページの説明文。30分ごとの生成で「いつ時点・最新の火事・件数」を書き込む（検索結果で新しさが伝わるように）"""
    now = datetime.datetime.now(JST)
    rs = records_in(p, c)
    head = f'【{now.month}/{now.day} {now.hour}:{now.minute:02d}時点】'
    where = c or p
    if not rs:
        return head + f'{p}{c or ""}で火事？サイレンや煙の目撃報告・口コミ・報道を、町ごとにリアルタイムでまとめています。'
    r = rs[0]; k = rec_kind(r)
    since = (now - datetime.timedelta(days=30)).date().isoformat()
    recent = sum(1 for q in rs if q['day'] >= since)
    return (head + f'{where}の最新は{jmd(r["day"])} {(r["city"] if c is None or r["city"] != c else "") + r["town"]}の{k if k.endswith("火災") else (k + "の火事") if k else "火事"}。'
            + (f'直近30日の火事{recent}件。' if recent else '') + (f'記録{len(rs)}件。' if len(rs) > recent else '') + 'サイレン・煙の目撃報告と口コミも町ごとにリアルタイムで。')

_dp = RAW / 'dial_numbers.json'
DIAL = json.load(open(_dp, encoding='utf-8'))['dial'] if _dp.exists() else {}
def dial_block(p, c):
    """市区町村ページ: 火災・災害の案内ダイヤル（サイレンが聞こえたときの確認先）と出動情報ページ"""
    par = WARD_PARENT.get((p, c))
    d = DIAL.get(f'{p}|{c}') or (DIAL.get(f'{p}|{par}') if par else None)
    if not d: return ''
    tels = ''.join(f'<li><a class="num" href="tel:{esc(t.replace("-", ""))}">{esc(t)}</a></li>' for t in d.get('tel', []))
    webs = ''.join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{esc(c if not par else par)}の消防の出動情報（公式）↗</a></li>' for u in d.get('web', []))
    return (f'<section class="section" aria-labelledby="dial"><h2 id="dial">{esc(c)}の火災・災害を電話で確かめる</h2>'
            f'<p class="small">サイレンが聞こえたら、消防本部の案内ダイヤルで、いま出動している火災・災害を確かめられます。<strong>確認のための119番はやめてください</strong>（緊急の通報がつながりにくくなります）。</p>'
            + (f'<ul class="plain">{tels}</ul>' if tels else '') + (f'<ul class="plain">{webs}</ul>' if webs else '')
            + '<p class="small muted">番号・ページは各消防本部の公表によるものです。変わることがあるため、つながらないときは公式サイトでご確認ください。</p>'
            + f'<p class="small"><a href="dial-{esc(p)}.html">{esc(p)}の案内ダイヤル一覧 →</a>　<a href="g-kajidoko.html">今どこで火事か調べる方法 →</a></p></section>')

def city_records(p, c, cls='news-item', town_grid=True):
    """市区町村ページ: これまでの火事の記録（新しい順）と、年・種別・町ごとの件数。
    23区の区のページは cls='rec-item'（区のページの .news-item は「報道された火事」の欄だけ、という検査 R10 の前提を守る）。
    23区の町のページには「火事の記録」の欄がなく数字を確かめられないので、区のページでは town_grid=False で「火事の記録が多い町」を出さない（count_check）"""
    rs = records_in(p, c)
    if not rs: return ''
    years = collections.Counter(r['day'][:4] for r in rs)
    kinds = collections.Counter(rec_kind(r) for r in rs if rec_kind(r))
    towns = collections.Counter((r['city'], r['town']) for r in rs if r['town'])
    yrs = '・'.join(f'{y}年 {n}件' for y, n in sorted(years.items(), reverse=True)[:6])
    kd = '・'.join(f'{k} {n}件' for k, n in kinds.most_common(6))
    tw = ''.join(f'<a href="{esc(town_href(p, cc2, t))}">{esc((cc2[len(c):] if cc2 != c else "") + t)}<span class="cnt">{n}</span></a>'
                 for (cc2, t), n in towns.most_common(40))
    return (f'<section class="section" aria-labelledby="rec"><h2 id="rec">{esc(c)}の火事の記録（{len(rs)}件）</h2>'
            f'<p class="small">{yrs}</p>' + (f'<p class="small">{kd}</p>' if kd else '')
            + (f'<h3 style="font-size:15px">火事の記録が多い町</h3><div class="town-grid">{tw}</div>' if tw and town_grid else '')
            + f'<h3 style="font-size:15px">最近の火事</h3>{record_list(rs[:20], cls=cls)}{older_records(rs[20:]) if CODE_OF.get((p, c)) else ''}'   # 政令市のページでは出さない（区のページにある）
            f'<p class="small muted">当サイトが報道・消防本部の発表・自治体のオープンデータから記録した火事です（{SITE_NAME}の収録分。すべての火事ではありません）。</p></section>')

WARD_SLUG_FILES = {w['slug'] + '.html' for w in wards}   # 23区の区のページ（build.py の ward_page）
_A_LINK = re.compile(r'<a href="([^"]+)">((?:(?!</a>).)*?)</a>((?:<span class="cnt">\d+</span>)?)')
_CNT = re.compile(r'<span class="cnt">(\d+)</span>')
_REC_HEAD = re.compile(r'<h2 id="rec">.*?の火事の記録（(\d+)件）</h2>')
def count_check(pages):
    """生成のたびの検査（AdSense の対応 P0-5）：都道府県ページの市区町村の一覧・市区町村ページの区／町の一覧・「火事の記録が多い町」の
    数字が、リンク先のページの「火事の記録（N件）」と同じか。23区の町のページ（記録の欄がない）へのリンクに数字が付いていないか"""
    errs = []
    def rec_n(fn):
        h = pages.get(fn)
        if h is None: return None
        m = _REC_HEAD.search(h)
        return int(m.group(1)) if m else 0
    def sections(h, ids):
        for i in ids:
            k = h.find(f'id="{i}"')
            if k < 0: continue
            e = h.find('</section>', k)
            yield i, h[k:e]
    for fn, h in pages.items():
        if fn.startswith('p-'): ids = ('cities',)
        elif fn.startswith('c-') or fn in WARD_SLUG_FILES: ids = ('tl', 'wl', 'rec')
        else: continue
        for i, sec in sections(h, ids):
            if i == 'rec':
                k = sec.find('火事の記録が多い町'); e = sec.find('最近の火事')
                if k < 0: continue
                sec = sec[k:e]
            for href, inner, after in _A_LINK.findall(sec):
                href = html.unescape(href)
                m_ = _CNT.search(inner) or _CNT.match(after)   # 政令市の見出しは、数字がリンクのすぐ後ろにある
                n = int(m_.group(1)) if m_ else 0
                if re.match(r'm-[a-z]+-', href):   # 23区の町のページには「火事の記録」の欄がないので、数字を付けない
                    if n: errs.append(f'{fn}: {href} に {n}件と出ているが、23区の町のページには記録の一覧がない')
                    continue
                if not href.startswith(('c-', 'm-', 'town.html')) and not href in WARD_SLUG_FILES: continue   # ほかの型
                if href.startswith('town.html'):
                    if n: errs.append(f'{fn}: {href} に {n}件と出ているが、町の固定ページがない')
                    continue
                if i == 'rec' and not n: continue
                m = rec_n(href)
                if m != n: errs.append(f'{fn}: {href} に {n}件と出ているが、リンク先の記録は {m}件')
    return errs

def static_pages():
    pages = {}
    for r in RECORDS:
        if has_page(r): pages[fire_href(r['fid'])] = static_fire_page(r)
    for p, c, t in sorted(STATIC_TOWNS): pages[static_town_file(p, c, t)] = static_town_page(p, c, t)
    return pages

def national_pages():
    pages = {}
    for p in PREFS: pages[pref_file(p)] = pref_page(p)
    for p, lst in AREAS_RAW['prefs'].items():
        for c, code in lst:
            if not is23(p, c): pages[city_file(p, c)] = city_page(p, c)
    for p, lst in PARENTS.items():
        for name, _ in lst: pages[city_file(p, name)] = city_page(p, name)
    pages['town.html'] = town_page()
    pages.update(static_pages())
    return pages

# ---------- Atom フィード（docs/growth.md の C8。SEO 担当の決定 2026-11-25・seo/decisions.md） ----------
# 新しい火事のページだけを並べた「短いサイトマップ」として Google に読ませ、WebSub で更新を知らせる。全国1本 /feed.xml から始める。
# 入れるのは、その回のサイトマップに載った f-n-・f-o- のうち町名まで分かったもの（市までの -x-・noindex・移動ページ・fire.html?id= は除く）、直近3日・最大100件。
# 見出し・けが人・番地・報道社名は書かない。id・link は utm なしの canonical。published・updated は情報源の時刻（生成時刻は使わない）
FEED_DAYS, FEED_MAX = 3, 100
WEBSUB_HUB = 'https://pubsubhubbub.appspot.com/'
def _rfc3339(iso):
    t = datetime.datetime.fromisoformat(str(iso).replace('Z', '+00:00'))
    if t.tzinfo is None: t = t.replace(tzinfo=datetime.timezone.utc)
    return t.astimezone(JST).isoformat(timespec='seconds')
def feed_entries(listed, titles, now=None):
    """listed：サイトマップに載せたファイル名の集合。titles：ファイル名 → <title> の文"""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    since = now - datetime.timedelta(days=FEED_DAYS)
    out = []
    for r in RECORDS:
        if not has_page(r) or not r['town']: continue
        fn = fire_href(r['fid'])
        if fn not in listed or '-x-' in fn: continue
        x, o = r['x'] or {}, r.get('official') or {}
        if x.get('sensitive'): continue
        times = [t for t in [o.get('at'), x.get('first')] if t]
        if not times: continue
        try:
            pub = min(_rfc3339(t) for t in times)
            upd = max([_rfc3339(t) for t in times] + [_rfc3339(s['pub']) for s in x.get('sources', []) if s.get('pub')])
        except (TypeError, ValueError):
            continue
        if datetime.datetime.fromisoformat(pub) < since: continue
        chome = x.get('chome')
        place = place_of(r['pref'], r['city'], r['town'] + (f'{chome}丁目' if chome else ''))
        k = rec_kind(r)
        tm = jtime(min(times))
        what = k if k.endswith(('火災', '火事')) else f'{k}の火事' if k else '火事'
        summary = f'{tm}ごろ、{place}で{what}。情報源：{rec_src(r)}。' + ('鎮火しました。' if o.get('status') == '鎮火' else '')
        title = re.sub(r'｜' + re.escape(SITE_NAME) + r'$', '', titles.get(fn) or f'{place}の火事')
        out.append({'id': f'{SITE_URL}/{quote(fn)}', 'title': title, 'summary': summary, 'published': pub, 'updated': upd})
    out.sort(key=lambda e: e['published'], reverse=True)
    return out[:FEED_MAX]
def feed_xml(entries):
    self_url = f'{SITE_URL}/feed.xml'
    updated = max((e['updated'] for e in entries), default=None) or datetime.datetime.now(JST).isoformat(timespec='seconds')
    x = lambda s: html.escape(str(s), quote=True)
    return ('<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="ja">\n'
            f'<title>{x(SITE_NAME)}｜全国の新しい火事（町名まで分かったもの）</title>\n<id>{x(self_url)}</id>\n'
            f'<link rel="self" type="application/atom+xml" href="{x(self_url)}"/>\n<link rel="hub" href="{x(WEBSUB_HUB)}"/>\n'
            f'<link rel="alternate" type="text/html" href="{x(SITE_URL)}/"/>\n<updated>{x(updated)}</updated>\n<author><name>{x(SITE_NAME)}</name></author>\n'
            + ''.join(f'<entry><id>{x(e["id"])}</id><title>{x(e["title"])}</title><link rel="alternate" type="text/html" href="{x(e["id"])}"/>'
                      f'<published>{x(e["published"])}</published><updated>{x(e["updated"])}</updated><summary>{x(e["summary"])}</summary></entry>\n' for e in entries)
            + '</feed>\n')
