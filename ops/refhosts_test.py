"""ops/refhosts.py のテスト（PR の check で動く。python3 ops/refhosts_test.py）"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from refhosts import ref_source, ref_counts

cases = {
    't.co': 'x', 'x.com': 'x', 'mobile.twitter.com': 'x',
    'bsky.app': 'bsky', 'go.bsky.app': 'bsky',
    'threads.com': 'threads', 'www.threads.com': 'threads', 'l.threads.com': 'threads', 'www.threads.net': 'threads',
    'l.instagram.com': 'instagram', 'www.instagram.com': 'instagram',
    'www.facebook.com': 'facebook', 'm.facebook.com': 'facebook', 'lm.facebook.com': 'facebook',
    'www.tiktok.com': 'tiktok', 'm.youtube.com': 'youtube', 'youtu.be': 'youtube',
    'note.com': 'note', 'b.hatena.ne.jp': 'hatena', 'kajisoku.hatenadiary.jp': 'hatena', 'kajisoku.hatenablog.com': 'hatena',
    'misskey.io': 'misskey', 'WWW.Threads.Com.': 'threads',
    # 似ているが別のドメインは数えない
    'notx.com': None, 'fakebsky.app': None, 'note.com.example.jp': None, 'kajisoku.jp': None, '': None, None: None,
    'www.bing.com': None, 'duckduckgo.com': None,
}
bad = [(h, want, ref_source(h)) for h, want in cases.items() if ref_source(h) != want]
for h, want, got in bad:
    print(f'NG {h!r}: 期待 {want} ・結果 {got}')

# 2026-11-30 の実データ（ops/analytics/latest.json の top_referers）
refs = {'t.co': 513, '': 142, 'kajisoku.jp': 101, 'www.bing.com': 47, 'www.facebook.com': 12, 'm.facebook.com': 4,
        'l.threads.com': 2, 'duckduckgo.com': 1, 'www.ecosia.org': 1, 'l.instagram.com': 1}
c = ref_counts(refs)
want = {'x': 513, 'facebook': 16, 'threads': 2, 'instagram': 1, 'bsky': 0, 'hatena': 0}
for k, v in want.items():
    if c.get(k) != v:
        bad.append(k); print(f'NG ref_counts[{k}]: 期待 {v} ・結果 {c.get(k)}')
if bad:
    sys.exit(1)
print(f'refhosts: {len(cases)} 件と実データの集計が合格')
