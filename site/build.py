#!/usr/bin/env python3
"""火事速（かじそく） 静的サイト生成（全国＋東京23区の詳しいページ）
入力: data/raw/tfd_*.json（東京消防庁から収集）, pop_*.json（東京都の統計）, contacts.json
出力: dist/（そのまま公開できる静的サイト）
"""
import json, re, html, glob, os, shutil, datetime
from urllib.parse import quote
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / 'data' / 'raw'
DIST = ROOT / 'dist'
SITE = ROOT / 'site'
SITE_NAME = '火事速'
SITE_URL = (os.environ.get('SITE_URL') or 'https://kajisoku.jp').rstrip('/')  # 独自ドメインにしたら GitHub の変数 SITE_URL を設定するだけで全ページの正規URL・共有URL・サイトマップが切り替わる
# 公式アカウント（backlog G6・seo/decisions.md 2026-11-29）。構造化データの sameAs・フッター・運営者情報に使う
SOCIAL_ACCOUNTS = [('X', 'https://x.com/kaji_sokuohu'), ('Bluesky', 'https://bsky.app/profile/kajisoku.jp'), ('Instagram', 'https://www.instagram.com/kajisoku_jp/'),
                   ('Threads', 'https://www.threads.com/@kajisoku_jp'), ('note', 'https://note.com/kajisoku'), ('はてなブログ', 'https://kajisoku.hatenadiary.jp/')]
ORG_ID = f'{SITE_URL}/#organization'
ORG_REF = {"@type": "Organization", "@id": ORG_ID, "name": SITE_NAME}   # ほかのページからの参照（そのページだけで意味が通るよう name も書く）
TFD = 'https://www.tfd.metro.tokyo.lg.jp'
THIS_YEAR = 2026

def latest(pattern):
    files = sorted(glob.glob(str(RAW / pattern)))
    return json.load(open(files[-1], encoding='utf-8')), Path(files[-1]).name

tfd, tfd_file = latest('tfd_*.json')
pop, pop_file = latest('pop_*.json')
contacts = json.load(open(RAW / 'contacts.json', encoding='utf-8'))
TEL = {c['key']: c for c in contacts['items']}
_np = RAW / 'news.json'
news = json.load(open(_np, encoding='utf-8')) if _np.exists() else {'collectedAt': None, 'incidents': []}
_wu = ROOT / 'worker' / 'url.txt'  # worker.yml が公開後に書く
CF_BEACON = (os.environ.get('CF_BEACON_TOKEN') or '').strip()   # Cloudflare Web Analytics（Cookie なし）。GitHub の変数 CF_BEACON_TOKEN を入れると全ページに入る
REPORTS_API = os.environ.get('REPORTS_API') or (_wu.read_text().strip() if _wu.exists() else '')

# ---------- 区のマスタ（URL用のローマ字、全国地方公共団体コード、隣接区、タイル位置） ----------
WARD_META = {
  # tfd_slug: (url_slug, code, (row, col))
  'nerima': ('nerima', '13120', (1, 1)), 'itabashi': ('itabashi', '13119', (1, 2)), 'kita': ('kita', '13117', (1, 3)),
  'adati': ('adachi', '13121', (1, 4)), 'katusika': ('katsushika', '13122', (1, 5)),
  'suginami': ('suginami', '13115', (2, 1)), 'nakano': ('nakano', '13114', (2, 2)), 'toshima': ('toshima', '13116', (2, 3)),
  'arakawa': ('arakawa', '13118', (2, 5)), 'edogawa': ('edogawa', '13123', (2, 6)),
  'setagaya': ('setagaya', '13112', (3, 1)), 'shibuya': ('shibuya', '13113', (3, 2)), 'shinjuku': ('shinjuku', '13104', (3, 3)),
  'bunkyo': ('bunkyo', '13105', (3, 4)), 'taito': ('taito', '13106', (3, 5)), 'sumida': ('sumida', '13107', (3, 6)),
  'meguro': ('meguro', '13110', (4, 2)), 'minato': ('minato', '13103', (4, 3)), 'chiyoda': ('chiyoda', '13101', (4, 4)),
  'chuo': ('chuo', '13102', (4, 5)), 'koto': ('koto', '13108', (4, 6)),
  'ota': ('ota', '13111', (5, 2)), 'shinagawa': ('shinagawa', '13109', (5, 3)),
}
ADJ = {
  'chiyoda': ['chuo', 'minato', 'shinjuku', 'bunkyo', 'taito'], 'chuo': ['chiyoda', 'minato', 'koto', 'taito', 'sumida'],
  'minato': ['chiyoda', 'chuo', 'shinjuku', 'shibuya', 'shinagawa'], 'shinjuku': ['chiyoda', 'minato', 'shibuya', 'nakano', 'toshima', 'bunkyo'],
  'bunkyo': ['chiyoda', 'shinjuku', 'toshima', 'kita', 'arakawa', 'taito'], 'taito': ['chiyoda', 'chuo', 'bunkyo', 'arakawa', 'sumida'],
  'sumida': ['taito', 'koto', 'arakawa', 'adati', 'katusika', 'edogawa'], 'koto': ['chuo', 'sumida', 'edogawa'],
  'shinagawa': ['minato', 'shibuya', 'meguro', 'ota'], 'meguro': ['shibuya', 'shinagawa', 'ota', 'setagaya'],
  'ota': ['shinagawa', 'meguro', 'setagaya'], 'setagaya': ['shibuya', 'meguro', 'ota', 'suginami'],
  'shibuya': ['minato', 'shinjuku', 'nakano', 'suginami', 'setagaya', 'meguro', 'shinagawa'],
  'nakano': ['shinjuku', 'shibuya', 'suginami', 'nerima', 'toshima'], 'suginami': ['nakano', 'shibuya', 'setagaya', 'nerima'],
  'toshima': ['shinjuku', 'bunkyo', 'kita', 'itabashi', 'nerima', 'nakano'], 'kita': ['toshima', 'bunkyo', 'arakawa', 'adati', 'itabashi'],
  'arakawa': ['bunkyo', 'taito', 'sumida', 'adati', 'kita'], 'itabashi': ['kita', 'toshima', 'nerima'],
  'nerima': ['itabashi', 'toshima', 'nakano', 'suginami'], 'adati': ['kita', 'arakawa', 'sumida', 'katusika'],
  'katusika': ['adati', 'sumida', 'edogawa'], 'edogawa': ['katusika', 'sumida', 'koto'],
}

esc = lambda s: html.escape(str(s), quote=True)
fmt = lambda n: f'{n:,}' if isinstance(n, int) else ('—' if n is None else str(n))

def fix_town(t):
    # 「大井大井3～7丁目」のような見出しの重複を除く
    return re.sub(r'^(.{2,6}?)\1', r'\1', t)

def jdate(s):
    """'2026-10-31' → '10月31日'、'2026-08-末' → '8月末'"""
    if not s: return None
    m = re.match(r'(\d{4})-(\d{2})-(\d{2}|末)', s)
    if not m: return s
    y, mo, d = m.groups()
    lab = f'{int(mo)}月{d if d == "末" else int(d)}' + ('' if d == '末' else '日')
    return lab if int(y) == THIS_YEAR else f'{y}年{lab}'

# ---------- 集計 ----------
stations = {}
for slug, s in tfd['stations'].items():
    st = dict(slug=slug, name=s['n'], url=TFD + s['u'], status=s['s'], ytd=s['y'], prev=s['p'],
              annual={int(k): v for k, v in (s.get('a') or {}).items()}, asof=s.get('as'), updated=s.get('up'),
              src=s.get('src') or {}, warn=s.get('w') or [])
    st['when'] = st['asof'] or st['updated']
    stations[slug] = st

wards = []
for w in tfd['wards']:
    url_slug, code, pos = WARD_META[w['slug']]
    p = pop['wards'][code]
    sts = []
    for st_slug, towns in w['st'].items():
        st = stations[st_slug]
        st['ward'] = w['slug']; st['ward_name'] = w['name']; st['ward_url'] = url_slug
        st['towns'] = [fix_town(t) for t in towns]
        sts.append(st)
    ok = [s for s in sts if s['status'] == 'ok']
    complete = len(ok) == len(sts)
    ytd = sum(s['ytd'] for s in ok) if ok else None
    prev = sum(s['prev'] for s in ok) if ok and all(s['prev'] is not None for s in ok) else None
    years = sorted({y for s in sts for y in s['annual']})
    ward_annual = {y: sum(s['annual'][y] for s in sts) for y in years if all(y in s['annual'] for s in sts)}
    whens = sorted(s['when'] for s in ok if s['when'])
    wards.append(dict(
        tfd=w['slug'], slug=url_slug, name=w['name'], code=code, pos=pos, stations=sts, complete=complete,
        n_ok=len(ok), ytd=ytd, prev=prev, ward_annual=ward_annual, pop=p['pop'], households=p['households'],
        density=p['density'], area=round(p['pop'] / p['density'], 2),
        per100k=round(ytd / p['pop'] * 100000, 1) if complete and ytd is not None else None,
        when_min=whens[0] if whens else None, when_max=whens[-1] if whens else None,
        whole_ward=any(t.endswith('の区域') for s in sts for t in s['towns']),
    ))
by_tfd = {w['tfd']: w for w in wards}
by_name = {w['name']: w for w in wards}

# ---------- 町（丁目を除いた町名）ごとのまとまり ----------
towns_extra = json.load(open(RAW / 'towns_extra.json', encoding='utf-8'))
def base_of(t):
    t = re.sub(r'（.*$', '', t)
    return re.sub(r'[0-9０-９].*$', '', t).strip()
TOWNS = {}
for w in wards:
    for st in w['stations']:
        for t in st['towns']:
            if t.endswith('の区域'): continue
            for part in t.split('、'):
                b = base_of(part)
                if not b or re.search(r'[（）番]', b): continue
                d = TOWNS.setdefault((w['name'], b), dict(ward=w['name'], wslug=w['slug'], base=b, parts=[], stations=[]))
                if part not in d['parts']: d['parts'].append(part)
                if st['slug'] not in d['stations']: d['stations'].append(st['slug'])
for wn, e in towns_extra['wards'].items():
    w = by_name[wn]
    for b in e['towns']:
        TOWNS.setdefault((wn, b), dict(ward=wn, wslug=w['slug'], base=b, parts=[b], stations=[e['station']]))
for t in TOWNS.values(): t['file'] = f'm-{t["wslug"]}-{t["base"]}.html'
TOWN_LIST = sorted(TOWNS.values(), key=lambda t: (t['ward'], t['base']))
def towns_of(ward_name): return [t for t in TOWN_LIST if t['ward'] == ward_name]

# 人口あたりの色分け（全署が公表している区だけ）
vals = sorted(w['per100k'] for w in wards if w['per100k'] is not None)
def heat(v):
    if v is None: return 'hx'
    q = [vals[int(len(vals) * f)] for f in (0.25, 0.5, 0.75)]
    return 'h1' if v < q[0] else 'h2' if v < q[1] else 'h3' if v < q[2] else 'h4'
ranked = sorted([w for w in wards if w['per100k'] is not None], key=lambda w: -w['per100k'])
for i, w in enumerate(ranked): w['rank'] = i + 1
n_ranked = len(ranked)

daily = tfd['daily']
daily.setdefault('url', TFD + '/learning/elib/nikkan.html')
fire_d = daily['rows'].get('火災件数', {})
TOTAL_TOWNS = sum(len(s['towns']) for s in stations.values())
N_OK = sum(1 for s in stations.values() if s['status'] == 'ok')
N_ANNUAL = sum(1 for s in stations.values() if s['status'] == 'annual-only')
N_UNPUB = sum(1 for s in stations.values() if s['status'] == 'unpublished')
FETCHED = datetime.datetime.fromisoformat(tfd['fetchedAt'].replace('Z', '+00:00')).astimezone(datetime.timezone(datetime.timedelta(hours=9)))
FETCHED_LABEL = f'{FETCHED.month}月{FETCHED.day}日 {FETCHED.hour}:{FETCHED.minute:02d}'

def chg(cur, prev):
    if cur is None or prev is None: return ''
    d = cur - prev
    cls = 'up' if d > 0 else 'down' if d < 0 else 'flat'
    sign = '+' if d > 0 else ''
    return f'<span class="chg {cls}">前年同時期 {prev}件 → {sign}{d}</span>'

JST = datetime.timezone(datetime.timedelta(hours=9))
TODAY_JST = datetime.datetime.now(JST).date().isoformat()   # 件別の OG 画像を作る範囲（nation.py の fire_og）
def jtime(iso):
    t = datetime.datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(JST)
    return f'{t.month}月{t.day}日 {t.hour}:{t.minute:02d}'

def news_fire_id(x): return 'n-' + x['id']
def fire_href(fid):
    """報道された火事は、検索エンジンにも載る固定ページ（f-<ID>.html）。目撃報告の火事は fire.html?id= のまま"""
    if fid.startswith('n-'):   # 消防の発表のページに添えた報道は、そのページへ（nation.py の NEWS_ALIAS・改修 B の PR3）
        fid = globals().get('NEWS_ALIAS', {}).get(fid[2:], fid)
    return f'f-{fid}.html' if fid.startswith(('n-', 'o-')) else f'fire.html?id={quote(fid)}'
def town_link(ward, town):
    """町名から町ページへのリンク先（なければ区ページ）"""
    if town:
        t = TOWNS.get((ward, base_of(town)))
        if t: return t['file']
    w = by_name.get(ward)
    return f'{w["slug"]}.html' if w else 'index.html'

def news_list(items, show_ward=True, empty='直近30日に、この区の火事の報道は見つかっていません。'):
    """報道された火事の一覧。見出しの文章は載せず、場所・建物・けが人の有無だけを示して元記事へリンクする"""
    if not items: return f'<p class="muted small news-empty">{empty}</p>'
    lis = []
    for x in items:
        place = (esc(x['ward']) + ' ' if show_ward else '') + (esc(x['town']) + (f'{x["chome"]}丁目' if x.get('chome') else '') if x['town'] else '町名は報道で不明')
        tags = [f'<span class="tag">{esc(x["building"])}</span>'] if x['building'] != '建物不明' else []
        if not x.get('sensitive'):
            if x['dead']: tags.append('<span class="tag dark">亡くなった方あり</span>')
            elif x['injured']: tags.append('<span class="tag warn">けが人あり</span>')
        srcs = '・'.join(f'<a href="{esc(s["link"])}" target="_blank" rel="noopener nofollow">{esc(s["name"])}</a>' for s in x['sources'])
        lis.append(f'<li class="news-item" data-ward="{esc(x["ward"])}"><div class="row"><a class="place" href="{esc(fire_href(news_fire_id(x)))}"><b>{place}</b></a>{"".join(tags)}</div>'
                   f'<span class="small muted">最初の報道 {jtime(x["first"])}　報道：{srcs}</span></li>')
    return f'<ul class="news">{"".join(lis)}</ul>'

def news_for(ward_name, base=None):
    return [x for x in news['incidents'] if x['ward'] == ward_name and (base is None or (x['town'] and base_of(x['town']) == base))]
NEWS_NOTE = ('<p class="small muted">報道各社のニュースから、23区内の火事の場所（町名まで）・建物の種類・けが人の有無だけを自動で取り出しています。'
             '詳しい内容はリンク先の記事でご確認ください。報道されない小さな火事は載りません。' +
             (f'最終確認：{jtime(news["collectedAt"])}' if news['collectedAt'] else '') + '</p>')

AREAS = json.load(open(RAW / 'areas.json', encoding='utf-8'))['prefs']
PREF_OPTIONS = ''.join(f'<option>{esc(p)}</option>' for p in AREAS)

