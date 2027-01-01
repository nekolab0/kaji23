"""ページごとの来訪の出どころをまとめる（ops/fetch_cf_analytics.py の page_sources → ops/metrics.py）。2026-12-22・backlog 8.0

town.html の PV と「参照元なし」が同じ時期に急に増えたので、人の来訪か、JavaScript を動かす自動の巡回かを見分ける材料にする。
判定はしない（数字を並べるだけ）。見分けの目安：参照元なしの来訪が、1つのブラウザ・OS・国に偏る、1訪問1ページばかり、特定の日に固まる。
"""

import datetime

LIMIT_BY_DAY_REF = 200   # fetch_cf_analytics.py の byDayRef の limit。これと同じ行数なら一部しか取れていない
LIMIT_NOREF_UA = 30      # 同じく noref の limit


def summarize(ps):
    """ps：page_sources の1ページ分（by_day_ref・noref_by_ua）。なければ None"""
    if not ps:
        return None
    rows = ps.get('by_day_ref') or []
    pv = sum(r['pageviews'] for r in rows)
    noref = [r for r in rows if not r.get('host')]
    noref_pv = sum(r['pageviews'] for r in noref)
    days = {}
    for r in rows:
        d = days.setdefault(r['date'], [0, 0])
        d[0] += r['pageviews']
        if not r.get('host'):
            d[1] += r['pageviews']
    hosts = {}
    for r in rows:
        if r.get('host'):
            hosts[r['host']] = hosts.get(r['host'], 0) + r['pageviews']
    ua = sorted(ps.get('noref_by_ua') or [], key=lambda x: -x['pageviews'])
    ua_pv = sum(x['pageviews'] for x in ua)
    ua_visits = sum(x.get('visits') or 0 for x in ua)
    return {
        'pageviews': pv,
        'noref_pageviews': noref_pv,
        'noref_share': round(noref_pv / pv, 2) if pv else None,
        'by_day': [{'date': d, 'pageviews': v[0], 'noref': v[1]} for d, v in sorted(days.items())],
        'top_hosts': sorted(hosts.items(), key=lambda x: -x[1])[:5],
        'noref_top_ua': [{k: x.get(k) for k in ('browser', 'os', 'device', 'country', 'pageviews')} for x in ua[:3]],
        # 分母は参照元なしの PV 全体（上位30組の合計だと、打ち切られたときに偏りを高く見せる。12/22 の検証役の指摘）
        'noref_top_ua_share': round(ua[0]['pageviews'] / max(noref_pv, ua_pv), 2) if ua and max(noref_pv, ua_pv) else None,
        'noref_pages_per_visit': round(ua_pv / ua_visits, 2) if ua_visits else None,
        'partial': len(rows) >= LIMIT_BY_DAY_REF,
        'ua_partial': len(ua) >= LIMIT_NOREF_UA,
    }


def line(path, s):
    """ops/metrics/latest.md の1行（| ページ | PV | 参照元なし | 参照元なしで多いブラウザ・国 | 日ごと |）"""
    if s is None:
        return f'| {path} | 不明 | 不明 | 不明 | 不明 |\n'
    ua = '・'.join(f"{x['browser'] or '?'}/{x['os'] or '?'}/{x['device'] or '?'}/{x['country'] or '?'} {x['pageviews']}" for x in s['noref_top_ua']) or 'なし'
    if s['noref_top_ua_share'] is not None:
        ua += f"（1位が参照元なしの {int(s['noref_top_ua_share'] * 100)}%・1訪問 {s['noref_pages_per_visit']} ページ{'・上位30組まで' if s.get('ua_partial') else ''}）"
    day = ' '.join(f"{d['date'][5:]}:{d['pageviews']}({d['noref']})" for d in s['by_day']) or 'なし'
    share = '―' if s['noref_share'] is None else f"{int(s['noref_share'] * 100)}%"
    return f"| {path} | {s['pageviews']}{'（一部）' if s['partial'] else ''} | {s['noref_pageviews']}（{share}） | {ua} | {day} |\n"


LIMIT_AUDIENCE = 1000    # fetch_cf_analytics.py の audience の limit


