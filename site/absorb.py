"""報道の火事を、先に公開した消防の発表のページ（f-o-）に添えるかの判定（改修 B の PR3・seo/decisions.md 2026-12-06）。
nation.py が使い、absorb_test.py が確かめる（check.yml）"""

def should_absorb(aid, oid, absorbed, first_seen):
    """報道 aid を発表 oid のページに添えるか。
    報道のページ f-n-{aid} を一度でも公開していたら添えない（公開済みの URL を移動ページにしない）。
    そのうえで、前の回に同じ組を添えていた（記録 absorbed）か、発表のページ f-{oid} を先に公開していたら添える"""
    if f'f-n-{aid}.html' in first_seen: return False
    return absorbed.get(aid) == oid or f'f-{oid}.html' in first_seen

def prune_absorbed(absorbed, news_aids_now, used_now):
    """記録の組のうち、報道がこの回のデータにあるのに添えなかったもの（町名がついた・発表が外れたなど）を消す。
    報道がもうデータにない組（古い分）は、移動ページの行き先のために残す。消した組の報道 id を返す"""
    drop = [a for a in absorbed if a in news_aids_now and a not in used_now]
    for a in drop: del absorbed[a]
    return drop