def post_panel(pref='', city='', town='', title='サイレン・煙・火に気づいたら', note=None):
    """全国共通の投稿欄。場所（都道府県→市区町村→町名）を選び、
    「ボタンで報告」（サイレン／煙・におい／火）か「口コミを書く」（自由記入）で送る"""
    uid = 'p' + re.sub(r'[^0-9a-zA-Z]', '', quote(f'{pref}{city}{town}'))[-24:]
    dl = ''
    if pref == '東京都' and city in by_name:
        dl = f'<datalist id="dl-{uid}">' + ''.join(f'<option value="{esc(t["base"])}">' for t in towns_of(city)) + '</datalist>'
    pref_opts = PREF_OPTIONS.replace(f'<option>{esc(pref)}</option>', f'<option selected>{esc(pref)}</option>') if pref else PREF_OPTIONS
    note = note or '同じ場所の近くの人の報告とまとめて「火事のページ」ができ、近所の人と共有できます。消防への通報にはなりません。'
    return (f'<div class="panel post" data-post data-pref="{esc(pref)}" data-city="{esc(city)}" data-town="{esc(town)}">'
            f'<h3>{esc(title)}</h3>'
            f'<p class="small muted">{esc(note)}<strong>火や煙が見えたら119番へ。</strong></p>'
            '<fieldset class="area"><legend class="sr">場所</legend>'
            f'<label class="small" for="pf-{uid}">都道府県</label><select id="pf-{uid}" name="pref"><option value="">都道府県を選ぶ</option>{pref_opts}</select>'
            f'<label class="small" for="ct-{uid}">市区町村</label><select id="ct-{uid}" name="city"><option value="">市区町村を選ぶ</option>'
            + (f'<option selected>{esc(city)}</option>' if city else '') + '</select>'
            f'<label class="small" for="tw-{uid}">町名（丁目まで・任意）</label>'
            f'<input id="tw-{uid}" name="town" maxlength="20" value="{esc(town)}" placeholder="例：{esc(town or "本町")}2丁目" autocomplete="off"' + (f' list="dl-{uid}"' if dl else '') + f'>{dl}'
            '<button type="button" class="btn ghost geo-fill" hidden>現在地の場所を入れる</button></fieldset>'
            '<div class="tabs" role="tablist" aria-label="送り方">'
            f'<button type="button" role="tab" id="tq-{uid}" aria-controls="pq-{uid}" aria-selected="true" data-tab="quick">ボタンで報告</button>'
            f'<button type="button" role="tab" id="tt-{uid}" aria-controls="pt-{uid}" aria-selected="false" data-tab="text" tabindex="-1">口コミを書く</button></div>'
            f'<form class="quick" id="pq-{uid}" role="tabpanel" aria-labelledby="tq-{uid}" data-pane="quick">'
            '<p class="small muted">いちばん近いものを押すだけで送れます。</p>'
            '<div class="btn-row kinds"><button type="submit" class="btn" name="kind" value="siren">サイレンが聞こえた</button>'
            '<button type="submit" class="btn" name="kind" value="smoke">煙・においがする</button>'
            '<button type="submit" class="btn primary" name="kind" value="fire">火が見える</button></div></form>'
            f'<form class="text" id="pt-{uid}" role="tabpanel" aria-labelledby="tt-{uid}" data-pane="text" hidden>'
            f'<label class="sr" for="tx-{uid}">口コミ</label>'
            f'<textarea id="tx-{uid}" name="body" maxlength="200" rows="3" placeholder="例：黒い煙が北の方に見えます。消防車が5台ほど来ています。"></textarea>'
            '<p class="small muted">見えたこと・聞こえたことを200文字まで。番地や人の名前、原因や被害者についての憶測は書かないでください。<a href="rules.html">投稿のルール</a></p>'
            '<button class="btn primary" type="submit">口コミを投稿する</button></form>'
            '<p class="post-status small" aria-live="polite"></p></div>')

def comment_block(ward, town=None, pref='東京都'):
    """口コミの一覧（投稿は post_panel の「口コミを書く」から）"""
    attrs = f'data-pref="{esc(pref)}" data-city="{esc(ward)}"' + (f' data-town="{esc(town)}"' if town else '')
    return (f'<div class="comments" data-comments {attrs}>'
            '<ul class="com-list" aria-live="polite"><li class="muted small">口コミを読み込んでいます…</li></ul></div>')

def sns_links(words):
    """X・Yahoo!リアルタイム検索・Googleニュースで、その場所の火事を探すリンク"""
    q = ' '.join(words) + ' 火事'
    return ('<div class="btn-row sns">'
            f'<a class="btn" href="https://x.com/search?q={quote(q)}&amp;f=live" target="_blank" rel="noopener">Xで「{esc(q)}」を見る</a>'
            f'<a class="btn" href="https://search.yahoo.co.jp/realtime/search?p={quote(q)}" target="_blank" rel="noopener">Yahoo!リアルタイム検索</a>'
            f'<a class="btn" href="https://news.google.com/search?q={quote(q)}&amp;hl=ja&amp;gl=JP&amp;ceid=JP:ja" target="_blank" rel="noopener">ニュースを探す</a>'
            '</div>')

# ---------- いまの報告の書き出し（docs/adsense-remediation.md P0-3・2026-11-29） ----------
# 報告欄は JavaScript で受付サーバーから読み込むため、JS を動かさない読み手（審査・検索のロボット）には
# 「いまの報告を読み込んでいます…」しか見えなかった。生成のときに /api/live?hours=24 を1回だけ読み、
# 直近24時間の報告を HTML に書いておく（ページを開いたあとは、これまでどおり JS が最新に置き換える）。
# 口コミの本文は書き出さない（消された口コミが静的ページに残らないように。表示のルールは変えない）。
# 読めなかったときは、これまでどおり「読み込んでいます…」のまま（推測で「報告はありません」と書かない）。
def _load_live_snapshot():
    if os.environ.get('LIVE_SNAPSHOT') == '0': return None
    f = os.environ.get('LIVE_SNAPSHOT_FILE')   # 手元の確かめ用
    try:
        if f: return json.load(open(f, encoding='utf-8'))
        if not REPORTS_API: return None
        import urllib.request
        req = urllib.request.Request(REPORTS_API.rstrip('/') + '/api/live?hours=24', headers={'User-Agent': 'kaji23-build'})
        with urllib.request.urlopen(req, timeout=15) as r: j = json.loads(r.read().decode('utf-8'))
        return j if isinstance(j.get('incidents'), list) and j.get('generatedAt') else None
    except Exception as e:
        print('いまの報告を読めませんでした（報告欄は JS の読み込みだけにします）:', e)
        return None
