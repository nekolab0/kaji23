#!/usr/bin/env python3
"""自動改善の数字をまとめる（docs/goals.md・docs/autopilot.md）。

読むもの：seo/gsc/api/（Search Console）、data/raw/（火事の記録・掲載時刻）、verify/report.json（検査）、
          ops/analytics/latest.json（Cloudflare Web Analytics。なければ回遊は「不明」）
書くもの：ops/metrics/latest.json・latest.md（今日の数字と今の段階）、ops/metrics/history.csv（1日1行）
"""
import csv, datetime, json, os, re, statistics, sys, urllib.request
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'ops' / 'metrics'
JST = datetime.timezone(datetime.timedelta(hours=9))
today = datetime.datetime.now(JST).date()


def load(p, default=None):
    p = ROOT / p
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except Exception:
        return default


def days_back(n, end=None):
    end = end or today - datetime.timedelta(days=1)   # 今日は途中なので含めない
    return [(end - datetime.timedelta(days=i)).isoformat() for i in range(n)]


m = {'date': today.isoformat()}

# ---- 1. インデックス（URL 検査の要約。調べ終わった URL のうち登録済みの数）
meta = load('seo/gsc/api/meta.json', {})
cov = meta.get('coverage') or {}
m['indexed'] = sum(v for k, v in cov.items() if '登録されました' in k or ('登録済み' in k and '未登録' not in k))
m['inspected'] = meta.get('inspectedUrls')
m['sitemap_urls'] = meta.get('sitemapUrls')
m['gsc_fetched_at'] = meta.get('fetchedAt')

# ---- 1b. 型ごとの登録（どの型が詰まっているかを見る。型はサイトマップの分け方と同じ）
import urllib.parse
KINDS = [('main', 'トップ・読み物・一覧'), ('dial', '案内ダイヤル'), ('pref', '都道府県'), ('city', '市区町村'), ('town', '町'), ('fire', '火事')]
def kind_of(u):
    n = urllib.parse.unquote(u.rsplit('/', 1)[-1])
    if n.startswith('f-'): return 'fire'
    if n.startswith('m-'): return 'town'
    if n.startswith('c-'): return 'city'
    if n.startswith('p-'): return 'pref'
    if n.startswith('dial-') and n != 'dial-list.html': return 'dial'
    return 'main'
def is_indexed(state):
    return '登録されました' in state or ('登録済み' in state and '未登録' not in state)
by_kind = {k: {'sitemap': (meta.get('sitemapUrlsByKind') or {}).get(k), 'inspected': 0, 'indexed': 0, 'crawled': 0, 'known': 0} for k, _ in KINDS}
p = ROOT / 'seo/gsc/api/inspection.csv'
if p.exists():
    for r in csv.DictReader(p.open(encoding='utf-8')):
        b = by_kind[kind_of(r['url'])]
        st = r.get('coverageState') or ''
        b['inspected'] += 1
        b['indexed'] += is_indexed(st)
        b['crawled'] += bool(r.get('lastCrawlTime'))           # Google が1回でも読みに来た
        b['known'] += bool(st) and '認識されていません' not in st   # 登録・検出・クロール済みなど、Google が URL を知っている
m['index_by_kind'] = by_kind
# 型ごとのサイトマップを Google が読んだか（索引の子。まだ取れていなければ None）
kids = None
for x in meta.get('submittedSitemaps') or []:
    if x.get('children') is not None:
        kids = {re.sub(r'^.*/sitemap-|\.xml$', '', c.get('path') or ''): (c.get('lastDownloaded') or '')[:10] for c in x['children']}
m['sitemap_children_downloaded'] = kids
# 索引（sitemap.xml）そのものを Google が読んだ日（子の記録が空でも、索引は読まれていることがある）
idx = [x for x in meta.get('submittedSitemaps') or [] if (x.get('path') or '').endswith('/sitemap.xml')]
m['sitemap_index_downloaded'] = ((idx[0].get('lastDownloaded') or '')[:10] or None) if idx else None
m['sitemap_index_submitted_urls'] = idx[0].get('submittedUrls') if idx else None

# ---- 2. 検索流入（Search Console は2日ほど遅れる。データのある直近7日）
rows = []
p = ROOT / 'seo/gsc/api/by_date.csv'
if p.exists():
    rows = sorted(csv.DictReader(p.open(encoding='utf-8')), key=lambda r: r['date'])
last7 = rows[-7:]
m['clicks_7d'] = sum(int(r['clicks']) for r in last7)
m['impressions_7d'] = sum(int(r['impressions']) for r in last7)
m['clicks_per_day_7d'] = round(m['clicks_7d'] / 7, 1)
m['gsc_last_day'] = rows[-1]['date'] if rows else None

