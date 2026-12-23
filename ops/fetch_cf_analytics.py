#!/usr/bin/env python3
"""Cloudflare Web Analytics（Cookie を使わない無料のアクセス解析）の直近7日を ops/analytics/latest.json に保存する。

必要（GitHub の Secrets and variables → Actions）：
  Secret   CF_ANALYTICS_TOKEN … Cloudflare の API トークン（権限は「Account Analytics: Read」だけ）
  Variable CF_ACCOUNT_ID      … Cloudflare のアカウント ID
  Variable CF_SITE_TAG        … Web Analytics のサイトタグ（kajisoku.jp のもの）
どれかが無ければ何もしない（回遊の数字は「不明」のまま）。
"""
import datetime, json, os, sys
from pathlib import Path
import requests

tok, acc, site = (os.environ.get(k, '').strip() for k in ('CF_ANALYTICS_TOKEN', 'CF_ACCOUNT_ID', 'CF_SITE_TAG'))
if not (tok and acc and site):
    print('Cloudflare Web Analytics の設定がないので飛ばします'); sys.exit(0)

now = datetime.datetime.now(datetime.timezone.utc).replace(minute=0, second=0, microsecond=0)
until = now.replace(hour=0)
since = until - datetime.timedelta(days=7)
Q = '''query($acc: String!, $f: AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject!) {
  viewer { accounts(filter: {accountTag: $acc}) {
    daily: rumPageloadEventsAdaptiveGroups(limit: 10, filter: $f, orderBy: [date_ASC]) { count sum { visits } dimensions { date } }
    paths: rumPageloadEventsAdaptiveGroups(limit: 30, filter: $f, orderBy: [count_DESC]) { count sum { visits } dimensions { requestPath } }
    refs: rumPageloadEventsAdaptiveGroups(limit: 40, filter: $f, orderBy: [count_DESC]) { count dimensions { refererHost } }
  } } }'''
flt = {'siteTag': site, 'datetime_geq': since.isoformat().replace('+00:00', 'Z'), 'datetime_lt': until.isoformat().replace('+00:00', 'Z'), 'bot': 0}
r = requests.post('https://api.cloudflare.com/client/v4/graphql', timeout=60,
                  headers={'Authorization': f'Bearer {tok}'}, json={'query': Q, 'variables': {'acc': acc, 'f': flt}})
d = r.json()
if d.get('errors') or not d.get('data'):
    print('取得に失敗：', json.dumps(d.get('errors'), ensure_ascii=False)[:500]); sys.exit(1)
a = d['data']['viewer']['accounts'][0]
out = {
    'fetchedAt': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='minutes'),
    'range': [since.date().isoformat(), (until - datetime.timedelta(days=1)).date().isoformat()],
    'pageviews_7d': sum(x['count'] for x in a['daily']),
    'visits_7d': sum(x['sum']['visits'] for x in a['daily']),
    'daily': [{'date': x['dimensions']['date'], 'pageviews': x['count'], 'visits': x['sum']['visits']} for x in a['daily']],
    'top_paths': [{'path': x['dimensions']['requestPath'], 'pageviews': x['count'], 'visits': x['sum']['visits']} for x in a['paths']],
    'top_referers': [{'host': x['dimensions']['refererHost'], 'pageviews': x['count']} for x in a['refs']],
}
# ---- ページ×参照元×日と、参照元なしの来訪のブラウザ・国（2026-12-22・backlog 8.0）
# town.html の PV と「参照元なし」が同じ時期に急に増えた。人の来訪か、JavaScript を動かす自動の巡回かを見分ける材料。
# 項目名の誤りや Cloudflare 側の変更で失敗しても、上の基本の数字は今までどおり保存する（page_sources を入れないだけ）。
SRC_PATHS = ['/town.html', '/fire.html']
Q2 = '''query($acc: String!, $ft: AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject!, $fn: AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject!) {
  viewer { accounts(filter: {accountTag: $acc}) {
    byDayRef: rumPageloadEventsAdaptiveGroups(limit: 200, filter: $ft, orderBy: [count_DESC]) { count sum { visits } dimensions { date refererHost } }
    noref: rumPageloadEventsAdaptiveGroups(limit: 30, filter: $fn, orderBy: [count_DESC]) { count sum { visits } dimensions { userAgentBrowser userAgentOS deviceType countryName } }
  } } }'''
def page_sources(path):
    ft = dict(flt, requestPath=path)
    fn = dict(ft, refererHost='')
    r2 = requests.post('https://api.cloudflare.com/client/v4/graphql', timeout=60,
                       headers={'Authorization': f'Bearer {tok}'}, json={'query': Q2, 'variables': {'acc': acc, 'ft': ft, 'fn': fn}})
    d2 = r2.json()
    if d2.get('errors') or not d2.get('data'):
        raise RuntimeError(json.dumps(d2.get('errors'), ensure_ascii=False)[:300])
    a2 = d2['data']['viewer']['accounts'][0]
    return {
        'by_day_ref': [{'date': x['dimensions']['date'], 'host': x['dimensions']['refererHost'], 'pageviews': x['count'], 'visits': x['sum']['visits']} for x in a2['byDayRef']],
        'noref_by_ua': [{'browser': x['dimensions']['userAgentBrowser'], 'os': x['dimensions']['userAgentOS'], 'device': x['dimensions']['deviceType'],
                         'country': x['dimensions']['countryName'], 'pageviews': x['count'], 'visits': x['sum']['visits']} for x in a2['noref']],
    }
try:
    out['page_sources'] = {path: page_sources(path) for path in SRC_PATHS}
except Exception as e:
    print('ページごとの参照元の取得に失敗（基本の数字は保存する）：', str(e)[:300])
# ---- サイト全体の 日×国×ブラウザ（2026-12-23・E041）。海外からの自動の巡回とみられる分を分けて PV を見るため。失敗しても基本の数字は保存する。
Q3 = '''query($acc: String!, $f: AccountRumPageloadEventsAdaptiveGroupsFilter_InputObject!) {
  viewer { accounts(filter: {accountTag: $acc}) {
    aud: rumPageloadEventsAdaptiveGroups(limit: 1000, filter: $f, orderBy: [count_DESC]) { count sum { visits } dimensions { date countryName userAgentBrowser } }
  } } }'''
try:
    r3 = requests.post('https://api.cloudflare.com/client/v4/graphql', timeout=60,
                       headers={'Authorization': f'Bearer {tok}'}, json={'query': Q3, 'variables': {'acc': acc, 'f': flt}})
    d3 = r3.json()
    if d3.get('errors') or not d3.get('data'):
        raise RuntimeError(json.dumps(d3.get('errors'), ensure_ascii=False)[:300])
    out['audience'] = [{'date': x['dimensions']['date'], 'country': x['dimensions']['countryName'], 'browser': x['dimensions']['userAgentBrowser'],
                        'pageviews': x['count'], 'visits': x['sum']['visits']} for x in d3['data']['viewer']['accounts'][0]['aud']]
except Exception as e:
    print('国とブラウザの取得に失敗（基本の数字は保存する）：', str(e)[:300])

p = Path(__file__).resolve().parent / 'analytics' / 'latest.json'
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(f"PV {out['pageviews_7d']}・訪問 {out['visits_7d']}")