LIVE_SNAP = _load_live_snapshot()
_KNUM = {k: i + 1 for i, k in enumerate('一二三四五六七八九')}
def _kanji_num(n):
    K = ['', '一', '二', '三', '四', '五', '六', '七', '八', '九']
    return str(n) if n <= 0 or n > 99 else (K[n // 10] if n >= 20 else '') + ('十' if n >= 10 else '') + K[n % 10]
def live_base_town(t):
    """site.js の baseTown と同じ（町名から丁目・番地を外す）"""
    s = re.sub(r'\s', '', str(t or '').strip().translate(str.maketrans('０１２３４５６７８９', '0123456789')))
    s = re.sub(r'(\d{1,2})(?=条|線|軒)', lambda m: _kanji_num(int(m.group(1))), s)
    s = re.sub(r'(\d+|[一二三四五六七八九十]+)丁目.*$', '', s)
    s = re.sub(r'\d+(番地?|号|-|－|ー).*$', '', s)[:20]
    return re.sub(r'\d+$', '', s)
_LIVE_LOADING = '<p class="muted small live-loading">いまの報告を読み込んでいます…</p>'
LIVE_STATIC_MAX = 6   # site.js の LIVE_FIRST と同じ（残りは「ほか n 件」とだけ書く）
def live_static(pref=None, city=None, town=None, empty=''):
    """報告欄の中身（生成の時点）。読めていなければ None"""
    if not LIVE_SNAP: return None
    at = jtime(LIVE_SNAP['generatedAt'])
    lst = [x for x in LIVE_SNAP['incidents']
           if (not pref or (x.get('pref') or '東京都') == pref) and (not city or x.get('ward') == city)
           and (not town or (x.get('town') and live_base_town(x['town']) == town))]
    if not lst:
        return f'<p class="muted live-empty">{esc(empty)}（直近24時間・{at}時点）</p>'
    now = datetime.datetime.fromisoformat(LIVE_SNAP['generatedAt'].replace('Z', '+00:00'))
    lis = []
    for x in lst[:LIVE_STATIC_MAX]:
        try: t = datetime.datetime.fromisoformat(x['last'].replace('Z', '+00:00'))
        except Exception: continue
        calm = (now - t).total_seconds() > 90 * 60
        tj = t.astimezone(JST)
        pf = x.get('pref') or '東京都'
        pl = x.get('place') or ((x.get('city') or x.get('ward') or '') + (x.get('town') or ''))
        if pl.startswith(pf): pl = pl[len(pf):]
        fid = str(x.get('id', ''))
        href = f'f-{fid}.html' if fid.startswith('n-') else f'fire.html?id={quote(fid)}'
        c = x.get('counts') or {}
        tags = ''
        if x.get('official'): tags += f'<span class="tag off">消防の発表・{esc((x["official"] or {}).get("kind") or "火災")}</span>'
        if c.get('total'): tags += f'<span class="tag warn">報告 {int(c["total"])}件</span>'
        ct = '・'.join(f'{n} {int(c[k])}' for k, n in (('fire', '火'), ('smoke', '煙・におい'), ('siren', 'サイレン')) if c.get(k))
        if ct: tags += f'<span class="small muted">{esc(ct)}</span>'
        if x.get('comments'): tags += f'<span class="tag">口コミ {int(x["comments"])}</span>'
        if calm: tags += '<span class="small muted">落ち着いている可能性</span>'
        lis.append(f'<li class="fire-card{" calm" if calm else ""}"><div class="fc-time"><span class="fc-day">{tj.month}/{tj.day}</span>'
                   f'<b>{tj.hour}:{tj.minute:02d}</b></div><div class="fc-body"><a class="place" href="{esc(href)}">'
                   f'<span class="fc-pref">{esc(pf)}</span><b>{esc(pl)}付近</b></a><div class="row">{tags}</div></div></li>')
    more = f'<p class="small muted">ほか {len(lst) - LIVE_STATIC_MAX}件</p>' if len(lst) > LIVE_STATIC_MAX else ''
    return f'<ul class="fires">{"".join(lis)}</ul>{more}<p class="small muted live-at">直近24時間の報告（{at}時点）</p>'

def live_box(attrs, empty, pref=None, city=None, town=None):
    inner = live_static(pref, city, town, empty) or _LIVE_LOADING
    # <!--live-->〜<!--/live--> は生成のたびに変わる中身なので、サイトマップの lastmod の比較から外す（page_lastmod の _LIVE_SNAP_RE）
    return f'<div class="live" data-live{attrs} data-empty="{esc(empty)}"><!--live-->{inner}<!--/live--></div>'

def live_block(ward=None, town=None, empty=None):
    """いま報告が上がっている火事（受付サーバーから読み込み）"""
    attrs = (f' data-pref="東京都" data-city="{esc(ward)}"' if ward else '') + (f' data-town="{esc(town)}"' if town else '')
    empty = empty or ('この町から、いま上がっている報告はありません。' if town else f'{ward}から、いま上がっている報告はありません。' if ward else 'いま、23区内で上がっている報告はありません。')
    return live_box(attrs, empty, '東京都' if ward else None, ward, town)

TOWN_INDEX_JSON = json.dumps([{'w': t['ward'], 't': t['base'], 'f': t['file'], 'p': ' '.join(t['parts'])[:80]} for t in TOWN_LIST], ensure_ascii=False).replace('</', '<\\/')

def search_block(autofocus=False):
    """町名検索（トップ・町名で探す）と現在地から探す"""
    return (f'<div class="search big-search" data-search><label for="q" class="sr">町名・区名で探す</label>'
            f'<div class="search-row"><input id="q" type="search" inputmode="search" autocomplete="off" placeholder="町名を入力（例：赤羽、豊洲、三軒茶屋）"{" autofocus" if autofocus else ""} aria-describedby="q-count">'
            '<button type="button" class="btn geo-go">現在地</button></div>'
            '<p id="q-count" class="small muted" aria-live="polite"></p><div class="results q-results"></div></div>'
            f'<script type="application/json" id="town-index">{TOWN_INDEX_JSON}</script>')

# ---------- 部品 ----------
FIRE_ICON = '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#c2341c" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2c1 4 5 6 5 11a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-6 1-10z"/></svg>'
NAV = [('index', 'いまの火事'), ('map', '火事マップ'), ('index#regions', '地域から探す'), ('p-東京都', '東京23区'), ('dial', 'サイレン・119'), ('rules', '投稿のルール'), ('about', '出典')]

ADS = json.loads((SITE / 'ads.json').read_text(encoding='utf-8'))
ADS_CLIENT = (ADS.get('client') or '').strip()
ADS_SLOT = (ADS.get('slot') or '').strip()
# 予備の広告（忍者AdMax）。AdSense の slot が空のあいだだけ使う。タグは管理画面のものをそのまま貼る
ADMAX = ADS.get('admax') or {}
ADMAX_TAG = (ADMAX.get('tag') or '').strip()
if ADMAX_TAG:
    # 貼ってよいのは忍者AdMax の配信元の script だけ（ほかの script・iframe・イベント属性が混じったら止める）
    _srcs = re.findall(r'<script\b[^>]*\bsrc="([^"]+)"', ADMAX_TAG, re.I)
    _bad = [u for u in _srcs if not re.match(r'^https://[a-z0-9.-]*\.shinobi\.jp/', u)]
    if _bad or re.search(r'<iframe|\son[a-z]+\s*=|javascript:', ADMAX_TAG, re.I) or not _srcs:
        raise SystemExit(f'ads.json の admax.tag に忍者AdMax 以外の中身があります: {_bad or "iframe/イベント属性/script なし"}')
ADS_PROVIDER = 'adsense' if (ADS_CLIENT and ADS_SLOT) else ('admax' if ADMAX_TAG else '')
# 広告は「区切りの間」にだけ置く（ポップアップ・画面下固定・全画面は使わない）。ボタンのすぐ近くには置かない
AD_AFTER = ('recent', 'news', 'rg', 'cities', 'wl', 'tl', 'near', 'st')  # 報告・投稿ボタンのある「いまの火事」の直後は避ける（誤クリック防止）。1ページ2つまで
AD_AFTER_FIRE = ('com',)                      # 火事のページは口コミの後だけ（報告・共有ボタンから離す）
NO_AD_PAGES = ('policy', 'rules', 'about', 'dial', 'editorial', 'contact', 'privacy', 'terms')
def ad_unit():
    if ADS_PROVIDER == 'admax':
        return (f'<aside class="ad ad-admax" aria-label="広告"><div class="ad-label">スポンサーリンク</div>'
                f'{ADMAX_TAG}</aside>')
    return (f'<aside class="ad" aria-label="広告"><div class="ad-label">スポンサーリンク</div>'
            f'<ins class="adsbygoogle" style="display:block" data-ad-client="{esc(ADS_CLIENT)}" data-ad-slot="{esc(ADS_SLOT)}" '
            f'data-ad-format="auto" data-full-width-responsive="true"></ins>'
            f'<script>(adsbygoogle=window.adsbygoogle||[]).push({{}});</script></aside>')
def insert_ads(name, body):
    if not ADS_PROVIDER or name in NO_AD_PAGES:
        return body
    keys = AD_AFTER_FIRE if name == 'fire' or name.startswith('f-') else AD_AFTER
    n = 0
    def rep(m):
        nonlocal n
        if n >= 2: return m.group(0)
        n += 1
        return m.group(0) + '\n' + ad_unit()
    pat = re.compile(r'<section class="section[^"]*"[^>]*? aria-labelledby="(?:' + '|'.join(keys) + r')"[^>]*>.*?</section>', re.S)
    return pat.sub(rep, body)

def org_ld():
    """Organization の本体（トップと運営者情報だけに置く。seo/decisions.md 2026-11-29）"""
    o = {"@context": "https://schema.org", "@type": "Organization", "@id": ORG_ID, "name": SITE_NAME, "url": SITE_URL + '/',
         "logo": f'{SITE_URL}/icon-512.png', "sameAs": [u for _, u in SOCIAL_ACCOUNTS]}
    if '@' in CONTACT: o["email"] = CONTACT
    return o
def site_ld():
    """WebSite（検索結果に出るサイト名。トップだけに置く）"""
    return {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE_URL + "/#website", "name": SITE_NAME, "alternateName": ["かじそく", "kajisoku.jp"],
            "url": SITE_URL + '/', "inLanguage": "ja", "publisher": ORG_REF}
def page(name, title, desc, body, og_image='og/index.png', full=True, ld_extra=None, og_title=None, og_desc=None):
    """og_title・og_desc：SNS のカードにだけ出す件別の文（<title>・description は変えない。火事のページで使う）"""
    body = insert_ads(name, body)
    nav = ''.join(f'<a href="{k.split("#")[0]}.html{("#" + k.split("#")[1]) if "#" in k else ""}"{" aria-current=\"page\"" if k == name else ""}>{esc(v)}</a>' for k, v in NAV)
    canon = f'{SITE_URL}/{quote(name)}.html' if name != 'index' else f'{SITE_URL}/'
    ogimg = f'{SITE_URL}/{quote(og_image)}'   # 火事のページの画像名には日本語が入る（X は生の日本語の URL を読めないことがある）
    head = f'''<title>{esc(title)}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{esc(og_title or title)}">
<meta property="og:description" content="{esc(og_desc or desc)}">
<meta property="og:image" content="{esc(ogimg)}">
<meta property="og:url" content="{esc(canon)}">
<link rel="canonical" href="{esc(canon)}">
<link rel="alternate" type="application/atom+xml" title="火事速 全国の新しい火事" href="{esc(SITE_URL)}/feed.xml">
<meta property="og:locale" content="ja_JP">
<meta name="twitter:card" content="summary_large_image">
<meta name="robots" content="max-image-preview:large">
<meta name="theme-color" content="#c2341c">
<meta name="kaji23-api" content="{esc(REPORTS_API)}">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="apple-touch-icon" href="/icon-180.png">
<meta name="theme-color" content="#c2341b">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=BIZ+UDPGothic:wght@400;700&family=Barlow+Condensed:wght@500;600&family=Zen+Kaku+Gothic+New:wght@700;900&display=swap">
<link rel="stylesheet" href="assets/site.css">'''
    if CF_BEACON:
        head += f'\n<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon=\'{{"token": "{esc(CF_BEACON)}"}}\'></script>'
    if ADS_CLIENT:
        head += f'\n<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={esc(ADS_CLIENT)}" crossorigin="anonymous"></script>'
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "description": desc, "inLanguage": "ja",
          "isPartOf": {"@type": "WebSite", "@id": SITE_URL + "/#website", "name": SITE_NAME, "url": SITE_URL + '/', "publisher": ORG_REF}}
    head += f'\n<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    for x in (ld_extra or []):
        head += f'\n<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>'
    header = f'''<header class="site-head"><div class="wrap">
  <div class="head-row">
    <a class="logo" href="index.html">{FIRE_ICON}<span>火事<b>速</b></span></a>
    <div class="tel-chip">火や煙を見たら<br><strong>119番</strong></div>
  </div>
  <nav class="nav" aria-label="サイト内">{nav}</nav>
</div></header>'''
    footer = f'''<footer class="site-foot"><div class="wrap foot-grid">
  <div>
    <h3>{SITE_NAME}について</h3>
    <p>「今どこで火事？」を地名で確かめられる、民間の非公式サイトです。利用者の目撃報告・口コミ、報道、東京消防庁などの公開情報をまとめています。報告や口コミは利用者の投稿で、内容を確認したものではありません。消防機関・自治体の公認や監修は受けていません。</p>
    <p style="margin-top:8px"><strong style="color:var(--ink)">火や煙が見えたら、すぐ119番。</strong>火事かどうかの確認だけで119番にかけないでください。</p>
  </div>
  <div><h3>さがす</h3><ul>
    <li><a href="index.html">いまの火事</a></li><li><a href="index.html#regions">地域から探す</a></li><li><a href="p-東京都.html#t23">東京23区</a></li><li><a href="ranking.html">23区の火災件数</a></li></ul></div>
  <div><h3>確かめる</h3><ul>
    <li><a href="dial.html">サイレンが聞こえたら</a></li><li><a href="guide.html">火事の調べ方・備え</a></li><li><a href="quiz.html">火事・防災クイズ</a></li><li><a href="dial-list.html">案内ダイヤル一覧（全国）</a></li><li><a href="rules.html">投稿のルール・削除依頼</a></li><li><a href="about.html">データの出典と集め方</a></li>
    <li><a href="{TFD}/" rel="noopener" target="_blank">東京消防庁 ↗</a></li><li><a href="https://disaportal.gsi.go.jp/" rel="noopener" target="_blank">ハザードマップポータル ↗</a></li></ul></div>
  <div><h3>火事速の公式アカウント</h3><ul>
    {''.join(f'<li><a href="{u}" rel="me noopener" target="_blank">{esc(n)} ↗</a></li>' for n, u in SOCIAL_ACCOUNTS)}</ul></div>
</div><nav class="wrap small foot-trust" aria-label="運営について" style="padding-block:0 8px">運営について：{'｜'.join(f'<a href="{k}.html">{esc(v)}</a>' for k, v in TRUST_PAGES[:5])}</nav><div class="wrap small muted" style="padding-block:0 20px">市区町村：総務省 全国地方公共団体コード／町名と位置：Geolonia 住所データ（CC BY 4.0）／23区の火災件数：東京消防庁 各消防署ページ（{FETCHED_LABEL}取得）　© {THIS_YEAR} {SITE_NAME}</div></footer>
<script src="assets/areas.js" defer></script>
<script src="assets/site.js" defer></script>'''
    inner = f'{head}\n{header}\n<main>\n{body}\n</main>\n{footer}'
    if full:
        return f'<!doctype html>\n<html lang="ja">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n{inner.replace(header, "</head><body>" + header, 1)}\n</body>\n</html>\n'
    return inner + '\n'

ALERT = f'''<div class="alert" role="note"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#9e2914" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 9v4"/><path d="M12 17h.01"/><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/></svg>
<p><strong>火や煙が見えたらすぐ119番。</strong>出動中の火事を確かめたいときは、東京消防庁の災害情報案内 <strong class="num">{TEL["fire_info"]["tel"]}</strong> へ（119番は使わないでください）。</p></div>'''

def push_box(p, c, t=''):
    """町・市区町村の火事を Web プッシュ通知で受け取る欄（ボタンの動きは assets/site.js）"""
    where = t or c
    return (f'<div class="push-box" data-push data-pref="{esc(p)}" data-city="{esc(c)}" data-town="{esc(t)}">'
            f'<button type="button" class="btn push-btn">{esc(where)}の火事を通知で受け取る</button>'
            f'<p class="small muted push-note">消防の発表・報道・近所の人の報告2件以上で、スマホやパソコンに知らせます（無料・登録不要・いつでも解除できます）。</p></div>')


def share_block(text, path):
    url = f'{SITE_URL}/{path}' if SITE_URL else ''
    from urllib.parse import quote
    x = f'https://twitter.com/intent/tweet?text={quote(text)}' + (f'&url={quote(url)}' if url else '')
    line = f'https://social-plugins.line.me/lineit/share?url={quote(url)}' if url else f'https://line.me/R/msg/text/?{quote(text)}'
    return f'''<div class="share" aria-label="シェア">
  <a class="btn" href="{esc(x)}" target="_blank" rel="noopener">Xでシェア</a>
  <a class="btn" href="{esc(line)}" target="_blank" rel="noopener">LINEで送る</a>
  <button class="btn" type="button" data-copy="{esc(text + (' ' + url if url else ''))}">文章をコピー</button>
</div>'''

def bar_chart(series, cur_value=None, label='火災件数（年間）'):
    """series: {year: count}。今年の途中値は朱色で最後に置く。"""
    items = [(str(y), v, False) for y, v in sorted(series.items())][-6:]
    if cur_value is not None: items.append((f'{THIS_YEAR}*', cur_value, True))
    if not items: return ''
    W, H, top, bottom = 320, 132, 18, 22
    vmax = max(v for _, v, _ in items) or 1
    bw = min(36, (W - 10) / len(items) - 10)
    gap = (W - bw * len(items)) / (len(items) + 1)
    out = [f'<svg class="chart" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(label)}">']
    out.append(f'<line class="base" x1="0" x2="{W}" y1="{H-bottom}" y2="{H-bottom}"/>')
    for i, (lab, v, cur) in enumerate(items):
        x = gap + i * (bw + gap)
        h = (H - top - bottom) * v / vmax
        y = H - bottom - h
        out.append(f'<rect class="bar{" cur" if cur else ""}" x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="3"/>')
        out.append(f'<text class="v" x="{x+bw/2:.1f}" y="{y-4:.1f}" text-anchor="middle">{v}</text>')
        out.append(f'<text x="{x+bw/2:.1f}" y="{H-6}" text-anchor="middle">{lab}</text>')
    out.append('</svg>')
    return ''.join(out)

SRC_LABEL = {'ytd': '今年の件数', 'prevSame': '前年同時期'}

def prov_block(st):
    lines = []
    for key in ('ytd', 'prevSame'):
        if key in st['src']:
            lines.append(f'<span>{SRC_LABEL[key]}：<code>{esc(st["src"][key])}</code></span>')
    for y in sorted([k for k in st['src'] if re.fullmatch(r'y\d{4}', k)], reverse=True)[:1]:
        lines.append(f'<span>{y[1:]}年：<code>{esc(st["src"][y])}</code></span>')
    when = f'（{jdate(st["when"])}時点の掲載）' if st['when'] else ''
    warn = ''.join(f'<span>※{esc(w)}</span>' for w in st['warn'])
    return f'''<div class="prov"><span><strong>出典</strong>：<a href="{esc(st["url"])}" target="_blank" rel="noopener">{esc(st["name"])}「災害情報」ページ ↗</a>{when}</span>
{"".join(lines)}{warn}</div>'''

# ---------- 区ページ ----------
def ward_page(w):
    sts = w['stations']
    name = w['name']
    adj = [by_tfd[a] for a in ADJ[w['tfd']]]
    cards = []
    for st in sts:
        towns = st['towns']
        town_html = '、'.join(esc(t) for t in towns)
        if st['status'] == 'ok':
            top = f'''<div class="row"><span class="big">{st["ytd"]}<small>件</small></span><span class="muted small">{THIS_YEAR}年の火災（{jdate(st["when"]) + "時点" if st["when"] else "集計日の記載なし"}）</span></div>
<div class="row">{chg(st["ytd"], st["prev"])}{f'<span class="small muted">{THIS_YEAR-1}年は年間 {st["annual"][THIS_YEAR-1]}件</span>' if THIS_YEAR-1 in st["annual"] else ''}</div>'''
            chart = bar_chart(st['annual'], st['ytd'], f'{st["name"]}の火災件数の推移')
        elif st['status'] == 'annual-only':
            last = max(st['annual'])
            top = f'''<div class="row"><span class="big" style="color:var(--ink)">{st["annual"][last]}<small>件</small></span><span class="muted small">{last}年の年間火災件数</span></div>
<p class="small muted">この署は今年の件数をまだ掲載していません（年ごとの件数のみ）。</p>'''
            chart = bar_chart(st['annual'], None, f'{st["name"]}の火災件数の推移')
        else:
            top = '<p class="big">火災件数は未掲載</p><p class="small muted">この消防署のサイトには、火災件数のページがありません。件数は災害情報案内か、東京消防庁の年報で確認できます。</p>'
            chart = ''
        cls = ' none' if st['status'] == 'unpublished' else ''
        cards.append(f'''<article class="st-card{cls}" id="st-{st["slug"]}">
<header><h3>{esc(st["name"])}</h3><span class="small muted">管轄 {len(towns)}地区</span></header>
{top}
{chart}
{prov_block(st) if st['status'] != 'unpublished' else f'<div class="prov"><span><strong>確認先</strong>：<a href="{esc(st["url"])}" target="_blank" rel="noopener">{esc(st["name"])} ↗</a></span></div>'}
<details class="towns"><summary>{esc(st["name"])}が管轄する町名</summary><p>{town_html}</p></details>
</article>''')

    # 区のまとめ
    if w['ytd'] is not None:
        part = '' if w['complete'] else f'<p class="small muted">※区内{len(sts)}署のうち{w["n_ok"]}署の合計です（{len(sts) - w["n_ok"]}署は今年の件数を掲載していません）。</p>'
        when = f'{jdate(w["when_min"])}〜{jdate(w["when_max"])}' if w['when_min'] != w['when_max'] else jdate(w['when_min'])
        summary = f'''<div class="stats">
  <div class="stat hot"><span class="k">{THIS_YEAR}年の火災（{"区内全署" if w["complete"] else "掲載署の合計"}）</span><span class="v">{w["ytd"]}<small>件</small></span><span class="d">各署の集計時点：{when}</span></div>
  <div class="stat"><span class="k">前年同時期</span><span class="v">{fmt(w["prev"]) if w["prev"] is not None else "—"}<small>{"件" if w["prev"] is not None else ""}</small></span><span class="d">{chg(w["ytd"], w["prev"]) if w["prev"] is not None else "比較できる署がそろっていません"}</span></div>
  <div class="stat"><span class="k">人口10万人あたり</span><span class="v">{w["per100k"] if w["per100k"] is not None else "—"}<small>{"件" if w["per100k"] is not None else ""}</small></span><span class="d">{f'23区で{w["rank"]}番目に多い（{n_ranked}区中）' if w.get("rank") else "全署の件数がそろわないため算出していません"}</span></div>
  <div class="stat"><span class="k">人口・人口密度</span><span class="v">{w["pop"]//10000}<small>万人</small></span><span class="d">{fmt(w["density"])}人/km²（{jdate(pop["asof"])}）</span></div>
</div>{part}'''
    else:
        summary = '<p>この区の消防署は、今年の火災件数を掲載していません。</p>'

    ward_chart = ''
    if len(w['ward_annual']) >= 2:
        ward_chart = f'<div class="panel"><h3 style="font-size:15px">区全体の火災件数の推移（区内全署の合計）</h3>{bar_chart(w["ward_annual"], w["ytd"] if w["complete"] else None, name + "の火災件数の推移")}<p class="small muted">* は{THIS_YEAR}年の途中までの件数です。</p></div>'

    station_names = '・'.join(s['name'] for s in sts)
    share_text = (f'【{name}の火災】{THIS_YEAR}年はこれまでに{w["ytd"]}件' + (f'（前年同時期{w["prev"]}件）' if w['prev'] is not None else '') +
                  f'。消防署別の件数と管轄の町名まとめ（出典：東京消防庁） #{name} #火事') if w['ytd'] is not None else f'{name}の火事・消防署情報まとめ #{name}'
    title = f'{name}で火事？いまの目撃情報・口コミ・火災件数【町名別】｜{SITE_NAME}'
    desc = f'{name}で火事？サイレンや煙の目撃報告・口コミ・報道を、{len(towns_of(name))}の町ごとにリアルタイムでまとめています。消防署（{station_names}）ごとの火災件数も。'
    adj_links = ''.join(f'<a class="btn" href="{a["slug"]}.html">{esc(a["name"])}{f" {a["ytd"]}件" if a["ytd"] is not None else ""}</a>' for a in adj)
    body = f'''<div class="wrap">
<nav class="crumbs" aria-label="パンくず"><a href="index.html">トップ</a> ／ <a href="p-東京都.html">東京都</a> ／ {esc(name)}</nav>
<section class="hero">
  <span class="eyebrow">{esc(name)}の火事情報</span>
  <h1>{esc(name)}で火事？</h1>
  <p class="lead">{esc(name)}の目撃報告・口コミ・報道を、町ごとにリアルタイムでまとめています。町名を選ぶと、その町のページが開きます。</p>
  {ALERT}
  {push_box('東京都', name)}
</section>
<section class="section" aria-labelledby="now">
  <h2 id="now">いまの{esc(name)}</h2>
  {live_block(ward=name)}
  {post_panel('東京都', name, title=f'{name}で気づいたことを知らせる')}
</section>
<section class="section" aria-labelledby="machi">
  <h2 id="machi">{esc(name)}の町から探す（{len(towns_of(name))}町）</h2>
  <div class="town-grid">{"".join(f'<a href="{t["file"]}">{esc(t["base"])}</a>' for t in towns_of(name))}</div>
</section>
<section class="section" aria-labelledby="news">
  <h2 id="news">{esc(name)}で報道された火事</h2>
  {news_list(news_for(name), show_ward=False)}
  {NEWS_NOTE}
</section>
{city_records('東京都', name, cls='rec-item', town_grid=False)}
<section class="section" aria-labelledby="sns">
  <h2 id="sns">SNS・ニュースで確かめる</h2>
  {sns_links([name])}
</section>
{trend_section('東京都', name)}<section class="section" aria-labelledby="sum">
  <h2 id="sum">{esc(name)}の火災件数（統計）</h2>
  <p class="small muted">ここからは、東京消防庁の各消防署が公表している火災件数の統計です。</p>
  {summary}
  {ward_chart}
</section>
<section class="section" aria-labelledby="sts">
  <h2 id="sts">消防署ごとの火災件数</h2>
  <p class="muted small">各署のページは更新日がばらばらです。カードごとの「時点」を確認してください。</p>
  <div class="stations">{"".join(cards)}</div>
</section>
<section class="section" aria-labelledby="adj">
  <h2 id="adj">となりの区</h2>
  <div class="btn-row">{adj_links}</div>
</section>
</div>'''
    return page(w['slug'], title, desc, body, og_image=f'og/{w["slug"]}.png')

# ---------- トップ（いまの火事） ----------
def index_page(full=True):
    tiles = []
    for w in wards:
        r, c = w['pos']
        tiles.append(f'<a class="tile hx" style="grid-row:{r};grid-column:{c}" href="{w["slug"]}.html" data-ward-tile="{esc(w["name"])}">'
                     f'{esc(w["name"].replace("区", ""))}<span class="small tile-n"></span></a>')
    recent = [x for x in news['incidents']][:6]
    f_day = fire_d.get('day')
    body = f'''<div class="wrap">
<section class="hero">
  <span class="eyebrow">東京23区・町名ごとにリアルタイム</span>
  <h1><span class="nb">近くで火事？</span><span class="nb">町名で、いまの状況を。</span></h1>
  <p class="lead">サイレンや煙に気づいたら、町名を入れてください。近所の人の目撃報告・口コミと、報道された火事をその町のページにまとめています。</p>
  {search_block()}
  {ALERT}
</section>
<section class="section" aria-labelledby="now">
  <div class="sec-head"><h2 id="now">いま報告が上がっている場所（全国）</h2><span class="small muted live-updated"></span></div>
  {live_block(empty='いま上がっている報告はありません。サイレンや煙に気づいたら、下の欄から知らせてください。')}
</section>
<section class="section" aria-labelledby="rep">
  <h2 id="rep" class="sr">報告する</h2>
  {post_panel(title='サイレン・煙・火に気づいたら', note='全国どこからでも送れます。同じ場所の近くの人の報告とまとめて「火事のページ」ができ、近所の人と共有できます。消防への通報にはなりません。')}
</section>
<section class="section" aria-labelledby="recent">
  <h2 id="recent">最近報道された23区の火事</h2>
  {news_list(recent, empty='直近30日に、23区の火事の報道は見つかっていません。')}
  {NEWS_NOTE}
</section>
<section class="section" id="wards" aria-labelledby="wh">
  <h2 id="wh">区から探す</h2>
  <p class="muted small">区を選ぶと、その区の町名一覧と、いまの報告が見られます。数字はいま上がっている報告の件数です。</p>
  <div class="tilemap">{"".join(tiles)}</div>
</section>
<section class="section" aria-labelledby="tfd">
  <h2 id="tfd">東京消防庁の発表（参考）</h2>
  <p>{esc(re.sub(r"^令和\\d+年|計$", "", daily["label"]))}の火災は<strong class="num">{fmt(f_day)}</strong>件、救急出動は<strong class="num">{fmt(daily["rows"].get("救急件数", {}).get("day"))}</strong>件でした（東京消防庁管内・速報値）。サイレンの多くは救急車です。<a href="ranking.html">区・消防署ごとの火災件数の統計</a></p>
</section>
</div>'''
    title = f'{SITE_NAME}｜近くで火事？東京23区の火事の目撃情報を町名でリアルタイムに'
    desc = '近くで火事？サイレンや煙に気づいたら町名で検索。東京23区の火事の目撃報告・口コミ・報道を、町ごとにリアルタイムでまとめています。'
    return page('index', title, desc, body, full=full, ld_extra=[org_ld()])

# ---------- 町ページ ----------
def machi_page(t):
    w = by_name[t['ward']]
    base, ward = t['base'], t['ward']
    sts = [stations[s] for s in t['stations'] if s in stations]
    st_html = ''.join(
        f'<li><a href="{w["slug"]}.html#st-{s["slug"]}">{esc(s["name"])}</a>'
        + (f'<span class="small muted">　今年の火災 {s["ytd"]}件（{jdate(s["when"]) + "時点、" if s["when"] else ""}署の管轄全体）</span>' if s['status'] == 'ok' else '')
        + '</li>' for s in sts)
    neighbors = [x for x in TOWN_LIST if x is not t and x['ward'] == ward and set(x['stations']) & set(t['stations'])][:40]
    nb_html = ''.join(f'<a href="{x["file"]}">{esc(x["base"])}</a>' for x in neighbors)
    parts = '、'.join(esc(p) for p in t['parts'])
    body = f'''<div class="wrap">
<nav class="crumbs" aria-label="パンくず"><a href="index.html">トップ</a> ／ <a href="p-東京都.html">東京都</a> ／ <a href="{w["slug"]}.html">{esc(ward)}</a> ／ {esc(base)}</nav>
<section class="hero">
  <span class="eyebrow">{esc(ward)}{esc(base)}の火事情報</span>
  <h1>{esc(base)}（{esc(ward)}）で火事？</h1>
  <p class="lead">{esc(base)}付近の目撃報告と口コミを、リアルタイムで表示しています。サイレンや煙に気づいたら、報告ボタンで近所の人と共有できます。</p>
  {ALERT}
  {push_box('東京都', ward, base)}
</section>
<section class="section" aria-labelledby="now">
  <h2 id="now">いまの{esc(base)}</h2>
  {live_block(ward=ward, town=base)}
  {post_panel('東京都', ward, base, title=f'{base}で気づいたことを知らせる')}
</section>
<section class="section" aria-labelledby="board">
  <h2 id="board">{esc(base)}の口コミ</h2>
  <p class="small muted">火事やサイレン、消防車について、{esc(base)}で書き込まれた口コミです。いま起きている火事の口コミは、その火事のページにも表示されます。</p>
  {comment_block(ward, town=base)}
  <p class="small muted">口コミは上の欄の「口コミを書く」から投稿できます。</p>
</section>
<section class="section" aria-labelledby="sns">
  <h2 id="sns">SNS・ニュースで確かめる</h2>
  {sns_links([base])}
  <p class="small muted">外部サイトの検索結果です。投稿の内容は確かめられていないものも含みます。</p>
</section>
<section class="section" aria-labelledby="news">
  <h2 id="news">{esc(base)}で報道された火事</h2>
  {news_list(news_for(ward, base), show_ward=False, empty=f'直近30日に、{base}の火事の報道は見つかっていません。')}
</section>
{trend_town_line('東京都', ward, base)}<section class="section" aria-labelledby="st">
  <h2 id="st">{esc(base)}を受け持つ消防署</h2>
  <ul class="plain">{st_html}</ul>
  <p class="small muted">対象の地区：{parts}（東京消防庁の管轄区域表より）</p>
  {f'<h3 style="font-size:15px">同じ消防署が受け持つ近くの町</h3><div class="town-grid">{nb_html}</div>' if nb_html else ''}
</section>
</div>'''
    title = f'{base}（{ward}）の火事情報｜いまの目撃情報・口コミ｜{SITE_NAME}'
    desc = f'{ward}{base}で火事？サイレンや煙の目撃情報、近所の人の口コミ、報道された火事を町ごとにリアルタイムでまとめています。管轄は{"・".join(s["name"] for s in sts) or "東京消防庁"}。'
    return page(t['file'][:-5], title, desc, body, og_image='og/live.png')

# ---------- Web プッシュ通知 ----------
SW_JS = """// 火事速のサービスワーカー: 通知を表示し、押されたら火事のページを開く（ページの保存・オフライン表示はしない）
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });
self.addEventListener('push', function (e) {
  var d = {}; try { d = e.data ? e.data.json() : {}; } catch (err) { d = { title: '火事速', body: e.data ? e.data.text() : '' }; }
  e.waitUntil(self.registration.showNotification(d.title || '火事速', { body: d.body || '', tag: d.tag || undefined, renotify: true, icon: '/icon-192.png', badge: '/icon-192.png', data: { url: d.url || '/' }, lang: 'ja' }));
});
self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  var url = (e.notification.data && e.notification.data.url) || '/';
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (list) {
    for (var i = 0; i < list.length; i++) { if (list[i].url === url && 'focus' in list[i]) return list[i].focus(); }
    return self.clients.openWindow(url);
  }));
});
"""

def make_icons(dist):
    """通知・ホーム画面用のアイコン（赤地に白い炎）。Pillow がなければ作らない"""
    try:
        from PIL import Image, ImageDraw
    except Exception:
        return
    for n in (180, 192, 512):
        im = Image.new('RGB', (n, n), (194, 52, 27)); d = ImageDraw.Draw(im)
        u = n / 100
        flame = [(50, 14), (64, 34), (72, 52), (70, 68), (62, 80), (50, 86), (38, 80), (30, 68), (28, 54), (34, 42), (40, 50), (42, 36)]
        d.polygon([(x * u, y * u) for x, y in flame], fill=(255, 255, 255))
        inner = [(50, 50), (58, 62), (58, 72), (50, 78), (42, 72), (43, 62)]
        d.polygon([(x * u, y * u) for x, y in inner], fill=(194, 52, 27))
        im.save(dist / f'icon-{n}.png')

# ---------- 火事のページ ----------
# 目撃報告の火事（fire.html?id=）だけに置く欄。X から来た人の多くが1ページで帰るので、
# 同じ地域のほかの火事と、その町の通知への入口を出す（中身は assets/site.js の showNear）。固定ページは nation.py の after に同じ役の欄がある
NEAR_SECS = '''<section class="section f-push-sec" aria-labelledby="fpush" hidden>
  <h2 id="fpush" class="f-push-h">この町の次の火事を知らせる</h2>
  <div class="f-push"></div>
</section>
<section class="section f-near-sec" aria-labelledby="fnear" hidden>
  <h2 id="fnear" class="f-near-h">近くのほかの火事</h2>
  <div class="f-near"></div>
</section>
'''

# 火事のページに来た人がすぐ帰る対策（2026-12-02 運営者の依頼）。中身は assets/site.js の fireExtras が入れる
# ①場所の地図（町の代表点と、同じ都道府県の直近の火事）②これまでの経過（消防の発表・報告・報道の時刻）
# ④今日の火事に関わる気象（気象庁の乾燥・強風などの注意報・警報）。③この場所の火事の記録・⑤次に見る は下のほう
FIRE_TOP_SECS = '''<section class="section f-map-sec" aria-labelledby="fmap" hidden>
  <h2 id="fmap">場所の地図</h2>
  <div class="f-map"></div>
  <p class="small muted f-map-note"></p>
</section>
<section class="section f-tl-sec" aria-labelledby="ftl" hidden>
  <h2 id="ftl">これまでの経過</h2>
  <p class="f-tl-state"></p>
  <ol class="f-tl"></ol>
  <p class="small muted f-tl-note"></p>
</section>
<section class="section f-risk-sec" aria-labelledby="frisk" hidden>
  <h2 id="frisk">今日の火事に関わる気象</h2>
  <div class="f-risk"></div>
</section>
'''

def fire_page(pre=None):
    """pre を渡すと、報道された火事の固定ページ（中身をHTMLに書き込み済み。JSが報告・口コミを足す）"""
    pre = pre or {}
    attrs = ''.join(f' data-{k}="{esc(pre[k])}"' for k in ('id', 'pref', 'city', 'town', 'lat', 'lng', 'exact') if pre.get(k))
    body = f'''<div class="wrap">
<nav class="crumbs" aria-label="パンくず"><a href="index.html">トップ</a> ／ <span class="f-crumb">{pre.get('crumb', '火事のページ')}</span></nav>
<div data-fire{attrs}>
<section class="hero">
  <span class="eyebrow f-kind">{esc(pre.get('kind', '火事の目撃情報'))}</span>
  <h1 class="f-title">{esc(pre.get('h1', '火事のページ'))}</h1>
  <p class="lead f-lead">{esc(pre.get('lead', '読み込んでいます…'))}</p>
  <div class="f-stats stats"></div>
  {pre.get('alert') or ALERT_JP}
</section>
{FIRE_TOP_SECS}<section class="section f-share-sec" aria-labelledby="share" hidden>
  <h2 id="share">近所の人に知らせる</h2>
  <p class="small muted">このページを共有すると、見た人も報告や口コミを追加できます。<strong>現場には近づかないでください。</strong></p>
  <div class="share f-share"></div>
</section>
<section class="section f-rep-sec" aria-labelledby="rep" hidden>
  <h2 id="rep">あなたも見た・聞いた？</h2>
  <div class="f-report"></div>
</section>
<section class="section" aria-labelledby="com">
  <h2 id="com">現場の口コミ</h2>
  <div class="f-comments"></div>
</section>
<section class="section f-off-sec" aria-labelledby="offh" hidden>
  <h2 id="offh">消防本部の発表</h2>
  <ul class="plain f-off"></ul>
  <p class="small muted">各消防本部が公開している出動情報から、火災の出動だけを自動で取り出して表示しています。最新の状況は出典のページでご確認ください。</p>
</section>
<section class="section f-news-sec" aria-labelledby="src"{'' if pre.get('news') else ' hidden'}>
  <h2 id="src">報道</h2>
  <div class="f-news">{pre.get('news', '')}</div>
</section>
<section class="section f-ctx-sec" aria-labelledby="fctx" hidden>
  <h2 id="fctx" class="f-ctx-h">この場所の火事の記録</h2>
  <div class="f-ctx"></div>
</section>
{'' if pre else NEAR_SECS}<section class="section f-next-sec" aria-labelledby="fnext" hidden>
  <h2 id="fnext">次に見る</h2>
  <div class="f-next next-grid"></div>
</section>
<section class="section" aria-labelledby="sns">
  <h2 id="sns">SNS・ニュースで確かめる</h2>
  <div class="f-sns"></div>
</section>
</div>
{pre.get('after', '')}
</div>
'''
    if pre:
        return page(pre['name'], pre['title'], pre['desc'], body, og_image=pre.get('og_image', 'og/live.png'), ld_extra=pre.get('ld'),
                    og_title=pre.get('og_title'), og_desc=pre.get('og_desc'))
    title = f'火事の目撃情報｜{SITE_NAME}'
    desc = '近所の人から寄せられたサイレン・煙・火の目撃報告と、現場の口コミ。全国の火事を町名ごとにリアルタイムで。'
    return page('fire', title, desc, body, og_image='og/live.png')

# ---------- 投稿のルール ----------
def rules_page():
    body = f'''<div class="wrap">
<nav class="crumbs" aria-label="パンくず"><a href="index.html">トップ</a> ／ 投稿のルール</nav>
<section class="hero"><span class="eyebrow">報告・口コミを書く前に</span><h1>投稿のルールと削除依頼</h1>
<p class="lead">このサイトの報告と口コミは、近所の人どうしで「いま何が起きているか」を確かめるためのものです。火事にあった人や近所の人が傷つかないよう、次のルールを守ってください。</p></section>
<section class="section"><h2>書いてよいこと</h2>
<ul class="plain checks"><li>見えたこと・聞こえたこと（煙の色や方向、サイレン、消防車の台数、通行止めなど）</li><li>町名・丁目までの場所、目印になる大きな建物や交差点</li><li>火が消えた、消防車が引き上げたなどの様子</li></ul></section>
<section class="section"><h2>書かないでください</h2>
<ul class="plain ngs"><li>番地・部屋番号・表札など、家や人が特定できる情報</li><li>人の名前、顔や家の写真の場所、けがをした人についての憶測</li><li>原因や「放火」などの推測、誰かを責める書き込み、誹謗中傷</li><li>URL・電話番号・メールアドレス、宣伝</li></ul>
<p class="small muted">番地・電話番号・URLなどは、自動で投稿できないようにしています。</p></section>
<section class="section"><h2>不適切な口コミを見つけたら</h2>
<p>各口コミの「通報」を押してください。<strong>3人から通報があると自動で非表示</strong>になります。運営者も確認し、ルールに反するものは削除します。</p>
<p>ご自身や家族に関する書き込みの削除を急ぐ場合も、まず「通報」を押してください。そのうえで、下の欄から削除の依頼を送れます。</p>
<form class="panel contact-form"><label for="ct-body"><strong>削除の依頼・お問い合わせ</strong></label>
<textarea id="ct-body" name="body" rows="4" maxlength="1000" placeholder="対象のページ（町名や火事のページ）と、口コミの内容・投稿日時、削除してほしい理由を書いてください。"></textarea>
<div class="row"><button class="btn primary" type="submit">送信する</button><span class="ct-status small" aria-live="polite"></span></div>
<p class="small muted">返信が必要な場合のご連絡先は書かないでください（このフォームは返信できません）。内容は運営者だけが読みます。</p></form></section>
<section class="section"><h2>報告と口コミのしくみ</h2>
<ul class="plain"><li>報告と口コミは匿名です。会員登録はありません。</li>
<li>連投を防ぐため、送信元の情報を元に戻せない形（日ごとに変わるハッシュ）で一時的に使います。IPアドレスそのものは保存しません。</li>
<li>報告と口コミは全国どこからでも送れます。場所は都道府県・市区町村（政令市は区）・町名（丁目まで）で、市区町村の一覧は総務省「全国地方公共団体コード」（令和6年1月1日現在）によります。</li>
<li>同じ町で2時間以内にあった報告は、同じ「火事のページ」にまとめます。場所だけ選んで書いた口コミも、その場所で進行中の火事があればそのページに表示します。</li>
<li>報告の明細は30日で削除します。</li>
<li>報告・口コミは利用者の投稿で、運営者が内容を確認したものではありません。消防への通報にもなりません。</li></ul></section>
</div>'''
    return page('rules', f'投稿のルールと削除依頼｜{SITE_NAME}', '火事速の目撃報告・口コミの投稿ルール、不適切な投稿の通報と削除依頼について。', body)

# ---------- 比較 ----------
def ranking_page():
    wrows = []
    for w in sorted(wards, key=lambda w: (w['per100k'] is None, -(w['per100k'] or 0))):
        note = '' if w['complete'] else f'<br><span class="small muted">{len(w["stations"]) - w["n_ok"]}署が今年分未掲載</span>'
        d = (w['ytd'] - w['prev']) if (w['ytd'] is not None and w['prev'] is not None) else None
        wrows.append(f'''<tr><td data-v="{esc(w["name"])}"><a href="{w["slug"]}.html">{esc(w["name"])}</a>{note}</td>
<td class="n" data-v="{w["per100k"] if w["per100k"] is not None else ""}">{w["per100k"] if w["per100k"] is not None else "—"}</td>
<td class="n" data-v="{w["ytd"] if w["ytd"] is not None else ""}">{fmt(w["ytd"])}</td>
<td class="n" data-v="{d if d is not None else ""}">{("+" if d and d > 0 else "") + str(d) if d is not None else "—"}</td>
<td class="n" data-v="{w["pop"]}">{fmt(w["pop"])}</td>
<td class="n" data-v="{w["density"]}">{fmt(w["density"])}</td></tr>''')
    srows = []
    for s in sorted(stations.values(), key=lambda s: (s['ytd'] is None, -(s['ytd'] or 0))):
        d = (s['ytd'] - s['prev']) if (s['ytd'] is not None and s['prev'] is not None) else None
        last = s['annual'].get(THIS_YEAR - 1)
        stat = {'ok': '', 'annual-only': '年ごとのみ', 'unpublished': '未掲載'}[s['status']]
        srows.append(f'''<tr><td data-v="{esc(s["name"])}"><a href="{s["ward_url"]}.html#st-{s["slug"]}">{esc(s["name"])}</a>{f'<br><span class="small muted">{stat}</span>' if stat else ''}</td>
<td data-v="{esc(s["ward_name"])}">{esc(s["ward_name"])}</td>
<td class="n" data-v="{s["ytd"] if s["ytd"] is not None else ""}">{fmt(s["ytd"])}</td>
<td class="n" data-v="{s["prev"] if s["prev"] is not None else ""}">{fmt(s["prev"])}</td>
<td class="n" data-v="{d if d is not None else ""}">{("+" if d and d > 0 else "") + str(d) if d is not None else "—"}</td>
<td class="n" data-v="{last if last is not None else ""}">{fmt(last)}</td>
<td data-v="{s["when"] or ""}">{esc(jdate(s["when"]) or "—")}</td>
<td><a href="{esc(s["url"])}" target="_blank" rel="noopener">公式 ↗</a></td></tr>''')
    body = f'''<div class="wrap">
<nav class="crumbs" aria-label="パンくず"><a href="index.html">トップ</a> ／ 区・消防署の比較</nav>
<section class="hero"><span class="eyebrow">{THIS_YEAR}年の火災件数</span><h1>23区と58消防署の火災件数を比べる</h1>
<p class="lead">区の件数は、区内の消防署が公表している件数の合計です。人口10万人あたりの件数は、区内の全署が今年の件数を掲載している区だけ計算しています。見出しを押すと並べ替えられます。</p></section>
<section class="section" aria-labelledby="w"><h2 id="w">区の比較</h2>
<div class="table-box"><table data-sortable><thead><tr>
<th data-sort="text"><button type="button">区</button></th><th class="n" data-sort="num" aria-sort="descending"><button type="button">10万人あたり</button></th>
<th class="n" data-sort="num"><button type="button">今年の件数</button></th><th class="n" data-sort="num"><button type="button">前年同時期比</button></th>
<th class="n" data-sort="num"><button type="button">人口</button></th><th class="n" data-sort="num"><button type="button">人口密度</button></th></tr></thead>
<tbody>{"".join(wrows)}</tbody></table></div>
<p class="small muted">人口・人口密度：東京都の統計「住民基本台帳による東京都の世帯と人口」{jdate(pop["asof"])}現在。前年同時期比は、区内全署が前年同時期の値を掲載している場合だけ表示しています。</p></section>
<section class="section" aria-labelledby="s"><h2 id="s">消防署の一覧</h2>
<div class="table-box"><table data-sortable><thead><tr>
<th data-sort="text"><button type="button">消防署</button></th><th data-sort="text"><button type="button">区</button></th>
<th class="n" data-sort="num" aria-sort="descending"><button type="button">今年</button></th><th class="n" data-sort="num"><button type="button">前年同時期</button></th>
<th class="n" data-sort="num"><button type="button">増減</button></th><th class="n" data-sort="num"><button type="button">{THIS_YEAR-1}年</button></th>
<th data-sort="text"><button type="button">時点</button></th><th>出典</th></tr></thead>
<tbody>{"".join(srows)}</tbody></table></div></section>
</div>'''
    return page('ranking', f'23区・消防署別の火災件数ランキング【{THIS_YEAR}年】｜{SITE_NAME}', f'東京23区の区別・消防署別の火災件数（{THIS_YEAR}年）と人口10万人あたりの件数、前年同時期との比較。東京消防庁の公開データから集計。', body)

# ---------- 町名検索 ----------
def towns_page():
    groups = ''.join(f'<details class="towns"><summary>{esc(w["name"])}（{len(towns_of(w["name"]))}町）</summary><div class="town-grid">'
                     + ''.join(f'<a href="{t["file"]}">{esc(t["base"])}</a>' for t in towns_of(w["name"])) + '</div></details>'
                     for w in sorted(wards, key=lambda w: w['name']))
    body = f'''<div class="wrap">
<nav class="crumbs" aria-label="パンくず"><a href="index.html">トップ</a> ／ 町名で探す</nav>
<section class="hero"><span class="eyebrow">東京23区の{len(TOWN_LIST)}町</span><h1>町名で探す</h1>
<p class="lead">町名を入れると、その町のページが開きます。町のページでは、いまの目撃報告・口コミ・報道された火事・受け持つ消防署が見られます。</p>
{search_block(autofocus=True)}</section>
<section class="section"><h2>区ごとの町名一覧</h2>{groups}</section>
</div>'''
    return page('towns', f'町名で探す：東京23区の火事の目撃情報・口コミ（{len(TOWN_LIST)}町）｜{SITE_NAME}', f'東京23区の{len(TOWN_LIST)}町について、町名からいまの火事の目撃情報・口コミ・報道を調べられます。', body)

# ---------- サイレン ----------
def dial_page():
    fi, ems = TEL['fire_info'], TEL['ems_consult']
    body = f'''<div class="wrap">
<nav class="crumbs" aria-label="パンくず"><a href="index.html">トップ</a> ／ サイレンが聞こえたら</nav>
<section class="hero"><span class="eyebrow">119番の前に知っておきたいこと</span><h1>サイレンが聞こえたら</h1>
<p class="lead">「今のサイレンは火事？」と気になっても、確認のために119番へかけるのはやめましょう。本当の通報がつながりにくくなります。迷ったときは次の順で。</p></section>
<section class="section"><ol class="steps">
<li><span><strong>火や煙が見える・焦げたにおいが強い</strong><br>すぐに119番。住所と目印を落ち着いて伝えます。</span></li>
<li><span><strong>出動中の火事を確かめたい</strong><br>お住まいの地域の消防の案内ダイヤルへ。<a href="dial-list.html">全国の案内ダイヤルを都道府県から探す →</a><br>東京23区は、東京消防庁の{esc(fi["name"])}へ。{esc(fi["note"])}<br><span class="tel-big">{esc(fi["tel"])}</span><span class="small muted">（{esc(fi["area"])}）</span></span></li>
<li><span><strong>具合が悪い人がいて、救急車を呼ぶか迷う</strong><br>救急安心センター（#7119）へ。使えない地域もあります。<a href="https://www.fdma.go.jp/mission/enrichment/appropriate/appropriate007.html" target="_blank" rel="noopener">使える地域を消防庁のサイトで確かめる ↗</a><br><span class="tel-big">{esc(ems["tel"])}</span><span class="small muted">（東京でつながらない場合 {esc(ems["alt"])}）</span></span></li>
<li><span><strong>近所で何が起きているか知りたい</strong><br><a href="index.html">トップで町名を探す</a>と、近所の人の目撃報告と口コミが見られます。気づいたことを報告することもできます。</span></li>
</ol>
<p class="small muted">電話番号の出典：<a href="{esc(contacts["url"])}" target="_blank" rel="noopener">{esc(contacts["source"])}</a>（{jdate(contacts["checked"])}確認）。電話番号の表示は、タップしても発信できない場合があります。</p></section>
<section class="section"><h2>火事に気づいたら</h2>
<div class="stats">
<div class="stat"><span class="k">知らせる</span><span class="d" style="color:var(--ink);font-size:15px">大声で周りに知らせ、119番。</span></div>
<div class="stat"><span class="k">消す</span><span class="d" style="color:var(--ink);font-size:15px">初期消火は火が天井に届くまで。無理だと思ったらすぐ離れる。</span></div>
<div class="stat"><span class="k">逃げる</span><span class="d" style="color:var(--ink);font-size:15px">煙を吸わないよう姿勢を低く。取りに戻らない。</span></div>
</div>
<p><a href="{TFD}/" target="_blank" rel="noopener">東京の方：東京消防庁のサイトで詳しく見る ↗</a>　<a href="https://disaportal.gsi.go.jp/" target="_blank" rel="noopener">ハザードマップポータル ↗</a></p>
<p><a href="g-siren.html">サイレンの音の意味 →</a>　<a href="g-kajidoko.html">今どこで火事か調べる方法 →</a></p></section>
</div>'''
    return page('dial', f'サイレンが聞こえたら：119番にかける前に確かめること（電話の使い分け）｜{SITE_NAME}', '「今のサイレンは火事？」の確認に119番は使わないで。出動中の火事を確かめる消防の案内ダイヤル（全国の一覧へ）、救急車を呼ぶか迷ったときの#7119、119番にかけるときの使い分けをまとめました。', body)

# ---------- 出典 ----------
def about_page(report):
    unpub = '、'.join(f'{s["name"]}（{s["ward_name"]}）' for s in stations.values() if s['status'] == 'unpublished')
    annual = '、'.join(f'{s["name"]}（{s["ward_name"]}）' for s in stations.values() if s['status'] == 'annual-only')
    rep = ''
    if report:
        rows = ''.join(f'<tr><td>{esc(c["name"])}</td><td>{"合格" if c["ok"] else "要確認"}</td><td class="small">{esc(c["detail"])}</td></tr>' for c in report['checks'])
        rep = f'''<section class="section" aria-labelledby="ver"><h2 id="ver">自動チェックの結果</h2>
<p class="muted">サイトを作るたびに、データと表示を自動で検査しています。最終実行：{esc(report["ran_at"])}</p>
<div class="table-box"><table><thead><tr><th>項目</th><th>結果</th><th>内容</th></tr></thead><tbody>{rows}</tbody></table></div></section>'''
    body = f'''<div class="wrap">
<nav class="crumbs" aria-label="パンくず"><a href="index.html">トップ</a> ／ データの出典</nav>
<section class="hero"><span class="eyebrow">出典と集め方</span><h1>データの出典と集め方</h1>
<p class="lead">{SITE_NAME}の数字は、すべて東京消防庁と東京都が公開しているページから、プログラムで毎日読み取っています。人の手で数字を打ち込むことはしていません。</p></section>
<section class="section" aria-labelledby="src"><h2 id="src">使っているデータ</h2>
<div class="table-box"><table><thead><tr><th>データ</th><th>出典</th><th>使い方</th></tr></thead><tbody>
<tr><td>消防署ごとの火災件数</td><td><a href="{TFD}/fs/index.html" target="_blank" rel="noopener">東京消防庁 各消防署「災害情報」ページ</a></td><td>今年の累計・前年同時期・過去の年間件数</td></tr>
<tr><td>町名と管轄消防署の対応</td><td><a href="{TFD}/fs/index.html" target="_blank" rel="noopener">東京消防庁「住所から管轄消防署を探す」</a></td><td>{fmt(TOTAL_TOWNS)}地区を58署に対応づけ</td></tr>
<tr><td>東京消防庁全体の日次件数</td><td><a href="{esc(daily["url"])}" target="_blank" rel="noopener">東京消防庁「災害・救急情報」</a></td><td>前日の火災・救急件数と今年の累計</td></tr>
<tr><td>人口・世帯数・人口密度</td><td><a href="{esc(pop["url"])}" target="_blank" rel="noopener">東京都の統計「住民基本台帳による東京都の世帯と人口」</a></td><td>人口10万人あたりの件数（{jdate(pop["asof"])}現在）</td></tr>
<tr><td>電話番号</td><td><a href="{esc(contacts["url"])}" target="_blank" rel="noopener">{esc(contacts["source"])}</a></td><td>災害情報案内・救急相談センター</td></tr>
</tbody></table></div></section>
<section class="section" aria-labelledby="how"><h2 id="how">集め方</h2>
<ol class="steps">
<li><span>23区それぞれの「住所から管轄消防署を探す」表を読み、町名と消防署の対応を作ります。</span></li>
<li><span>58署それぞれのトップページから「災害情報」「災害状況」などのページを自動で見つけます。</span></li>
<li><span>署ごとに書式が違う表を読み分けます。「本年累計」「今年」は今年の件数、「前年同期」「昨年同日」は前年同時期、「令和7年中」「昨年総件数」は前年の年間件数として扱い、「増減」「前年比」の列は使いません。東京消防庁全体の数字が並ぶ列も除きます。</span></li>
<li><span>読み取った値ごとに、表のどの行・どの見出しから取ったかを記録し、区ページの各カードに表示します。</span></li>
<li><span>前年同時期の値が今年の3倍を大きく超えるなど、明らかに不自然な値は採用せず、その旨を表示します。</span></li>
</ol></section>
<section class="section" aria-labelledby="cov"><h2 id="cov">集計できていない消防署</h2>
<p><strong>今年の件数を掲載していない署（年ごとの件数のみ）</strong>：{esc(annual) or "なし"}</p>
<p><strong>火災件数のページがない署</strong>：{esc(unpub) or "なし"}</p>
<p class="muted small">これらの署がある区では、区の合計は「掲載署の合計」となり、人口あたりの比較から外しています。</p></section>
<section class="section" aria-labelledby="off"><h2 id="off">消防本部の出動情報（全国）</h2>
<p>次の{len(OFFICIAL_SOURCES)}ページ（消防本部・市町村が公開している出動情報・火災情報メールの公開ページ）を、受付サーバーがおよそ10分ごとに読み、<strong>火災の出動だけ</strong>を取り出して「火事のページ」と町・市区町村ページの記録に使っています（救急・救助・警戒・誤報は使いません）。場所は町名までにとどめ、目標物や番地、文章そのものは保存しません。各サイトの robots.txt で読み取りが禁止されている場合は読みません。</p>
<p>火事が起きている町については、X（旧Twitter）の公開投稿を X API で町名と「火事・煙・サイレン」などの言葉で探し、見つかった投稿を<strong>口コミ（未確認）</strong>として X の公式の埋め込みで表示します。当サイトは投稿のIDと時刻だけを保存し、本文や画像は保存しません。表示をやめてほしい投稿は、問い合わせからお知らせください。</p>
<p>火災情報メールの公開ページ（WordPress）に残っている過去の発表は、日時・市区町村・町名・種別だけを取り出して記録に加えています。また、市町村ごとの案内ダイヤルと出動情報ページの所在は、各市町村の公表内容をまとめた民間サイト（shobo.info）を手がかりに探し、番号・ページは各消防本部の公開ページの内容として掲載しています。</p>
<ul class="plain">{''.join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{esc(n)}</a></li>' for n, u in OFFICIAL_SOURCES)}</ul>
<p class="small muted">読み取りの状況：受付サーバーの <code>/api/sources</code> で確認できます。掲載の停止を希望される消防本部の方は、<a href="rules.html">お問い合わせ欄</a>からご連絡ください。</p></section>
{rep}
<section class="section" aria-labelledby="note"><h2 id="note">ご利用にあたって</h2>
<p>このサイトは民間が独自に運営する非公式サイトです。東京消防庁・東京都・各区の公認や監修は受けていません。各消防署のページは更新日がばらばらで、集計時点がそろっていません。数字が食い違う場合は公式発表を優先してください。目撃報告・口コミは利用者の投稿で、消防の出動情報は各消防本部の公開ページから自動で取り出したものです。最新・正確な情報は各消防本部の発表をご確認ください。火や煙を見たら119番へ通報してください。</p>
<p class="muted small">運営者・お問い合わせ：<a href="policy.html">運営者情報</a>・<a href="contact.html">お問い合わせ・訂正の依頼</a></p></section>
</div>'''
    return page('about', f'データの出典と集め方｜{SITE_NAME}', f'{SITE_NAME}の火災件数・管轄区域・人口データの出典と、各消防署ページからの読み取り方法、自動チェックの結果。', body)

# ---------- 運営者情報・プライバシーポリシー・利用規約 ----------
OPERATOR = os.environ.get('SITE_OPERATOR') or '火事速 運営事務局'
CONTACT = os.environ.get('SITE_CONTACT') or 'contact@kajisoku.jp'
# 信頼性のページ（AdSense の対応 P0-6・docs/adsense-remediation.md）。2026-12-02 に policy.html の1枚から分けた：
# 運営者情報（policy.html。URL は変えない）・編集方針（editorial.html）・お問い合わせ（contact.html）・
# プライバシーポリシー（privacy.html）・利用規約（terms.html）。全ページのフッターの「運営について」から行ける
TRUST_PAGES = (('policy', '運営者情報'), ('editorial', '編集方針'), ('contact', 'お問い合わせ・訂正の依頼'),
               ('privacy', 'プライバシーポリシー'), ('terms', '利用規約'), ('rules', '投稿のルール'), ('about', 'データの出典'))
def _contact_link():
    return f'<a href="mailto:{esc(CONTACT)}">{esc(CONTACT)}</a>' if '@' in CONTACT else esc(CONTACT)
def trust_links(cur):
    """信頼性のページどうしの行き来（ページの最後に置く）"""
    return ('<section class="section" aria-labelledby="trust"><h2 id="trust">運営についてのページ</h2><ul class="plain">'
            + ''.join(f'<li><a href="{k}.html">{esc(v)}</a></li>' for k, v in TRUST_PAGES if k != cur) + '</ul></section>')
def _trust_page(name, crumb, eyebrow, h1, lead, inner, title, desc, ld_extra=None):
    body = f'''<div class="wrap">
<nav class="crumbs" aria-label="パンくず"><a href="index.html">トップ</a> ／ {esc(crumb)}</nav>
<section class="hero"><span class="eyebrow">{esc(eyebrow)}</span><h1>{esc(h1)}</h1>
<p class="lead">{lead}</p></section>
{inner}
{trust_links(name)}
</div>'''
    return page(name, title, desc, body, ld_extra=ld_extra)

def policy_page():
    inner = f'''<section class="section" id="operator" aria-labelledby="op"><h2 id="op">運営者</h2>
<ul class="plain"><li>サイト名：{esc(SITE_NAME)}（{esc(SITE_URL.split("//")[-1])}）</li><li>運営者：{esc(OPERATOR)}</li><li>お問い合わせ：{_contact_link()}（くわしくは<a href="contact.html">お問い合わせ・訂正の依頼</a>）</li>
<li>公式アカウント：{'／'.join(f'<a href="{u}" rel="me noopener" target="_blank">{esc(n)}</a>' for n, u in SOCIAL_ACCOUNTS)}</li>
<li>本サイトは民間の非公式サイトです。消防機関・自治体・報道機関の公認や監修は受けていません。</li></ul></section>
<section class="section" aria-labelledby="pur"><h2 id="pur">運営の目的</h2>
<p>近くでサイレンが鳴ったり煙が見えたりしたときに、「どこで火事なのか」を町の単位ですぐ確かめられる場所をつくるために運営しています。消防本部の出動情報・報道・近所の人の目撃報告を、都道府県・市区町村・町名からまとめて探せるようにしています。</p>
<p>火事にあった人や近所の人が傷つかないことを優先し、番地や人の名前は載せません。けがをした人については、報道に「けが人がいる」とあるかどうかだけを示します。載せる情報と載せない情報の線引きは<a href="editorial.html">編集方針</a>に書いています。</p></section>
<section class="section" aria-labelledby="sys"><h2 id="sys">運営の体制</h2>
<ul class="plain"><li>情報の取り込み・ページの作成・表示の検査は、プログラムで自動で行っています。消防本部の出動情報のページはくり返し自動で読み取り、サイトはおよそ30分ごとに作り直しています。</li>
<li>作り直すたびに、データと表示を自動で検査しています（結果は<a href="about.html">データの出典と集め方</a>）。</li>
<li>目撃報告・口コミは利用者の投稿です。不適切なものは通報で自動的に非表示になり、運営者も確認します（<a href="rules.html">投稿のルール</a>）。</li>
<li>誤りのご指摘・掲載の停止のご依頼は、<a href="contact.html">お問い合わせ・訂正の依頼</a>のページの方法で受け付けています。</li></ul></section>
<section class="section" aria-labelledby="moved"><h2 id="moved">プライバシーポリシーと利用規約</h2>
<p>このページにあったプライバシーポリシーと利用規約は、それぞれ<a href="privacy.html">プライバシーポリシー</a>・<a href="terms.html">利用規約</a>のページに分けました（内容は同じです）。</p></section>'''
    return _trust_page('policy', '運営者情報', f'{SITE_NAME}について', '運営者情報',
                       f'{esc(SITE_NAME)}（以下「本サイト」）の運営者・運営の目的・運営の体制です。', inner,
                       f'運営者情報｜{SITE_NAME}', f'{SITE_NAME}の運営者・運営の目的・運営の体制と、お問い合わせ先。', ld_extra=[org_ld()])

def editorial_page():
    inner = f'''<section class="section" aria-labelledby="ed1"><h2 id="ed1">載せる情報</h2>
<ul class="plain"><li><strong>消防本部の発表</strong>：消防本部・市町村が公開している出動情報・火災情報メールのページから、火災の出動だけを取り出して載せます。出典のページへのリンクを付けます。</li>
<li><strong>報道</strong>：火事の報道から、<strong>場所（町名まで）と日付などの事実だけ</strong>を使います。記事の見出しや本文は保存・転載せず、元の記事へのリンクを付けます。</li>
<li><strong>近所の人の目撃報告・口コミ</strong>：利用者の投稿です。運営者が内容を確かめたものではありません。X の公開投稿は「口コミ・未確認」として別の欄に出します。</li>
<li><strong>件数のまとめ</strong>：上のデータを町・市区町村・都道府県ごとに数えたものです。数え方と期間はそれぞれのページに書いています。</li></ul></section>
<section class="section" aria-labelledby="ed2"><h2 id="ed2">載せない情報</h2>
<ul class="plain ngs"><li>番地・部屋番号・表札など、家や人が特定できる情報（場所は町名・丁目までにとどめます）</li>
<li>火事にあった人・けがをした人・亡くなった人の名前や様子（報道の火事には「けが人あり」「亡くなった方あり」の有無だけを示し、SNS に流す文面には書きません）</li>
<li>火事の原因の推測や、誰かを責める内容</li>
<li>実際の火事の現場や、被災した人が写った写真</li></ul></section>
<section class="section" aria-labelledby="ed3"><h2 id="ed3">書き方</h2>
<ul class="plain"><li>不安をあおる言葉は使いません。SNS に流す文面は、場所・時刻・情報源の種類・ページへのリンクだけにします。</li>
<li>町名まで分かった火事だけを、町のページに載せます。町名が分からないものは市区町村までの表示にします。</li>
<li>情報は自動で取り出しているため、遅れや誤りがありえます。最新・正確な情報は、消防本部・自治体の発表でご確認ください。</li>
<li>読み物（火事の調べ方・備え）は、公的機関の資料と、本サイトが集めたデータをもとに書き、出典をページの最後に載せます。</li></ul></section>
<section class="section" aria-labelledby="ed4"><h2 id="ed4">誤りを見つけたとき</h2>
<p>場所・日付・件数などの誤りは、<a href="contact.html">お問い合わせ・訂正の依頼</a>の方法でお知らせください。確かめたうえで、直せるものから直します。プログラムの読み誤りが原因のときは、同じ誤りがほかのページに出ていないかも確かめます。</p>
<p>データの出典と、読み取りのしくみは<a href="about.html">データの出典と集め方</a>にまとめています。</p></section>'''
    return _trust_page('editorial', '編集方針', '載せること・載せないこと', '編集方針',
                       f'{esc(SITE_NAME)}が、どんな情報を、どう選んで載せているかの方針です。', inner,
                       f'編集方針｜{SITE_NAME}', f'{SITE_NAME}が載せる情報・載せない情報（番地や人の名前は載せない）、報道の使い方、誤りを見つけたときの直し方。')

def contact_page():
    inner = f'''<section class="section" aria-labelledby="ct1"><h2 id="ct1">連絡先</h2>
<p>メール：{_contact_link()}</p>
<p class="small muted">本サイトは火事の通報・問い合わせの窓口ではありません。火や煙が見えたら、すぐ119番に電話してください。火事の状況のお問い合わせには、お答えできません。</p></section>
<section class="section" aria-labelledby="ct2"><h2 id="ct2">訂正のご依頼（場所・日付・件数の誤り）</h2>
<p>次のことを書いて、上のメールアドレスへお送りください。</p>
<ul class="plain"><li>誤りがあったページ（ページの名前か URL）</li><li>誤っている箇所と、正しい内容</li><li>正しい内容がわかる公開の情報（消防本部・自治体の発表など）があれば、そのページ</li></ul>
<p>確かめたうえで、直せるものから直します。どんな情報を載せているかは<a href="editorial.html">編集方針</a>をご覧ください。</p></section>
<section class="section" aria-labelledby="ct3"><h2 id="ct3">目撃報告・口コミの削除のご依頼</h2>
<p>まず、その口コミの「通報」を押してください。3人から通報があると自動で非表示になります。急ぐ場合は、<a href="rules.html">投稿のルール</a>のページの欄から削除のご依頼を送れます（返信はできない欄です）。メールでも受け付けます。</p></section>
<section class="section" aria-labelledby="ct4"><h2 id="ct4">消防本部・自治体・報道機関の方へ</h2>
<p>出動情報・発表の掲載の停止や、表示のしかたについてのご要望は、上のメールアドレスへご連絡ください。どのページを読んでいるかは<a href="about.html">データの出典と集め方</a>に載せています。</p></section>'''
    return _trust_page('contact', 'お問い合わせ・訂正の依頼', 'お問い合わせ', 'お問い合わせ・訂正の依頼',
                       f'{esc(SITE_NAME)}へのご連絡は、メールで受け付けています。', inner,
                       f'お問い合わせ・訂正の依頼｜{SITE_NAME}', f'{SITE_NAME}への連絡先と、火事の場所・日付の誤りの訂正、口コミの削除、掲載の停止のご依頼の送り方。')

def privacy_page():
    inner = f'''<section class="section" aria-labelledby="pv"><h2 id="pv">情報の扱い</h2>
<h3>1. 集める情報</h3>
<ul class="plain"><li><strong>目撃報告</strong>：選んだ場所（都道府県・市区町村・町名と丁目）、報告の種類（サイレン／煙・におい／火）、送信日時。</li>
<li><strong>口コミ</strong>：本文（200文字まで）、場所、送信日時。会員登録はなく、名前やメールアドレスは集めません。</li>
<li><strong>連投防止の情報</strong>：送信元の情報（IPアドレス）を、日ごとに変わる値と組み合わせて元に戻せない形（ハッシュ）にしたものだけを保存します。IPアドレスそのものは保存しません。</li>
<li><strong>削除依頼・お問い合わせ</strong>：入力された本文と送信日時。</li>
<li><strong>現在地</strong>：「現在地から調べる」を押したときだけ、端末の位置情報を使って町名を調べます（国土地理院の逆ジオコーダを利用）。位置情報そのものは本サイトに保存しません。</li>
<li><strong>端末内の保存</strong>：報告の連投を防ぐため、最後に報告した時刻をお使いのブラウザ（localStorage）に保存することがあります。また、トップの「わたしの町」を出すため、この端末で開いた町・市区町村の名前を5か所まで同じ場所に保存します。これらはサーバーには送らず、トップの「見た町の記録を消す」ボタンかブラウザの設定で消せます。</li></ul>
<h3>2. 使い道</h3>
<p>火事の場所と状況を地域の人どうしで共有するための表示、同じ火事の報告のとりまとめ、連投・荒らしの防止、不適切な投稿への対応、件数の集計にだけ使います。</p>
<h3>3. 保存期間</h3>
<p>報告の明細は30日で削除します。火事ごとの件数と口コミは、削除依頼や通報による非表示の対象にならない限り残ります。</p>
<h3>4. 第三者への提供</h3>
<p>法令に基づく場合を除き、集めた情報を第三者に提供しません。本サイトはGitHub（ページの配信）とCloudflare（報告・口コミの受付）を利用しており、各社のサーバーにアクセスの記録が残ることがあります。</p>
<h3>5. 外部サービス・広告</h3>
<p>本サイトは{"" if ADS_CLIENT else "今後、"}第三者配信の広告サービス「Google AdSense」を利用{"しています" if ADS_CLIENT else "する予定です"}。Google などの第三者配信事業者は、Cookie を使って、利用者が本サイトや他のサイトに過去にアクセスした情報に基づいて広告を配信することがあります。Google が広告 Cookie を使うことで、Google やそのパートナーは本サイトや他のサイトへのアクセス情報に基づいて適切な広告を表示できます。利用者は <a href="https://adssettings.google.com/" rel="noopener" target="_blank">Google の広告設定</a> でパーソナライズ広告を無効にできます。また <a href="https://www.aboutads.info/choices/" rel="noopener" target="_blank">www.aboutads.info</a> で、第三者配信事業者の Cookie を無効にできます。詳しくは <a href="https://policies.google.com/technologies/ads?hl=ja" rel="noopener" target="_blank">Google の広告に関するポリシー</a> をご覧ください。{"あわせて、第三者配信の広告サービス「忍者AdMax」（株式会社サムライファクトリー）を利用しています。忍者AdMax も Cookie を使って広告を配信することがあります。" if ADS_PROVIDER == "admax" else ""}{"読み物の一部には、防災用品を紹介するアフィリエイト（成果報酬型の広告）のリンクがあり、「PR」と表示しています。リンクから商品が購入されると、本サイトに紹介料が入ることがあります。" if globals().get("AFF_ACTIVE") else ""}広告はページの区切りの間にだけ表示し、画面を覆うポップアップ型の広告は使いません。{"アクセス解析には Cloudflare Web Analytics を使っています。Cookie を使わず、個人を特定する情報は集めません。" if CF_BEACON else "アクセス解析は現在使っていません。"}</p>
<h3>6. 外部サイトへのリンク</h3>
<p>報道記事、消防本部の公開ページ、X・Yahoo!リアルタイム検索などへのリンクがあります。リンク先での情報の扱いは各サイトの方針によります。</p>
<p class="small muted">制定：2026年11月3日（2026年12月2日に運営者情報のページから分けました）</p></section>'''
    return _trust_page('privacy', 'プライバシーポリシー', f'{SITE_NAME}について', 'プライバシーポリシー',
                       f'{esc(SITE_NAME)}（以下「本サイト」）で集める情報と、その使い道です。', inner,
                       f'プライバシーポリシー｜{SITE_NAME}', f'{SITE_NAME}の目撃報告・口コミで集める情報、使い道、保存期間、広告・アクセス解析の Cookie について。')

def terms_page():
    inner = f'''<section class="section" aria-labelledby="tm"><h2 id="tm">ご利用のルール</h2>
<ol class="plain"><li><strong>情報の正確さ</strong>：目撃報告・口コミは利用者の投稿で、運営者が確認したものではありません。消防の出動情報・報道は各機関の公開情報から自動で取り出したもので、遅れや誤りがありえます。最新・正確な情報は各機関の発表をご確認ください。</li>
<li><strong>緊急時</strong>：本サイトは119番通報の代わりにはなりません。火や煙を見たら119番へ。現場には近づかないでください。</li>
<li><strong>投稿のルール</strong>：<a href="rules.html">投稿のルール</a>に反する投稿（個人や家の特定、誹謗中傷、原因や被害者についての憶測、宣伝など）はしないでください。運営者の判断で予告なく非表示・削除することがあります。</li>
<li><strong>投稿の扱い</strong>：投稿の著作権は投稿者に残ります。投稿者は、本サイトでの表示、共有用の要約（件数・場所）への利用、表示に必要な範囲での改変を、運営者に無償で許可するものとします。</li>
<li><strong>禁止事項</strong>：虚偽の報告、大量・自動の送信、サイトの運営を妨げる行為、法令や公序良俗に反する行為。</li>
<li><strong>免責</strong>：本サイトの情報を利用して生じた損害について、運営者は故意または重大な過失がある場合を除き責任を負いません。</li>
<li><strong>変更</strong>：本規約とプライバシーポリシーは、必要に応じて変更することがあります。変更後の内容は各ページに掲載した時点から有効とします。</li></ol>
<p class="small muted">制定：2026年11月3日（2026年12月2日に運営者情報のページから分けました）</p>
</section>'''
    return _trust_page('terms', '利用規約', f'{SITE_NAME}について', '利用規約',
                       f'{esc(SITE_NAME)}（以下「本サイト」）をご利用いただくときのルールです。', inner,
                       f'利用規約｜{SITE_NAME}', f'{SITE_NAME}の利用規約（情報の正確さ・緊急時・投稿の扱い・禁止事項・免責）。')

# 受付サーバーが読む消防本部の出動情報ページ（worker/src/official.js の一覧から）
_off = (ROOT / 'worker' / 'src' / 'official.js').read_text(encoding='utf-8')
OFFICIAL_SOURCES = list(dict.fromkeys((m.group(1), m.group(2).replace('${k}', 'kurume')) for m in re.finditer(r"name: '([^']+)', url: [`']([^`']+)[`']", _off)))
# 調査で見つけた全国のページ（worker/src/sources_auto.js）
_auto = ROOT / 'worker' / 'src' / 'sources_auto.js'
if _auto.exists():
    _aj = json.loads(_auto.read_text(encoding='utf-8').split('export const AUTO_SOURCES = ', 1)[1].rstrip().rstrip(';'))
    OFFICIAL_SOURCES = list(dict.fromkeys(OFFICIAL_SOURCES + [(x['name'], x['url']) for x in _aj]))
exec((SITE / 'nation.py').read_text(encoding='utf-8'))   # 全国版（都道府県・市区町村・町のページ、検索索引）
exec((SITE / 'guides.py').read_text(encoding='utf-8'))   # 読み物（ガイド記事）と案内ダイヤルの一覧
exec((SITE / 'quiz.py').read_text(encoding='utf-8'))   # 火事・防災クイズ（quiz.html）
exec((SITE / 'weekly.py').read_text(encoding='utf-8'))   # 週の火事まとめ（w-YYYY-MM-DD.html・weekly.html）
exec((SITE / 'mapview.py').read_text(encoding='utf-8'))   # 火事マップ（map.html）
exec((SITE / 'trend.py').read_text(encoding='utf-8'))   # 町ごとの火事の傾向（火事発生マップ・ロードマップ①）

# サイトマップの lastmod：ページの中身が実際に変わった日を記録する（data/raw/sitemap_lastmod.json）
# Google は lastmod が実際の更新日と一致しているサイトだけ信用するので、生成のたびに今日にはしない。
# 生成のたびに変わるだけの文字（説明文の「【11/7 10:58時点】」、「最終収集 0.4時間前」）は比べる前に取り除く
_VOLATILE = re.compile(r'【\d{1,2}/\d{1,2} \d{1,2}:\d{2}時点】|[\d.]+時間前|（\d{1,2}月\d{1,2}日 \d{1,2}:\d{2}(?:時点|取得)）|\d{1,2}月\d{1,2}日(?: \d{1,2}:\d{2})?時点')
# 比べるのは題名・説明文・本文（<main>）だけ。共通のメニューやフッター（「11月11日 10:20取得」など）が変わっても更新日は動かさない
# （2026-11-11：フッターの取得時刻のせいで、全ページの lastmod が毎日「今日」になっていた）
_SIG_PARTS = re.compile(r'<title>.*?</title>|<meta name="description"[^>]*>|<main.*?</main>', re.S)

# 報告欄の中身（生成の時点の報告・live_box）は、報告が出入りするたびに変わるだけなので比べない。
# 「読み込んでいます…」だけだった 11/28 までの署名と同じになるように、その文に置き換えてから比べる（2026-11-29）
_LIVE_SNAP_RE = re.compile(r'<!--live-->.*?<!--/live-->', re.S)
def page_lastmod(pages):
    import hashlib
    path = RAW / 'sitemap_lastmod.json'
    old = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    today = datetime.datetime.now(JST).date().isoformat()
    new = {}
    for fn, h in pages.items():
        sig = hashlib.sha1(_VOLATILE.sub('', _LIVE_SNAP_RE.sub(_LIVE_LOADING, ''.join(_SIG_PARTS.findall(h)) or h)).encode('utf-8')).hexdigest()[:12]
        prev = old.get(fn)
        new[fn] = prev if prev and prev[0] == sig else [sig, today]
    path.write_text(json.dumps(new, ensure_ascii=False, separators=(',', ':'), sort_keys=True), encoding='utf-8')
    return {fn: v[1] for fn, v in new.items()}

# 有事の速さ（docs/goals.md の D）：火事のページが最初に生成された時刻と、情報源の時刻（報道の配信・消防の発表）を残す。
# 値は [最初に生成した時刻(UTC), 情報源の時刻(UTC), 火事の日]。ファイルがない最初の回は、既存のページの生成時刻を「不明」（空）にする
# ファイル名が変わった火事（あとから町名がわかった・消防の発表のページが報道のページにまとまった）は、前のページの時刻を引き継ぐ。
# 前のページの値には4つ目（引き継ぎ先のファイル名）を足し、ops/metrics.py が同じ火事を2回数えないようにする（2026-11-16・実験 E005）
FIRST_SEEN_SRC_GAP_MIN = 6 * 60   # 情報源の時刻がこれより離れていれば、同じ市・同じ日でも別の火事として引き継がない
def _first_seen_inherit(seen, pages):
    def t(s): return datetime.datetime.fromisoformat(s.replace('Z', '+00:00'))
    since = (datetime.datetime.now(JST).date() - datetime.timedelta(days=30)).isoformat()
    n = 0
    for old in sorted(seen):
        v = seen[old]
        if old in pages or len(v) > 3 or not v[0] or not v[1] or v[2] < since: continue
        to = moved_target(old, pages)
        w = seen.get(to) if to else None
        if not w or not to.startswith('f-') or w[2] != v[2] or not w[1]: continue
        if abs((t(w[1]) - t(v[1])).total_seconds()) / 60 > FIRST_SEEN_SRC_GAP_MIN: continue
        if not w[0] or v[0] < w[0]: w[0] = v[0]
        seen[old] = v[:3] + [to]
        n += 1
    # 町名があとからわかると、市までのページ（…-x-日付）と町名つきのページの両方が残る。同じ市・同じ日・同じ情報源時刻なら同じ火事として、
    # 先にできたページの時刻だけを数える（あとからできたページに4つ目を足す）
    groups = {}
    for fn, v in seen.items():
        if fn.startswith('f-n-') and len(v) == 3 and v[0] and v[1] and v[2] >= since:
            pl = news_page_place(fn)   # 新しい形式 f-n-{7文字} も場所で組にする（2026-12-07・PR #109 の検証役の指摘）
            groups.setdefault(((pl[0], pl[1]) if pl else fn, v[1], v[2]), []).append(fn)
    for fns in groups.values():
        fns.sort(key=lambda f: (seen[f][0], f))
        for later in fns[1:]:
            seen[later] = seen[later][:3] + [fns[0]]
            n += 1
    return n

def fire_first_seen(pages):
    path = RAW / 'fire_first_seen.json'
    boot = not path.exists()
    seen = {} if boot else json.loads(path.read_text(encoding='utf-8'))
    now = '' if boot else datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
    for r in RECORDS:
        fn = fire_href(r['fid'])
        if fn in seen or fn not in pages: continue
        ts = [t for t in ((r['x'] or {}).get('first'), (r.get('official') or {}).get('at')) if t]
        seen[fn] = [now, (min(ts)[:16] + 'Z') if ts else '', r['day']]
    n = _first_seen_inherit(seen, pages)
    if n: print(f'掲載時刻の引き継ぎ：{n}件')
    limit = (datetime.datetime.now(JST).date() - datetime.timedelta(days=120)).isoformat()
    seen = {k: v for k, v in seen.items() if v[2] >= limit}
    path.write_text(json.dumps(seen, ensure_ascii=False, separators=(',', ':'), sort_keys=True), encoding='utf-8')

# 消えたページの引っ越し先（Search Console の「見つかりませんでした（404）」対策）
# 報道の火事のページ（f-…）は、あとから町名がわかる・同じ火事の記事がまとまるなどで ID が変わり、前の URL が消える。
# 町のページ（m-…）も記録がなくなると消える。一度公開した URL は data/raw/moved_pages.json に残し、
# 同じ市区町村・同じ日の火事のページ（なければ町・市区町村のページ）へ自動で移る小さなページを置く（サイトマップには載せない）
# 報道の火事のページの場所 (都道府県, 市区町村, 町名, 日付)。町名なしは ''、わからないときは None。
# 今までの形式 f-n-{都道府県}-{市区町村}-{町名|x}-{日付}.html はファイル名から、新しい形式 f-n-{英小文字＋数字7文字}.html は
# 記録（news_archive.json・nation.py の ARCHIVE）から引く（2026-12-07・seo/decisions.md の改修 B の PR2）
_NEWS_PLACE = {}
# E036 で記録から消えた報道の火事（2026-12-07〜16・ops/lost_news.py --write）。id → [都道府県, 市区町村, 町名, 日付]。
# 移動ページだけを作る。移動先は同じ日・同じ町の報道のページか、市区町村・都道府県のページ（同じ市の別の火事へは送らない・seo/decisions.md 2026-12-18）
_lp = RAW / 'lost_news.json'
LOST_NEWS = json.loads(_lp.read_text(encoding='utf-8')).get('fires', {}) if _lp.exists() else {}
def news_page_place(fn):
    if fn in _NEWS_PLACE: return _NEWS_PLACE[fn]
    out = None
    stem = fn[:-5] if fn.endswith('.html') else fn
    if stem.startswith('f-n-'):
        nid = stem[4:]
        if re.fullmatch(r'[0-9a-z]{7}', nid):
            v = ARCHIVE.get(nid) or LOST_NEWS.get(nid)
            x = NEWS_BY_ID.get(nid)
            if v: out = (v[0], v[1], v[2] or '', v[3])
            elif x: out = (x.get('pref') or '東京都', x.get('city') or x.get('ward'), x.get('town') or '', x['first'][:10])
        else:
            parts = nid.split('-')
            if len(parts) >= 6:
                t = '-'.join(parts[2:-3])
                out = (parts[0], parts[1], '' if t == 'x' else t, '-'.join(parts[-3:]))
            elif len(parts) >= 4:
                out = (parts[0], parts[1], None, parts[-1])
    _NEWS_PLACE[fn] = out
    return out

def _news_pages_on(pages, p, c, day):
    return [f for f in pages if f.startswith('f-n-') and (q := news_page_place(f)) and q[0] == p and q[1] == c and q[3] == day]

def moved_target(fn, pages):
    stem = fn[:-5]
    if stem.startswith('f-n-') and stem[4:] in LOST_NEWS:   # 記録から消えた火事：同じ町のときだけ同じ日の報道のページへ
        p, c, t, day = (list(LOST_NEWS[stem[4:]]) + [''] * 4)[:4]
        same = [f for f in _news_pages_on(pages, p, c, day) if t and news_page_place(f)[2] == t]
        for cand in sorted(same)[:1] + [city_file(p, c), pref_file(p)]:
            if cand in pages: return cand
        return None
    if stem.startswith('f-n-'):
        oid = NEWS_ABSORBED.get(stem[4:])   # 消防の発表のページに添えた報道（nation.py・改修 B の PR3）は、その発表のページへ
        if oid and f'f-{oid}.html' in pages: return f'f-{oid}.html'
        pl = news_page_place(fn)
        if pl:
            p, c, t, day = pl
            same = _news_pages_on(pages, p, c, day)
            best = [f for f in same if t is not None and news_page_place(f)[2] == t] or same
            if best: return sorted(best)[0]
            cf = city_file(p, c)
            if cf in pages: return cf
            if pref_file(p) in pages: return pref_file(p)
    if stem.startswith('f-o-'):   # 消防の発表のページ：あとから同じ火事の報道が来ると、報道のページにまとまる
        v = OFFICIAL.get(stem[2:])
        if v:
            p, c, t, day = (list(v) + [''] * 4)[:4]
            # ほかの都道府県の発表（outside.py）は、同じ日・同じ市の報道（別の火事）へ送らない（SEO 担当 2026-12-29）
            same = [] if in_other_pref(p, t) else _news_pages_on(pages, p, c, day)
            t = norm_town(p, c, t)
            best = [f for f in same if t and news_page_place(f)[2] == t] or same
            if best: return sorted(best)[0]
            for cand in (city_file(p, c), pref_file(p)):
                if cand in pages: return cand
    if stem.startswith('m-'):
        parts = stem[2:].split('-', 2)
        if len(parts) == 3:
            p, c, t = parts
            for cand in (town_href(p, c, t), city_file(p, c), pref_file(p)):
                if cand.split('?')[0] in pages or cand.startswith('town.html'): return cand
    return None   # 移動先が見つからない：移動ページは作らない（404）

def moved_pages(pages):
    """SEO 担当の決定（2026-11-11）：noindex は付けない（0秒の meta refresh は恒久的な移動として扱われ、noindex と食い違う）。
    移動先が見つからないもの（トップに送るしかないもの）は移動ページを作らず 404 のままにする（ソフト404を避ける）。記録から1年で消す"""
    path = RAW / 'moved_pages.json'
    today = datetime.datetime.now(JST).date().isoformat()
    moved = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    if isinstance(moved, list): moved = {fn: today for fn in moved}   # 前の形式（ファイル名の一覧）
    old = RAW / 'sitemap_lastmod.json'
    if old.exists():
        for fn in json.loads(old.read_text(encoding='utf-8')):
            if fn.startswith(('f-', 'm-')): moved.setdefault(fn, today)
    for aid in NEWS_ABSORBED: moved.setdefault(f'f-n-{aid}.html', today)
    for aid in LOST_NEWS: moved.setdefault(f'f-n-{aid}.html', today)   # E036 で記録から消えた火事（seo/decisions.md 2026-12-18）   # 発表のページに添えた報道の URL も移動ページにする（改修 B の PR3）
    limit = (datetime.datetime.now(JST).date() - datetime.timedelta(days=365)).isoformat()
    moved = {fn: d for fn, d in moved.items() if fn not in pages and d >= limit}
    path.write_text(json.dumps(dict(sorted(moved.items())), ensure_ascii=False, indent=0), encoding='utf-8')
    n = 0
    for fn in moved:
        to = moved_target(fn, pages)
        if not to: continue
        to = esc(to)
        (DIST / fn).write_text(f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><title>ページが移動しました｜{SITE_NAME}</title>'
            f'<link rel="canonical" href="{SITE_URL}/{to}"><meta http-equiv="refresh" content="0;url={to}">'
            f'</head><body><p>このページは移動しました。<a href="{to}">移動先のページ</a>をご覧ください。</p></body></html>', encoding='utf-8')
        n += 1
    return n

def live_pages(pages, days=3):
    """受付サーバーの /api/live が読む、直近の火事とそのページの対応（改修 B の PR4・seo/decisions.md 2026-12-06）。
    official … 受付サーバーの火事の id → ページのファイル名（発表のページ f-o- か、まとまった先の報道のページ f-n-）
    news …… 消防の発表がまだない報道の火事（自殺などに関わる記事は出さない）
    この回に中身のあるページとして出したものだけを載せる（移動ページ・まだないページは載せない。受付サーバーは urlReady: false にする）"""
    since = (datetime.datetime.now(JST).date() - datetime.timedelta(days=days)).isoformat()
    official = {}
    for oid, fid in OFFICIAL_PAGE.items():
        if oid.startswith('o-b-') or not oid.startswith('o-'): continue   # さかのぼって取り込んだ分は受付サーバーの火事ではない
        v = OFFICIAL.get(oid) or []
        if len(v) < 4 or (v[3] or '') < since: continue
        href = fire_href(fid)
        if href in pages: official[oid[2:]] = href
    news = []
    for r in RECORDS:
        x = r.get('x')
        if not x or not r['fid'].startswith('n-') or r.get('official') or x.get('sensitive') or (r['day'] or '') < since: continue
        href = fire_href(r['fid'])
        if href not in pages: continue
        news.append({'id': r['fid'], 'pref': r['pref'], 'city': r['city'], 'town': r['town'] or '', 'first': x.get('first') or r['day'],
                     'last': x.get('last') or x.get('first') or r['day'], 'building': x.get('building') or '', 'sources': len(x.get('sources') or []), 'url': href})
    news.sort(key=lambda n: n['last'], reverse=True)
    return {'generatedAt': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'site': SITE_URL, 'official': official, 'news': news}

def not_found_page():
    """GitHub Pages が、ないページのかわりに出すページ（404.html）"""
    body = '''<div class="wrap"><section class="hero"><h1>ページが見つかりません</h1>
<p class="lead">お探しのページは、移動したか、なくなった可能性があります。火事の情報は、下のページから探せます。</p></section>
<section class="section"><ul class="plain">
<li><a href="index.html"><b>トップ（町名で検索・いまの火事）</b></a></li>
<li><a href="map.html">火事マップ（全国）</a></li>
<li><a href="index.html#regions">地域から探す（都道府県・市区町村・町）</a></li>
<li><a href="guide.html">火事の調べ方・備え</a></li>
</ul></section></div>'''
    h = page('404', f'ページが見つかりません｜{SITE_NAME}', 'お探しのページは見つかりませんでした。町名の検索や火事マップから、火事の情報を探せます。', body)
    return h.replace('<title>', '<meta name="robots" content="noindex">\n<title>', 1)

# サイトマップの型（SEO 担当の決定 2026-11-11）。sitemap-main は トップ・読み物・地図・一覧・23区の区ページなど
SITEMAP_KINDS = ('main', 'dial', 'pref', 'city', 'town', 'fire')
def sitemap_kind(fn):
    if fn.startswith('f-'): return 'fire'
    if fn.startswith('m-'): return 'town'
    if fn.startswith('c-'): return 'city'
    if fn.startswith('p-'): return 'pref'
    if fn.startswith('dial-') and fn != 'dial-list.html': return 'dial'
    return 'main'

def thin_pages(old_day):
    """クロールが少ない間、サイトマップから外すページ（ページは残す。noindex なし。新しい火事が入れば自動で戻る）
    (1) 火事の記録も案内ダイヤルもない市区町村 (2) 23区以外の町で、記録が1件だけで90日より古いもの (3) 23区の町で、町単位の記録がないもの
    ※ 近所の人の報告・口コミは受付サーバーにあり生成時には見えないので、条件に使っていない"""
    by_city, by_town = {}, {}
    for r in RECORDS:
        p, c, t = r['pref'], r['city'], r['town']
        for cc in {c, WARD_PARENT.get((p, c))} - {None}: by_city[(p, cc)] = by_city.get((p, cc), 0) + 1
        if t: by_town.setdefault((p, c, t), []).append(r['day'])
    out = set()
    for p, lst in AREAS_RAW['prefs'].items():
        for c, _ in lst:
            if is23(p, c): continue
            par = WARD_PARENT.get((p, c))
            if not by_city.get((p, c)) and not (DIAL.get(f'{p}|{c}') or (par and DIAL.get(f'{p}|{par}'))): out.add(city_file(p, c))
    for p, lst in PARENTS.items():
        for name, _ in lst:
            if not by_city.get((p, name)) and not DIAL.get(f'{p}|{name}'): out.add(city_file(p, name))
    for p, c, t in STATIC_TOWNS:
        days = by_town.get((p, c, t), [])
        if len(days) <= 1 and (not days or days[0] < old_day): out.add(static_town_file(p, c, t))
    for t in TOWN_LIST:
        if not by_town.get(('東京都', t['ward'], t['base'])): out.add(t['file'])
    return out

# AdSense の再申請まで、Google に見せるページを絞る（2026-12-08・運営者の判断。docs/adsense-remediation.md の P0-1）。
# 自動で作る火事のページ（f-）・町のページ（m-）は、ほとんどが定型文と出典のリンクで、数千ページあると
# サイト全体が「有用性の低いコンテンツ」に見える。2026-12-07 時点でサイトマップの 5,681件のうち Google の登録は1件だけ。
# 見せるのは、トップ・読み物・一覧・信頼性のページ・週のまとめ・都道府県・案内ダイヤル・23区の区ページと、
# 記録が REVIEW_CITY_MIN 件以上ある市区町村ページ（合わせて約300）。ページは消さず、利用者は今までどおり見られる（noindex, follow）。
# 戻すときは REVIEW_HOLD を False にする（AdSense の承認のあと、火事のページの index の条件を決め直してから）
REVIEW_HOLD = True
REVIEW_CITY_MIN = 10
def review_hold(pages):
    if not REVIEW_HOLD: return set()
    n = {}
    for r in RECORDS:
        for cc in {r['city'], WARD_PARENT.get((r['pref'], r['city']))} - {None}:
            n[(r['pref'], cc)] = n.get((r['pref'], cc), 0) + 1
    city_of = {city_file(p, c): (p, c) for p, lst in AREAS_RAW['prefs'].items() for c, _ in lst if not is23(p, c)}
    city_of.update({city_file(p, name): (p, name) for p, lst in PARENTS.items() for name, _ in lst})
    out = set()
    for fn in pages:
        if fn.startswith(('f-', 'm-')): out.add(fn)
        elif fn.startswith('c-') and n.get(city_of.get(fn), 0) < REVIEW_CITY_MIN: out.add(fn)
    return out

def build(report=None):
    # og/（OGP画像）は og.js が作るので残す
    if DIST.exists():
        for p in DIST.iterdir():
            if p.name in ('og',): continue
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    (DIST / 'assets').mkdir(parents=True, exist_ok=True)
    (DIST / 'data').mkdir(exist_ok=True)
    for f in ('site.css', 'site.js', 'map.js', 'trend.js'):
        shutil.copy(SITE / 'assets' / f, DIST / 'assets' / f)
    shutil.copytree(SITE / 'assets' / 'vendor', DIST / 'assets' / 'vendor', dirs_exist_ok=True)   # Leaflet 1.9.4（BSD-2-Clause）。火事マップで使う
    if (SITE / 'assets' / 'img').is_dir():   # 読み物の写真・イラスト（写真AC・イラストAC）
        shutil.copytree(SITE / 'assets' / 'img', DIST / 'assets' / 'img', dirs_exist_ok=True)
    sizes = build_search_index(DIST)
    (DIST / 'assets' / 'areas.js').write_text(areas_js(sizes), encoding='utf-8')
    town_files(DIST)
    pages = {'index.html': index_page(), 'ranking.html': ranking_page(), 'towns.html': towns_page(),
             'dial.html': dial_page(), 'about.html': about_page(report), 'fire.html': fire_page(), 'rules.html': rules_page(), 'policy.html': policy_page(),
             'editorial.html': editorial_page(), 'contact.html': contact_page(), 'privacy.html': privacy_page(), 'terms.html': terms_page()}
    for w in wards: pages[w['slug'] + '.html'] = ward_page(w)
    for t in TOWN_LIST: pages[t['file']] = machi_page(t)
    pages.update(national_pages())
    pages.update(guide_pages())
    pages['index.html'] = pages['index.html'].replace('<!--GUIDE_CARDS-->', GUIDE_CARDS_HTML, 1)   # トップに新しい読み物のカード（guides.py）
    pages.update(quiz_pages())
    pages.update(weekly_pages())
    pages['404.html'] = not_found_page()
    pages['map.html'], mapdata = map_page()
    pages[TREND_METHOD] = trend_method_page()
    (DIST / 'data' / 'map.js').write_text('window.KAJI_MAP = ' + json.dumps(mapdata, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')   # ファイルのままでも読めるよう script で
    geo_files(DIST)
    trend_files(DIST)   # 火事のページの「この場所の火事の記録」欄（2026-12-02）
    (DIST / 'data' / 'risk.js').write_text(risk_js(), encoding='utf-8')   # 火事のページの「今日の火事に関わる気象」欄（2026-12-02）
    for fn, h in pages.items(): (DIST / fn).write_text(h, encoding='utf-8')
    (ROOT / 'ops' / 'x_drafts').mkdir(parents=True, exist_ok=True)
    (ROOT / 'ops' / 'x_drafts' / 'latest.md').write_text(x_drafts_md(), encoding='utf-8')   # X 用の投稿文（E014。daily が保存する）
    (ROOT / 'ops' / 'social').mkdir(parents=True, exist_ok=True)   # X 以外の SNS への投稿キュー（docs/growth.md の C1。daily が保存する）
    _sq = social_queue()
    (ROOT / 'ops' / 'social' / 'queue.json').write_text(json.dumps(_sq, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    (ROOT / 'ops' / 'social' / 'drafts.md').write_text(social_drafts_md(_sq), encoding='utf-8')
    write_weekly_social(ROOT)   # 週のまとめの SNS 用素材（G8。画像は weekly_social.js。daily が保存する）
    # 公開データ（誰でも検証できるように）
    public = {'fetchedAt': tfd['fetchedAt'], 'source': tfd_file, 'population_source': pop['url'], 'daily': daily,
              'news': {'collectedAt': news['collectedAt'], 'incidents': [{k: x[k] for k in ('id', 'ward', 'town', 'chome', 'building', 'injured', 'dead', 'first', 'sources')} for x in news['incidents']]},
              'wards': [{k: w[k] for k in ('slug', 'name', 'code', 'ytd', 'prev', 'complete', 'per100k', 'pop', 'households', 'density')}
                        | {'stations': [s['slug'] for s in w['stations']]} for w in wards],
              'stations': [{k: s[k] for k in ('slug', 'name', 'ward', 'url', 'status', 'ytd', 'prev', 'annual', 'when', 'src', 'warn')}
                           | {'towns': s['towns']} for s in stations.values()]}
    (DIST / 'data' / 'news.js').write_text(news_js(), encoding='utf-8')
    (DIST / 'data' / 'kaji23.json').write_text(json.dumps(public, ensure_ascii=False, indent=1), encoding='utf-8')
    # 内部用（OG画像・検査で使う）
    (DIST / 'data' / '_guides.json').write_text(json.dumps(GUIDE_OG, ensure_ascii=False), encoding='utf-8')   # 読み物の OG 画像用（og.js）
    (DIST / 'data' / '_fires_og.json').write_text(json.dumps(FIRE_OG, ensure_ascii=False), encoding='utf-8')   # 直近の火事のページの OG 画像用（og.js）
    (DIST / 'data' / '_model.json').write_text(json.dumps({'wards': [{k: v for k, v in w.items() if k != 'stations'} | {'stations': [s['slug'] for s in w['stations']]} for w in wards],
                                                            'stations': stations, 'daily': daily, 'n_ranked': n_ranked, 'news': news,
                                                            'towns': [{k: t[k] for k in ('ward', 'base', 'file', 'stations')} for t in TOWN_LIST]}, ensure_ascii=False, default=str), encoding='utf-8')
    # 検索エンジン向け: サイトマップと robots.txt（独自ドメインに移すと robots.txt がドメインの直下に置かれて有効になる）
    skip = {'fire.html', 'town.html', '404.html'}   # 中身が URL のパラメータで変わるページは載せない
    n_moved = moved_pages(pages)   # page_lastmod が前回のページ一覧を上書きする前に呼ぶ
    (DIST / 'data' / 'live_pages.json').write_text(json.dumps(live_pages(pages), ensure_ascii=False, separators=(',', ':')), encoding='utf-8')   # 受付サーバーの /api/live 用（改修 B の PR4）
    lastmod = page_lastmod({fn: h for fn, h in pages.items() if fn not in skip})
    fire_first_seen(pages)
    # 90日より前の火事のページは定型文が中心なので、サイトマップからは外す（ページは残し、町・市区町村のページからたどれる）。
    # 新しいサイトのうちは、Google に先に見てほしいページへ巡回を寄せる（SEO 担当の決定 2026-11-11）
    old_day = (datetime.datetime.now(JST).date() - datetime.timedelta(days=90)).isoformat()
    old_fire = {fire_href(r['fid']) for r in RECORDS if r['day'] < old_day}
    thin = thin_pages(old_day)
    hold = review_hold(pages)   # AdSense の再申請まで Google に見せないページ（review_hold）。trend_check には渡さない（データの薄さの判定とは別）
    (DIST / 'data' / '_sitemap_skip.json').write_text(json.dumps(sorted(old_fire | thin | hold), ensure_ascii=False), encoding='utf-8')
    skip_sm = skip | old_fire | thin | hold
    # 町ごとの火事の傾向（site/trend.py）：色分けした町の町ページが noindex でないこと・件数の合計が合うことを確かめる（合わなければ生成を止める）
    _terr = trend_check(old_fire | thin)
    if _terr:
        raise SystemExit('町ごとの火事の傾向の検査に失敗しました:\n' + '\n'.join(_terr[:30]))
    # 件数の表示とリンク先の一覧が合っていること（AdSense の対応 P0-5・docs/adsense-remediation.md）。合わなければ生成を止める
    _cerr = count_check(pages)
    if _cerr:
        raise SystemExit('件数の表示とリンク先の「火事の記録」が合いません:\n' + '\n'.join(_cerr[:30]))
    (DIST / 'data' / '_trend_summary.json').write_text(json.dumps(trend_summary(), ensure_ascii=False), encoding='utf-8')
    # サイトマップから外したページ（定型文が中心）には noindex を付ける（2026-11-18・実験 E009）。
    # Google はサイト全体の品質の見え方でクロールの量を決め、低いとサイトマップをしばらく読まない（Mueller 氏 2026-10-01、seo/knowledge.md 12章）。
    # 公開中の約9,600ページのうち約5,300ページが定型文中心で、ここが品質の見え方を下げている見立て。ページと内部リンクは残す（follow）。
    # 新しい火事・報告が入れば thin から外れ、noindex も自動で外れる
    n_noindex = 0
    for fn in sorted((old_fire | thin | hold) & set(pages)):
        h = pages[fn]
        if '<meta name="robots" content="max-image-preview:large">' not in h: continue
        (DIST / fn).write_text(h.replace('<meta name="robots" content="max-image-preview:large">', '<meta name="robots" content="noindex, follow">', 1), encoding='utf-8')
        n_noindex += 1
    (DIST / 'data' / '_noindex_count.json').write_text(json.dumps({'noindex': n_noindex, 'hold': len(hold & set(pages)), 'pages': len(pages)}), encoding='utf-8')
    urls = [(fn, (f'{SITE_URL}/' if fn == 'index.html' else f'{SITE_URL}/{quote(fn)}'), lastmod[fn]) for fn in sorted(pages) if fn not in skip_sm]
    # 型ごとにファイルを分け、Search Console の「特定のサイトマップ」で型ごとの登録率を見られるようにする（SEO 担当の決定 2026-11-11）。
    # 1ファイル5万件までの決まりがあるので、4万件を超えた型だけ -2 … と分ける。索引（sitemap.xml）の URL は変えない
    # priority・changefreq は Google が使わないので書かない。lastmod は「中身が実際に変わった日」（page_lastmod）
    CH = 40000
    groups = {k: [] for k in SITEMAP_KINDS}
    for fn, u, d in urls: groups[sitemap_kind(fn)].append((u, d))
    files = []
    for k, lst in groups.items():
        if not lst:
            # URL が0件の型（REVIEW_HOLD の間の fire・town）も、空のファイルを置く。Search Console に送信済みなので 404 にしない（SEO 担当 2026-12-08）。
            # 索引（sitemap.xml）と robots.txt には載せない
            (DIST / f'sitemap-{k}.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n</urlset>\n', encoding='utf-8')
            continue
        for i in range(0, len(lst), CH):
            name = f'sitemap-{k}.xml' if i == 0 else f'sitemap-{k}-{i // CH + 1}.xml'
            part = lst[i:i + CH]
            (DIST / name).write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + ''.join(f'<url><loc>{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in part) + '</urlset>\n', encoding='utf-8')
            files.append((name, max(d for _, d in part)))
    (DIST / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + ''.join(f'<sitemap><loc>{SITE_URL}/{n}</loc><lastmod>{d}</lastmod></sitemap>\n' for n, d in files) + '</sitemapindex>\n', encoding='utf-8')
    # IndexNow（公開のあと daily.yml が送る）：今日中身が変わった URL
    today = datetime.datetime.now(JST).date().isoformat()
    (DIST / 'data' / '_changed_today.json').write_text(json.dumps([u for _, u, d in urls if d == today], ensure_ascii=False), encoding='utf-8')
    # Web プッシュ通知: サービスワーカー（サイトの直下に置く）と、ホーム画面に追加するための manifest・アイコン
    (DIST / 'sw.js').write_text(SW_JS, encoding='utf-8')
    (DIST / 'manifest.webmanifest').write_text(json.dumps({'name': SITE_NAME + '｜近くの火事を町名で', 'short_name': SITE_NAME, 'start_url': '/', 'scope': '/', 'display': 'standalone',
        'background_color': '#ffffff', 'theme_color': '#c2341b', 'lang': 'ja',
        'icons': [{'src': '/icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': '/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any maskable'}]}, ensure_ascii=False), encoding='utf-8')
    make_icons(DIST)
    # IndexNow（Bing など）の確認用の鍵ファイル
    _ik = (SITE / 'indexnow_key.txt').read_text().strip()
    (DIST / f'{_ik}.txt').write_text(_ik, encoding='utf-8')
    # 索引に加えて、型ごとのサイトマップも1本ずつ書く。Google が索引を読んでも子を読みに来ないため（実験 E006・2026-11-17）。
    # robots.txt のサイトマップの行は何本でも書け、索引と個別の両方を知らせてよい（seo/knowledge.md の11章）
    (DIST / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /data/_model.json\nDisallow: /data/_guides.json\nDisallow: /data/_fires_og.json\nSitemap: {SITE_URL}/sitemap.xml\n'
        + ''.join(f'Sitemap: {SITE_URL}/{n}\n' for n, _ in files) + f'Sitemap: {SITE_URL}/feed.xml\n', encoding='utf-8')
    # Atom フィード（新しい火事だけの短いサイトマップ。docs/growth.md の C8・seo/decisions.md 2026-11-25）。
    # 中身（entry の id と updated）が前の回から変わったときだけ websub/ping.txt を書き、daily.yml の公開後のジョブがハブに知らせる
    _listed = {fn for fn, _, _ in urls}
    _titles = {fn: html.unescape(m.group(1)) for fn in _listed if fn.startswith('f-') for m in [re.search(r'<title>(.*?)</title>', pages[fn])] if m}
    _entries = feed_entries(_listed, _titles)
    (DIST / 'feed.xml').write_text(feed_xml(_entries), encoding='utf-8')
    _sig = sorted(f"{e['id']} {e['updated']}" for e in _entries)
    _sp = ROOT / 'data' / 'raw' / 'feed_sig.json'
    _old = json.loads(_sp.read_text(encoding='utf-8')) if _sp.exists() else None
    if _old != _sig:
        _sp.write_text(json.dumps(_sig, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
        (ROOT / 'websub').mkdir(exist_ok=True)
        (ROOT / 'websub' / 'ping.txt').write_text(f'{SITE_URL}/feed.xml\n', encoding='utf-8')
    (DIST / '.nojekyll').write_text('', encoding='utf-8')
    if ADS_CLIENT:
        (DIST / 'ads.txt').write_text(f"google.com, {ADS_CLIENT.replace('ca-pub-', 'pub-')}, DIRECT, f08c47fec0942fa0\n", encoding='utf-8')
    _host = SITE_URL.split('://', 1)[-1].split('/')[0]
    if '/' not in SITE_URL.split('://', 1)[-1] and not _host.endswith('github.io'):
        (DIST / 'CNAME').write_text(_host + '\n', encoding='utf-8')  # GitHub Pages の独自ドメイン
    return sorted(pages)

if __name__ == '__main__':
    rp = DIST.parent / 'verify' / 'report.json'
    report = json.load(open(rp, encoding='utf-8')) if rp.exists() else None
    files = build(report)
    print(f'built {len(files)} pages →', DIST)
