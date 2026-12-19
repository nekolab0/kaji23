"""ops/lost_news.py のテストと、daily が最新の main から始まる設定が消えていないかの検査（PR の check で動く）"""
import datetime, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'ops'))
from lost_news import lost

at = datetime.datetime(2026, 12, 15, 23, 0, tzinfo=datetime.timezone.utc)
f = lambda d: {'first': d + 'T00:00:00.000Z'}
old = {'a': f('2026-12-14'), 'b': f('2026-12-13'), 'old': f('2026-11-15')}
assert lost(old, {'a': f('2026-12-14')}, at) == ['b'], '消えた火事を数える・30日の期限で落ちたものは数えない'
assert lost(old, old, at) == []

# build の最初の checkout に ref がないと、順番待ちのあいだに前の回が保存した火事を上書きして消す（2026-12-16・E036）
yml = (ROOT / '.github/workflows/daily.yml').read_text(encoding='utf-8')
build = re.search(r'^  build:\n(.*?)^  deploy:', yml, re.S | re.M).group(1)
assert re.search(r"actions/checkout@v\d+\n\s+with: \{[^}\n]*ref: '\$\{\{ github\.ref_name \}\}'", build), 'daily の build の checkout に ref: github.ref_name がない'
# 記録から消えた火事（data/raw/lost_news.json・2026-12-18）：場所と日付の4つだけ（見出しは入れない）。build.py が移動ページに使う
import json
lostf = json.loads((ROOT / 'data/raw/lost_news.json').read_text(encoding='utf-8'))['fires']
assert all(isinstance(v, list) and len(v) == 4 and re.fullmatch(r'\d{4}-\d{2}-\d{2}', v[3]) for v in lostf.values()), 'lost_news.json は [都道府県, 市区町村, 町名, 日付] だけ'
assert 'LOST_NEWS' in (ROOT / 'site/build.py').read_text(encoding='utf-8'), 'build.py が lost_news.json を読んでいない'
print('lost_news_test: 合格')