# ---- 3. 回遊（Cloudflare Web Analytics）
an = load('ops/analytics/latest.json')
if an and an.get('visits_7d'):
    m['pageviews_7d'] = an['pageviews_7d']
    m['visits_7d'] = an['visits_7d']
    m['pages_per_visit_7d'] = round(an['pageviews_7d'] / an['visits_7d'], 2)
else:
    m['pageviews_7d'] = m['visits_7d'] = m['pages_per_visit_7d'] = None

m['rpm'] = None   # AdSense の数字はまだ取っていない

# ---- 3b. 配信先ごとの来訪（docs/growth.md の C5）：utm つきのリンクから来た回数（受付サーバーの share_clicks）と、参照元のホスト（Web Analytics）
SOCIAL_SRC = ['x', 'bsky', 'misskey', 'mastodon', 'threads', 'instagram', 'facebook', 'tiktok', 'youtube', 'note', 'hatena']
# 参照元のホストは「そのドメインか、そのサブドメイン」で数える（go.bsky.app・www.threads.com・kajisoku.hatenadiary.jp・www.facebook.com などの漏れを防ぐ。2026-12-01・ops/refhosts.py）
sys.path.insert(1, str(ROOT / 'site'))
from outside import unusable   # 使わない発表（火事ではない取り込み・ほかの都道府県の発表）。下の D・掲載件数・読み誤りの疑いで使う
from refhosts import REF_DOMAINS as REF_HOSTS, ref_counts
import workerhealth
from pagesrc import summarize as summarize_pagesrc, line as pagesrc_line, audience, audience_line, visit_drops, drops_line
AI_HOSTS = ['chatgpt.com', 'chat.openai.com', 'perplexity.ai', 'www.perplexity.ai', 'gemini.google.com', 'copilot.microsoft.com', 'claude.ai', 'search.brave.com']
def social_clicks():
    try:
        url = (os.environ.get('WORKER_URL') or 'https://api.kajisoku.jp').rstrip('/') + '/api/share-clicks?days=7'
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'kaji23-metrics'}), timeout=20) as r:
            return json.load(r)
    except Exception:
        return None
sc = social_clicks()
# Threads のトークンの残り日数（受付サーバーの /api/social/status。値は返さない。backlog G5）
def social_status():
    try:
        url = (os.environ.get('WORKER_URL') or 'https://api.kajisoku.jp').rstrip('/') + '/api/social/status?days=1'
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'kaji23-metrics'}), timeout=20) as r:
            return json.load(r)
    except Exception:
        return None
_ss_social = social_status()
_tt = (_ss_social or {}).get('threadsToken') if _ss_social else None
m['threads_token_days_left'] = _tt.get('daysLeft') if _tt else None
m['threads_token_expires'] = _tt.get('expires') if _tt else None
m['threads_token_source'] = _tt.get('source') if _tt else None
m['social_status_ok'] = _ss_social is not None
# Web プッシュ通知の登録の数（受付サーバーの /api/push/stats。場所は返さない。2026-12-08・E029）
def push_stats():
    try:
        url = (os.environ.get('WORKER_URL') or 'https://api.kajisoku.jp').rstrip('/') + '/api/push/stats'
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'kaji23-metrics'}), timeout=20) as r:
            return json.load(r)
    except Exception:
        return None
_ps = push_stats()
m['push_devices'] = _ps.get('devices') if _ps else None
m['push_areas'] = _ps.get('areas') if _ps else None
m['push_multi_devices'] = _ps.get('multiAreaDevices') if _ps else None
# 使われている機能の数（受付サーバーの /api/usage。合計だけで、場所・本文・人は返さない。2026-12-11・E032）
def usage_stats():
    try:
        url = (os.environ.get('WORKER_URL') or 'https://api.kajisoku.jp').rstrip('/') + '/api/usage?days=7'
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'kaji23-metrics'}), timeout=20) as r:
            return json.load(r)
    except Exception:
        return None