def audience(rows):
    """サイト全体の 日×国×ブラウザ（audience）を、日本から・海外から・国が不明 に分ける。取れていなければ None（2026-12-23・E041）

    日本語の町の火事のサイトなので、海外からの PV は自動の巡回が多いとみる（12/22：town.html の参照元なしは中国・米国のブラウザ不明が8割）。
    ただし海外の PV がすべて巡回とは言えず、日本からの PV がすべて人とも言えない。「人の PV」とは呼ばず、国で分けた数字として出す。
    """
    if not rows:
        return None
    out = {'jp': 0, 'jp_visits': 0, 'jp_unknown_browser': 0, 'overseas': 0, 'overseas_unknown_browser': 0, 'no_country': 0}
    days, countries = {}, {}
    for r in rows:
        n, c = r['pageviews'], (r.get('country') or '').strip()
        unknown = (r.get('browser') or 'Unknown') == 'Unknown'
        d = days.setdefault(r['date'], [0, 0])
        d[1] += n
        if c == 'JP':
            out['jp'] += n
            out['jp_visits'] += r.get('visits') or 0
            out['jp_unknown_browser'] += n if unknown else 0
            d[0] += n
        elif c in ('', 'XX', 'Unknown'):
            out['no_country'] += n
        else:
            out['overseas'] += n
            out['overseas_unknown_browser'] += n if unknown else 0
            countries[c] = countries.get(c, 0) + n
    out['total'] = out['jp'] + out['overseas'] + out['no_country']
    out['top_overseas'] = sorted(countries.items(), key=lambda x: -x[1])[:3]
    out['by_day'] = [{'date': k, 'jp': v[0], 'pageviews': v[1]} for k, v in sorted(days.items())]
    out['partial'] = len(rows) >= LIMIT_AUDIENCE
    return out


def audience_line(a):
    """ops/metrics/latest.md の「今日の数字」の1行"""
    if a is None:
        return '| うち日本からの PV・訪問（7日） | 不明 |\n'
    top = '・'.join(f'{c} {n}' for c, n in a['top_overseas']) or 'なし'
    day = ' '.join(f"{d['date'][5:]}:{d['jp']}" for d in a['by_day'])
    return (f"| うち日本からの PV・訪問（7日） | {a['jp']}・{a['jp_visits']}{'（一部）' if a['partial'] else ''}（うちブラウザ不明 {a['jp_unknown_browser']}。日ごと {day}）。"
            f"海外 {a['overseas']}（うちブラウザ不明 {a['overseas_unknown_browser']}。{top}）・国が不明 {a['no_country']} |\n")


# 来訪の急な減りの注意（2026-12-31・E048）。history.csv の列名 → 表示する名前
DROP_COLS = {'pageviews_jp_7d': '日本からの PV', 'ref_x_pv_7d': 'X からの PV', 'ref_facebook_pv_7d': 'Facebook からの PV', 'ref_threads_pv_7d': 'Threads からの PV'}
DROP_MIN_PREV = 100      # 前の7日がこれより少ない数字は、少しの増減で半分になるので見ない


def visit_drops(hist, now, date):
    """直近7日の数字が、ちょうど7日前の行（＝その前の7日）の半分を下回ったものの文。
    どちらかの数字がない日は、減ったとは言わず「比べられない」に入れる。戻り値は (減ったもの, 比べられないもの)"""
    day = (datetime.date.fromisoformat(date) - datetime.timedelta(days=7)).isoformat()
    prev = next((r for r in hist if r.get('date') == day), {})
    drops, unknown = [], []
    for col, name in DROP_COLS.items():
        a, b = prev.get(col), now.get(col)
        if a in (None, '') or b in (None, ''):
            unknown.append(name)
        elif int(a) >= DROP_MIN_PREV and int(b) * 2 < int(a):
            drops.append(f'{name}が前の7日の半分未満（{int(a)}→{int(b)}）')
    return drops, unknown


def drops_line(drops, unknown):
    """ops/metrics/latest.md の1行。「守る数字の警告」とは別（改善は止めない）"""
    note = f"（7日前の数字がなく比べられない：{'・'.join(unknown)}）" if unknown else ''
    return f"来訪の注意：{'、'.join(drops) or 'なし'}{note}"
