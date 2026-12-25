"""ops/workerhealth.py のテスト（PR の check で動く。python3 ops/workerhealth_test.py）"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from workerhealth import probe, summarize, line, alert


def run(seq):
    it = iter(seq)
    return probe('x', tries=len(seq), fetch=lambda u: next(it), wait=0)


ok = summarize(run([200] * 10))
assert ok == {'tries': 10, 'fails': 0, 'by': {}} and alert(ok) is None, ok
# 2026-12-24 の形（ほとんどが 500）は警告になる
bad = summarize(run([500] * 9 + [200]))
assert bad['fails'] == 9 and 'HTTP 500 9回' in line(bad) and alert(bad), bad
assert alert(summarize(run([500] * 10)))
# 1〜2回の失敗では警告しない。3回から警告する
assert alert(summarize(run([500, 500] + [200] * 8))) is None
assert alert(summarize(run([500, None, 429] + [200] * 7)))
# 作業環境から届かないときは「不明」。3回で打ち切り、警告もしない
none = run([None] * 10)
assert len(none) == 3 and summarize(none) is None and alert(None) is None and line(None).startswith('不明')
assert summarize(run([403] * 10)) is None
print('workerhealth_test: 合格')