_us = usage_stats()
m['reports_7d'] = (_us.get('reports') or {}).get('total') if _us else None
m['reporters_7d'] = _us.get('reporters') if _us else None
m['comments_7d'] = (_us.get('comments') or {}).get('total') if _us else None
m['comments_hidden_7d'] = (_us.get('comments') or {}).get('hidden') if _us else None
m['push_sent_24h'] = _us.get('pushSent24h') if _us else None
# 受付サーバーの応答の失敗の割合（続けて10回呼ぶ。2026-12-25・E043・ops/workerhealth.py）
m['worker_health'] = workerhealth.summarize(workerhealth.probe((os.environ.get('WORKER_URL') or 'https://api.kajisoku.jp').rstrip('/') + '/api/push/stats'))
m['worker_fails_of_10'] = None if m['worker_health'] is None else m['worker_health']['fails']
refs = {x['host']: x['pageviews'] for x in ((an or {}).get('top_referers') or [])}
m['social_visits_7d'] = None if sc is None else {k: 0 for k in SOCIAL_SRC}
if sc is not None:
    for row in sc.get('byDay', []):
        m['social_visits_7d'][row['src']] = m['social_visits_7d'].get(row['src'], 0) + row['n']
m['social_referer_pv_7d'] = None if an is None else ref_counts(refs)
m['ai_referer_pv_7d'] = None if an is None else {h: refs[h] for h in AI_HOSTS if refs.get(h)}
# ページごとの来訪の出どころ（2026-12-22・backlog 8.0。ops/pagesrc.py。取れていない日は None）
PAGESRC_PATHS = ['/town.html', '/fire.html']
m['page_sources_7d'] = {path: summarize_pagesrc(((an or {}).get('page_sources') or {}).get(path)) for path in PAGESRC_PATHS}
# 日本からの PV と海外からの PV を分ける（2026-12-23・E041）。合計の pageviews_7d と目標の判定は変えない
m['audience_7d'] = audience((an or {}).get('audience'))
m['pageviews_jp_7d'] = m['audience_7d']['jp'] if m['audience_7d'] else None

# ---- D. 有事の速さ（情報源の時刻 → 火事のページが最初に生成されるまで）
seen = load('data/raw/fire_first_seen.json', {})
week = set(days_back(7))
not_fire = {f'f-{k}.html' for k, v in (load('data/raw/official_archive.json', {}) or {}).get('fires', {}).items() if unusable(v)}
mins = []
for fn, v in seen.items():
    first, src, day = v[:3]
    if len(v) > 3: continue   # ファイル名が変わった火事の前のページ（時刻は引き継ぎ先のページで数える。site/build.py の _first_seen_inherit）
    if day not in week or not first or not src: continue
    if fn in not_fire: continue   # 火事ではない取り込み・ほかの都道府県の発表（site/outside.py）のページは数えない
    a = datetime.datetime.fromisoformat(src.replace('Z', '+00:00'))
    b = datetime.datetime.fromisoformat(first.replace('Z', '+00:00'))
    d = (b - a).total_seconds() / 60
    if 0 <= d <= 24 * 60: mins.append(d)   # 1日以上あとに見つけたもの（さかのぼり取り込み）は速さに数えない
m['publish_samples_7d'] = len(mins)
# 報道のページ（f-n-）だけの「掲載まで6時間超」の割合（2026-11-18・E008 の判定に使う。11/18 は 229件中68件＝0.30）
_nm = []
for fn, v in seen.items():
    if not fn.startswith('f-n-') or len(v) > 3 or v[2] not in week or not v[0] or not v[1]: continue
    d = (datetime.datetime.fromisoformat(v[0].replace('Z', '+00:00')) - datetime.datetime.fromisoformat(v[1].replace('Z', '+00:00'))).total_seconds() / 60
    if 0 <= d <= 24 * 60: _nm.append(d)
m['news_samples_7d'] = len(_nm)
m['news_over_6h_7d'] = round(sum(1 for x in _nm if x > 360) / len(_nm), 2) if _nm else None
m['publish_minutes_median_7d'] = round(statistics.median(mins)) if mins else None
m['publish_minutes_p90_7d'] = round(sorted(mins)[int(len(mins) * 0.9) - 1]) if len(mins) >= 10 else None
m['publish_within_30m_7d'] = round(sum(1 for x in mins if x <= 30) / len(mins), 2) if mins else None

# ---- 守る数字：掲載件数（報道＋消防の発表）
per_day = Counter()
for v in (load('data/raw/news_archive.json', {}) or {}).get('fires', {}).values(): per_day[v[3]] += 1
for v in (load('data/raw/official_archive.json', {}) or {}).get('fires', {}).values():
    if not unusable(v): per_day[v[3]] += 1   # 火事ではない取り込み・ほかの都道府県の発表（site/outside.py）
m['fires_per_day_7d'] = round(sum(per_day[d] for d in days_back(7)) / 7, 1)
m['fires_per_day_prev7d'] = round(sum(per_day[d] for d in days_back(7, today - datetime.timedelta(days=8))) / 7, 1)

