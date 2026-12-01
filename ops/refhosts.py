"""配信先ごとの「参照元の PV」の数え方（ops/metrics.py から使う）。

参照元のホスト（Cloudflare Web Analytics の refererHost）を、配信先のドメインそのものか、
そのサブドメインのときに数える。完全一致で数えていたころは、Bluesky の go.bsky.app、
Threads の www.threads.com、はてなブログの kajisoku.hatenadiary.jp、Facebook の
www.facebook.com が漏れ、「2週続けて0なら投稿の上限を半分」（docs/growth.md 5章）を
誤って当てるおそれがあった（2026-11-30 の週次で見つけ、2026-12-01 に直した）。
テストは ops/refhosts_test.py（PR の check で動く）。
"""

# 配信先 → ドメイン（サブドメインも含めて数える）
REF_DOMAINS = {
    'x': ['t.co', 'x.com', 'twitter.com'],
    'bsky': ['bsky.app'],
    'misskey': ['misskey.io'],
    'threads': ['threads.com', 'threads.net'],
    'instagram': ['instagram.com'],
    'facebook': ['facebook.com'],
    'tiktok': ['tiktok.com'],
    'youtube': ['youtube.com', 'youtu.be'],
    'note': ['note.com'],
    'hatena': ['hatena.ne.jp', 'hatenablog.com', 'hatenablog.jp', 'hatenadiary.jp', 'hatenadiary.com', 'hateblo.jp'],
}


def ref_source(host):
    """参照元のホストが、どの配信先のものかを返す（どれでもなければ None）。"""
    h = (host or '').strip().lower().rstrip('.')
    if not h:
        return None
    for src, doms in REF_DOMAINS.items():
        for d in doms:
            if h == d or h.endswith('.' + d):
                return src
    return None


def ref_counts(refs):
    """{ホスト: PV} から {配信先: PV} を作る。配信先はすべて出す（0 も）。"""
    out = {k: 0 for k in REF_DOMAINS}
    for host, pv in (refs or {}).items():
        src = ref_source(host)
        if src:
            out[src] += pv or 0
    return out
