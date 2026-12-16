"""報道の火事の id（ページ f-n-{id}.html）が、あとの保存で消えていないかを git の履歴から数える（2026-12-16・E036）。

使い方：git fetch --shallow-since=<日付> origin main のあと、python3 ops/lost_news.py <日付（UTC）>
daily の回が古い main から始まると、直前の回が保存した火事・id を上書きして消す（12/15 に実際に起きていた）。
30日より前の火事が記録から落ちるのは正しい動きなので数えない。
"""
import datetime, json, subprocess, sys

FILE = 'data/raw/news.json'


def lost(old, new, at):
    """old にあって new にない火事（30日の期限で落ちたものを除く）"""
    cut = (at - datetime.timedelta(days=29)).strftime('%Y-%m-%dT%H:%M')
    return [i for i, x in old.items() if i not in new and x['first'] > cut]


def git(*a):
    return subprocess.run(['git', *a], capture_output=True, text=True, check=True).stdout


def main(since):
    prev, saves, bad, gone = None, 0, 0, {}
    for line in git('log', '--reverse', '--format=%H %cI', '--since=' + since, '--', FILE).splitlines():
        c, at = line.split()
        cur = {x['id']: x for x in json.loads(git('show', f'{c}:{FILE}'))['incidents']}
        for i in cur:
            gone.pop(i, None)
        if prev is not None:
            saves += 1
            ids = lost(prev, cur, datetime.datetime.fromisoformat(at))
            bad += bool(ids)
            gone.update({i: prev[i] for i in ids})
        prev = cur
    print(f'保存 {saves}回のうち、前の保存の火事を消した回 {bad}回・いまも記録にない id {len(gone)}件')
    for i, x in gone.items():
        print(' ', i, x['first'][:16], x['city'], x.get('town') or '（町名なし）', x.get('building'))


if __name__ == '__main__':
    main(sys.argv[1])