# ---- 守る数字：読み誤りの疑い（2026-11-14 の茨城の件を、次からは数字で気づけるようにした）
# 同じ市区町村・同じ町名・同じ時刻（分まで）の発表が、直近14日のうち3日以上あるのは、
# 火事ではなくページの決まった文言（「過去の火災・事故発生情報」など）を毎日読んでいる疑いが強い
_rep = defaultdict(set)
_d14 = set(days_back(14))
for v in (load('data/raw/official_archive.json', {}) or {}).get('fires', {}).values():
    if unusable(v) or v[3] not in _d14 or not v[5]: continue   # 対処済みのもの（site/outside.py）
    _rep[(v[0], v[1], v[2] or '', v[5][11:16])].add(v[3])
m['misread_suspects'] = sorted(f"{k[0]}{k[1]} {k[2] or '（町名なし）'} 毎日{k[3]}UTC（{len(d)}日）" for k, d in _rep.items() if len(d) >= 3)

# ---- 守る数字：同じ記事が別の日の火事になっている（2026-11-18 に直した型。collector/news_jp.js の pinKnownPubDates）
# Google ニュースの RSS は、更新された記事の公開時刻を新しくして返すことがあり、数日前の火事が「今日の火事」として二重に載っていた。
# 直した日（11/19）より後の日付の火事で、同じ記事（link）が別の日の火事にも使われていたら警告に出す
# 日付は火事の first から取る（2026-12-07：報道の id が7文字の固定の名前になり、id の末尾から日付を読めなくなったため）
_by_link = defaultdict(set)
for x in (load('data/raw/news.json', {}) or {}).get('incidents', []):
    for s_ in x.get('sources', []): _by_link[s_['link']].add((x['id'], (x.get('first') or '')[:10]))
m['news_reused_articles'] = sorted({max(p, key=lambda t: (t[1], t[0]))[0] for p in _by_link.values()
    if len({d for _, d in p}) > 1 and max(d for _, d in p) >= '2026-11-19'})

# ---- 収集元の読み取り状況（verify/sources_status.json。collector/official_run.mjs が毎回の生成で記録）
_ss = load('verify/sources_status.json', {}) or {}
_src = _ss.get('sources', [])
m['sources_status_at'] = _ss.get('at')
m['sources_total'] = len(_src) or None
m['sources_failing'] = sorted(f"{x['id']}（{x['status']}・{x['fails']}回続けて）" for x in _src if x.get('status') and x['status'] != 'ok') if _src else None
m['fire_mail_senders'] = len(_ss.get('mails', [])) if _ss else None

# ---- 報道の検索の取りこぼし（data/raw/news_queries.json。collector/news_run.mjs が毎回記録。2026-11-22〜）
# 「掲載件数が減った」とき、検索が100件で頭打ち・取得失敗で取りこぼしたのか、火事そのものが少ないのかを分ける
_nq = load('data/raw/news_queries.json', {}) or {}
_nr = [r for r in _nq.get('runs', []) if r.get('at', '')[:10] >= (today - datetime.timedelta(days=7)).isoformat()]   # 今日の回も含める
m['news_query_runs_7d'] = len(_nr) or None
m['news_saturated_last'] = _nq.get('saturated')
m['news_failed_runs_7d'] = sum(1 for r in _nr if r.get('failed')) if _nr else None
# E035（2026-12-14〜）：失敗した検索は最後に1回やり直す。やり直す前に失敗のあった回（failedFirst）と、やり直しで取れた本数を数える
_nr2 = [r for r in _nr if 'failedFirst' in r]
m['news_failed_first_runs_7d'] = sum(1 for r in _nr2 if r.get('failedFirst')) if _nr2 else None
m['news_retry_recovered_7d'] = sum((r.get('retried') or 0) - (r.get('failed') or 0) for r in _nr2 if r.get('retried')) if _nr2 else None

# ---- 改修 B の物差し（2026-12-06・seo/decisions.md の PR1）。B の前後でこの3つが減ったかを見る
# ①公式件のページ（f-o-{7文字}）が、あとから来た報道件にまとめられて移動ページになった数（moved_pages.json の記録日で数える）
_d7 = set(days_back(7))
_fo = Counter(d for fn, d in ((load('data/raw/moved_pages.json', {}) or {}).items())
              if isinstance(d, str) and re.fullmatch(r'f-o-[0-9a-z]{7}\.html', fn))
