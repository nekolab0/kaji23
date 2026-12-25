"""受付サーバー（api.kajisoku.jp）の応答の失敗の割合（2026-12-25・E043）。

2026-12-24 に、受付サーバーの呼び出しの約94%が HTTP 500 だったことが Cloudflare の画面でわかった。
検査の M1 は1回つながれば合格なので、毎日の数字では気づけなかった。読むだけの口を続けて10回呼び、失敗の数を数える。
"""
import time, urllib.error, urllib.request

TRIES = 10
WARN_FAILS = 3          # 10回のうちこの回数以上失敗したら警告（1〜2回は一時的な不調とみる）


def fetch_status(url):
    """HTTP の番号を返す。つながらない・時間切れは None"""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'kaji23-metrics'}), timeout=10) as r:
            r.read()
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return None


def probe(url, tries=TRIES, fetch=fetch_status, wait=1.0):
    """続けて呼んだ HTTP の番号の一覧。最初の3回ともつながらなければ、作業環境から届かないとみて打ち切る"""
    out = []
    for i in range(tries):
        if i: time.sleep(wait)
        out.append(fetch(url))
        if len(out) == 3 and not any(out): break
    return out


def summarize(statuses):
    """{'tries', 'fails', 'by'}。一度もサーバーの応答がなければ None（不明）。
    403・407 だけのときは作業環境の通信の制限か WAF で、サーバーの失敗とは言えないので不明にする"""
    if not any(s is not None and s not in (403, 407) for s in statuses): return None
    by = {}
    for s in statuses:
        if s is None or s >= 400:
            k = 'つながらない' if s is None else f'HTTP {s}'
            by[k] = by.get(k, 0) + 1
    return {'tries': len(statuses), 'fails': sum(by.values()), 'by': by}


def line(h):
    if h is None: return '不明（受付サーバーに届かない）'
    by = '・'.join(f'{k} {n}回' for k, n in sorted(h['by'].items()))
    return f"{h['tries']}回のうち失敗 {h['fails']}回" + (f'（{by}）' if by else '')


def alert(h):
    """守る数字の警告の文。警告しないときは None"""
    if h is None or h['fails'] < WARN_FAILS: return None
    return f"受付サーバーの応答の失敗が多い（{line(h)}）。報告・口コミ・通知が使えていない疑い"
