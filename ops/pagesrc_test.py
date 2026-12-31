"""ops/pagesrc.py のテスト（PR の check で動く。python3 ops/pagesrc_test.py）"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pagesrc import summarize, line, audience, audience_line, visit_drops, drops_line, DROP_COLS

ng = []
def eq(name, got, want):
    if got != want:
        ng.append(f'NG {name}: 期待 {want!r} ・結果 {got!r}')

eq('データなし', summarize(None), None)
eq('データなしの行', line('/town.html', None), '| /town.html | 不明 | 不明 | 不明 | 不明 |\n')

ps = {
    'by_day_ref': [
        {'date': '2026-12-15', 'host': '', 'pageviews': 10, 'visits': 10},
        {'date': '2026-12-15', 'host': 't.co', 'pageviews': 5, 'visits': 5},
        {'date': '2026-12-16', 'host': '', 'pageviews': 80, 'visits': 79},
        {'date': '2026-12-16', 'host': 'kajisoku.jp', 'pageviews': 5, 'visits': 1},
    ],
    'noref_by_ua': [
        {'browser': 'Chrome', 'os': 'Linux', 'device': 'desktop', 'country': 'US', 'pageviews': 72, 'visits': 72},
        {'browser': 'MobileSafari', 'os': 'iOS', 'device': 'mobile', 'country': 'JP', 'pageviews': 18, 'visits': 17},
    ],
}
s = summarize(ps)
eq('PV', s['pageviews'], 100)
eq('参照元なし', s['noref_pageviews'], 90)
eq('割合', s['noref_share'], 0.9)
eq('日ごと', s['by_day'], [{'date': '2026-12-15', 'pageviews': 15, 'noref': 10}, {'date': '2026-12-16', 'pageviews': 85, 'noref': 80}])
eq('参照元', s['top_hosts'], [('t.co', 5), ('kajisoku.jp', 5)])
eq('1位の偏り', s['noref_top_ua_share'], 0.8)
eq('1訪問のページ', s['noref_pages_per_visit'], 1.01)
eq('一部', s['partial'], False)
l = line('/town.html', s)
for part in ('| /town.html | 100 |', '90（90%）', 'Chrome/Linux/desktop/US 72', '1位が参照元なしの 80%', '12-16:85(80)'):
    if part not in l:
        ng.append(f'NG 行に {part!r} がない：{l!r}')

# 行が上限ちょうどなら「一部」と出す
full = {'by_day_ref': [{'date': '2026-12-15', 'host': f'h{i}', 'pageviews': 1, 'visits': 1} for i in range(200)], 'noref_by_ua': []}
s2 = summarize(full)
eq('上限で一部', s2['partial'], True)
eq('参照元なしが0', (s2['noref_pageviews'], s2['noref_share'], s2['noref_top_ua_share']), (0, 0.0, None))
if '（一部）' not in line('/fire.html', s2):
    ng.append('NG 上限のとき（一部）が出ない')
# 上位の組が打ち切られても、1位の割合は参照元なしの PV 全体で割る
cut = {'by_day_ref': [{'date': '2026-12-15', 'host': '', 'pageviews': 1000, 'visits': 1000}],
       'noref_by_ua': [{'browser': f'B{i}', 'os': 'o', 'device': 'd', 'country': 'JP', 'pageviews': 100 if i == 0 else 5, 'visits': 5} for i in range(30)]}
s3 = summarize(cut)
eq('打ち切りの分母', s3['noref_top_ua_share'], 0.1)
eq('打ち切りの印', s3['ua_partial'], True)
if '上位30組まで' not in line('/town.html', s3):
    ng.append('NG 打ち切りのとき「上位30組まで」が出ない')
eq('PV が0', summarize({'by_day_ref': [], 'noref_by_ua': []})['noref_share'], None)

# 国とブラウザ（E041）
eq('国：データなし', (audience(None), audience([])), (None, None))
eq('国：データなしの行', audience_line(None), '| うち日本からの PV・訪問（7日） | 不明 |\n')
R = lambda date, country, browser, pv, v: {'date': date, 'country': country, 'browser': browser, 'pageviews': pv, 'visits': v}
au = audience([R('2026-12-16', 'CN', 'Unknown', 150, 150), R('2026-12-16', 'JP', 'MobileSafari', 100, 70), R('2026-12-15', 'JP', 'Unknown', 4, 4),
               R('2026-12-15', 'US', 'Chrome', 20, 18), R('2026-12-15', None, None, 3, 3), R('2026-12-15', 'XX', 'Chrome', 2, 2)])
eq('国：内訳', [au[k] for k in ('jp', 'jp_visits', 'jp_unknown_browser', 'overseas', 'overseas_unknown_browser', 'no_country', 'total')], [104, 74, 4, 170, 150, 5, 279])
eq('国：日ごと', au['by_day'], [{'date': '2026-12-15', 'jp': 4, 'pageviews': 29}, {'date': '2026-12-16', 'jp': 100, 'pageviews': 250}])
eq('国：上位', au['top_overseas'], [('CN', 150), ('US', 20)])
for part in ('104・74（うち', '12-15:4 12-16:100', '海外 170（うちブラウザ不明 150。CN 150・US 20）', '国が不明 5'):
    if part not in audience_line(au):
        ng.append(f'NG 国の行に {part!r} がない：{audience_line(au)!r}')
eq('国：上限で一部', audience([R('2026-12-15', 'JP', f'B{i}', 1, 1) for i in range(1000)])['partial'], True)

# 来訪の急な減り（E048）。日本からの PV と X の数字は 2026-12 の ops/metrics/latest.json の実際の値
H = lambda date, jp='', x='', fb='', th='': {'date': date, 'pageviews_jp_7d': jp, 'ref_x_pv_7d': x, 'ref_facebook_pv_7d': fb, 'ref_threads_pv_7d': th}
hist = [H('2026-12-18', '', '1064', '88', '116'), H('2026-12-23', '1610', '785', '84', '93'), H('2026-12-24', '1462')]
eq('減り：12/25 の X', visit_drops(hist, H('', 1225, 454, 91, 71), '2026-12-25'), (['X からの PVが前の7日の半分未満（1064→454）'], ['日本からの PV']))
eq('減り：12/30', visit_drops(hist, H('', 799, 89, 71, 45), '2026-12-30')[0], ['日本からの PVが前の7日の半分未満（1610→799）', 'X からの PVが前の7日の半分未満（785→89）'])
eq('減り：ちょうど半分は出さない', visit_drops(hist, H('', 805, 393, 84, 93), '2026-12-30'), ([], []))
eq('減り：もとが100未満は見ない', visit_drops(hist, H('', 1610, 785, 0, 0), '2026-12-30'), ([], []))
eq('減り：0 は「ない」ではない', visit_drops(hist, H('', 1610, 0, 84, 93), '2026-12-30')[0], ['X からの PVが前の7日の半分未満（785→0）'])
eq('減り：今日の数字がなければ比べない', visit_drops(hist, dict.fromkeys(DROP_COLS), '2026-12-30'), ([], list(DROP_COLS.values())))
eq('減り：7日前の行がない', visit_drops([], H('', 1, 1, 1, 1), '2026-12-30'), ([], list(DROP_COLS.values())))
eq('減り：列がない古い行', visit_drops([{'date': '2026-12-23', 'pageviews_jp_7d': '1610'}], H('', 1000, 1, 1, 1), '2026-12-30')[1], ['X からの PV', 'Facebook からの PV', 'Threads からの PV'])
eq('減り：行', drops_line([], []), '来訪の注意：なし')
eq('減り：行（あり）', drops_line(['A', 'B'], ['C']), '来訪の注意：A、B（7日前の数字がなく比べられない：C）')

for x in ng:
    print(x)
if ng:
    sys.exit(1)
print('pagesrc: すべて合格')