m['fo_moved_7d'] = sum(_fo[d] for d in _d7)
m['fo_moved_total'] = sum(_fo.values())
# ②町名なしの報道件（id が -x-）で、前の回と用途（建物）が食い違った数＝別の火事が混ざった疑い（collector/news_run.mjs が記録）
_nw = load('data/raw/news_watch.json')
m['news_x_use_changed_7d'] = None if _nw is None else sum(1 for c in _nw.get('useChanged', []) if (c.get('at') or '')[:10] in _d7)
# ③町名なしの報道件で、最初と最後の記事が6時間を超えて離れているもの＝別の火事をまとめすぎた疑い（分母は町名なしの件数）
_nx = _nx6 = 0
for x in (load('data/raw/news.json', {}) or {}).get('incidents', []):
    if x.get('town') or not x.get('first') or x['first'][:10] not in _d7: continue
    _nx += 1
    try:
        span = (datetime.datetime.fromisoformat(x['last'].replace('Z', '+00:00')) - datetime.datetime.fromisoformat(x['first'].replace('Z', '+00:00'))).total_seconds()
    except Exception:
        continue
    _nx6 += span > 6 * 3600
m['news_x_7d'] = _nx
m['news_x_span_over_6h_7d'] = _nx6
# ④町名つきの報道件で、同じ町・同じ建物の火事が1〜3日後にまた報道の火事になったもの＝続報（身元判明・原因など）を別の火事として取り込んだ疑い
# （2026-12-12 の毎日の回で見つけた。長崎市城山町の住宅が 12/7・8・10・11 に4件。記事は毎回別なので「同じ記事が別の日」の警告にはかからない）
# 本当に続けて起きた火事もありうるので、警告にはせず数だけ見る。後の火事の日で数える
FOLLOWUP_MAX_DAYS = 3
_ft = defaultdict(list)
for x in (load('data/raw/news.json', {}) or {}).get('incidents', []):
    if x.get('town') and x.get('first'):
        _ft[(x.get('pref') or '東京都', x.get('city') or x.get('ward'), x['town'])].append(x)
_fu = []
for k, xs in _ft.items():
    xs.sort(key=lambda x: x['first'])
    for a, b in zip(xs, xs[1:]):
        gap = (datetime.date.fromisoformat(b['first'][:10]) - datetime.date.fromisoformat(a['first'][:10])).days
        if 1 <= gap <= FOLLOWUP_MAX_DAYS and a.get('building') == b.get('building') and b['first'][:10] in _d7:
            _fu.append(f"{k[1]}{k[2]} {a['first'][5:10]}→{b['first'][5:10]}")
m['news_followup_suspects_7d'] = len(_fu)
m['news_followup_examples'] = sorted(_fu)[-3:]
# ⑤前の回の火事に添えた続報（2026-12-13〜・collector/news_jp.js の attachFollowups が news_watch.json に記録）。
# 別の火事をまとめてしまった疑いを、組み合わせ（前の id・町名・建物）で見る（SEO 担当の条件・seo/decisions.md 2026-12-13）
# 同じ続報は、検索結果に残っているあいだ毎回（30分ごと）記録されるので、組み合わせごとに1件と数える（2026-12-16。1件が14件に見えていた）
_fa = list({(c.get('id'), c.get('first')): c for c in ((_nw or {}).get('followups') or []) if (c.get('at') or '')[:10] in _d7}.values())
m['news_followups_attached_7d'] = None if _nw is None else len(_fa)
m['news_followups_attached_examples'] = [f"{c.get('id')}（{c.get('city')}{c.get('town')}・{c.get('building')}・{(c.get('prevFirst') or '')[5:10]}→{(c.get('first') or '')[5:10]}）" for c in _fa[-3:]]
# 続報の見出しでなく「24時間未満」で添えたもの（reason が day・2026-12-27〜・E045）は、別の火事をまとめる危険が大きいので分けて数える
_fday = [c for c in _fa if c.get('reason') == 'day']
m['news_followups_day_7d'] = None if _nw is None else len(_fday)
m['news_followups_day_examples'] = [f"{c.get('id')}（{c.get('city')}{c.get('town')}・{c.get('building')}・{(c.get('prevFirst') or '')[5:16]}→{(c.get('first') or '')[5:16]}）" for c in _fday[-3:]]


# ---- 収益（ops/revenue.json・収益担当が週1回更新。docs/revenue.md）
_rv = load('ops/revenue.json', {}) or {}
_ra = _rv.get('rpm_assumption') or {}
m['pv_30d_projection'] = round(m['pageviews_7d'] / 7 * 30) if m.get('pageviews_7d') else None
def _est(rpm):
    return None if m['pv_30d_projection'] is None or rpm is None else round(m['pv_30d_projection'] / 1000 * rpm)
