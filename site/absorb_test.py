"""absorb.py のテスト（check.yml で動く）。python3 site/absorb_test.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from absorb import should_absorb, prune_absorbed

fails = []
def ok(name, cond):
    print(('ok   ' if cond else 'FAIL ') + name)
    if not cond: fails.append(name)

fs = {'f-o-aaa1111.html': ['', '', '2026-12-07']}
ok('発表のページを先に公開していて、報道のページは未公開なら添える', should_absorb('n1', 'o-aaa1111', {}, fs))
ok('発表のページが未公開なら添えない', not should_absorb('n1', 'o-bbb2222', {}, fs))
ok('報道のページを先に公開していたら添えない', not should_absorb('n1', 'o-aaa1111', {}, fs | {'f-n-n1.html': ['', '', '2026-12-07']}))
ok('記録に組があれば、発表のページの記録が消えたあとも添える', should_absorb('n1', 'o-ccc3333', {'n1': 'o-ccc3333'}, {}))
ok('記録に組があっても、報道のページを公開済みなら添えない（検証役の指摘）', not should_absorb('n1', 'o-ccc3333', {'n1': 'o-ccc3333'}, {'f-n-n1.html': ['', '', '2026-12-07']}))
ok('記録の組と別の発表には、記録だけでは添えない', not should_absorb('n1', 'o-ddd4444', {'n1': 'o-ccc3333'}, {}))
ab = {'n1': 'o-a', 'n2': 'o-b', 'n3': 'o-c'}
drop = prune_absorbed(ab, news_aids_now={'n1', 'n2'}, used_now={'n1'})
ok('データにあるのに添えなかった組は消し、使った組と古い組は残す', drop == ['n2'] and ab == {'n1': 'o-a', 'n3': 'o-c'})
if fails: sys.exit(1)
print('absorb: すべて合格')