m['ad_revenue_est_month'] = {'adsense_low': _est(_ra.get('adsense_low')), 'adsense_high': _est(_ra.get('adsense_high')), 'admax': _est(_ra.get('admax'))}
m['revenue_status'] = _rv.get('status') or {}
_months = _rv.get('months') or []
m['revenue_last_month'] = _months[-1] if _months else None

# ---- 守る数字：検査
rep = load('verify/report.json', {})
bad = [c['name'] for c in rep.get('checks', []) if c.get('level') == 'error' and not c.get('ok')]
m['verify_ok'] = not bad if rep else None
m['verify_failed'] = bad

# ---- 今の段階（合格ラインを越えていない最初の段階）
goals = load('ops/goals.json')
stage = None
for s in goals['stages']:
    v = m.get(s['metric'])
    if s['gate'] is None or v is None or v < s['gate']:
        stage = s; break
m['stage'] = stage['id']
m['stage_name'] = stage['name']
m['stage_metric'] = stage['metric']
m['stage_value'] = m.get(stage['metric'])
m['stage_gate'] = stage['gate']

g = []
if m['verify_ok'] is False: g.append('検査に不合格：' + '・'.join(bad))
if m['fires_per_day_prev7d'] and m['fires_per_day_7d'] < m['fires_per_day_prev7d'] * 0.8:
    g.append(f"掲載件数が減った（{m['fires_per_day_prev7d']}→{m['fires_per_day_7d']}件/日）")
if m['gsc_fetched_at'] and m['gsc_fetched_at'][:10] < (today - datetime.timedelta(days=2)).isoformat():
    g.append(f"Search Console の取得が止まっている可能性（最終 {m['gsc_fetched_at']}）")
if m['misread_suspects']:
    g.append(f"読み誤りの疑い {len(m['misread_suspects'])}件（同じ町・同じ時刻の発表が毎日続く）：" + '・'.join(m['misread_suspects'][:3]))
if m['news_reused_articles']:
    g.append(f"同じ記事が別の日の火事になっている {len(m['news_reused_articles'])}件（更新された古い記事を新しい火事として取り込んだ疑い）：" + '・'.join(m['news_reused_articles'][:3]))
THREADS_WARN_DAYS = 14
if m['threads_token_days_left'] is not None and m['threads_token_days_left'] < THREADS_WARN_DAYS:
    g.append(f"Threads のトークンが残り{m['threads_token_days_left']}日（{(m['threads_token_expires'] or '')[:10]} に切れる。自動の更新が止まっている。切れたら Muse・運営者が Meta のアプリで出し直して THREADS_TOKEN を入れ直す）")
if workerhealth.alert(m['worker_health']): g.append(workerhealth.alert(m['worker_health']))
m['guard_alerts'] = g
# 来訪の急な減り（2026-12-31・E048）。12/25 に X からの来訪が半分を切ったのに、12/28 の週次まで気づけなかった。守る数字の警告とは分ける（改善は止めない）
for k in ('x', 'facebook', 'threads'):
    m[f'ref_{k}_pv_7d'] = (m['social_referer_pv_7d'] or {}).get(k)
hp = OUT / 'history.csv'
hist = [r for r in csv.DictReader(hp.open(encoding='utf-8'))] if hp.exists() else []
m['visit_drops'], m['visit_drops_unknown'] = visit_drops(hist, m, m['date'])

OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'latest.json').write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding='utf-8')

news_retry_note = '' if m.get('news_failed_first_runs_7d') is None else '（やり直す前は %d回・やり直しで取れた検索 %d本）' % (m['news_failed_first_runs_7d'], m['news_retry_recovered_7d'])
def f(v, unit=''):
    return '不明' if v is None else f'{v}{unit}'

md = f"""# 今日の数字（{m['date']}）

**今の段階：{m['stage']}. {m['stage_name']}**（{m['stage_metric']} = {f(m['stage_value'])} ／ 合格ライン {f(m['stage_gate'])}）

| 数字 | 値 |
|---|---|
| インデックス登録 | {f(m['indexed'])}（調べた {f(m['inspected'])}／サイトマップ {f(m['sitemap_urls'])}） |
| 検索クリック（直近7日） | {m['clicks_7d']}（1日 {m['clicks_per_day_7d']}、表示 {m['impressions_7d']}、最終日 {f(m['gsc_last_day'])}） |
| PV・訪問（直近7日） | {f(m['pageviews_7d'])}・{f(m['visits_7d'])}（1訪問 {f(m['pages_per_visit_7d'])} ページ） |
{audience_line(m['audience_7d'])}| 掲載までの分数（中央値・90%） | {f(m['publish_minutes_median_7d'], '分')}・{f(m['publish_minutes_p90_7d'], '分')}（30分以内 {f(m['publish_within_30m_7d'])}、{m['publish_samples_7d']}件） |
| 報道のページの掲載まで6時間超（7日） | {f(m['news_over_6h_7d'])}（{m['news_samples_7d']}件） |
| 掲載件数（7日平均） | {m['fires_per_day_7d']}件/日（前の7日 {m['fires_per_day_prev7d']}） |
| 報道の検索の取りこぼし | {'不明（data/raw/news_queries.json がまだない）' if m['news_saturated_last'] is None else f"直近の回で100件の頭打ち {len(m['news_saturated_last'])}本{'（' + '・'.join(m['news_saturated_last'][:6]) + '）' if m['news_saturated_last'] else ''}・7日で取得失敗のあった回 {f(m['news_failed_runs_7d'])}/{f(m['news_query_runs_7d'])}{news_retry_note}"} |
| Web プッシュの登録（端末・地域・2か所以上の端末） | {'不明（受付サーバーの状況を読めない）' if m['push_devices'] is None else f"{m['push_devices']}台・{m['push_areas']}か所・{m['push_multi_devices']}台"} |
| 目撃報告・口コミ（直近7日）・通知の送信（24時間） | {'不明（受付サーバーの状況を読めない）' if m['reports_7d'] is None else f"報告 {m['reports_7d']}件（{m['reporters_7d']}人）・口コミ {m['comments_7d']}件（うち非表示 {m['comments_hidden_7d']}）・通知 {'不明' if m['push_sent_24h'] is None else str(m['push_sent_24h']) + '通'}"} |
| 受付サーバーの応答（続けて10回呼ぶ） | {workerhealth.line(m['worker_health'])} |
| Threads のトークンの残り | {'不明（受付サーバーの状況を読めない）' if not m['social_status_ok'] else 'Threads は未設定' if m['threads_token_days_left'] is None else f"{m['threads_token_days_left']}日（{(m['threads_token_expires'] or '')[:10]} まで・{'D1 で更新済み' if m['threads_token_source'] == 'd1' else 'Secret のまま'}。14日を切ると警告）"} |
| 公式件のページが移動ページになった数（7日） | {m['fo_moved_7d']}件（これまで {m['fo_moved_total']}件。改修 B の PR3 で0に近づける） |
| 町名なしの報道件：用途が変わった・6時間超でまとめた（7日） | {f(m['news_x_use_changed_7d'], '件')}・{m['news_x_span_over_6h_7d']}件（町名なしの件 {m['news_x_7d']}件。別の火事が混ざった疑い） |
| 続報を別の火事にした疑い（町名つきの報道件・7日） | {m['news_followup_suspects_7d']}件（同じ町・同じ建物で1〜{FOLLOWUP_MAX_DAYS}日後にまた火事。例：{'・'.join(m['news_followup_examples']) or 'なし'}） |
| 前の回の火事に添えた続報（7日） | {'不明' if m['news_followups_attached_7d'] is None else str(m['news_followups_attached_7d']) + '件'}（例：{'・'.join(m['news_followups_attached_examples']) or 'なし'}） |
| うち「24時間未満」で添えたもの（7日） | {'不明' if m['news_followups_day_7d'] is None else str(m['news_followups_day_7d']) + '件'}（例：{'・'.join(m['news_followups_day_examples']) or 'なし'}） |
| 検査 | {'合格' if m['verify_ok'] else '不合格' if m['verify_ok'] is False else '不明'} |
| 出動情報ページの読み取り | {f'{m["sources_total"] - len(m["sources_failing"])}/{m["sources_total"]} ページが読めている（{m["sources_status_at"]}）' if m['sources_total'] else '不明（verify/sources_status.json がまだない）'} |

守る数字の警告：{'、'.join(g) if g else 'なし'}

{drops_line(m['visit_drops'], m['visit_drops_unknown'])}
{('' if not m['sources_failing'] else chr(10) + '読めていない出動情報ページ：' + '、'.join(m['sources_failing'][:15]) + chr(10))}

## 配信先ごとの来訪（直近7日）
「utm つきの来訪」は、投稿のリンク（utm_source つき）から開かれた回数（受付サーバーの share_clicks。ボットは除く）。「参照元の PV」は Cloudflare Web Analytics の参照元のホストで数えた PV（アプリ内のブラウザでは参照元が落ちるので少なめに出る）。2週続けて両方0の配信先は、投稿の上限を半分にする（docs/growth.md 5章）。

| 配信先 | utm つきの来訪 | 参照元の PV |
|---|---|---|
""" + ''.join(f"| {k} | {'不明' if m['social_visits_7d'] is None else m['social_visits_7d'].get(k, 0)} | {'不明' if m['social_referer_pv_7d'] is None else m['social_referer_pv_7d'].get(k, '―')} |\n" for k in SOCIAL_SRC) + f"""
AI からの来訪（参照元の PV）：{'不明' if m['ai_referer_pv_7d'] is None else ('、'.join(f'{h} {n}' for h, n in m['ai_referer_pv_7d'].items()) or 'なし')}

## ページごとの来訪の出どころ（直近7日）
人の来訪か、JavaScript を動かす自動の巡回かを見分ける材料（ops/pagesrc.py）。「参照元なし」で多いブラウザ・国は ブラウザ/OS/端末/国 PV。1つに偏る・1訪問1ページばかり・特定の日に固まるなら、自動の巡回を疑う。日ごとは 月-日（UTC）:PV(うち参照元なし)。「不明」は Cloudflare から取れていない回。

| ページ | PV | 参照元なし | 参照元なしで多いブラウザ・国 | 日ごと |
|---|---|---|---|---|
""" + ''.join(pagesrc_line(path, m['page_sources_7d'][path]) for path in PAGESRC_PATHS) + f"""

## 型ごとの登録（URL 検査）
「知っている」は、登録・検出・クロール済みなど、Google が URL を知っている数。「読みに来た」は、クロールの日付がある数。

| 型 | サイトマップ | 調べた | 知っている | 読みに来た | 登録 | サイトマップを Google が読んだ日 |
|---|---|---|---|---|---|---|
""" + ''.join(f"| {name} | {f(b['sitemap'])} | {b['inspected']} | {b['known']} | {b['crawled']} | {b['indexed']} | {'不明' if kids is None else (kids.get(k) or 'まだ')} |\n"
              for k, name in KINDS for b in [by_kind[k]])
md += f"""
## 収益（収益担当・docs/revenue.md）
| 項目 | 値 |
|---|---|
| PV の月の見込み（直近7日×30/7） | {f(m['pv_30d_projection'])} |
| 広告を入れた場合の月の見積もり（仮置きの RPM） | AdSense {f(m['ad_revenue_est_month']['adsense_low'], '円')}〜{f(m['ad_revenue_est_month']['adsense_high'], '円')}・忍者AdMax {f(m['ad_revenue_est_month']['admax'], '円')} |
| AdSense | {m['revenue_status'].get('adsense', '不明')} |
| 忍者AdMax | {m['revenue_status'].get('admax', '不明')} |
| アフィリエイト | {m['revenue_status'].get('affiliate', '不明')} |
| 直近の月の実績（{(m['revenue_last_month'] or {}).get('month', '不明')}） | {'不明' if not m['revenue_last_month'] else f"AdSense {f(m['revenue_last_month'].get('adsense'), '円')}・アフィリエイト {f(m['revenue_last_month'].get('affiliate'), '円')}（クリック {f(m['revenue_last_month'].get('affiliate_clicks'))}・注文 {f(m['revenue_last_month'].get('affiliate_orders'))}）"} |
"""
md += f"\n索引（sitemap.xml）を Google が読んだ日：{m['sitemap_index_downloaded'] or 'まだ'}（Google が数えた URL：{f(m['sitemap_index_submitted_urls'])}。いまのサイトマップは {f(m['sitemap_urls'])}件）\n"
(OUT / 'latest.md').write_text(md, encoding='utf-8')

# 1日1行（同じ日は上書き）
cols = ['date', 'stage', 'indexed', 'inspected', 'clicks_7d', 'impressions_7d', 'pageviews_7d', 'visits_7d', 'pages_per_visit_7d',
        'publish_minutes_median_7d', 'publish_within_30m_7d', 'fires_per_day_7d', 'verify_ok', 'news_over_6h_7d', 'pv_30d_projection', 'fo_moved_7d', 'news_x_use_changed_7d', 'news_x_span_over_6h_7d', 'news_x_7d', 'push_devices', 'push_areas', 'push_multi_devices', 'reports_7d', 'comments_7d', 'push_sent_24h', 'news_followup_suspects_7d', 'pageviews_jp_7d', 'worker_fails_of_10', 'ref_x_pv_7d', 'ref_facebook_pv_7d', 'ref_threads_pv_7d']
hist = [r for r in hist if r['date'] != m['date']] + [{c: ('' if m.get(c) is None else m.get(c)) for c in cols}]
with hp.open('w', encoding='utf-8', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(sorted(hist, key=lambda r: r['date']))
print(md)
