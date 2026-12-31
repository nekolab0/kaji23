# 読み物（ガイド記事）と、都道府県ごとの「火災の案内ダイヤル」一覧のページ
# build.py の名前空間で exec される（page・esc・SITE_NAME・SITE_URL・DIAL・RECORDS・bc_ld・push_box などを使う）
import datetime as _dt
import re as _re
exec((SITE / 'guide_art.py').read_text(encoding='utf-8'))   # 図・イラスト（オリジナルの SVG）

GUIDE_UPDATED = '2026-11-05'   # 一覧ページ用
# 記事ごとの公開日・更新日（記事を足しても、ほかの記事の更新日は変わらないように）
GUIDE_DATES = {'kajidoko': ('2026-11-05', '2026-11-08'), 'siren': ('2026-11-05', '2026-11-08'), '119': ('2026-11-05', '2026-11-08'), 'cause': ('2026-11-05', '2026-11-08'), 'taika-itoigawa': ('2026-11-08', '2026-11-08'), 'stats': ('2026-11-09', '2026-11-09'), 'jukeiki': ('2026-11-29', '2026-12-03'), 'shokaki': ('2026-11-29', '2026-11-29'), 'kanshin': ('2026-11-29', '2026-11-29'), 'kasai-hoken': ('2026-11-29', '2026-12-08'), 'coverage': ('2026-12-08', '2026-12-08'), 'stove': ('2026-12-09', '2026-12-09'), 'nenmatsu': ('2026-12-16', '2026-12-16'), 'kuruma': ('2026-12-20', '2026-12-20'), 'chinka': ('2026-12-22', '2026-12-22'), 'karekusa': ('2026-12-25', '2026-12-25'), 'shutsudo': ('2026-12-28', '2026-12-28'), 'tsuzuku': ('2026-12-31', '2026-12-31')}
GUIDE_OG = []   # og.js で記事ごとの OG 画像を作るための情報

# 外部のフリー素材（写真AC・イラストAC）。1200×675 に整えて site/assets/img/ に置き、dist/assets/img/ へコピーする
PHOTOS = {
    'kajidoko': ('g-kajidoko.png', '炎と煙が上がる家のイラスト', 'イラストAC'),
    'siren': ('g-siren.png', '赤い消防ポンプ自動車のイラスト', 'イラストAC'),
    '119': ('g-119.jpg', 'スマートフォンの画面に表示された「119」', '写真AC'),
    'cause': ('g-cause.png', 'こんろの鍋から火が上がるイラスト', 'イラストAC'),
    'stats': ('g-stats.png', '「火の用心」のイラスト', 'イラストAC No.643950'),
    'taika-itoigawa': ('g-taika-itoigawa.jpg', '糸魚川駅の駅舎と赤れんがの建物', '写真AC'),
    'kasai-hoken': ('g-kasai-hoken.jpg', '家と保険の書類と、電話をかける人のイラストと「火災保険の請求は、自分でできる」の文字', 'Canva（デザイン DAHdGukuB9E を書き出し）'),
    'coverage': ('g-coverage.jpg', '日本地図と虫めがねのイラストと「印が少ない＝火事が少ない？」の文字', 'Canva（デザイン DAHdGWhXqr0 を書き出し）'),
    'jukeiki': ('g-jukeiki.jpg', '天井に付いた白い住宅用火災警報器と「火災警報器、10年たっていませんか？」の文字', 'Canva（デザイン DAHcuLCAcG0 を書き出し）'),
    'stove': ('g-stove.jpg', '電気ストーブのそばに布団と洗濯物があるイラストと「電気ストーブも、火事になる」の文字', 'Canva（画像生成 MAHdNoiTJ4g をデザイン DAHdNwaXEJI に入れて書き出し）'),
    'kuruma': ('g-kuruma.jpg', 'ボンネットから煙が出ている車のイラストと「車から煙が出たら はなれて119番」の文字', 'いらすとや「故障した車のイラスト」 https://www.irasutoya.com/2013/07/blog-post_9910.html'),
    'chinka': ('g-chinka.jpg', '消防士がホースで放水しているイラストと「火事が消えるまで 何分？」の文字', 'いらすとや「消防士と消防車のイラスト」 https://www.irasutoya.com/2014/02/blog-post_3352.html'),
    'karekusa': ('g-karekusa.jpg', '枯れ草が燃え広がるイラストと「枯れ草や山の火事 多いのは何時？」の文字', 'いらすとや「野焼きのイラスト」 https://www.irasutoya.com/2014/12/blog-post_682.html'),
    'shutsudo': ('g-shutsudo.jpg', '急いで走る消防車のイラストと「消防車が出動！本当に火事？」の文字', 'いらすとや「急ぐ消防車のイラスト」 https://www.irasutoya.com/2015/12/blog-post_874.html'),
    'tsuzuku': ('g-tsuzuku.jpg', 'カレンダーを見て心配する人とサイコロのイラストと「火事は続く？それとも偶然？」の文字', 'いらすとや「カレンダーを見て焦る人のイラスト（女性）」 https://www.irasutoya.com/2018/01/blog-post_24.html ・「サイコロのイラスト」 https://www.irasutoya.com/2014/02/blog-post_5667.html'),
}

def photo(slug):
    """記事のアイキャッチ。画像ファイルがまだなければ None（オリジナルの SVG を使う）"""
    f, alt, src = PHOTOS.get(slug, (None, '', ''))
    if not f or not (SITE / 'assets' / 'img' / f).exists():
        return None
    return f'<img src="assets/img/{f}" width="1200" height="675" alt="{esc(alt)}" decoding="async">'

def _src(items):
    return ('<section class="section" aria-labelledby="src"><h2 id="src">出典・参考</h2><ul class="plain">'
            + ''.join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{esc(n)} ↗</a></li>' for n, u in items) + '</ul></section>')

def _article_ld(slug, title, desc):
    pub, mod = GUIDE_DATES.get(slug, (GUIDE_UPDATED, GUIDE_UPDATED))
    return {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc,
            "datePublished": pub, "dateModified": mod, "inLanguage": "ja", "image": [f'{SITE_URL}/og/g-{slug}.png'],
            "author": {"@type": "Organization", "@id": ORG_ID, "name": SITE_NAME, "url": SITE_URL + '/'},
            "publisher": {"@type": "Organization", "@id": ORG_ID, "name": SITE_NAME}, "mainEntityOfPage": f'{SITE_URL}/g-{slug}.html'}

def _kind_stats(days=30):
    """火事速の記録（直近30日）の種別ごとの件数"""
    today = max((r['day'] for r in RECORDS), default=None)
    if not today: return [], 0
    since = (_dt.date.fromisoformat(today) - _dt.timedelta(days=days)).isoformat()
    rs = [r for r in RECORDS if r['day'] > since]
    def norm(k):
        if not k: return None
        if '車' in k: return '車両火災'
        if '林野' in k or '山林' in k: return '林野火災'
        if '枯' in k or '草' in k: return '枯草火災'
        if k in ('その他火災', 'その他', '船舶火災', '航空機火災'): return 'その他の火災'
        return '建物火災'   # 住宅・共同住宅・店舗・工場など
    c = collections.Counter(n for n in (norm(rec_kind(r)) for r in rs) if n)
    return c.most_common(8), sum(c.values())

def _plain_len(html):
    return len(_re.sub(r'<[^>]+>|\s', '', html))


# ---------- 防災グッズの物販アフィリエイト（site/affiliate.json） ----------
import json as _json
from urllib.parse import urlparse as _urlparse
AFF = _json.loads((SITE / 'affiliate.json').read_text(encoding='utf-8'))
_AFF_HOSTS = set(AFF.get('allowed_hosts', []))
_AFF_SHOPS = (('amazon', 'Amazonで見る'), ('rakuten', '楽天市場で見る'), ('yahoo', 'Yahoo!ショッピングで見る'), ('service', 'サービスの詳細を見る'))
def _aff_ok(u):
    pu = _urlparse(u)
    return pu.scheme == 'https' and pu.hostname in _AFF_HOSTS
AFF_ITEMS = {}
for _it in AFF.get('items', []):
    _ln = {k: (v or '').strip() for k, v in (_it.get('links') or {}).items() if (v or '').strip()}
    for _u in list(_ln.values()) + ([_it['img']] if _it.get('img') else []):
        if not _aff_ok(_u):
            raise SystemExit(f'affiliate.json の {_it.get("id")} に使えない URL があります: {_u}')
    if _ln:
        AFF_ITEMS[_it['id']] = dict(_it, links=_ln)
for _k, _u in (AFF.get('impression') or {}).items():
    if not _aff_ok(_u):
        raise SystemExit(f'affiliate.json の impression.{_k} に使えない URL があります: {_u}')
AFF_ACTIVE = bool(AFF_ITEMS)

def aff_box(slug):
    """読み物の本文の後に出す PR の枠。リンクが1つもなければ空"""
    ids = [i for i in (AFF.get('pages') or {}).get(slug, []) if i in AFF_ITEMS]
    if not ids:
        return ''
    lis, shops = [], set()
    for i in ids:
        it = AFF_ITEMS[i]
        shops |= set(it['links'])
        btns = ''.join(f'<a class="btn aff-btn" href="{esc(it["links"][k])}" rel="sponsored nofollow noopener" referrerpolicy="no-referrer-when-downgrade" target="_blank" data-aff="{esc(i)}:{k}">{n}</a>' for k, n in _AFF_SHOPS if k in it['links'])
        img = f'<img class="aff-img" src="{esc(it["img"])}" width="96" height="96" alt="" loading="lazy" decoding="async">' if it.get('img') else ''
        lis.append(f'<li class="aff-item{" aff-has-img" if img else ""}">{img}<div><p class="aff-name">{esc(it["name"])}</p><p class="small">{esc(it.get("why", ""))}</p><p class="aff-btns">{btns}</p></div></li>')
    imp = ''.join(f'<img src="{esc(u)}" width="1" height="1" alt="" loading="lazy" style="border:0;position:absolute">' for k, u in (AFF.get('impression') or {}).items() if k in shops)
    service = all(AFF_ITEMS[i].get('kind') == 'service' for i in ids)
    head = '紹介しているサービス' if service else '備えに使えるもの'
    note = (f'このリンクから申し込まれると、{SITE_NAME}に紹介料が入ることがあります。' if service else
            f'このリンクから商品が購入されると、{SITE_NAME}に紹介料が入ることがあります。価格・在庫はリンク先でご確認ください。')
    return (f'<aside class="aff" aria-label="広告（PR）"><p class="aff-h"><span class="aff-pr">PR</span>{head}</p>'
            f'<ul class="plain aff-list">{"".join(lis)}</ul><p class="small muted">{note}</p>{imp}</aside>')

def jukeiki_checker():
    """g-jukeiki の「製造年月から交換の目安を調べる」（2026-12-03・backlog 6.0）。計算はブラウザで、入力はどこにも送らない"""
    y0 = _dt.date.today().year
    ys = ''.join(f'<option value="{y}">{y}年</option>' for y in range(y0, y0 - 26, -1))
    ms = ''.join(f'<option value="{m}">{m}月</option>' for m in range(1, 13))
    return f'''<div class="g-tool" id="jk-tool">
<p class="g-tool-h">製造年月から、交換の目安を調べる</p>
<p class="small">本体（ふたの内側や裏）に書かれた<strong>製造年月</strong>を選んでください。目安は「設置から10年」です。いつ付けたか分からないときは、製造年月で数えます。</p>
<form id="jk-form" class="g-tool-f"><label>製造年 <select id="jk-y" required><option value="">選ぶ</option>{ys}<option value="old">{y0 - 25}年より前</option></select></label>
<label>月 <select id="jk-m"><option value="">分からない</option>{ms}</select></label>
<button type="submit" class="btn">調べる</button></form>
<p id="jk-out" class="g-tool-out" role="status" aria-live="polite"></p>
<noscript><p class="small">この道具は JavaScript で動きます。製造年に10を足した年が、交換の目安の年です。</p></noscript>
<p class="small muted">選んだ年月は、このページの中で計算するだけで、どこにも送りません。</p>
</div>
<script>(function(){{
/*jk-calc*/function jkCalc(yv,mv,n){{if(!yv)return['','製造年を選んでください。'];
if(yv==='old')return['over','製造から25年以上たっています。交換の目安（10年）を大きく過ぎているので、鳴るかどうかにかかわらず、本体ごとの交換をおすすめします。'];
var y=+yv,ny=n.getFullYear(),nm=n.getMonth()+1,m=mv?+mv:(y===ny?nm:6),el=(ny-y)*12+(nm-m),ey=y+10,lim=ey+'年'+(mv?m+'月':'')+'ごろ';
if(el<0)return['','まだ来ていない年月です。選び直してください。'];
var age=el<12?'1年未満':'約'+Math.floor(el/12)+'年',left=120-el;
if(left<=0)return['over','製造から'+age+'。交換の目安（'+lim+'）'+(left<0?'を過ぎています':'になりました')+'。ボタンを押して鳴っても、部品の劣化で火事に気づかないおそれがあります。本体ごとの交換をおすすめします。'];
if(left<=24)return['soon','製造から'+age+'。交換の目安は'+lim+'（あと'+(left<12?left+'か月':'約'+Math.floor(left/12)+'年')+'）です。そろそろ交換の準備を。それまでは年1〜2回、ボタンで点検してください。'];
return['ok','製造から'+age+'。交換の目安は'+lim+'です。それまでは年1〜2回、ボタンで点検してください。'];}}/*jk-end*/
var f=document.getElementById('jk-form');if(!f)return;f.addEventListener('submit',function(e){{e.preventDefault();
var o=document.getElementById('jk-out'),r=jkCalc(document.getElementById('jk-y').value,document.getElementById('jk-m').value,new Date());
o.className='g-tool-out'+(r[0]?' '+r[0]:'');o.textContent=r[1];
}});}})();</script>'''


def g_quiz(q, choices, ans, exp, label='クイズ'):
    """記事の中のクイズ（2026-12-22 運営者の指示）。ans は正解の番号（0から）。exp は答えの説明（HTML）。選ぶと正解と説明が開く。JavaScript が動かなくても「答えを見る」で読める"""
    if not 0 <= ans < len(choices): raise ValueError(f'g_quiz: 正解の番号が選択肢の外です（{q}）')
    lis = ''.join(f'<li><button type="button" class="g-quiz-c"{" data-ok" if i == ans else ""}>{esc(c)}</button></li>' for i, c in enumerate(choices))
    return (f'<div class="g-quiz"><p class="g-quiz-h">{esc(label)}</p><p class="g-quiz-q">{esc(q)}</p><ul class="g-quiz-cs">{lis}</ul>'
            f'<p class="g-quiz-r" role="status" aria-live="polite"></p><details><summary>答えを見る</summary><p><strong>答え：{esc(choices[ans])}</strong></p><p>{exp}</p></details></div>')


G_QUIZ_JS = '''<script>document.querySelectorAll('.g-quiz').forEach(function(z){var b=z.querySelectorAll('.g-quiz-c');b.forEach(function(c){c.addEventListener('click',function(){
var ok=c.hasAttribute('data-ok');b.forEach(function(x){x.disabled=true;if(x.hasAttribute('data-ok'))x.classList.add('ok');});if(!ok)c.classList.add('ng');
z.querySelector('.g-quiz-r').textContent=ok?'正解です！':'残念！正解はこちら';z.querySelector('details').open=true;});});});</script>'''


def guide_article(slug, title, h1, desc, lead, body, sources, related, art=None):
    """読み物のページ。art: {'hero': SVG, 'points': [要点], 'figs': {見出しの一部: 図のHTML}, 'warn': [見出しの一部], 'tip': [見出しの一部],
    'quiz': 冒頭のクイズ（g_quiz）, 'parts': {名前: HTML}}。parts は本文の <!--part:名前--> の場所に入る（図をクイズの答えより後に出したいときなど）"""
    art = art or {}
    # 見出しに番号の id を振り、目次を作る。図は対応する見出しの直後に差し込む
    toc, n = [], [0]
    def h2(m):
        n[0] += 1; t = m.group(1); hid = f'h{n[0]}'; toc.append((hid, _re.sub('<[^>]+>', '', t)))
        extra = ''.join(f for k, f in (art.get('figs') or {}).items() if k in t)
        return f'<h2 id="{hid}">{t}</h2>{extra}'
    body2 = _re.sub(r'<h2>(.*?)</h2>', h2, body)
    for k in art.get('warn', []): body2 = _re.sub(r'<section class="section">(<h2 id="h\d+">[^<]*' + _re.escape(k) + ')', r'<section class="section g-warn">\1', body2)
    for k in art.get('tip', []): body2 = _re.sub(r'<section class="section">(<h2 id="h\d+">[^<]*' + _re.escape(k) + ')', r'<section class="section g-tip">\1', body2)
    body2 = _re.sub(r'<!--part:([\w-]+)-->', lambda m: art['parts'][m.group(1)], body2)
    mins = max(1, round(_plain_len(body) / 500))
    pts = ''.join(f'<li>{p_}</li>' for p_ in art.get('points', []))
    points = f'<aside class="g-points" aria-label="この記事でわかること"><p class="g-points-h">この記事でわかること</p><ul>{pts}</ul></aside>' if pts else ''
    tocs = ''.join(f'<li><a href="#{hid}">{esc(t)}</a></li>' for hid, t in toc)
    toc_html = f'<nav class="g-toc" aria-label="目次"><p class="g-toc-h">目次</p><ol>{tocs}</ol></nav>' if len(toc) >= 3 else ''
    hero = f'<figure class="g-hero">{art["hero"]}</figure>' if art.get('hero') else ''
    rel = ''.join(f'<li><a href="g-{esc(s_)}.html">{esc(t_)}</a></li>' for s_, t_ in related)
    cta = f'''<aside class="g-cta"><p class="g-cta-h">あなたの町の「いまの火事」を見る</p>
<p>都道府県・市区町村・町名で検索すると、その町の報道・消防の発表・近所の人の報告をまとめて見られます。町のページの「火事を通知で受け取る」で、次に火事があったときにスマホへ知らせることもできます。</p>
<p><a class="btn" href="index.html">町名で検索する</a></p></aside>'''
    html = f'''<section class="hero"><div class="wrap">
  <p class="crumb"><a href="index.html">トップ</a> ／ <a href="guide.html">火事の調べ方・備え</a></p>
  <h1>{esc(h1)}</h1>
  <p class="lead">{lead}</p>
  <p class="small muted">{SITE_NAME}編集部　更新：{GUIDE_DATES.get(slug, (0, GUIDE_UPDATED))[1].replace("-", "/")}　約{mins}分で読めます</p>
</div></section>
<div class="wrap article">
{hero}
{art.get('quiz', '')}
{points}
{toc_html}
{body2}
{G_QUIZ_JS if 'class="g-quiz"' in body2 + art.get('quiz', '') else ''}
{aff_box(slug)}
{cta}
{_src(sources)}
<section class="section" aria-labelledby="more"><h2 id="more">あわせて読みたい</h2><ul class="plain">{rel}<li><a href="quiz.html">火事・防災クイズに挑戦する（1回5問）</a></li><li><a href="guide.html">火事の調べ方・備えの記事一覧</a></li></ul></section>
</div>'''
    GUIDE_OG.append({'slug': slug, 'h1': h1, 'hero': art.get('hero', '')})
    return page(f'g-{slug}', f'{title}｜{SITE_NAME}', desc, html, og_image=f'og/g-{slug}.png', ld_extra=[bc_ld([('火事の調べ方・備え', 'guide.html'), (h1, None)]), _article_ld(slug, title, desc)])


# ---------- 火事が多い月・曜日・時間帯（g-stats.html） ----------
# SEO 担当の決定（2026-11-07）：月・季節は消防庁の公的な統計で示す。火事速の記録は収録元が増え続けているので
# 月ごとの件数は季節の根拠にしない。記録は時間帯・曜日・直近の件数にだけ使い、「収録分のみ」と明記する
NAT_MONTH = [3761, 3277, 3634, 3289, 3261, 2585, 2618, 3248, 2605, 2512, 2579, 3772]   # 令和6年 月別出火件数（確定値）
NAT_HOUR2 = [1518, 1254, 1309, 1755, 3105, 4953, 4967, 4860, 4007, 3223, 2438, 1861]   # 0〜1時台…22〜23時台（不明 1,891件を除く）
NAT_SRC = ('総務省消防庁「令和6年（1～12月）における火災の状況（確定値）」', 'https://www.fdma.go.jp/pressrelease/statistics/items/cfff9e3173795eb802e15902ab9b9a348f3259ad.pdf')
WDAY = '月火水木金土日'

def _own_times():
    """消防本部の出動情報（火事速の記録）の出動時刻"""
    try: F = json.loads((RAW / 'official_archive.json').read_text(encoding='utf-8'))['fires']
    except (OSError, ValueError, KeyError): return []
    out = []
    for x in F.values():
        if unusable(x): continue   # 火事ではない取り込み・ほかの都道府県の発表（outside.py）
        try: out.append(datetime.datetime.fromisoformat(x[5].replace('Z', '+00:00')).astimezone(JST))
        except (TypeError, ValueError, IndexError): pass
    return out

def stats_article():
    ts = _own_times()
    n = len(ts)
    h2 = [0] * 12; wd = [0] * 7
    for t in ts: h2[t.hour // 2] += 1; wd[t.weekday()] += 1
    since = min(ts) if ts else None
    now = datetime.datetime.now(JST)
    n30 = sum(1 for t in ts if now - t <= datetime.timedelta(days=30))
    total = sum(NAT_MONTH)
    winter_spring = NAT_MONTH[11] + NAT_MONTH[0] + NAT_MONTH[1] + NAT_MONTH[2] + NAT_MONTH[3] + NAT_MONTH[4]
    day = sum(NAT_HOUR2[5:8]); known = sum(NAT_HOUR2)
    own_day = sum(h2[5:8])
    wmax = max(range(7), key=lambda i: wd[i]) if n else 0
    wmin = min(range(7), key=lambda i: wd[i]) if n else 0
    sp = f'{since.year}年{since.month}月' if since else ''
    month_rows = ''.join(f'<tr><td>{i + 1}月</td><td class="num">{v:,}件</td></tr>' for i, v in enumerate(NAT_MONTH))
    hour_rows = ''.join(f'<tr><td>{i * 2}〜{i * 2 + 1}時台</td><td class="num">{v:,}件</td><td class="num">{h2[i]:,}件</td></tr>' for i, v in enumerate(NAT_HOUR2))
    wd_rows = ''.join(f'<tr><td>{WDAY[i]}曜日</td><td class="num">{wd[i]:,}件</td></tr>' for i in range(7))
    body = f'''<section class="section"><h2>火事が多い月・季節は冬〜春（12月・1月・3月）</h2>
<p>2024年（令和6年）に全国で起きた火事は<strong>{total:,}件</strong>。月別にみると、<strong>12月（{NAT_MONTH[11]:,}件）・1月（{NAT_MONTH[0]:,}件）・3月（{NAT_MONTH[2]:,}件）</strong>が多く、少ないのは10月（{NAT_MONTH[9]:,}件）でした。</p>
<p>冬（12〜2月）と春（3〜5月）の6か月で全体の約{round(winter_spring / total * 100)}％。消防白書は、山林の火事（林野火災）が多いのは「降水量が少なく空気が乾燥し、強風が吹く時期」だとしています。</p>
<p>冬は暖房を使うので、家の中の火事にも注意が要ります（<a href="g-stove.html">ストーブの火事、いちばん多いのは電気ストーブ</a>）。</p>
<p>火事速の記録では、年末の12月28・29日ごろに火事が多く、お正月の三が日は少なくなります（<a href="g-nenmatsu.html">年末は火事が多く、お正月の三が日は少ない</a>）。</p>
<details class="g-data"><summary>月別の件数（表）</summary><div class="tbl-wrap"><table class="tbl"><thead><tr><th>月</th><th>件数</th></tr></thead><tbody>{month_rows}</tbody></table></div></details></section>
<section class="section"><h2>火事が多い時間帯は昼の10時〜15時台</h2>
<p>時間帯別では、<strong>10〜15時台の6時間に全体の約{round(day / known * 100)}％</strong>が集中しています。いちばん少ないのは深夜2〜3時台（{NAT_HOUR2[1]:,}件）です（時刻がわからない火事を除く）。</p>
<p>火事速が記録した消防本部の出動情報（{n:,}件）でも、10〜15時台が約{round(own_day / n * 100) if n else 0}％と、同じ傾向でした。車の火事は、とくに昼間に多くなります（<a href="g-kuruma.html">車の火事は、昼間と平日に多い</a>）。</p>
<details class="g-data"><summary>時間帯別の件数（表）</summary><div class="tbl-wrap"><table class="tbl"><thead><tr><th>時間帯</th><th>全国（2024年）</th><th>火事速の記録</th></tr></thead><tbody>{hour_rows}</tbody></table></div></details></section>
<section class="section"><h2>火事が多い曜日は？差は小さい（火事速の記録）</h2>
<p>全国の統計には、すべての火事の曜日別の件数はありません（放火だけは公表されていて、日曜・月曜・土曜がやや多い）。</p>
<p>火事速の記録（収録分のみ・{n:,}件）では、多いのは{WDAY[wmax]}曜日（{wd[wmax]:,}件）、少ないのは{WDAY[wmin]}曜日（{wd[wmin]:,}件）で、<strong>曜日による差は大きくありません</strong>。曜日に関係なく、毎日気をつける必要があります。ただし車の火事だけを見ると、平日のほうが多くなっていました（<a href="g-kuruma.html">車の火事は、昼間と平日に多い</a>）。</p>
<details class="g-data"><summary>曜日別の件数（火事速の記録）</summary><div class="tbl-wrap"><table class="tbl"><thead><tr><th>曜日</th><th>件数</th></tr></thead><tbody>{wd_rows}</tbody></table></div></details></section>
<section class="section"><h2>多い時期・時間に気をつけたいこと</h2>
<ul>
<li><strong>冬〜春の乾燥した日・風の強い日</strong>は、たき火や屋外での火の使用を控える。原因の上位には、たばこ・たき火・こんろが並びます（<a href="g-cause.html">火事の原因ランキング</a>）</li>
<li><strong>昼の調理中</strong>は、こんろから離れるときに必ず火を消す</li>
<li>寝る前・出かける前に、たばこの火や暖房器具を確かめる</li>
<li>住宅用火災警報器が鳴るか、ときどきテストする</li>
</ul>
<p>点検と交換の目安は<a href="g-jukeiki.html">住宅用火災警報器（火災報知器）の交換は10年が目安</a>に、家の消火器の選び方は<a href="g-shokaki.html">住宅用消火器の選び方</a>にまとめています。</p></section>
<section class="section"><h2>いま、どこで火事が起きているか</h2>
<p>火事速が直近30日に記録した火事は<strong>{n30:,}件</strong>（消防本部の出動情報のうち、収録している分）。いまの火事は<a href="map.html">火事マップ</a>と<a href="index.html">トップ</a>で確かめられます。</p></section>
<p class="small muted">「火事速の記録」は、全国の消防本部が出している出動情報のうち火事速が収録している分（{sp}以降、{n:,}件。{now.month}月{now.day}日時点）で、すべての火事ではありません。収録元は増え続けているため、月ごとの件数の比較には使っていません。</p>'''
    entry = ('stats', '火事が多い月・時期・時間帯・曜日は？消防庁の統計（2024年）と火事速の記録',
             '火事が多い月・時期・時間帯・曜日は？',
             f'火事が多いのは12月・1月・3月、時間帯は昼の10〜15時台。消防庁の統計（2024年・{total:,}件）と、火事速が記録した消防の出動情報（{n:,}件）から、火事が起きやすい時期・時間帯・曜日をグラフで紹介します。',
             '火事が多いのは何月？何時ごろ？消防庁がまとめた2024年の全国の統計と、火事速が記録した消防本部の出動情報から、火事が起きやすい時期・時間帯・曜日をグラフでまとめます。',
             body, [NAT_SRC, ('令和7年版 消防白書「火災の状況」', 'https://www.fdma.go.jp/publication/hakusho/r7/chapter1/section1/para1/69224.html'), ('令和7年版 消防白書「火災種別ごとの状況」', 'https://www.fdma.go.jp/publication/hakusho/r7/chapter1/section1/para1/69235.html')],
             [('cause', '火事の原因ランキング'), ('kajidoko', '今どこで火事か調べる方法'), ('karekusa', '枯れ草や山の火事、いちばん多いのは何時？'), ('tsuzuku', '「最近、火事が多い」は本当？火事は続くのか'), ('coverage', '火事の記録が少ない地域＝火事が少ない、ではない'), ('taika-itoigawa', '糸魚川大火（2016年）とは')])
    art = {'hero': photo('stats'),
           'points': [f'多い月は<strong>12月・1月・3月</strong>。冬〜春の6か月で全体の約{round(winter_spring / total * 100)}％', f'多い時間帯は<strong>昼の10〜15時台</strong>（全体の約{round(day / known * 100)}％）。少ないのは深夜2〜3時台', '曜日による差は小さい（火事速の記録）'],
           'figs': {'多い月・季節は': fig(art_cols([(f'{i + 1}', v) for i, v in enumerate(NAT_MONTH)], '月別の火事の件数（全国・2024年）', 3, '単位：件・月'), '出典：総務省消防庁'),
                    '多い時間帯は': fig(art_cols([(str(i * 2), v) for i, v in enumerate(NAT_HOUR2)], '時間帯別の件数（全国・2024年）', 3, '数字は〇時台から2時間'), '出典：総務省消防庁'),
                    '多い曜日は': fig(art_cols([(WDAY[i], wd[i]) for i in range(7)], f'曜日別の件数（火事速の記録 {n:,}件）', 2), '火事速の記録（収録分のみ）')},
           'tip': ['気をつけたいこと']}
    return entry, art

def guide_pages():
    pages = {}
    stats, n30 = _kind_stats()
    stat_rows = ''.join(f'<tr><td>{esc(k)}</td><td class="num">{v}件</td></tr>' for k, v in stats)
    G = [
      ('kajidoko', '近くで火事？今どこで火事か調べる方法5つ（サイレン・煙が気になったとき）', '今どこで火事？を調べる方法5つ',
       'サイレンや煙に気づいたとき、どこで火事が起きているかを調べる方法を5つ紹介します。消防の案内ダイヤル、自治体の火災メール、X・ニュース、火事速の町名検索の使い分けと、やってはいけないこと。',
       'サイレンが続けて聞こえる、煙が見える。「どこで火事？」と気になったときに、落ち着いて場所を確かめる方法をまとめました。',
       f'''<section class="section"><h2>まず：火や煙が目の前に見えたら、すぐ119番</h2>
<p>自分の家や近所で火や煙が見えているなら、調べる前に<strong>119番</strong>です。「誰かがもう通報しただろう」と思わず、見つけた人が通報してください。伝え方は<a href="g-119.html">119番通報の伝え方</a>にまとめています。</p>
<p>一方で、<strong>「どこで火事か知りたい」だけで119番にかけるのはやめてください。</strong>本当に助けが必要な人の通報がつながりにくくなります。場所を確かめたいときは、次の方法を使います。</p></section>
<section class="section"><h2>1. 消防本部の「案内ダイヤル」に電話する</h2>
<p>多くの消防本部は、いま出動している火災・災害を自動音声で案内する電話（災害案内ダイヤル・テレホンサービス）を用意しています。いちばん確実な一次情報です。全国の番号は<a href="dial-list.html">都道府県別の案内ダイヤル一覧</a>から探せます。</p></section>
<section class="section"><h2>2. 自治体・消防本部の「火災メール」やWebの出動情報を見る</h2>
<p>市町村によっては、火災が起きると町名入りでメールを配信したり、Webに出動情報を載せたりしています。住んでいる地域で登録しておくと、次から真っ先に分かります。各市区町村のページに、わかっている公式の出動情報ページを載せています。「鎮火」のお知らせが出るまでの時間は<a href="g-chinka.html">火事が消えるまで、何分かかる？</a>で紹介しています。</p></section>
<section class="section"><h2>3. 火事速で町名を検索する</h2>
<p>{SITE_NAME}では、<a href="index.html">トップの検索</a>から都道府県・市区町村・町名を入れると、その町の火事の報道、消防の発表、近所の人のサイレン・煙の報告をまとめて見られます。気づいたことをボタンひとつで共有することもできます。</p>
<p>よく見る町は、ページの「火事を通知で受け取る」ボタンで登録しておくと、次に火事があったときに通知が届きます。</p></section>
<section class="section"><h2>4. X（旧Twitter）やニュースで町名＋「火事」を検索する</h2>
<p>近くの人が写真や動画を投稿していることがあります。各町のページの「Xで見る」「Yahoo!リアルタイム検索」のボタンから、町名と「火事」で検索した結果を開けます。ただし、投稿は確認された情報ではありません。古い写真の使い回しや、別の場所の火事のこともあります。</p></section>
<section class="section"><h2>5. 煙の方角と、サイレンの音で見当をつける</h2>
<p>消防車は火災出動のときに「ウーウー」に鐘の「カンカン」を合わせて鳴らすことが多く、救急車は「ピーポー」です。音の違いは<a href="g-siren.html">サイレンの見分け方</a>で説明しています。</p></section>
<section class="section"><h2>やってはいけないこと</h2>
<ul class="plain"><li>確かめるための119番・110番</li><li>現場に見に行くこと（消防活動の妨げになり、煙を吸う危険もあります）</li><li>被害にあった家の人がわかる写真や、根拠のない原因（放火など）を投稿・拡散すること</li></ul></section>''',
       [('総務省消防庁「119番通報について」', 'https://www.fdma.go.jp/'), ('東京消防庁「119番通報」', 'https://www.tfd.metro.tokyo.lg.jp/lfe/119/119.html')],
       [('siren', 'サイレンの見分け方'), ('119', '119番通報の伝え方'), ('cause', '火事の原因ランキング')]),
      ('siren', '消防車のサイレン「ウーウーカンカン」の意味は？救急車・パトカーとの違い', 'サイレンの見分け方（消防車・救急車）',
       '消防車の「ウーウー」と鐘の「カンカン」はどう使い分けられているのか。火災出動・救助出動・救急車の音の違いと、近くでサイレンが鳴ったときに火事かどうかを確かめる方法。',
       'サイレンが聞こえたとき、それが火事なのか救急なのかは、音である程度見分けられます。ただし使い分けは消防本部ごとに違うので、目安として読んでください。',
       '''<section class="section"><h2>消防車：「ウーウー」と鐘の「カンカン」</h2>
<p>消防車は、サイレンの「ウーウー」と、鐘（警鐘）の「カンカン」を組み合わせて鳴らします。多くの消防本部では、<strong>火災に出動するときはサイレンと鐘をいっしょに</strong>鳴らし、救助や警戒など火災以外の出動ではサイレンだけにする、といった使い分けをしています。</p>
<p>たとえば秋田市消防本部は、火災出動は「ウーウーカンカン」、救助出動など火災以外は「ウーウー」と、音で災害の種類が分かるように運用を変えたと案内しています。鐘だけを鳴らして走るのは、火災予防の巡回や、現場から引き上げるときなどに使われることがあります。</p></section>
<section class="section"><h2>救急車：「ピーポー」</h2>
<p>救急車は「ピーポー」というサイレンです。救急車の近くで消防車の音が混ざるときは、救急に消防隊が一緒に向かう出動（はしご車で救助するときなど）の場合もあります。</p></section>
<section class="section"><h2>パトカー：「ウー」の連続音</h2>
<p>パトカーは「ウー」という連続音で、消防車の鐘の音はありません。</p></section>
<section class="section"><h2>「カンカン」が聞こえたら、火事かどうかを確かめるには</h2>
<p>鐘が混ざる音が続くときは、近くで火災出動がある可能性があります。場所を確かめるには、<a href="dial-list.html">消防本部の案内ダイヤル</a>や、<a href="index.html">火事速の町名検索</a>を使ってください。確かめるための119番は使わないでください。くわしくは<a href="g-kajidoko.html">今どこで火事か調べる方法</a>にまとめています。</p></section>''',
       [('秋田市「消防車両のサイレン吹鳴方法を変更します」', 'https://www.city.akita.lg.jp/shobo/oshirase/1012634.html'), ('乗りものニュース「消防車『カンカン』の意味」', 'https://trafficnews.jp/post/75896')],
       [('kajidoko', '今どこで火事か調べる方法'), ('119', '119番通報の伝え方'), ('shutsudo', '消防車が出動！本当に火事だったのは何割？')]),
      ('119', '火事を見つけたら：119番通報の伝え方（聞かれる順番と答え方）', '119番通報の伝え方（火事のとき）',
       '火事を見つけたときの119番通報で聞かれることと答え方。「火事です」→住所→燃えているもの→通報者の名前。携帯電話からの注意点、住所がわからないときの伝え方。',
       '119番では、聞かれる順番が決まっています。順番どおりに答えれば、あわてていても必要なことが伝わります。',
       '''<section class="section"><h2>聞かれる順番</h2>
<ol class="plain"><li><strong>「火事ですか、救急ですか」</strong> → 「火事です」</li>
<li><strong>「住所はどこですか」</strong> → 市区町村から、町・丁目・番地、建物名・部屋番号まで</li>
<li><strong>「何が燃えていますか」</strong> → 「2階の部屋が燃えています」「車が燃えています」など</li>
<li><strong>逃げ遅れた人・けが人がいるか</strong>、通報している人の名前と電話番号</li></ol>
<p>聞き間違いを防ぐために、住所などを2回聞かれることがあります。</p></section>
<section class="section"><h2>住所がわからないとき</h2>
<p>外出先などで住所がわからないときは、近くの<strong>交差点の名前、目立つ建物・お店、電柱の番号</strong>などを伝えます。同じ町名が別の市にあることもあるので、最初に市区町村名を伝えてください。</p></section>
<section class="section"><h2>携帯電話からかけるとき</h2>
<p>通報のあと、消防から確認の電話がかかってくることがあります。消防車が着くまで電源を切らず、つながる状態にしておいてください。</p></section>
<section class="section"><h2>通報のあと</h2>
<p>自分の安全を最優先に、煙を吸わないよう低い姿勢で離れます。消火器で消せるのは、火が天井に届く前までが目安です。</p></section>''',
       [('東京消防庁「119番通報」', 'https://www.tfd.metro.tokyo.lg.jp/lfe/119/119.html'), ('千葉県「119番のかけ方」', 'https://www.pref.chiba.lg.jp/bousaik/jibun/koudou/119kakekata.html')],
       [('kajidoko', '今どこで火事か調べる方法'), ('cause', '火事の原因ランキング'), ('shutsudo', '消防車が出動！本当に火事だったのは何割？')]),
      ('cause', '火事の原因ランキング：1位はたばこ（令和6年・消防白書）と、身近な火事の傾向', '火事の原因ランキング（消防白書）',
       '令和6年に全国で起きた火事は37,141件、1日当たり約102件。原因の1位はたばこ、2位たき火、3位こんろ（令和7年版消防白書）。火事速の記録から見た直近の火事の種類も紹介します。',
       '全国では、1日に100件ほどの火事が起きています。どんな原因が多いのかを知ると、家でできる備えが見えてきます。',
       f'''<section class="section"><h2>全国の火事は1年で37,141件</h2>
<p>令和7年版消防白書によると、令和6年（2024年）中に全国で起きた火事は<strong>37,141件</strong>でした。1日当たり約102件、およそ14分に1件の割合です。</p></section>
<section class="section"><h2>原因の上位3つ</h2>
<details class="g-data"><summary>数字で見る</summary><table class="tbl"><thead><tr><th>順位</th><th>原因</th><th>件数（令和6年）</th></tr></thead><tbody>
<tr><td>1</td><td>たばこ</td><td class="num">3,058件</td></tr><tr><td>2</td><td>たき火</td><td class="num">2,781件</td></tr><tr><td>3</td><td>こんろ</td><td class="num">2,718件</td></tr></tbody></table></details></section>
<section class="section"><h2>家でできる備え</h2>
<ul class="plain"><li><strong>たばこ</strong>：寝たばこをしない。灰皿に水を入れ、吸い殻をためない</li>
<li><strong>たき火</strong>：風の強い日・乾燥した日はしない。その場を離れない。消火用の水を用意する（<a href="g-karekusa.html">枯れ草や山の火事が多い時間</a>）</li>
<li><strong>こんろ</strong>：火をつけたまま離れない。鍋の油が少ない揚げ物に注意。こんろの周りに燃えやすいものを置かない</li>
<li><strong>ストーブ</strong>：寝るとき・出かけるときは消す。布団や洗濯物を近づけない（<a href="g-stove.html">ストーブの火事、いちばん多いのは電気ストーブ</a>）</li>
<li><strong>住宅用火災警報器</strong>：設置から10年たったものは交換の目安です</li></ul>
<p>くわしくは<a href="g-jukeiki.html">住宅用火災警報器（火災報知器）の交換は10年が目安</a>と<a href="g-shokaki.html">住宅用消火器の選び方</a>へ。</p></section>
<section class="section"><h2>火事速の記録から（直近30日・種類がわかった{n30}件）</h2>
<p>{SITE_NAME}が報道・消防本部の発表から記録した、直近30日の火事の種類です（収録分のみで、すべての火事ではありません）。</p>
<details class="g-data"><summary>数字で見る</summary><table class="tbl"><thead><tr><th>種類</th><th>件数</th></tr></thead><tbody>{stat_rows}</tbody></table></details>
<p class="small muted">毎日自動で更新しています。</p>
<p>車の火事の原因と、多い時間・曜日は<a href="g-kuruma.html">車の火事は、昼間と平日に多い</a>にまとめています。</p></section>''',
       [('総務省消防庁「令和7年版 消防白書」火災の現状', 'https://www.fdma.go.jp/publication/hakusho/r7/chapter1/section1/para1/69229.html')],
       [('kajidoko', '今どこで火事か調べる方法'), ('119', '119番通報の伝え方'), ('siren', 'サイレンの見分け方')]),
      ('taika-itoigawa', '糸魚川大火とは？原因・被害とその後、10年で変わったこと（2016年）', '糸魚川大火とは？原因・被害とその後、10年で変わったこと（2016年）',
       '2016年12月22日の糸魚川市駅北大火。こんろの消し忘れから、強い南風と飛び火で約4万㎡・147棟が焼けました。燃え広がった理由と消防の活動、その後に変わった決まり・まちづくり、家やお店でできる備えを公的な報告書からまとめます。',
       '2016年12月22日、新潟県糸魚川市の駅の北側で起きた火事は、約30時間燃え続け、147棟が焼けました。地震によらない市街地の大火としては、1976年の酒田大火以来40年ぶりです。2026年12月で10年。何が起き、何が変わったのかを、国・県の報告書をもとにまとめます。',
       '''<section class="section"><h2>糸魚川大火の概要と被害</h2>
<p>2016年12月22日の午前10時20分ごろ、糸魚川駅の北側（大町1丁目）の飲食店で、<strong>大型こんろの火の消し忘れ</strong>から火が出ました。当日は強い南風が吹いていて、火は風下の北側（海の方向）へ燃え広がりました。</p>
<div class="tbl-wrap"><table class="tbl"><tbody>
<tr><th>出火</th><td>2016年12月22日 午前10時20分ごろ</td></tr>
<tr><th>場所</th><td>新潟県糸魚川市大町1丁目（飲食店）</td></tr>
<tr><th>原因</th><td>大型こんろの消し忘れ</td></tr>
<tr><th>風</th><td>南風。最大瞬間風速27.2m/s（午前11時40分）</td></tr>
<tr><th>焼けた範囲</th><td>約40,000㎡（全焼120棟・半焼5棟・部分焼22棟、計147棟）</td></tr>
<tr><th>けが人</th><td>17人（消防団員15人・一般2人）。亡くなった方はいません</td></tr>
<tr><th>被災</th><td>145世帯・260人・56事業所</td></tr>
<tr><th>消えるまで</th><td>出火から約11時間後に鎮圧、約30時間後に鎮火</td></tr>
</tbody></table></div></section>
<section class="section"><h2>原因と、燃え広がった理由</h2>
<ul>
<li><strong>強い南風</strong>：最大瞬間風速は27.2m/s。風下へ火の粉が飛びました。</li>
<li><strong>飛び火</strong>：火の粉が離れた建物の屋根などに燃え移り、<strong>10か所で同時に</strong>燃え広がりました。消防が1か所を抑えても、別の場所から火が出る状態でした。</li>
<li><strong>古い木造の建物が密集</strong>：火元の一帯は、昔ながらの木造の建物が多く、火に弱い区画でした。</li>
<li><strong>水が足りない</strong>：消火栓や防火水槽の水だけでは足りず、地元の建設会社のコンクリートミキサー車などで水を運びました。</li>
</ul>
<p>国の検討会は「糸魚川市が特に強風の多い地域というわけではない」としています。つまり、<strong>強い風の日に古い木造の家が集まる地域なら、どこでも起こりうる</strong>火事でした。</p></section>
<section class="section"><h2>消防の活動</h2>
<p>糸魚川市の消防だけでは足りず、新潟県内17、長野県1、富山県1の<strong>計19の消防本部</strong>が応援に駆けつけました。強風の中の活動で、消防団員11人が目に異物が入り、2人が釘を踏み抜いてけがをしています。放水に使った消防団の小型ポンプの約3割に不具合が出たこと、携帯無線が足りず指示が届きにくかったことも、課題として報告されました。ほかの火事が消えるまでの時間は<a href="g-chinka.html">火事が消えるまで、何分かかる？</a>にまとめています。</p></section>
<section class="section"><h2>その後の10年で変わったこと</h2>
<p>この火事を受けて、国（総務省消防庁）は2017年5月に報告書をまとめ、全国の消防に次のような対策を求めました。</p>
<ul>
<li><strong>燃え広がりやすい地域の計画</strong>：危ない地域を確かめ、その地域での消火の計画をつくる</li>
<li><strong>応援の出し方</strong>：大きな火事では、はじめから持てる力を出して同時に応援を頼む。隣の消防本部は頼まれるのを待たずに出動する</li>
<li><strong>水の確保</strong>：建設業の団体などと、水を運ぶ協定を結ぶ。遠くから大量に水を送る車両（スーパーポンパー）を整える</li>
<li><strong>小さな飲食店にも消火器</strong>：これまで義務がなかった<strong>延べ面積150㎡未満の飲食店</strong>でも、こんろなど火を使う設備があれば消火器を置くことが義務になりました（2019年10月1日から）</li>
</ul>
<p>糸魚川のまちも変わりました。焼けた地区には、2020年4月に駅北広場「キターレ」ができ、その地下には国内最大級の耐震性防火水槽がつくられました。周りには、火に強い木（シラカシ・ケヤキ）を植えた小さな公園が8か所整えられています。</p></section>
<section class="section"><h2>家やお店でできること</h2>
<ul>
<li><strong>こんろから離れるときは、必ず火を消す</strong>。糸魚川大火は、この1つから始まりました</li>
<li>飲食店は、厨房の換気扇・排気ダクトの油汚れを定期的に掃除する</li>
<li>家に<strong>消火器</strong>と<strong>住宅用火災警報器</strong>を。1か所で鳴ると家中で鳴る「連動型」なら、離れた部屋の火事にも気づけます</li>
<li><strong>風の強い日</strong>は、たき火や屋外での火の使用をやめる。近くで火事があれば、飛んでくる火の粉に気をつけ、家のまわりの燃えやすいものを片づける</li>
<li>高齢の家族や近所の人の避難を、ふだんから話し合っておく</li>
</ul>
<p>原因で多いものは<a href="g-cause.html">火事の原因ランキング</a>にまとめています。</p></section>
<section class="section"><h2>糸魚川市の、いまの火事情報</h2>
<p>糸魚川市で最近あった火事や、近所の人の報告は<a href="c-新潟県-糸魚川市.html">糸魚川市の火事情報</a>で見られます。サイレンが聞こえたときは<a href="g-kajidoko.html">今どこで火事か調べる方法</a>もどうぞ。</p></section>''',
       [('新潟県 災害アーカイブ「糸魚川市駅北大火」', 'https://www.pref.niigata.lg.jp/site/saigai-archive/itoigawa-daikibokasai.html'),
        ('総務省消防庁「糸魚川市大規模火災を踏まえた今後の消防のあり方に関する検討会」報告書（2017年5月19日）', 'https://www.fdma.go.jp/pressrelease/houdou/assets/290519_houdou_1.pdf'),
        ('宮城県「小規模飲食店等における消火器具の設置義務化について」', 'https://www.pref.miyagi.jp/soshiki/syoubou/syoukiboinsyokuten.html')],
       [('cause', '火事の原因ランキング'), ('kajidoko', '今どこで火事か調べる方法'), ('119', '119番通報の伝え方')]),
    ('jukeiki', '住宅用火災警報器（火災報知器）の交換は10年が目安｜鳴らない時の点検と選び方', '住宅用火災警報器（火災報知器）、10年たっていませんか？',
     '住宅用火災警報器（火災報知器）は設置から10年が交換の目安。2011年に全国で義務になってから15年がたち、最初に付けたものは交換の時期を過ぎています。死者数の違い、1分でできる点検、煙式と熱式の選び方をまとめます。',
     '「うちには付いているから大丈夫」と思っていませんか。住宅用火災警報器は、古くなると電池切れや部品の劣化で、火事でも鳴らないことがあります。全国で設置が義務になったのは2011年です。',
     '''<section class="section"><h2>付いている家と付いていない家の違い</h2>
<p>住宅の火事は、火事全体の件数のうち<strong>約3割</strong>です。ところが、火事で亡くなる人のうち<strong>約7割</strong>は住宅の火事で亡くなっています（2024年・全国）。逃げ遅れが多いのが、家の火事のこわいところです。</p>
<p>総務省消防庁の分析では、住宅用火災警報器が付いている場合は、付いていない場合に比べて<strong>死者数と損害額がおおむね半分</strong>、焼けた床の面積は<strong>約6割減</strong>でした。東京消防庁の集計（2024年）でも、火事100件あたりの死者数は、付いていない家で<strong>9.6人</strong>、付いている家で<strong>3.0人</strong>です。</p></section>
<section class="section"><h2>全国の3世帯に1世帯は「足りていない」</h2>
<p>住宅用火災警報器は、新築の家は2006年6月から、それまでに建った家も市町村の条例で2011年6月までに、<strong>すべての住宅で設置が義務</strong>になりました。</p>
<p>消防庁の調査（2026年6月1日時点）では、1か所以上付いている世帯は<strong>85.5％</strong>。ただし、条例で決められた場所の<strong>すべてに</strong>付いている世帯は<strong>66.8％</strong>にとどまります。寝室には付いているけれど階段にはない、といった家が、全国でおよそ3世帯に1世帯あるということです。</p>
<p>どこに付けるかは市町村の条例で決まっています。<strong>寝室と、寝室がある階の階段</strong>は全国共通で、東京都のように<strong>すべての居室・台所・階段</strong>に求めているところもあります。くわしくは住んでいる市町村の消防本部のページで確かめてください。</p></section>
<section class="section"><h2>10年たつと鳴らないことがある</h2>
<p>住宅用火災警報器は、鳴っていないときもセンサーがずっと見張っています。そのため、設置から10年ほどたつと、<strong>電池切れや電子部品の劣化</strong>で、火事が起きても煙や熱に気づかなくなるおそれがあります。消防庁や東京消防庁は、<strong>設置から10年を目安に本体ごと交換</strong>するよう呼びかけています。電池だけ替えても、ほかの部品の劣化は残るためです。</p>
<p>消防庁の調査では、作動を確かめた世帯のうち<strong>3.0％</strong>で電池切れや故障が見つかりました。全国で義務になった2011年から15年がたち、最初に付けたものをそのまま使っている家は、交換の時期を過ぎています。</p></section>
<section class="section"><h2>今日できる点検（1分）</h2>
<ol>
<li><strong>ボタンを押すか、ひもを引く</strong>。「正常です」などの音声や警報音が鳴れば大丈夫です</li>
<li><strong>鳴らなければ</strong>、電池がきちんと入っているかを確かめる。それでも鳴らなければ故障です</li>
<li><strong>いつ付けたか分からなければ</strong>、本体（ふたの内側や裏）に書かれた<strong>製造年月</strong>を見る。10年たっていれば交換します</li>
</ol>
''' + jukeiki_checker() + '''
<p>点検は、春と秋の火災予防運動のころなど、年に1〜2回決めておくと忘れません。高い場所の作業なので、脚立から落ちないよう気をつけてください。</p></section>
<section class="section"><h2>煙式と熱式、どちらを付ける？</h2>
<ul>
<li><strong>煙式</strong>：煙で気づくので、火事を早く知らせます。<strong>寝室・階段・廊下</strong>はこちらが基本です</li>
<li><strong>熱式</strong>：まわりの温度で気づきます。湯気や調理の煙で鳴りやすい<strong>台所</strong>などに向いています</li>
<li><strong>連動型</strong>：1か所で鳴ると、家じゅうの警報器が鳴ります。2階の寝室にいても1階の台所の火事に気づけるので、家族が別の階で寝ている家に向いています</li>
</ul>
<p>電池式なら工事は要らず、自分で付けられます。家電量販店・ホームセンターのほか、通販でも買えます。</p></section>
<section class="section"><h2>「交換が義務です」の訪問販売に注意</h2>
<p>点検や交換をきっかけにした悪質な訪問販売の相談が、国民生活センターに寄せられています。消防署が警報器を売り歩いたり、家を回って点検費用を求めたりすることはありません。その場で契約せず、困ったら<strong>消費者ホットライン「188」</strong>に相談してください。</p></section>
<section class="section"><h2>あなたの町の、いまの火事</h2>
<p>近くで火事が起きたときは、<a href="index.html">町名検索</a>で場所を確かめられます。火事の原因で多いものは<a href="g-cause.html">火事の原因ランキング</a>、家の消火器の選び方は<a href="g-shokaki.html">住宅用消火器の選び方</a>にまとめています。</p></section>''',
     [('総務省消防庁「住宅用火災警報器の適切な設置・維持管理の推進」', 'https://www.fdma.go.jp/singi_kento/kento/items/post-166/01/shiryou7.pdf'),
      ('総務省消防庁「消防の動き」2026年10月号 住宅用火災警報器の設置率等の調査結果', 'https://www.fdma.go.jp/publication/ugoki/items/rei_0810_15.pdf'),
      ('総務省消防庁 予防課「住宅用火災警報器の普及推進について」（2026年3月）', 'https://www.fdma.go.jp/singi_kento/kento/items/post-187/02/shiryou3.pdf'),
      ('東京消防庁「STOP！住宅火災」リーフレット', 'https://www.tfd.metro.tokyo.lg.jp/content/000110986.pdf'),
      ('東京消防庁「鳴りますか？住宅用火災警報器」', 'https://www.tfd.metro.tokyo.lg.jp/lfe/kasai/jyuukeiki/p1_7.html'),
      ('国民生活センター「住宅用火災警報器の点検をしましょう！」（2017年9月7日）', 'https://www.kokusen.go.jp/news/data/n-20170907_2.html')],
     [('shokaki', '住宅用消火器の選び方'), ('cause', '火事の原因ランキング'), ('taika-itoigawa', '糸魚川大火（2016年）とは')]),
    ('shokaki', '住宅用消火器の選び方｜粉末と強化液の違い・使用期限・天ぷら油の火事・捨て方', '家に消火器、ありますか？住宅用消火器の選び方',
     '住宅用消火器の使用期限はおおむね5年。消火器などを使った初期消火は7割以上で被害を抑えています（東京消防庁・2024年）。粉末と強化液の選び方、天ぷら油の火事での使い方、捨て方、悪質な訪問販売への注意をまとめます。',
     '火事は、最初の数分で燃え広がるかどうかが決まります。消防車が着く前に、家にいる人ができることのひとつが消火器です。家庭向けの「住宅用消火器」の選び方と、いざというときの使い方をまとめました。',
     '''<section class="section"><h2>初期消火は7割以上で効いている</h2>
<p>東京消防庁の集計（2024年）では、消火器などの消火器具を使った火事のうち<strong>75.5％</strong>で、被害を抑えることができました。消火器は、ふつうの火事だけでなく、<strong>天ぷら油・ストーブ・電気の火事</strong>にも使えます。</p>
<p>ただし、火が天井に届くほど大きくなったら、消そうとせずに<strong>すぐ逃げて119番</strong>です。消火器は「小さいうちに消す」ための道具です。</p></section>
<section class="section"><h2>住宅用消火器と、ふつうの消火器の違い</h2>
<ul>
<li><strong>住宅用消火器</strong>：家庭で使いやすいように作られたもの。ホースのない軽いものもあり、高齢の人でも扱いやすい。<strong>薬剤の詰め替えや内部の点検は要りません</strong>が、使用期限があります。使える火事の種類が<strong>絵で表示</strong>されています</li>
<li><strong>ふつうの消火器（業務用）</strong>：消火の力が強く、薬剤を詰め替えて使えます。耐用年数は約10年です</li>
<li><strong>エアゾール式簡易消火具</strong>：ヘアスプレーのような缶で、片手で使えます。天ぷら鍋の発火やくずかごの火など、<strong>ごく初期の火事</strong>向け。消火器の代わりではなく、<strong>補助</strong>として置くものです</li>
</ul></section>
<section class="section"><h2>粉末と強化液、どちらを選ぶ？</h2>
<ul>
<li><strong>粉末タイプ</strong>：粉が広い範囲を覆って、火の勢いを一気に抑えます。後片づけで粉が広く散ります</li>
<li><strong>強化液タイプ</strong>：霧状の液で消します。水系なので冷やす力と、しみこむ力があり、<strong>布団の火事や天ぷら油の火事</strong>に効果的です</li>
</ul>
<p>どちらも、本体の絵表示で「天ぷら油」「ストーブ」「電気」などに使えるかを確かめてから選んでください。置き場所は、<strong>台所の近くで、すぐ手が届くところ</strong>。火元のすぐ横だと、火事のときに取りに行けません。</p></section>
<section class="section"><h2>天ぷら油の火事で、やってはいけないこと</h2>
<p><strong>水をかけてはいけません</strong>。油が飛び散って、一気に燃え広がります。火が小さいうちに消火器を使い、薬剤は途中で止めずに出し切ります。消えたように見えても、また燃え出すことがあるためです。</p>
<p>火事の原因の3位は「こんろ」です（<a href="g-cause.html">火事の原因ランキング</a>）。こんろから離れるときに火を消すのが、いちばんの備えです。</p></section>
<section class="section"><h2>使用期限は、おおむね5年</h2>
<p>住宅用消火器の使用期限は<strong>おおむね5年</strong>で、詰め替えはできません。本体に書かれた使用期限を確かめ、過ぎていたら新しいものに替えます。</p>
<p>古い消火器は<strong>ふつうのごみには出せません</strong>。消火器の販売店などの「特定窓口」に頼む、メーカーの営業所などの「指定引取場所」に持ち込む、ゆうパックで回収を頼む、のどれかで処分します。</p></section>
<section class="section"><h2>「消防署の方から来ました」に注意</h2>
<p>「消防署の方から来た」「家庭にも設置の義務がある」などと言って、高い値段で消火器を売ったり、点検や詰め替えの費用を求めたりする業者がいます。家庭に消火器を置く義務はありませんし、消防署が消火器を売り歩くことはありません。その場で契約せず、困ったら<strong>消費者ホットライン「188」</strong>に相談してください。</p></section>
<section class="section"><h2>火事に早く気づくために</h2>
<p>消火器は、火事に気づいてはじめて使えます。早く気づくための<a href="g-jukeiki.html">住宅用火災警報器の点検と交換</a>もあわせてどうぞ。近くの火事は<a href="index.html">町名検索</a>で確かめられます。</p></section>''',
     [('総務省消防庁「住宅用消火器・エアゾール式簡易消火具」', 'https://www.fdma.go.jp/relocation/html/life/yobou_contents/fire_extinguisher/'),
      ('東京消防庁「STOP！住宅火災」リーフレット', 'https://www.tfd.metro.tokyo.lg.jp/content/000110986.pdf'),
      ('東京消防庁「消火器等の種類」', 'https://www.tfd.metro.tokyo.lg.jp/lfe/kasai/extinguisher.html'),
      ('鹿児島県「老朽化消火器・住宅用消火器の更新」', 'https://www.pref.kagoshima.jp/aj03/kurashi-kankyo/anzen/shoubou/kasai_yobou/yobou/roukyukasyoukaki.html'),
      ('船橋市「エアゾール式簡易消火具」', 'https://www.city.funabashi.lg.jp/kurashi/shoubou/005/p129342.html')],
     [('jukeiki', '住宅用火災警報器（火災報知器）の交換は10年が目安'), ('cause', '火事の原因ランキング'), ('119', '119番通報の伝え方')]),
    ('kanshin', '感震ブレーカーとは｜通電火災を防ぐしくみ・種類・選び方と補助金', '感震ブレーカーで、地震の後の火事を防ぐ',
     '大きな地震の火事は、電気が原因のものが半数以上。揺れを感じると電気を止める「感震ブレーカー」の設置率は5.2％にとどまります。停電が戻ったときに起きる「通電火災」のしくみ、分電盤タイプと簡易タイプの違い、選び方、自治体の購入支援をまとめます。',
     '大きな地震のあと、停電から電気が戻った瞬間に火事が起きることがあります。「通電火災」と呼ばれる火事で、家にいなくても起こります。防ぐ道具が「感震ブレーカー」です。',
     '''<section class="section"><h2>地震の火事は、電気が原因のものが多い</h2>
<p>消防庁によると、過去の大きな地震では、<strong>電気が原因の火事が半数以上</strong>を占めています。ところが、揺れを感じると電気を止める<strong>感震ブレーカー</strong>の設置率は、2022年9月時点で<strong>5.2％</strong>にとどまっています（内閣府の調査）。</p>
<p>2024年の能登半島地震では、輪島市の朝市通りのまわりで火事が燃え広がり、<strong>約4万9千㎡・約240棟</strong>が焼けました。これを受けて、国の防災基本計画（2024年6月修正）にも、感震ブレーカーを広めることが書き込まれています。</p></section>
<section class="section"><h2>「通電火災」はこうして起きる</h2>
<p>地震で停電したあと、電気が戻ったときに、倒れた家具や壊れた電気製品から火が出るのが通電火災です。愛知県は、次のような例を紹介しています。</p>
<ul>
<li>地震で本棚が倒れ、雑誌が電気ストーブのまわりに散らばった状態で停電。<strong>電気が戻るとストーブが動き出し</strong>、紙に火がついた（ふだんのストーブの火事の注意は<a href="g-stove.html">こちら</a>）</li>
<li>家具が倒れて電気コードが下敷きになり、傷ついた状態で停電。電気が戻ったときに、傷んだコードから火が出た</li>
</ul>
<p>避難したあとで家に誰もいないときや、慌てていてブレーカーを切る余裕がないときにも、感震ブレーカーなら自動で電気を止められます。特に、火事が燃え広がりやすい<strong>木造の家が集まる地域</strong>では、設置がすすめられています。</p></section>
<section class="section"><h2>感震ブレーカーの種類</h2>
<ul>
<li><strong>分電盤タイプ（内蔵型・後付型）</strong>：分電盤のセンサーが揺れを感じると、ブレーカーを自動で切ります。内蔵型は、揺れを感じてから<strong>3分たつと</strong>電気を止めるものがあります。<strong>電気工事が必要</strong>で、資格のある人に頼みます</li>
<li><strong>簡易タイプ</strong>：ばねやおもりの力で、揺れたときにブレーカーのスイッチを落とします。<strong>工事は要らず</strong>、自分で取り付けられます。費用も安く、まず1つ付けるならこちらが手軽です</li>
<li><strong>コンセントタイプ</strong>：揺れを感じると、そのコンセントの電気だけを止めます。ストーブなど、特に心配な機器のそばに</li>
</ul></section>
<section class="section"><h2>選ぶときは「認定マーク」を見る</h2>
<p>感震ブレーカーには、性能を確かめる評価があります。<strong>分電盤タイプは日本配線システム工業会</strong>、<strong>それ以外のタイプは日本消防設備安全センター</strong>が評価していて、認められたものには<strong>認定マーク</strong>が付いています。買うときはこのマークを目安にしてください。</p>
<p>インターネットのほか、ホームセンターなどでも買えます。</p></section>
<section class="section"><h2>自治体の補助がないか確かめる</h2>
<p>消防庁のまとめでは、感震ブレーカーの設置や購入を支援している市区町村が<strong>約200</strong>あります（2025年時点）。対象のタイプや金額は自治体ごとに違うので、買う前に、住んでいる市区町村のページで「感震ブレーカー」と調べてみてください。</p></section>
<section class="section"><h2>付けたあとに気をつけること</h2>
<ul>
<li>夜中の地震で電気が止まると、家の中が真っ暗になります。<strong>懐中電灯</strong>を枕元など、すぐ手が届くところに</li>
<li>電気が止まったあと、ブレーカーを戻す前に、倒れた家具やストーブ、傷んだコードがないかを確かめる</li>
<li>避難するときに時間があれば、感震ブレーカーがあっても<strong>自分でブレーカーを切って</strong>から出る</li>
</ul></section>
<section class="section"><h2>あわせて読みたい備え</h2>
<p>家の火事に早く気づくための<a href="g-jukeiki.html">住宅用火災警報器（火災報知器）の交換は10年が目安</a>、小さな火を消すための<a href="g-shokaki.html">住宅用消火器の選び方</a>もどうぞ。強い風の日に燃え広がった火事の例は<a href="g-taika-itoigawa.html">糸魚川大火</a>にまとめています。</p></section>''',
     [('総務省消防庁「消防の動き」2024年12月号 感震ブレーカーの普及推進', 'https://www.fdma.go.jp/publication/ugoki/items/rei_0612_07.pdf'),
      ('総務省消防庁「消防の動き」2025年4月号 感震ブレーカーの普及推進について（令和6年度報告等）', 'https://www.fdma.go.jp/publication/ugoki/items/rei_0704_13.pdf'),
      ('愛知県「感震ブレーカーを設置しましょう」', 'https://www.pref.aichi.jp/soshiki/shobohoan/kanshin-breaker01.html'),
      ('栃木市「感震ブレーカー設置の留意点」（経済産業省・内閣府・消防庁）', 'https://www.city.tochigi.lg.jp/uploaded/attachment/14139.pdf'),
      ('内閣府「大規模地震時の電気火災の発生抑制対策の検討と推進について（報告）」', 'https://www.bousai.go.jp/jishin/syuto/denkikasaitaisaku/pdf/kasaitaisaku.pdf')],
     [('jukeiki', '住宅用火災警報器（火災報知器）の交換は10年が目安'), ('shokaki', '住宅用消火器の選び方'), ('taika-itoigawa', '糸魚川大火（2016年）とは')]),
    ('kasai-hoken', '火事にあったら｜火災保険の請求のしかた・り災証明書・もらい火・期限3年', '火事にあったら。火災保険の請求のしかた',
     '火事のあとの火災保険の請求は、加入している保険会社に自分で連絡すればできます。消防署の「り災証明書」、隣の家からのもらい火でも相手に賠償を求めにくい理由（失火責任法）、請求の期限（3年）、申請代行がいらない理由と悪質な勧誘への注意をまとめます。',
     '火事のあとは、何から手をつければいいか分からなくなります。生活を立て直すうえで大きいのが火災保険です。請求は、加入している保険会社に自分で連絡すればできます。流れと、気をつけたいことをまとめました。',
     '''<section class="section"><h2>まず：焼け跡は、消防の調査が終わるまでそのままに</h2>
<p>消防署は、火事の原因や損害を調べます。<strong>調査が終わるまでは現場に入らず、焼けたものの後片付けは調査のあと</strong>にしてください。保険会社も、被害の様子を確かめに来ることがあります。</p>
<p>片付けを始める前に、<strong>焼けた場所や物の写真</strong>をスマホで撮っておくと、あとで保険会社に被害を伝えるときに役立ちます。</p></section>
<section class="section"><h2>請求の流れ</h2>
<ol>
<li><strong>保険会社（または代理店）に連絡する</strong>：保険証券が焼けて見つからなくても、まず連絡して相談してください。どの会社に入っているか分からなければ、通帳やクレジットカードの保険料の引き落とし、保険会社からの郵便を探します</li>
<li><strong>消防署で「り災証明書」をもらう</strong>：火事があったことを消防署長が証明する書類で、保険金の請求や税金の減免に必要になることがあります（風水害や地震の「罹災証明書」とは別のものです）。発行の手数料や申請のしかたは市町村ごとに違うので、火事のあった地域の消防署に問い合わせてください</li>
<li><strong>保険会社から届く書類をそろえる</strong>：保険金の請求書、被害の写真、修理や建て直しの見積もりなど</li>
<li><strong>保険会社の確認・支払い</strong>：火災保険の約款では、手続きがそろってから<strong>30日以内</strong>に支払うと決めているのが一般的です（調べるのに時間がかかる場合は、それより延びます）</li>
</ol>
<p>保険の請求は<strong>自分で</strong>できます。分からないことは、保険会社や代理店に聞けば教えてもらえます。</p></section>
<section class="section"><h2>もらい火でも、相手には賠償を求めにくい</h2>
<p>隣の家からの火が燃え移って自分の家が焼けても、火元の人に<strong>重大な過失がない限り、損害賠償は請求できません</strong>。「失火責任法（失火ノ責任ニ関スル法律）」という法律で決まっています。木造の家が多い日本では燃え広がりやすく、火元の人も自分の家を失っていることが多いため、という考え方です。</p>
<p>つまり、もらい火で焼けた家は、<strong>自分の火災保険で直す</strong>のが基本です。建物と家財が別々の契約になっていることも多いので、両方入っているかを確かめておきましょう。</p></section>
<section class="section"><h2>請求の期限は3年</h2>
<p>保険金を請求する権利は、<strong>3年</strong>で時効により消えます（保険法）。火事のあとは手続きが多くて後回しになりがちですが、早めに保険会社へ連絡してください。</p></section>
<section class="section"><h2>保険のほかに、生活の立て直しで使える手続き</h2>
<ul>
<li><strong>税金の減免</strong>：被害の大きさによって、固定資産税・住民税・所得税などが減る場合があります（市区町村の税の窓口・税務署）</li>
<li><strong>保険料の減免</strong>：国民健康保険・介護保険などの保険料が減る場合があります</li>
<li><strong>焼けたものの処分</strong>：市区町村のごみの窓口へ。り災証明書で処分の手数料が減る自治体もあります</li>
<li><strong>見舞金</strong>：自治体によっては、火事にあった世帯への見舞金があります</li>
</ul>
<p>どれも、り災証明書があると手続きが進めやすくなります。</p></section>
<section class="section"><h2>注意：申請代行（申請サポート）は、いりません</h2>
<p>火災保険の請求を手伝う「申請代行」「申請サポート」というサービスがあります。でも、<strong>使う必要はありません</strong>。</p>
<ul>
<li>請求は、保険会社に<strong>自分で連絡すればできます</strong>。自分でするなら、<strong>手数料はかかりません</strong></li>
<li>書類の書き方や、被害が保険の対象になるかは、<strong>保険会社や代理店に聞けば教えてもらえます</strong></li>
<li>代行を頼むと、出た保険金の中から<strong>手数料を払う</strong>ことになり、手元に残るお金が減ります</li>
</ul>
<p>迷ったら、代行の会社ではなく、<strong>まず加入している保険会社に電話</strong>してください。</p></section>
<section class="section"><h2>「保険金で直せます」の勧誘に注意</h2>
<p>国民生活センターには、「火災保険を使って自己負担なく住宅の修理ができる」「保険金が出るようサポートする」と勧誘する事業者とのトラブルの相談が多く寄せられています。申し込みのときに手数料の説明がなかった、解約しようとしたら高い違約金を求められた、うその理由で請求しようと言われた、といった例です。</p>
<ul>
<li>「請求の期限が迫っている」などと急かされても、<strong>その場で契約しない</strong></li>
<li>まず<strong>加入している保険会社や代理店</strong>に、請求できるかを相談する</li>
<li><strong>うその理由で保険金を請求するのは詐欺</strong>になることがあります。勧められても応じない</li>
<li>家に来た業者と契約してしまっても、書面を受け取ってから<strong>8日以内ならクーリング・オフ</strong>できる場合があります</li>
<li>困ったら<strong>消費者ホットライン「188」</strong>へ</li>
</ul></section>''',
     [('総務省消防庁 防災・危機管理eカレッジ「火災保険加入の際の注意点」（失火責任法）', 'https://www.fdma.go.jp/relocation/e-college/cat65/cat63/cat41/3-12.html'),
      ('名古屋市消防局「り災証明書の交付」', 'https://www.city.nagoya.jp/bousai/shoubou/1013208/1011202/1011421/1011425.html'),
      ('東京消防庁 石神井消防署「火災に遭われた方へ」', 'https://www.tfd.metro.tokyo.lg.jp/fs/syakujii/risai.html'),
      ('尼崎市消防局「火災にあわれた皆様へ」', 'https://www.city.amagasaki.hyogo.jp/_res/projects/default_project/_page_/001/012/009/higai.pdf'),
      ('国民生活センター「保険金で住宅修理ができると勧誘する事業者に注意！」（2021年9月2日）', 'https://www.kokusen.go.jp/news/data/n-20210902_2.html'),
      ('国民生活センター「『保険金を使って住宅を修理しませんか』がきっかけでトラブルに！」（2018年9月6日）', 'https://www.kokusen.go.jp/news/data/n-20180906_1.html'),
      ('山形県「保険金を使って住宅修理ができる」という勧誘に注意', 'https://www.pref.yamagata.jp/documents/21257/20220114news.pdf')],
     [('119', '119番通報の伝え方'), ('jukeiki', '住宅用火災警報器（火災報知器）の交換は10年が目安'), ('kanshin', '感震ブレーカーとは')]),
    # 火事速の記録の地域差の読み方（2026-12-08・SEO 担当の決定）。数字は 2026-12-08 9:05 取得の official_archive.json から集計した固定値。
    # ビルドで自動更新しない（本文の主張が数字と結びついているため）。取り直すときは GUIDE_DATES・取得日時・title・description を一緒に変える
    ('coverage', '火事の記録が少ない地域は安全？都道府県の出火率と火事速の30日・599件を比べて', '火事の記録が少ない地域＝火事が少ない、ではない',
     '2026年11月8日〜12月7日に火事速が記録した消防の出動情報599件は、56％が4道県に集まり、出火率が全国で最も高い茨城県は0件でした。記録の多さが映しているものと、自分の地域の火事の多さを確かめる方法をまとめます。',
     '火事マップには、火事の印がたくさんある地域と、ほとんどない地域があります。印がない地域は、火事が少ないのでしょうか？ じつは、そうとはかぎりません。',
     '''<section class="section"><h2>火事速の地図は、どうやってできているの？</h2>
<p>火事速は、消防が出している「いま、ここに出動しています」というお知らせを、自動で読みとって地図にのせています。</p>
<p>ただ、このお知らせを読める形で出している消防は、まだ一部です。火事速が読みとれている消防などは、全国で<strong>53か所</strong>。読みとれていない地域では、火事があっても地図に印が出にくいのです。</p></section>
<section class="section"><h2>印が多い地域＝火事が多い地域、ではない</h2>
<p>2026年11月8日から12月7日までの30日間に、火事速が消防のお知らせから記録した火事は<strong>599件</strong>でした。</p>
<p>そのうち<strong>半分以上</strong>が、北海道・新潟県・愛知県・宮城県の4つに集まっています。反対に、<strong>24の都府県は0件</strong>でした。</p>
<p>でも、国の調べ（消防白書）では、人の数のわりに火事がいちばん多いのは<strong>茨城県</strong>です。その茨城県は、この30日の記録では<strong>0件</strong>でした。</p>
<p><strong>運営者のひとこと：</strong>毎日データを見ていて気づいたのは、地図の印の多さは「火事の多さ」ではなく、「火事速が読みとれているお知らせの多さ」をあらわしている、ということです。印がない地域でも、安心はできません。</p></section>
<section class="section"><h2>自分の町の火事は、どうやって調べる？</h2>
<ol>
<li><strong>町名で検索する</strong>：<a href="index.html">火事速の町名検索</a>で自分の市区町村のページを開き、「消防の発表」がのっているかを見ます。のっていなければ、地図に出ない火事があるかもしれません</li>
<li><strong>消防の電話案内を使う</strong>：いま出動している火事を、音声で教えてくれる電話があります。番号は<a href="dial-list.html">案内ダイヤル一覧</a>でさがせます</li>
<li><strong>国の数字でくらべる</strong>：地域どうしをくらべるときは、「人の数あたりの火事の数（出火率）」を使います。全国の平均は、1万人あたり1年に<strong>3.0件</strong>です</li>
</ol>
<p>くわしい調べ方は<a href="g-kajidoko.html">今どこで火事か調べる方法</a>にまとめています。</p></section>
<section class="section"><h2>今日からできること</h2>
<ul>
<li>自分の市区町村のページを開いてみる</li>
<li>地元の消防の<strong>案内ダイヤルの番号</strong>を、スマホに登録しておく（たしかめるための119番はしない）</li>
<li>家の<strong>火災警報器のボタンを押して</strong>、鳴るかをたしかめる（<a href="g-jukeiki.html">点検のしかた</a>）</li>
</ul></section>
<details class="g-data"><summary>くわしい数字と、集計の方法</summary>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>種類（消防の書き方）</th><th>件数</th></tr></thead><tbody>
<tr><td>「火災」とだけ書かれたもの</td><td class="num">356件</td></tr>
<tr><td>建物火災</td><td class="num">148件</td></tr>
<tr><td>車両火災</td><td class="num">55件</td></tr>
<tr><td>その他火災・枯草火災・林野火災</td><td class="num">40件</td></tr>
<tr><td>合計</td><td class="num">599件</td></tr>
</tbody></table></div>
<ul>
<li>上位4道県の件数：北海道134件（すべて札幌市消防局の出動情報）・新潟県98件・愛知県56件・宮城県47件。合わせて335件（全体の56％）</li>
<li>出火率（人口1万人あたりの出火件数・2024年）：全国平均3.0件、最も高い茨城県4.7件、最も低い富山県1.9件（令和7年版 消防白書）</li>
<li>1年前の同じ期間（2025年11月8日〜12月7日）の記録は229件。そのころ読みとれていた配信元は10か所で、今は53か所。件数がふえたのは、火事がふえたからではなく、読みとれる配信元がふえたため</li>
<li>東京都も消防の記録は0件です。東京消防庁の出動情報を火事速ではまだ取り込めていないためで、都内の火事は報道の記録としてのせています</li>
<li>30日ほどの短い期間の数字は、ぶれやすいことにも注意が要ります。この期間の建物火災148件では18〜20時台がいちばん多かった一方、2023年11月からの1,881件では12〜14時台がいちばん多くなりました（全国の時間帯の傾向は<a href="g-stats.html">火事が多い月・時期・時間帯・曜日は？</a>）</li>
</ul>
<p class="small muted">集計の方法：火事速の受付サーバー（api.kajisoku.jp/api/live）が受けとった消防本部・自治体の出動情報を、取得のたびに保存した記録（2026年12月8日 9時05分 取得）を使いました。期間は出動時刻（日本時間）で2026年11月8日0時〜12月7日24時。同じ出動は配信元の番号で1件にまとめ、消防のページの「過去の火災」一覧から取り込んだものは除いています。「出動」は火事と確定したものとは限りません（599件のうち「鎮火」「鎮圧」まで分かったのは110件）。</p>
</details>''',
     [('令和7年版 消防白書「出火状況」（2024年の出火件数・出火率）', 'https://www.fdma.go.jp/publication/hakusho/r7/chapter1/section1/para1/69224.html'),
      NAT_SRC],
     [('kajidoko', '今どこで火事か調べる方法'), ('stats', '火事が多い月・時期・時間帯・曜日は？'), ('jukeiki', '住宅用火災警報器（火災報知器）の交換は10年が目安')]),
    # 冬のストーブの火事（2026-12-09）。数字は東京消防庁「STOP！住宅火災シリーズ③ ストーブ火災」（令和8年1月発行・令和2〜6年の住宅火災）の固定値
    ('stove', '電気ストーブの火事が4件に3件｜ストーブ火災の原因と防ぎ方（東京消防庁）', 'ストーブの火事、いちばん多いのは電気ストーブ',
     '東京消防庁によると、2020〜2024年に東京の住宅で起きたストーブの火事451件のうち、76.7％が電気ストーブでした。布団や洗濯物がふれて燃えるのがいちばん多い原因です。寝るとき・出かけるときに気をつけることと、火事速の記録からわかった「冬に建物の火事がふえる時間帯」をまとめます。',
     '「火が見えない電気ストーブなら安全」と思っていませんか？ じつは、東京でストーブが原因の火事のうち、<strong>4件に3件は電気ストーブ</strong>です。',
     f'''<section class="section"><h2>ストーブの火事は、冬にふえる</h2>
<p>東京消防庁によると、2020年から2024年の5年間に、東京の家で起きたストーブの火事は<strong>451件</strong>でした。</p>
<p>いちばん多いのは<strong>1月（114件）</strong>、次が<strong>12月（97件）</strong>です。寒くなる10月ごろからふえはじめ、春の4月ごろまでつづきます。</p>
<p>12月・1月・2月の3か月だけで<strong>291件</strong>。1年のおよそ<strong>3分の2</strong>が、冬に集まっています。</p></section>
<section class="section"><h2>いちばん多いのは電気ストーブ</h2>
<p>451件のうち、<strong>電気ストーブが346件（76.7％）</strong>。石油ストーブ（68件）やガスストーブ（37件）より、ずっと多いのです。</p>
<p>電気ストーブは火が見えないので、つい近くに物を置いてしまいがちです。でも、熱くなった部分に<strong>布団や服がふれると、燃えだします</strong>。</p>
<p>ストーブの火事で亡くなった人は43人。そのうち<strong>34人（およそ8割）が電気ストーブ</strong>の火事でした。</p></section>
<section class="section"><h2>どうして燃えるの？</h2>
<p>ストーブの火事でけがをしたり亡くなったりした人は254人。その火事の<strong>半分以上（56.7％）</strong>は、<strong>布団や服などに火がついた</strong>ものでした。</p>
<ul>
<li><strong>布団・毛布がふれる</strong>：寝ているあいだに、布団がストーブのほうへずれる</li>
<li><strong>洗濯物が落ちる</strong>：ストーブの上やそばに干した服が、落ちてふれる</li>
<li><strong>スプレー缶が熱くなる</strong>：近くに置いたスプレー缶が熱でこわれて、中のガスに火がつく</li>
<li><strong>給油のとき</strong>：石油ストーブの火をつけたまま灯油を入れて、こぼれた灯油に火がつく</li>
</ul></section>
<section class="section"><h2>火事速の記録：冬は、夕方の火事がふえる</h2>
<p>火事速は、消防が出している「いま、ここに出動しています」というお知らせを記録しています。そのうち<strong>家などの建物の火事（建物火災）</strong>を、季節ごとに時間帯でくらべてみました。</p>
<p>春・夏・秋は、いちばん多いのは<strong>昼か午前中</strong>です。ところが冬（12〜2月）だけは、いちばん多いのが<strong>夕方6時〜9時</strong>になりました。冬の建物火災582件のうち<strong>109件（約19％）</strong>がこの3時間で、夏の約14％より多くなっています。</p>
<p>夕方は、家に帰って<strong>暖房をつけ、ごはんを作る</strong>時間です。火を使うものと電気の器具が、いっぺんにふえます。帰ってストーブをつけたら、まわりに物がないかを、まず見てください。</p>
<p class="small muted">消防のお知らせには、火事の原因はのっていません。このため、これらの火事がストーブのせいだとは言えません。</p>
<details class="g-data"><summary>くわしい数字と、集計の方法</summary>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>季節</th><th>件数</th><th>多い時間</th><th>夕方6〜9時</th></tr></thead><tbody>
<tr><td>冬</td><td class="num">582件</td><td>18〜20時</td><td class="num">109件<br>（18.7％）</td></tr>
<tr><td>夏</td><td class="num">377件</td><td>9〜11時</td><td class="num">51件<br>（13.5％）</td></tr>
<tr><td>春・秋</td><td class="num">925件</td><td>12〜14時</td><td class="num">133件<br>（14.4％）</td></tr>
</tbody></table></div>
<p class="small muted">集計の方法：火事速が記録した消防本部・自治体の出動情報（2023年11月〜2026年12月、2026年12月9日14時39分取得）のうち、種類が「建物火災」と書かれたもの（冬＝12〜2月、夏＝6〜8月、春・秋＝3〜5月と9〜11月）を、出動時刻（日本時間）の3時間ごとに数えました。「火災」とだけ書かれたものは、種類がわからないので除いています。読みとれている消防は年ごとにふえていて、季節によって地域のかたよりがあります。</p>
</details></section>
<section class="section"><h2>今日からできる、4つの約束</h2>
<ol>
<li><strong>寝るとき・出かけるときは、必ず消す</strong></li>
<li><strong>まわりに、布団・カーテン・洗濯物を置かない</strong></li>
<li><strong>スプレー缶を近づけない</strong></li>
<li><strong>灯油を入れるときは、火を消してから</strong></li>
</ol>
<p>年末の大掃除で見てほしいところは<a href="g-nenmatsu.html">年末年始の火事</a>にまとめています。</p>
<p>もしものときのために、<a href="g-jukeiki.html">住宅用火災警報器</a>が鳴るか、ボタンを押してたしかめておきましょう。家の消火器は<a href="g-shokaki.html">住宅用消火器の選び方</a>にまとめています。</p>
<p>いま近くで火事が起きていないかは、<a href="map.html">火事マップ</a>や<a href="index.html">町名検索</a>でたしかめられます。</p></section>''',
     [('東京消防庁「STOP！住宅火災シリーズ③ ストーブ火災」（令和8年1月発行）', 'https://www.tfd.metro.tokyo.lg.jp/content/000058825.pdf')],
     [('jukeiki', '住宅用火災警報器（火災報知器）の交換は10年が目安'), ('shokaki', '住宅用消火器の選び方'), ('cause', '火事の原因ランキング'), ('stats', '火事が多い月・時期・時間帯・曜日は？')]),
    # 年末年始の火事（2026-12-16）。数字は data/raw/official_archive.json（2026-12-16 16:20 取得）を手で数えた固定値
    ('nenmatsu', '年末は火事が多く、三が日は少ない｜火事速の記録と大掃除で気をつけること', '年末は火事が多く、お正月の三が日は少ない',
     '火事速が記録した3回の年末年始の消防の出動情報をくらべると、12月26〜31日は1日あたりの火事が多く、1月1〜3日はその半分ほどでした。県ごと・時間帯・火事の種類でもくらべ、大掃除で見てほしいコンセント・火災警報器・ごみの分け方と、年末年始に家をあけるときの注意をまとめます。',
     '年末は、大掃除に買い物に帰省のしたくと、いそがしい毎日です。火事速の記録を見ると、<strong>年の瀬は火事が多く、お正月の三が日はぐっと減る</strong>ことがわかりました。',
     f'''<section class="section"><h2>火事速の記録：年の瀬に多く、三が日は少ない</h2>
<p>火事速は、消防が出している「いま、ここに出動しています」というお知らせを記録しています。2023年・2024年・2025年の<strong>3回の年末年始</strong>を、1日ずつ数えてみました。</p>
<p>いちばん多かったのは<strong>12月28日と29日</strong>（3回の合計で、どちらも25件）。12月のはじめ（1〜23日）は1日あたり4.4件。年の瀬はそれより多くなりました。</p>
<p>ところが、お正月の<strong>1月1日〜3日</strong>になると、ぐっと少なくなります。1日あたりでくらべると、12月26〜31日の<strong>半分くらい</strong>でした。 1月4日からは、また年の瀬と同じくらいにもどります。</p>
<p>3回の年末年始の<strong>どれを見ても</strong>、三が日は年の瀬より少なくなっていました。</p>
<p class="small muted">消防のお知らせには、火事の原因はのっていません。このため、どうして年の瀬に多いのかは、この記録だけではわかりません。</p>
<details class="g-data"><summary>くわしい数字と、集計の方法</summary>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>年末年始</th><th>12/26〜31</th><th>1/1〜3</th></tr></thead><tbody>
<tr><td>2023→24年</td><td class="num">1日3.0件</td><td class="num">1日1.7件</td></tr>
<tr><td>2024→25年</td><td class="num">1日4.5件</td><td class="num">1日2.7件</td></tr>
<tr><td>2025→26年</td><td class="num">1日11.3件</td><td class="num">1日5.3件</td></tr>
<tr><td>3回の合計</td><td class="num">113件<br>（1日6.3件）</td><td class="num">29件<br>（1日3.2件）</td></tr>
</tbody></table></div>
<p>種類を書いている消防の分だけですが、家などの建物の火事（建物火災）で見ても、12月26〜31日は49件、1月1〜3日は8件でした。</p>
<p class="small muted">集計の方法：火事速が記録した消防本部・自治体の出動情報（2026年12月16日16時20分取得）のうち、2023年12月〜2026年1月の分を、出動した日（日本時間）ごとに数えました。火事の種類（建物・車・その他）はすべてふくめます。読みとれている消防は年ごとにふえているので、件数は年によって大きくちがいます。くらべるときは、同じ年末年始のなかでくらべています。全国のすべての火事ではありません。</p>
</details></section>
<section class="section"><h2>もう少しくわしく見ると</h2>
<h3>県ごとに見ると</h3>
<p>記録の多い4つの県で、1日あたりの件数をくらべました。</p>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>県</th><th>年の瀬</th><th>三が日</th></tr></thead><tbody>
<tr><td>宮崎県</td><td class="num">2.6件</td><td class="num">0.9件</td></tr>
<tr><td>愛知県</td><td class="num">1.1件</td><td class="num">1.4件</td></tr>
<tr><td>鹿児島県</td><td class="num">0.8件</td><td class="num">0.2件</td></tr>
<tr><td>広島県</td><td class="num">0.4件</td><td class="num">0.3件</td></tr>
</tbody></table></div>
<p>宮崎県・鹿児島県・広島県では、三が日のほうが少なくなっていました。でも<strong>愛知県だけは、三が日も減っていません</strong>。「お正月は火事が少ない」は、どこでも同じとはかぎらないようです。</p>
<p>年の瀬の113件のうち、およそ4割（47件）は宮崎県の記録です。全体の数字には、記録の多い県のようすが強く出ています。</p>
<h3>年の瀬の火事は、昼間が多め</h3>
<p>年の瀬の火事の<strong>6割</strong>（113件のうち70件）は、<strong>朝9時〜夕方6時の昼間</strong>でした。12月1〜25日は5割（341件のうち168件）です。宮崎県とほかの県に分けても、どちらも年の瀬のほうが昼間の割合が高くなっていました。</p>
<p>大掃除や片づけで、昼間に作業をする人が多い時期です。作業のあとは、コンセントのまわりや、火を使ったところを見ておきましょう。</p>
<h3>「その他の火事」がふえる</h3>
<p>消防は、火事を「建物」「車」「山林」「その他」などに分けて知らせています。「その他」は、<strong>ごみや、外に置いた物</strong>などが燃えた火事です。</p>
<p>年の瀬は、この「その他の火事」が<strong>15％</strong>（113件のうち17件）でした。12月1〜25日の6％（341件のうち21件）より多くなっています。片づけで出たごみは、外で燃やさずに、決まった日に出しましょう。</p>
<p class="small muted">どれも件数が少ないので、これからの記録で変わることがあります。県ごとの数字は、その県で火事速が読みとれている消防の分だけです。東京都や大阪府などは入っていません。</p></section>
<section class="section"><h2>大掃除で見てほしい3つの場所</h2>
<p>東京消防庁は、年末の大掃除のときに、次のところを見るようによびかけています。</p>
<ul>
<li><strong>コンセントとプラグ</strong>：プラグのすきまにたまった<strong>ほこり</strong>が湿気をすうと、火花が出て燃えることがあります（トラッキング）。家具のうしろのコンセントも、ほこりをふき取りましょう。</li>
<li><strong>住宅用火災警報器</strong>：ほこりがつくと、煙に気づきにくくなります。ほこりを取って、ボタンを押して鳴るかたしかめます。</li>
<li><strong>ごみの分け方</strong>：分け方をまちがえたごみから、ごみ収集車やごみ処理の施設で火事が起きています。捨てる前に、町のきまりをたしかめましょう。</li>
</ul>
<p>こげたあとがある電気製品は使うのをやめて、消防署に相談しましょう（東京消防庁は119番通報をよびかけています）。</p></section>
<section class="section"><h2>年末年始の4つの約束</h2>
<ol>
<li><strong>揚げ物をするときは、そばをはなれない</strong></li>
<li><strong>帰省や旅行で家をあけるときは、ストーブを消して、使わないプラグをぬく</strong></li>
<li><strong>ストーブのまわりに、洗濯物や布団を置かない</strong>（<a href="g-stove.html">ストーブの火事</a>）</li>
<li><strong>ろうそく・線香は、火を消してから寝る</strong></li>
</ol>
<p>火事を見つけたら、すぐに119番です。伝えることは<a href="g-119.html">119番通報の伝え方</a>にまとめています。</p>
<p>いま近くで火事が起きていないかは、<a href="map.html">火事マップ</a>や<a href="index.html">町名検索</a>でたしかめられます。</p></section>''',
     [('東京消防庁「年末の大掃除前にご確認を！」', 'https://www.tfd.metro.tokyo.lg.jp/inf/oosouji.html')],
     [('stove', 'ストーブの火事、いちばん多いのは電気ストーブ'), ('jukeiki', '住宅用火災警報器（火災報知器）の交換は10年が目安'), ('119', '119番通報の伝え方'), ('stats', '火事が多い月・時期・時間帯・曜日は？')]),
    # 車の火事（2026-12-17）。数字は data/raw/official_archive.json（2026-12-17 8:20 取得）を数えた固定値
    ('kuruma', '車両火災の原因1位は排気管｜車の火事が多い時間・曜日と防ぎ方', '車の火事は、昼間と平日に多い',
     '全国の車の火事（車両火災）は2024年に3,546件。原因でいちばん多いのは排気管（636件）で、電気機器・車の中の配線が続きます。火事速が記録した消防のお知らせ354件から、多い時間帯と曜日、防ぎ方と煙が出たときの逃げ方をまとめます。',
     '火事は、家だけで起きるものではありません。<strong>車の火事は、全国で1日に約10件</strong>。火事速の記録を見ると、<strong>昼間と平日に多い</strong>ことがわかりました。',
     '''<section class="section"><h2>車の火事は、1日に約10件</h2>
<p>総務省消防庁によると、2024年に全国で起きた車の火事（車両火災）は<strong>3,546件</strong>でした。1日に約10件です。</p>
<p>火事ぜんぶ（37,141件）の<strong>約1割</strong>が、車の火事ということになります。</p></section>
<section class="section"><h2>車両火災の原因、1位は排気管</h2>
<p>車の火事の原因でいちばん多いのは<strong>排気管（636件・全体の約18％）</strong>です。次が<strong>電気機器（316件）</strong>、<strong>車の中の配線（311件）</strong>でした。</p>
<p>排気管は、エンジンから出る熱いガスが通る管です。走ったあとは、とても熱くなります。そこに<strong>枯れ草・布・もれた油</strong>がふれると、燃えだすことがあります。白書では、排気管の火事は「熱い部分に物がふれた」「油などがもれた」「燃えやすい物がふれた」が、それぞれ140件ほどでした。</p>
<p>放火（疑いをふくむ・178件）や、たばこ（138件）もあります。</p>
<p class="small muted">この5つのほかの原因と、原因がわからないもの（調べている途中をふくむ）は、あわせて1,967件で、半分以上です。</p></section>
<section class="section"><h2>火事速の記録：昼間と平日に多い</h2>
<p>火事速は、消防が出している「いま、ここに出動しています」というお知らせを記録しています。そのうち、消防が「<strong>車両火災</strong>」と書いた<strong>お知らせ354件</strong>を、時間と曜日で数えてみました。</p>
<h3>昼間に多く、夜中はとても少ない</h3>
<p>車の火事の<strong>6割（215件）</strong>は、<strong>朝9時〜夕方6時</strong>でした。家などの建物の火事は、同じ時間で5割です。</p>
<p>夜中の0時〜3時は、わずか<strong>11件（3％）</strong>。建物の火事（7％）より、ずっと少なくなっています。</p>
<h3>平日に多く、土日は少ない</h3>
<p>月曜〜金曜は、1つの曜日あたり<strong>約55件</strong>。土曜・日曜は<strong>約39件</strong>で、平日のほうが<strong>約1.4倍</strong>多くなっていました。</p>
<p>建物の火事は、平日も土日も<strong>ほとんど同じ</strong>（1つの曜日あたり約273件）です。火事速の記録では、曜日で差が出たのは車の火事のほうでした。</p>
<p>車がたくさん走る時間・曜日に、車の火事が多いのかもしれません。</p>
<p class="small muted">消防のお知らせには、火事の原因や、走っていた車かどうかはのっていません。このため、なぜ昼間と平日に多いのかは、この記録だけではわかりません。</p>
<details class="g-data"><summary>くわしい数字と、集計の方法</summary>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>時間</th><th>車</th><th>建物</th></tr></thead><tbody>
<tr><td>0〜3時</td><td class="num">11件</td><td class="num">136件</td></tr>
<tr><td>3〜6時</td><td class="num">18件</td><td class="num">127件</td></tr>
<tr><td>6〜9時</td><td class="num">39件</td><td class="num">173件</td></tr>
<tr><td>9〜12時</td><td class="num">71件</td><td class="num">275件</td></tr>
<tr><td>12〜15時</td><td class="num">72件</td><td class="num">346件</td></tr>
<tr><td>15〜18時</td><td class="num">72件</td><td class="num">339件</td></tr>
<tr><td>18〜21時</td><td class="num">38件</td><td class="num">300件</td></tr>
<tr><td>21〜24時</td><td class="num">33件</td><td class="num">216件</td></tr>
<tr><td>合計</td><td class="num">354件</td><td class="num">1,912件</td></tr>
</tbody></table></div>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>曜日</th><th>車</th><th>建物</th></tr></thead><tbody>
<tr><td>月</td><td class="num">57件</td><td class="num">288件</td></tr>
<tr><td>火</td><td class="num">49件</td><td class="num">275件</td></tr>
<tr><td>水</td><td class="num">47件</td><td class="num">262件</td></tr>
<tr><td>木</td><td class="num">61件</td><td class="num">275件</td></tr>
<tr><td>金</td><td class="num">62件</td><td class="num">264件</td></tr>
<tr><td>土</td><td class="num">35件</td><td class="num">273件</td></tr>
<tr><td>日</td><td class="num">43件</td><td class="num">275件</td></tr>
</tbody></table></div>
<p class="small muted">集計の方法：火事速が記録した消防本部・自治体の出動情報（2023年11月〜2026年12月、2026年12月17日8時20分取得）のうち、種類が「車両火災」「建物火災」と書かれたものを、お知らせの時刻（出動または鎮火の時刻・日本時間）で数えました。同じ火事の「出動」と「鎮火」のお知らせが別々に入っているものがあります。同じ場所で4時間以内のものを1つにまとめると、車は約305件、建物は約1,625件になりますが、昼間が6割・平日が土日の約1.4倍という傾向は変わりませんでした。「火災」とだけ書かれたものは、種類がわからないので除いています。車の火事354件のうち、6割あまり（228件）は鹿児島市・宮崎県内・広島県の福山地区の消防の記録です。どの消防の分を1つ除いても、昼間が約6割で、平日のほうが多いのは変わりませんでした。ただし平日と土日の差は消防によってちがい、鹿児島市の記録だけでは曜日の差はほとんどありませんでした。全国のすべての火事ではありません。</p>
</details></section>
<section class="section"><h2>車の火事を防ぐ5つのこと</h2>
<ol>
<li><strong>枯れ草の上に車を止めない</strong>：熱い排気管が草にふれて、燃えることがあります（<a href="g-karekusa.html">枯れ草の火事が多い時間</a>）</li>
<li><strong>エンジンルームに物を置き忘れない</strong>：点検のあとの布や手ぶくろに注意</li>
<li><strong>油のもれ・へんなにおいは、早めにお店でみてもらう</strong></li>
<li><strong>あとから付けた電気の配線は、お店にたのむ</strong>：自分で付けた配線から火が出ることがあります</li>
<li><strong>ライターやスプレー缶を、車の中に置きっぱなしにしない</strong>：夏の車の中はとても熱くなります</li>
</ol></section>
<section class="section"><h2>もし車から煙が出たら</h2>
<ol>
<li><strong>安全な場所に止めて、エンジンを切る</strong></li>
<li><strong>みんなで車からおりて、はなれる</strong>。高速道路では、ガードレールの外へ</li>
<li><strong>119番</strong>に電話する。「車が燃えています」と、場所を伝える</li>
</ol>
<p>火を消そうとして、ボンネットを開けたり、車にもどったりしないでください。命がいちばん大切です。</p>
<p>119番で伝えることは<a href="g-119.html">119番通報の伝え方</a>に、火事が多い時間帯は<a href="g-stats.html">火事が多い月・時期・時間帯・曜日は？</a>にまとめています。</p>
<p>いま近くで火事が起きていないかは、<a href="map.html">火事マップ</a>や<a href="index.html">町名検索</a>でたしかめられます。</p></section>''',
     [('総務省消防庁「令和7年版 消防白書」火災種別ごとの状況', 'https://www.fdma.go.jp/publication/hakusho/r7/chapter1/section1/para1/69235.html'), ('総務省消防庁「令和7年版 消防白書」資料1-1-48 車両火災の主な出火原因', 'https://www.fdma.go.jp/publication/hakusho/r7/document/69420.html'), ('総務省消防庁「令和7年版 消防白書」火災の現状', 'https://www.fdma.go.jp/publication/hakusho/r7/chapter1/section1/para1/69229.html')],
     [('119', '119番通報の伝え方'), ('stats', '火事が多い月・時期・時間帯・曜日は？'), ('cause', '火事の原因ランキング')]),
    # 火事が消えるまでの時間（2026-12-21）。数字は data/raw/official_archive.json（2026-12-21 8:39 取得）を数えた固定値（id が o-b- のものだけ。受付サーバーの記録は出動と鎮火を1件にまとめるので除く）
    ('chinka', '火事は何分で消える？鎮火までの時間と「鎮圧」「鎮火」の違い', '火事が消えるまで、何分かかる？',
     '火事速が記録した消防のお知らせ608組で、「出動」から「鎮火」のお知らせまでの時間を調べました。真ん中は約36分。建物の火事は約69分、車の火事は約23分でした。「鎮圧」と「鎮火」の違い、国の統計、消えるまでに気をつけることもまとめます。',
     'とつぜんですが、クイズです。近くで火事が起きて、消防車が出動しました。<strong>「鎮火（ちんか）しました」というお知らせが出るまで、何分くらい</strong>だと思いますか？',
     '''<section class="section"><h2>答え合わせ。何分で消えた？</h2>
<p>正解は、<strong>約36分</strong>でした。思ったより早かったですか？ それとも、長かったですか？</p>
<p>これは、火事速が記録している消防のお知らせで調べた時間です。同じ火事の「出動しました」と「鎮火しました」がそろったものを、<strong>608組</strong>見つけました。短い順にならべた、ちょうど真ん中が約36分です。</p>
<p><strong>3件に2件</strong>は、1時間以内に鎮火のお知らせが出ていました。</p>
<p>でも、3時間をこえた火事も<strong>37組</strong>（約6％）ありました。この差は、どこから来るのでしょう？</p></section>
<section class="section"><h2>建物と車、どれだけ違う？</h2>
<p>何が燃えたかで分けてみると、はっきり違いが出ました。ここで、もう1問です。</p>
<!--part:q2-->
<!--part:f1-->
<p>種類がわかる5つの地域の<strong>どこで見ても</strong>、いちばん長いのは建物でした。</p>
<p>では、建物の火事だけを、時間ごとに分けてみます。</p>
<!--part:f2-->
<p>1時間以内に終わったのは、<strong>半分より少し下</strong>。2時間をこえたものも<strong>約21％</strong>ありました。5件に1件くらいです。</p>
<p class="small muted">お知らせには、燃えた広さや、時間がかかった理由はのっていません。このため、なぜ長いのかは、この記録だけではわかりません。</p>
<details class="g-data"><summary>くわしい数字と、集計の方法</summary>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>種類</th><th>組</th><th>真ん中</th><th>1時間以内</th></tr></thead><tbody>
<tr><td>建物</td><td class="num">271</td><td class="num">約69分</td><td class="num">46％</td></tr>
<tr><td>ごみ・草など</td><td class="num">164</td><td class="num">約26分</td><td class="num">84％</td></tr>
<tr><td>車</td><td class="num">45</td><td class="num">約23分</td><td class="num">91％</td></tr>
<tr><td>山林</td><td class="num">18</td><td class="num">約37分</td><td class="num">67％</td></tr>
<tr><td>ぜんぶ</td><td class="num">608</td><td class="num">約36分</td><td class="num">66％</td></tr>
</tbody></table></div>
<p class="small muted">「ぜんぶ」には、「火災」とだけ書かれた109組と、船の1組も入っています。「ごみ・草など」は、消防が「その他の火災」と書いたものです。山林は数が少ないので、目安です。</p>
<p class="small muted">集計の方法：火事速が記録した消防本部・自治体のお知らせ（2023年11月〜2026年11月はじめの分、2026年12月21日8時39分取得）を使いました。「出動」と「鎮火」の両方がまとまって残っている、宮崎県・滋賀県の湖北地域・彦根市・長野県上田市・新潟県上越市・福島県の会津若松地方の6つです。同じ消防・同じ町で、出動のあと12時間以内に出た鎮火を1組にしました。鎮火の記録1,030件のうち、組にできたのは608件（約6割）です。町名がない火事、12時間をこえた火事、出動と鎮火が1つの記録にまとまっていて時間がわからない火事などは、入っていません。全国のすべての火事ではありません。</p>
<p class="small muted">始まりは、お知らせに発生や通報の時刻が書かれていればその時刻、なければお知らせが出た時刻です。終わりは、鎮火のお知らせが出た時刻です。本文に火が消えた時刻が書かれたお知らせ14件で確かめると、鎮火のお知らせは、実際に消えてから1〜22分あと（真ん中は約6分）に出ていました。このため、本当に消えるまでの時間は、ここに書いた時間より少し短いと考えられます。</p>
</details></section>
<section class="section"><h2>長くかかった火事は、どれだけ広い？</h2>
<p>燃えた広さは、国（総務省消防庁）の統計でわかります。2023年の建物の火事9,898件を、消防が<strong>水をかけはじめてから</strong>鎮火までの時間で分けたものです。</p>
<ul>
<li><strong>5分以内</strong>に消えた火事：1件あたり約2㎡。たたみ1枚と少しです</li>
<li><strong>1時間半をこえた</strong>火事：約171㎡。なんと、<strong>たたみ約100枚分</strong>です</li>
</ul>
<p>しかも、1時間半をこえた火事は<strong>約42％</strong>。めずらしいことではありません。1時間以内に消えた火事も、同じ約42％でした。</p>
<p class="small muted">広さは、燃えた床の面積の平均です。たたみ1枚を約1.65㎡として計算しました。</p></section>
<section class="section"><h2>「鎮圧」と「鎮火」、実は違います</h2>
<p>ニュースで聞く「鎮圧（ちんあつ）」と「鎮火（ちんか）」。2つの言葉があるのを、ご存じですか？ どちらも「火が消えた」と聞こえますが、実は、意味が違うんです。</p>
<ul>
<li><strong>鎮圧</strong>：火の勢いをおさえて、もう<strong>広がる</strong>心配がなくなったこと。まだ火や煙が残っていることがあります</li>
<li><strong>鎮火</strong>：もう一度<strong>燃えだす</strong>おそれがないと、現場の消防の責任者が決めたこと</li>
</ul>
<p>つまり、「鎮圧」はまだ途中。炎が見えなくなっても、消防の仕事は続きます。かべの中や、くずれた物の下に火が残っていないかを調べて、残った火を消していくのです。</p>
<p>では、鎮圧から鎮火まで、どれくらいかかると思いますか？ 2016年の<a href="g-taika-itoigawa.html">糸魚川大火</a>では、火が出てから鎮圧まで約11時間、鎮火までは約30時間。広がる心配がなくなってからも、<strong>さらに20時間近く</strong>かかりました。</p>
<p class="small muted">「鎮圧」は川崎市消防局の決まり、「鎮火」は国の統計の説明をもとに、やさしく書きました。</p></section>
<section class="section"><h2>消えるまでに、気をつけること</h2>
<ol>
<li><strong>見に行かない</strong>：気になっても、がまんです。消防車やホースのじゃまになります。けむりをすう危険もあります</li>
<li><strong>けむりが来たら、窓をしめる</strong>：けむりを家に入れないようにします</li>
<li><strong>火の粉が飛んできたら、にげる用意をする</strong>：消防や警察の人の言うことを聞きます</li>
<li><strong>「消えましたか」と119番に聞かない</strong>：助けがいる人の電話が、つながりにくくなります</li>
</ol>
<p>鎮火したかどうかは、市町村の火災メールや、消防の<a href="dial-list.html">案内ダイヤル</a>でわかることがあります。調べ方は<a href="g-kajidoko.html">今どこで火事か調べる方法</a>にまとめています。</p>
<p>火事は、小さいうちに気づくことが大切です。<a href="g-jukeiki.html">火災警報器</a>が鳴るか、今日たしかめてみてください。</p></section>''',
     [('総務省消防庁「令和6年版 消防白書」資料1-1-46 建物火災の鎮火所要時間別1件当たり焼損状況等', 'https://www.fdma.go.jp/publication/hakusho/r6/document/68179.html'), ('川崎市消防局「再燃火災防止要綱」（鎮圧・鎮火の意味）', 'https://www.city.kawasaki.jp/templates/outline/cmsfiles/contents/0000007/7487/sainenboushiyoukou.pdf')],
     [('kajidoko', '今どこで火事か調べる方法'), ('taika-itoigawa', '糸魚川大火（2016年）とは'), ('119', '119番通報の伝え方'), ('stats', '火事が多い月・時期・時間帯・曜日は？'), ('shutsudo', '消防車が出動！本当に火事だったのは何割？')]),
    ('karekusa', '山火事・枯れ草火災が多い時間帯は？原因とたき火の注意、林野火災注意報', '枯れ草や山の火事、いちばん多いのは何時？',
     '枯れ草や山の火事は、何時に多いのでしょう。火事速が記録した消防のお知らせ345件を時間ごとに数え、建物の火事1,649件とくらべました。山火事の原因、2026年に始まった林野火災注意報・警報、たき火で気をつけることもまとめます。',
     '冬は、草も落ち葉もカラカラです。そこに小さな火がつくと、あっという間に広がることがあります。では、クイズです。<strong>枯れ草や山の火事は、何時ごろに多い</strong>と思いますか？',
     '''<section class="section"><h2>答え合わせ。多いのは何時？</h2>
<p>正解は、<strong>昼11時〜夕方4時</strong>でした。「火事は夜にこわいもの」と思っていた人には、意外かもしれません。</p>
<p>火事速の記録で、草や山の火事を345件見つけました。そのうち<strong>約6割</strong>が、この5時間に集まっていたのです。</p>
<p class="small muted">時刻は、消防のお知らせの時刻です。燃え始めた時刻ではなく、火が消えた時刻のものもあります。</p>
<!--part:f1-->
<p>1時間ごとに見ると、いちばん多いのは<strong>午後2時台</strong>で、49件でした。</p>
<p>反対に、夜8時から朝6時までは、10時間もあるのに<strong>約1割</strong>しかありませんでした。</p></section>
<section class="section"><h2>建物の火事とくらべると？</h2>
<p>「昼は人が起きているから、どんな火事も多いのでは？」と思いますよね。そこで、建物の火事1,649件も同じように数えました。</p>
<!--part:f2-->
<p>形がかなり違います。昼11時〜夕方4時の分は、建物では<strong>約3割</strong>。草や山の、半分くらいです。</p>
<p>夜はどうでしょう。建物の火事も夜は減りますが、草や山ほどではありません。夜8時〜朝6時の分は、草や山が約1割、建物は<strong>約3割</strong>でした。</p>
<p>記録が多い鹿児島市・広島県の福山地区・宮崎県を<strong>別々に見ても</strong>、草や山のほうが昼に集まっていました。</p>
<p>では、なぜ昼なのでしょう？ 火事速の記録には、原因がのっていません。だから、はっきりしたことは言えません。ただ、国の統計に、大きなヒントがあります。</p>
<details class="g-data"><summary>くわしい数字と、集計の方法</summary>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>火事</th><th>件</th><th>昼11〜16時</th><th>夜20〜6時</th></tr></thead><tbody>
<tr><td>草・山</td><td class="num">345</td><td class="num">61％</td><td class="num">10％</td></tr>
<tr><td>└鹿児島市</td><td class="num">173</td><td class="num">62％</td><td class="num">7％</td></tr>
<tr><td>└福山地区</td><td class="num">99</td><td class="num">58％</td><td class="num">11％</td></tr>
<tr><td>└宮崎県内</td><td class="num">36</td><td class="num">72％</td><td class="num">8％</td></tr>
<tr><td>建物</td><td class="num">1,649</td><td class="num">29％</td><td class="num">30％</td></tr>
<tr><td>└鹿児島市</td><td class="num">384</td><td class="num">29％</td><td class="num">30％</td></tr>
<tr><td>└福山地区</td><td class="num">264</td><td class="num">28％</td><td class="num">30％</td></tr>
<tr><td>└宮崎県内</td><td class="num">474</td><td class="num">33％</td><td class="num">29％</td></tr>
</tbody></table></div>
<p class="small muted">集計の方法：火事速が記録した消防本部・自治体のお知らせ（2023年11月〜2026年12月、2026年12月24日8時19分取得）を使いました。「草・山」は、消防が「枯草火災」「林野火災」と書いたものです。「建物」は「建物火災」と書いたものです。「火災」とだけ書かれたものは、種類がわからないので入れていません。同じ日・同じ町の同じ種類のお知らせは1件にまとめ、いちばん早い時刻（日本時間）で数えました。</p>
<p class="small muted">時刻は、発生や出動の時刻のほか、「鎮火」のお知らせの時刻しかわからないものもあります。「鎮火」「鎮圧」の記録を除いた196件で数えても、昼11時〜夕方4時は約60％でした。ただし、その約4分の3は鹿児島市の記録です。福山地区は、ほとんどが「鎮火」の時刻です。「宮崎県内」は、県内の消防本部の火災情報メールの分です。草・山の火事の約8割は、鹿児島市と福山地区の記録です。全国のすべての火事ではありません。</p>
</details></section>
<section class="section"><h2>山の火事、原因の1位は？</h2>
<p>ここで、もう1問です。</p>
<!--part:q2-->
<p>2位は「火入れ」。田畑や山の草を、わざと焼く作業のことです。こちらは153件で、約2割です。</p>
<p>林野庁によると、かみなりなど自然に起きる山火事は、日本では<strong>まれ</strong>です。多くは、人のちょっとした不注意から始まっています。</p>
<p>たき火も火入れも、人が外で動く時間にするもの。昼に多いことと関係があるかもしれませんが、火事速の記録だけではわかりません。</p>
<p>山火事が多い季節は<strong>1月〜5月</strong>。2020〜2024年の平均で、1年の約7割がこの時期に起きています。まさに、これからです。</p></section>
<section class="section"><h2>「林野火災注意報」って？</h2>
<p>「大雨注意報」は知っていても、「<strong>林野火災注意報</strong>」は初めて聞く人が多いのではないでしょうか。実は、2026年1月から各地で始まった、新しいお知らせなんです。</p>
<ul>
<li><strong>注意報</strong>：雨が少なく、山火事が起きやすい日に出ます。たき火など、外で火を使うのをひかえます</li>
<li><strong>警報</strong>：さらに風も強く、とても危ない日に出ます。決められた場所では、外で火を使うのは<strong>禁止</strong>。守らないと、罰金などになることがあります</li>
</ul>
<p>出すのは、市町村です。始まった時期や決まりは、町によって少し違います。「（市町村名） 林野火災注意報」で調べてみてください。</p></section>
<section class="section"><h2>火を使う前の5つの約束</h2>
<ol>
<li><strong>かわいた日・風の強い日は、火を使わない</strong>：注意報や警報が出ていないかも見ます</li>
<li><strong>枯れ草の近くで、たき火をしない</strong></li>
<li><strong>水を用意して、そばをはなれない</strong>：「ちょっとだけ」も、やめましょう</li>
<li><strong>最後は、完全に消す</strong>：炎が見えなくても、中に火が残っていることがあります</li>
<li><strong>草を焼く前に、市町村や消防に聞く</strong>：山やその近くで草を焼く「火入れ」は、市町村長の許可が必要です。ほかの場所でも、届け出がいることがあります</li>
</ol>
<p>「夜は火事が少ないから、夜に燃やせばいい」というのは、<strong>まちがい</strong>です。夜に少ないのは、夜が安全だからとは言えません。かわいた日や風の強い日は、昼も夜も火を使わないでください。</p>
<p>車も、枯れ草の上には止めないでください。<a href="g-kuruma.html">熱い排気管で草が燃える</a>ことがあります。</p></section>
<section class="section"><h2>もし火が広がったら</h2>
<ol>
<li><strong>すぐにはなれる</strong>：自分で消そうとして、火に近づきすぎないこと</li>
<li><strong>安全な場所から119番</strong>：「枯れ草が燃えています」と、場所を伝えます</li>
<li><strong>住所がわからないとき</strong>は、近くの建物や交差点、電柱の番号を言います</li>
</ol>
<p>くわしくは<a href="g-119.html">119番通報の伝え方</a>へ。山や畑に行く前に、一度読んでおくと安心です。</p></section>''',
     [('総務省消防庁「令和7年版 消防白書」火災種別ごとの状況（林野火災の件数・原因）', 'https://www.fdma.go.jp/publication/hakusho/r7/chapter1/section1/para1/69235.html'), ('林野庁「山火事のおきやすい時期はいつ？」', 'https://www.rinya.maff.go.jp/j/hogo/yamakaji/con_2.htm'), ('林野庁「山火事の直接的な原因にはどのようなものがあるの？」', 'https://www.rinya.maff.go.jp/j/hogo/yamakaji/con_3.htm'), ('林野庁「山火事予防に当たって注意することは？」', 'https://www.rinya.maff.go.jp/j/hogo/yamakaji/con_4.html'), ('青森県「林野火災警報・林野火災注意報について」', 'https://www.pref.aomori.lg.jp/soshiki/kikikanri/shobohoan/rinyakasaikeihou_tyuuihou.html'), ('総務省消防庁「林野火災への備え」', 'https://www.fdma.go.jp/mission/prevention/rinyakasai/sonae.html'), ('熊本市「林野火災注意報・林野火災警報」（出る条件と罰則）', 'https://www.city.kumamoto.jp/kiji00367985/index.html')],
     [('cause', '火事の原因ランキング（消防白書）'), ('stats', '火事が多い月・時期・時間帯・曜日は？'), ('tsuzuku', '「最近、火事が多い」は本当？火事は続くのか'), ('kuruma', '車の火事は、昼間と平日に多い'), ('119', '119番通報の伝え方')]),
    # 消防車が出動して本当に火事だった割合（2026-12-28）。数字は data/raw/official_archive.json（2026-12-28 8:33 取得）の名古屋市消防局の記録と、
    # 名古屋市火災情報の続報（鎮火・「火災ではありませんでした」。2026-12-28 9:18 取得）を、同じ区・同じ発生時刻（分まで）で突き合わせた固定値。対象は 2024-11-01〜2026-10-31
    ('shutsudo', '消防車が来たのに火事じゃない？出動のうち本当に火事だった割合', '消防車が出動！本当に火事だったのは何割？',
     '「火事です」の通報で消防車が出動しても、行ってみたら火事ではないことがあります。その割合を、火事速が記録した名古屋市の出動のお知らせ2年分・1,198件で調べました。火事と間違えやすいもの、まちがえて119番したときの伝え方もまとめます。',
     'ウーウー、カンカン。消防車が走っていくと、「どこかで火事だ」とドキッとしますよね。でも、着いてみたら火事ではなかった、ということもあるんです。では、クイズです。<strong>本当に火事だったのは、何割くらい</strong>だと思いますか？',
     '''<section class="section"><h2>答え合わせ。本当に火事だったのは？</h2>
<p>正解は、<strong>約6割</strong>でした。のこりの<strong>約4割は、火事ではなかった</strong>のです。</p>
<p>調べたのは、名古屋市です。名古屋市の消防は、消防車が出動すると「火災の通報があり消防車が出動しています」とお知らせします。そのあとに、<strong>結果も教えてくれる</strong>んです。</p>
<ul>
<li>火事だったとき：「〇時〇分に鎮火しました」</li>
<li>ちがったとき：「<strong>火災ではありませんでした</strong>」</li>
</ul>
<p>そこで、火事速が記録した2年分の出動1,198件に、この結果を1件ずつ合わせてみました。</p>
<!--part:f1-->
<p>10回出動したら、4回は火事ではなかった。思ったより多いと感じませんか？</p>
<details class="g-data"><summary>くわしい数字と、集計の方法</summary>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>結果</th><th>件</th><th>割合</th></tr></thead><tbody>
<tr><td>鎮火した（火事）</td><td class="num">713</td><td class="num">60％</td></tr>
<tr><td>火事ではなかった</td><td class="num">464</td><td class="num">39％</td></tr>
<tr><td>結果が見つからない</td><td class="num">21</td><td class="num">2％</td></tr>
</tbody></table></div>
<p class="small muted">集計の方法：火事速が記録した名古屋市消防局の出動のお知らせ（2024年11月1日〜2026年10月31日、2026年12月28日8時33分取得）を使いました。同じ区・同じ時刻のお知らせは1件にまとめています。結果は、名古屋市火災情報の「火災鎮火・誤報」のお知らせ（同じ日の9時18分取得）から、区と発生時刻が同じものを探しました。割合は四捨五入しているので、合計は100％になりません。</p>
<p class="small muted">名古屋市の「出動のお知らせ」だけの数字です。お知らせに出ない火事は入っていないので、市の火災の統計とは件数が合いません。お知らせの出し方は町によってちがうので、全国でも同じ割合とは言えません。</p>
</details></section>
<section class="section"><h2>夜は、まちがいが多い？</h2>
<p>「暗い夜は見まちがえやすいのでは？」と思って、時間ごとにもくらべてみました。</p>
<!--part:f2-->
<p>結果は、朝も昼も夜も<strong>3割台から4割台</strong>。「夜だけとくに多い」ということは、ありませんでした。</p></section>
<section class="section"><h2>火事のお知らせがない日は？</h2>
<p>名古屋市は、人口およそ230万人の大きな町です。ここで、もう1問です。</p>
<!--part:q2-->
<p>大きな町でも、<strong>5日に2日くらい</strong>は、「火事だった」というお知らせが1件もなかったのです。</p>
<p>ただし、お知らせに出ない火事もあるようです。「火事がまったくなかった日」とは言い切れません。</p>
<p>それに、消防車は休みではありません。この279日のうち、約半分の142日は、<strong>「火事かもしれない」と出動していた</strong>のです。</p></section>
<section class="section"><h2>どうして火事とまちがえるの？</h2>
<p>名古屋市のお知らせには、まちがえた理由までは書かれていません。だから、いちばん多い理由は、火事速の記録ではわかりません。</p>
<p>ただ、よく知られているものがあります。ビルなどについている<strong>自動火災報知設備</strong>です。煙や熱を見つけてベルを鳴らす機械ですが、堺市によると、こんなものにも反応することがあります。</p>
<ul>
<li>料理の熱や煙</li>
<li>煙によく似た<strong>湯気</strong></li>
<li>ほこりや、中に入った<strong>虫</strong></li>
<li>暖房などで、急に温度や湿度が変わったとき</li>
</ul>
<p>だからといって、ベルが鳴ったときに「どうせまちがいだ」と思うのは危険です。本当の火事のこともあります。まず、火事だと思って動いてください。</p></section>
<section class="section"><h2>火事かも？と思ったときの3つの約束</h2>
<ol>
<li><strong>煙や炎が見えたら、すぐ119番</strong>：近づいて確かめに行かないで、安全な場所からかけます</li>
<li><strong>見えたままを話す</strong>：「火事かどうかわからないけれど、2階の窓から煙が出ています」でだいじょうぶです</li>
<li><strong>かけたあとで火事ではないとわかったら、それも伝える</strong></li>
</ol>
<p>話す順番は、<a href="g-119.html">119番通報の伝え方</a>にまとめています。</p></section>
<section class="section"><h2>まちがえて119番にかけたら</h2>
<p>スマホのボタンを押してしまい、うっかり119番。そんなとき、あわてて切っていませんか？</p>
<p>実は、<strong>だまって切らないほうがいい</strong>んです。広島市によると、何も言わない電話には、もしものときを考えて救急車を出したり、確認の電話を何度もかけたりすることがあるそうです。</p>
<p>「<strong>すみません、まちがいです</strong>」と言えば、それで伝わります。</p>
<p>ただし、わざとうその通報をするのは別です。法律（消防法）で、罰せられることがあります。</p></section>
<section class="section"><h2>火事速の記録にも、入っています</h2>
<p>火事速の地図や町のページは、消防の「出動」のお知らせをもとにしています。そのため、<strong>あとから火事ではないとわかった出動</strong>が、残っていることがあります。</p>
<p>近くに印が出ていても、「出動があった」という意味で見てください。サイレンが聞こえたときの確かめ方は、<a href="g-kajidoko.html">今どこで火事か調べる方法</a>で紹介しています。</p></section>''',
     [('名古屋市消防局「名古屋市火災情報」火災鎮火・誤報', 'https://nagoya-fd.site2.ktaiwork.jp/?cat=3'), ('堺市「自動火災報知設備」（誤作動の原因）', 'https://www.city.sakai.lg.jp/kurashi/bosai/shobo/jigyosha/kasaiyobou/shoboyosetsubi/kasaihochi.html'), ('広島市「スマートフォンによる119番への間違い通報」', 'https://www.city.hiroshima.lg.jp/living/shobo-bohan/1006085/1025604/1025606/1013752.html'), ('e-Gov 法令検索「消防法」（第44条）', 'https://laws.e-gov.go.jp/law/323AC1000000186')],
     [('siren', 'サイレンの見分け方（消防車・救急車）'), ('119', '119番通報の伝え方'), ('tsuzuku', '「最近、火事が多い」は本当？火事は続くのか'), ('chinka', '火事が消えるまで、何分かかる？'), ('kajidoko', '今どこで火事か調べる方法')]),
    # 火事は続くのか（2026-12-31）。数字は data/raw/official_archive.json（2026-12-31 8:18 取得）の固定値。
    # 名古屋市：2024-11-01〜2026-10-31 の出動1,198件（同じ区・同じ時刻は1件。g-shutsudo と同じ数え方）。「計算」はポアソン分布（1日平均1.641件・730日）。
    # 福山地区・鹿児島市：2025-11-20〜2026-10-31（346日）。3時間以内の、同じ市町村で同じ町名か10分以内のお知らせは1件にまとめた
    ('tsuzuku', '火事が続くのはなぜ？ただの偶然？出動1,198件を1日ずつ数えた結果', '「最近、火事が多い」は本当？火事は続くのか',
     '火事が続くのは偶然？名古屋市の出動のお知らせ2年分・1,198件を1日ずつ数えると、多かった日の次の日も、ふだんと同じでした。ただし、山や枯れ草など外の火事は、次の日も多めの地域がありました。続くときに見る3つも紹介します。',
     'きのうも、きょうもサイレン。「最近、火事が多いな。まだ続くのかな」と思ったこと、ありませんか？ では、クイズです。<strong>出動が多かった日の次の日は、また多くなる</strong>と思いますか？',
     '''<section class="section"><h2>答え合わせ。次の日はどうなった？</h2>
<p>正解は、<strong>「ふだんと同じ」</strong>でした。</p>
<p>調べたのは、名古屋市の消防の「出動しました」というお知らせ、2年分です。1,198件を、1日ずつ数えてみました。</p>
<ul>
<li>ふだんの日：1日に平均<strong>1.64件</strong></li>
<li>3件以上あった日の、次の日：平均<strong>1.64件</strong></li>
</ul>
<p>なんと、ぴったり同じ。きのう多かったことは、きょうの数に関係がなさそうです。</p>
<p>この「出動」には、行ってみたら火事ではなかったものも入っています（<a href="g-shutsudo.html">本当に火事だったのは何割？</a>）。</p></section>
<section class="section"><h2>続いて見えるのは、どうして？</h2>
<p>サイコロを何回もふると、同じ目が3回つづくことがあります。サイコロに、しかけがなくてもです。</p>
<p>実は、<strong>偶然は、きれいにならばない</strong>んです。かたまったり、あいたりします。火事の出動も、これとよく似ていました。</p>
<!--part:f1-->
<p>1件もない日が137日。4件以上の日も66日。「でたらめに散らばったら、こうなる」と計算した日数と、だいたい同じです。</p>
<details class="g-data"><summary>計算した日数とくらべる</summary>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>1日の出動</th><th>実際</th><th>計算</th></tr></thead><tbody>
<tr><td>0件</td><td class="num">137日</td><td class="num">142日</td></tr>
<tr><td>1件</td><td class="num">237日</td><td class="num">232日</td></tr>
<tr><td>2件</td><td class="num">199日</td><td class="num">191日</td></tr>
<tr><td>3件</td><td class="num">91日</td><td class="num">104日</td></tr>
<tr><td>4件</td><td class="num">51日</td><td class="num">43日</td></tr>
<tr><td>5件以上</td><td class="num">15日</td><td class="num">19日</td></tr>
</tbody></table></div>
<p class="small muted">集計の方法：火事速が記録した名古屋市消防局の出動のお知らせ（2024年11月1日〜2026年10月31日の730日、2026年12月31日8時18分取得）を使いました。同じ区・同じ時刻のお知らせは1件にまとめています。「計算」は、出動がおたがいに関係なく起きると考えたときの日数です（ポアソン分布）。</p>
</details></section>
<section class="section"><h2>1時間に2回の出動は、めずらしい？</h2>
<p>では、もう1問。名古屋市の出動は、1日に平均1〜2件です。では、<strong>1時間もたたないうちに次の出動</strong>。これは、どのくらいあるでしょう？</p>
<!--part:q2-->
<p>市全体で見ると、ひと月に3回くらいは、あるんですね。これも、偶然だけで計算した回数とほぼ同じでした。</p>
<p>ほかにも、<strong>20日つづけて毎日出動</strong>したことがありました。はんたいに、5日つづけて1件もなかったこともあります。</p></section>
<section class="section"><h2>では、どんな火事も同じ？</h2>
<p>「なんだ、ぜんぶ偶然か」と思いましたか？ 実は、ちがう火事もあったんです。</p>
<p>火事の種類がわかる、広島県の福山地区でも調べました。火事が2件以上あった日の<strong>次の日</strong>を、ふだんの日とくらべます。</p>
<!--part:f2-->
<p>建物の火事は、ふだんと同じ。ところが、山や枯れ草など<strong>外の火事は、次の日も多め</strong>でした。鹿児島市でも、同じ向きの結果です。</p>
<details class="g-data"><summary>くわしい数字と、集計の方法</summary>
<div class="tbl-wrap"><table class="tbl"><thead><tr><th>100日あたり</th><th>ふだん</th><th>多い日の次の日</th></tr></thead><tbody>
<tr><td>福山・外</td><td class="num">68件</td><td class="num">100件</td></tr>
<tr><td>福山・建物</td><td class="num">71件</td><td class="num">70件</td></tr>
<tr><td>鹿児島・外</td><td class="num">47件</td><td class="num">81件</td></tr>
<tr><td>鹿児島・建物</td><td class="num">103件</td><td class="num">95件</td></tr>
</tbody></table></div>
<p class="small muted">集計の方法：福山地区消防組合と鹿児島市消防局のお知らせ（2025年11月20日〜2026年10月31日の346日、2026年12月31日8時18分取得）を使いました。「外」は、林野・枯れ草・その他の火災です（福山235件、鹿児島161件）。建物は福山244件、鹿児島356件。近い時刻・近い場所のお知らせは1件にまとめました。日付はお知らせの時刻で、鎮火の時刻のものもあります。</p>
<p class="small muted">外の火事の「多い日の次の日」は、福山が59日、鹿児島が27日だけです。数が少ないので、目安として見てください。次の章の「前後1か月ほどの平均」は、多い日の14日前から15日後まで（その日と次の日はのぞく）の平均です。鹿児島市の外の火事は、53件に対して81件でした。</p>
</details></section>
<section class="section"><h2>ちがいが出たのは、どうして？</h2>
<p>火事速の記録には、天気や原因が入っていません。だから、理由は言い切れません。</p>
<p>「外の火事が多い季節だから、続いて見えるだけでは？」とも考えました。前後1か月ほどの平均ともくらべましたが、福山地区では、100日あたり74件に対して、多い日の次の日は100件。季節だけでは、説明しきれないようです。</p>
<p>ただ、ヒントはあります。気象庁によると、空気や木がかわくと、火事は<strong>起きやすく、広がりやすく</strong>なるそうです。かわいた日が何日かつづけば、火事も続きやすいのかもしれません。</p>
<p>「実効湿度」という言葉をご存じですか？ 木のかわき具合を表す数字です。きょうだけでなく、<strong>きのうまでの湿度も入れて</strong>計算します。木は、何日もかけてかわいていくからです。</p>
<p>外の火事が多い時間は、<a href="g-karekusa.html">枯れ草や山の火事、いちばん多いのは何時？</a>で紹介しています。</p></section>
<section class="section"><h2>「続いているな」と思ったら、見る3つ</h2>
<ol>
<li><strong>乾燥注意報</strong>：出ている日は、たき火や草を焼くのをやめておきます</li>
<li><strong>場所</strong>：近くで続いているのか、はなれた町の火事なのか。<a href="map.html">火事マップ</a>でたしかめられます</li>
<li><strong>家のまわり</strong>：すぐ近くで続いて心配なときは、燃えやすい物を外に置かない。ごみは収集日の朝に出す。物置や車庫にはかぎをかける</li>
</ol>
<p>3つ目は、名古屋市の消防がすすめている、放火を防ぐ方法です。2024年の全国の火事のうち、放火と、その疑いがあるものは<strong>約10件に1件</strong>でした。あやしい火を見つけたら、すぐ119番です。</p></section>
<section class="section"><h2>きのう出動がなかったら、きょうは安心？</h2>
<p>最後に、もう1つ。出動が1件もなかった日の次の日は、平均1.55件。やっぱり、ふだんとあまり変わりませんでした。</p>
<p>続いているときも、静かなときも、家の火事への備えは同じです。寝る前に火のまわりを見る。火災警報器が鳴るか、ときどきためす（<a href="g-jukeiki.html">火災警報器の点検と交換</a>）。今夜、1つだけやってみませんか？</p></section>''',
     [('名古屋市消防局「名古屋市火災情報」（出動のお知らせ）', 'https://nagoya-fd.site2.ktaiwork.jp/?cat=2'), ('気象庁 はれるんライブラリー「最小湿度・実効湿度とは」', 'https://www.jma.go.jp/jma/kids/kids/faq/b1_11.html'), ('名古屋市「放火火災を防止するために」', 'https://www.city.nagoya.jp/bousai/shoubou/1012724/1013146/1013161/1013163.html'), ('総務省消防庁「令和7年版 消防白書」出火原因（放火の件数）', 'https://www.fdma.go.jp/publication/hakusho/r7/chapter1/section1/para1/69229.html')],
     [('shutsudo', '消防車が出動！本当に火事だったのは何割？'), ('karekusa', '枯れ草や山の火事、いちばん多いのは何時？'), ('stats', '火事が多い月・時期・時間帯・曜日は？'), ('kajidoko', '今どこで火事か調べる方法')]),
    ]
    ART = {
      'tsuzuku': {'hero': photo('tsuzuku'),
        'quiz': g_quiz('名古屋市で、消防の出動が3件以上あった日。その次の日の出動は、どうなった？', ['ふだんより多い', 'ふだんより少ない', 'ふだんと同じ'], 2, '名古屋市の2年分で、3件以上あった日は157日。その次の日は平均1.64件で、ふだんの1.64件と同じでした。', 'クイズ 1'),
        'points': ['出動が多かった日の<strong>次の日は、また多い</strong>？（名古屋市の2年分・1,198件で調べました）', '<strong>1時間に2回</strong>の出動は、めずらしい？', '<strong>続きやすい火事</strong>はある？', '続いていると感じたら、<strong>何を見ればいい</strong>？'],
        'parts': {'q2': g_quiz('名古屋市で、出動から1時間以内に次の出動があったのは、2年間で何回くらい？', ['約3回', '約30回', '約70回'], 2, '2年間で73回でした。次の出動までの時間のうち、約6％が1時間以内です。', 'クイズ 2'),
                  'f1': fig(art_cols([('0件', 137), ('1件', 237), ('2件', 199), ('3件', 91), ('4件', 51), ('5件〜', 15)], '1日の出動の数と、その日数', 6, '名古屋市・730日・単位：日'), '名古屋市・2024年11月〜2026年10月の1,198件（火事速の記録）'),
                  'f2': fig(art_bars([('多い日の次', 100), ('ふだん', 68)], '外の火事（山・枯れ草など）100日あたり'), '福山地区・2025年11月〜2026年10月の235件（火事速の記録）') + fig(art_bars([('多い日の次', 70), ('ふだん', 71)], '建物の火事 100日あたり'), '福山地区・同じ期間の244件（火事速の記録）')},
        'tip': ['見る3つ']},
      'shutsudo': {'hero': photo('shutsudo'),
        'quiz': g_quiz('火事の通報で消防車が出動。本当に火事だったのは、何割くらい？', ['約3割', '約6割', '約9割'], 1, '名古屋市の出動1,198件のうち、鎮火のお知らせが出た「本当の火事」は713件（約60％）でした。', 'クイズ 1'),
        'points': ['消防車が出動して、<strong>本当に火事だった割合</strong>は？（名古屋市の2年分・1,198件で調べました）', '<strong>夜は、まちがいが多い</strong>の？', '火事と<strong>まちがえやすいもの</strong>は？', '<strong>まちがえて119番</strong>にかけたら、どうする？'],
        'parts': {'q2': g_quiz('名古屋市で、「火事だった」というお知らせが1件もなかった日は、1年に何日くらい？', ['約20日', '約70日', '約140日'], 2, '2年（730日）のうち、279日でした。1年にすると、約140日です（結果が見つからない出動があった日は、入れていません）。', 'クイズ 2'),
                  'f1': fig(art_bars([('本当に火事', 713), ('ちがった', 464), ('わからない', 21)], '消防車が出動したあとの結果'), '名古屋市・2024年11月〜2026年10月の1,198件（火事速の記録と、名古屋市火災情報から集計）'),
                  'f2': fig(art_cols([('0', 35), ('3', 35), ('6', 40), ('9', 45), ('12', 33), ('15', 38), ('18', 43), ('21', 43)], '火事ではなかった割合（時間帯べつ）', 8, '単位：％・数字は〇時から3時間'), '名古屋市の、結果がわかった1,177件（火事速の記録と、名古屋市火災情報から集計）')},
        'tip': ['3つの約束']},
      'karekusa': {'hero': photo('karekusa'),
        'quiz': g_quiz('草や山の火事の約6割が、ある5時間に集まっていました。それはいつ？', ['朝6時〜11時', '昼11時〜夕方4時', '夕方4時〜夜9時'], 1, '火事速が記録した345件のうち、209件（約61％）が昼11時〜夕方4時でした。', 'クイズ 1'),
        'points': ['枯れ草や山の火事が<strong>多いのは何時</strong>？（火事速の記録345件で調べました）', '家などの<strong>建物の火事と、どう違う</strong>？', '山の火事の<strong>原因の1位</strong>は？', '2026年に始まった「<strong>林野火災注意報</strong>」って何？'],
        'parts': {'q2': g_quiz('山の火事の原因、全国でいちばん多いのは？', ['かみなり', 'たばこ', 'たき火'], 2, '2024年の山の火事831件のうち、245件がたき火でした。だいたい10件に3件です。', 'クイズ 2'),
                  'f1': fig(art_cols([('0', 8), ('3', 6), ('6', 11), ('9', 59), ('12', 135), ('15', 79), ('18', 33), ('21', 14)], '草や山の火事の時間帯', 2, '345件・数字は〇時から3時間'), '火事速の記録（読みとれている消防の分だけ）'),
                  'f2': fig(art_cols([('0', 127), ('3', 109), ('6', 148), ('9', 241), ('12', 294), ('15', 287), ('18', 259), ('21', 184)], '建物の火事の時間帯', 2, '1,649件・数字は〇時から3時間'), '火事速の記録（読みとれている消防の分だけ）')},
        'warn': ['火が広がったら'], 'tip': ['5つの約束']},
      'chinka': {'hero': photo('chinka'),
        'quiz': g_quiz('消防が出動してから鎮火のお知らせまで、だいたい何分？', ['約15分', '約36分', '約90分'], 1, '火事速が記録した608組のお知らせを短い順にならべると、真ん中は約36分でした。', 'クイズ 1'),
        'points': ['火事は<strong>何分くらいで消える</strong>？（火事速の記録608組で調べました）', '建物・車・ごみ。<strong>長くかかる火事はどれ</strong>？', '「<strong>鎮圧</strong>」と「<strong>鎮火</strong>」は何が違う？', '消えるまで、近くの人は<strong>何に気をつける</strong>？'],
        'parts': {'q2': g_quiz('建物の火事は、車の火事の何倍くらい時間がかかる？', ['ほとんど同じ', '約1.5倍', '約3倍'], 2, '車は約23分、建物は約69分。鎮火のお知らせまでに、3倍の時間がかかっていました（どちらも真ん中の時間）。', 'クイズ 2'),
                  'f1': fig(art_bars([('建物', 69), ('ごみ・枯れ草', 26), ('車', 23)], '鎮火のお知らせまでの時間（真ん中）', unit='分'), '火事速の記録（建物271組・ごみや枯れ草など164組・車45組）'),
                  'f2': fig(art_cols([('〜30分', 71), ('〜1時間', 55), ('〜2時間', 87), ('〜3時間', 35), ('3時間〜', 23)], '建物の火事が鎮火するまで', 5, '火事速の記録271組・単位：組'), '火事速の記録（6つの消防・自治体の分だけ）')},
        'warn': ['気をつけること']},
      'kuruma': {'hero': photo('kuruma') or art_kuruma_hero(),
        'points': ['車の火事は全国で<strong>1年に3,546件</strong>（1日に約10件）', '原因でいちばん多いのは<strong>排気管</strong>。次が電気機器・車の中の配線', '火事速の記録では、車の火事の<strong>6割が朝9時〜夕方6時</strong>。夜中はとても少ない', '<strong>平日は土日の約1.4倍</strong>。建物の火事は曜日でほとんど変わらない', '煙が出たら、<strong>止めて・おりて・はなれて・119番</strong>'],
        'figs': {'1位は排気管': fig(art_bars([('排気管', 636), ('電気機器', 316), ('車の配線', 311), ('放火', 178), ('たばこ', 138)], '車の火事の原因（全国・2024年）'), '出典：総務省消防庁「令和7年版 消防白書」（この5つ以外の原因と、不明・調査中の1,967件は図に入れていません）'),
                 '昼間と平日': fig(art_cols([('0', 11), ('3', 18), ('6', 39), ('9', 71), ('12', 72), ('15', 72), ('18', 38), ('21', 33)], '車の火事の時間帯（火事速の記録）', 3, '354件・数字は〇時から3時間'), '火事速の記録（読みとれている消防の分だけ）')
                              + fig(art_cols([('月', 57), ('火', 49), ('水', 47), ('木', 61), ('金', 62), ('土', 35), ('日', 43)], '車の火事の曜日（火事速の記録）', 2, '354件'), '火事速の記録（読みとれている消防の分だけ）')},
        'warn': ['煙が出たら'], 'tip': ['5つのこと']},
      'nenmatsu': {'hero': photo('nenmatsu') or art_nenmatsu_hero(),
        'points': ['火事速の記録では、3回の年末年始の合計で<strong>12月28日・29日</strong>がいちばん多かった', 'お正月の<strong>1月1〜3日</strong>は、年の瀬の<strong>半分くらい</strong>に減る（3回の年末年始すべて同じ）', 'ただし<strong>愛知県は三が日も減らなかった</strong>。年の瀬は<strong>昼間の火事</strong>と<strong>ごみなど「その他の火事」</strong>が多め', '大掃除では<strong>コンセントのほこり・火災警報器・ごみの分け方</strong>を見る', '家をあけるときは<strong>ストーブを消して、プラグをぬく</strong>'],
        'figs': {'年の瀬に多く': fig(art_cols([('24', 17), ('25', 18), ('26', 15), ('27', 19), ('28', 25), ('29', 25), ('30', 16), ('31', 13), ('1/1', 10), ('2', 13), ('3', 6), ('4', 16)], '年末年始の1日ごとの火事（火事速の記録）', 2, '12月24日〜1月4日・3回の年末年始の合計'), '火事速の記録（読みとれている消防の分だけ）')},
        'warn': ['3つの場所'], 'tip': ['4つの約束']},
      'stove': {'hero': photo('stove') or '',
        'points': ['ストーブの火事の<strong>4件に3件は電気ストーブ</strong>（東京・5年で451件のうち346件）', 'いちばん多い原因は、<strong>布団や洗濯物がふれること</strong>', '火事速の記録では、冬の建物火災は<strong>夕方6〜9時</strong>がいちばん多い', '寝るとき・出かけるときは<strong>必ず消す</strong>。まわりに物を置かない'],
        'figs': {'冬にふえる': fig(art_cols([(str(i + 1), v) for i, v in enumerate([114, 80, 61, 31, 11, 3, 2, 2, 2, 15, 33, 97])], '月別のストーブの火事（東京・5年分）', 3, '2020〜2024年の住宅火災・451件'), '出典：東京消防庁'),
                 'いちばん多いのは': fig(art_bars([('電気ストーブ', 346), ('石油ストーブ', 68), ('ガスストーブ', 37)], 'ストーブの種類ごとの火事（東京・5年分）'), '出典：東京消防庁（2020〜2024年の住宅火災）'),
                 '夕方の火事': fig(art_cols([('0', 40), ('3', 40), ('6', 55), ('9', 79), ('12', 96), ('15', 103), ('18', 109), ('21', 60)], '冬の建物火災の時間帯（火事速の記録）', 1, '582件・数字は〇時台から3時間'), '火事速の記録（読みとれている消防の分だけ）')},
        'warn': ['どうして燃える'], 'tip': ['4つの約束']},
      'coverage': {'hero': photo('coverage'),
        'points': ['地図の印が多い＝火事が多い、<strong>ではない</strong>', '30日の記録599件の<strong>半分以上が4つの道県</strong>。人の数のわりに火事がいちばん多い茨城県は<strong>0件</strong>', '自分の町の火事は<strong>町名検索・消防の電話案内・国の数字</strong>で調べる'],
        'figs': {'印が多い地域': fig(art_cols([('北海道', 134), ('新潟', 98), ('愛知', 56), ('宮城', 47), ('千葉', 38), ('広島', 34), ('埼玉', 29), ('熊本', 25)], '記録が多かった道県（30日・599件）', 4, '2026年11月8日〜12月7日'), '火事速の記録（読みとれている消防の分だけ）'),
                 'どうやって調べる': '<figure class="g-fig"><img src="assets/img/g-coverage-howto.jpg" width="1200" height="675" alt="スマートフォンの町名検索・電話・棒グラフの資料のイラストと「町名で検索」「電話で聞く」「国の数字でくらべる」の文字" loading="lazy" decoding="async" style="width:100%;height:auto;border-radius:12px"></figure>'},
        'tip': ['どうやって調べる']},
      'kanshin': {'hero': photo('kanshin'),
        'points': ['大きな地震の火事は、<strong>電気が原因のものが半数以上</strong>', '感震ブレーカーの設置率は<strong>5.2％</strong>（2022年）', '工事の要らない<strong>簡易タイプ</strong>なら自分で付けられる。<strong>認定マーク</strong>を目安に'],
        'tip': ['自治体の補助'], 'warn': ['付けたあとに']},
      'kasai-hoken': {'hero': photo('kasai-hoken'),
        'figs': {'申請代行': fig(art_daikou_compare(), '自分で請求すれば、手数料はかかりません'),
                 '請求の流れ': '<figure class="g-fig"><img src="assets/img/g-kasai-hoken-flow.jpg" width="1200" height="600" alt="保険会社に電話、消防署でり災証明書、書類と写真をそろえる、保険金が支払われる、の4つの手順のイラスト" loading="lazy" decoding="async" style="width:100%;height:auto;border-radius:12px"></figure>'},
        'points': ['火災保険の請求は、保険会社に<strong>自分で連絡</strong>すればできる。<strong>申請代行はいらない</strong>（自分でするなら手数料はかからない）', '消防署の<strong>り災証明書</strong>が必要になることがある', 'もらい火でも相手に賠償は求めにくい。<strong>請求の期限は3年</strong>'],
        'warn': ['申請代行', '勧誘に注意'], 'tip': ['請求の流れ']},
      'jukeiki': {'hero': photo('jukeiki'),
        'points': ['付いている家は、付いていない家に比べて<strong>死者数がおおむね半分</strong>', '全国で「決められた場所すべてに付いている」のは<strong>66.8％</strong>', '<strong>設置から10年</strong>を目安に本体ごと交換。点検はボタンを押すだけ'],
        'figs': {'付いている家と': fig(art_bars([('付いていない家', 9.6), ('付いている家', 3.0)], '火事100件あたりの死者数（東京消防庁・2024年）', unit='人'), '出典：東京消防庁「STOP！住宅火災」')},
        'tip': ['今日できる点検'], 'warn': ['訪問販売に注意']},
      'shokaki': {'hero': photo('shokaki'),
        'points': ['消火器などを使った初期消火は<strong>75.5％</strong>で被害を抑えた', '天ぷら油・布団の火事には<strong>強化液</strong>タイプが効果的', '住宅用の使用期限は<strong>おおむね5年</strong>。ふつうのごみには出せない'],
        'tip': ['使用期限は'], 'warn': ['やってはいけないこと', '消防署の方から']},
      'kajidoko': {'hero': photo('kajidoko') or art_kajidoko_hero(),
        'points': ['火や煙が目の前に見えたら、調べる前に<strong>119番</strong>', '場所を知りたいだけなら、<strong>案内ダイヤル・火災メール・火事速</strong>で確かめる', 'X の投稿は未確認の情報。<strong>確かめるための119番や現場見物はしない</strong>'],
        'figs': {'まず：': fig(art_kajidoko_flow(), '見えているか・知りたいだけかで、やることが変わります')}, 'warn': ['やってはいけないこと']},
      'siren': {'hero': photo('siren') or art_siren_hero(),
        'points': ['消防車は火災出動のとき「<strong>ウーウー＋カンカン</strong>」が多い', '救急車は「<strong>ピーポー</strong>」、パトカーは「<strong>ウー</strong>」', '使い分けは消防本部ごとに違う。場所は<strong>案内ダイヤルや火事速</strong>で確かめる'],
        'figs': {'消防車：': fig(art_siren_waves(), '3つのサイレンの音の動きのイメージ')}, 'tip': ['確かめるには']},
      '119': {'hero': photo('119') or art_119_hero(),
        'points': ['最初に「<strong>火事です</strong>」', '次に<strong>住所</strong>（市区町村から）と、<strong>何が燃えているか</strong>', '住所がわからなければ<strong>交差点・目立つ建物・電柱の番号</strong>'],
        'figs': {'聞かれる順番': fig(art_119_steps(), '119番で聞かれる順番と、答え方の例')}, 'tip': ['住所がわからないとき']},
      'cause': {'hero': photo('cause') or art_cause_hero(),
        'points': ['全国の火事は1年で<strong>37,141件</strong>（1日に約102件）', '原因の1位は<strong>たばこ</strong>、2位たき火、3位こんろ', '火事速の記録では、直近30日は<strong>建物火災</strong>がいちばん多い'],
        'figs': {'原因の上位3つ': fig(art_bars([('たばこ', 3058), ('たき火', 2781), ('こんろ', 2718)], '火事の原因 上位3つ（令和6年・全国）'), '出典：総務省消防庁「令和7年版 消防白書」'),
                 '火事速の記録から': fig(art_bars(stats, f'火事速の記録 直近30日の種類（{n30}件）', color='#2f6fb3'), '火事速が報道・消防本部の発表から記録したもの（毎日自動で更新）')},
        'tip': ['家でできる備え']},
      'taika-itoigawa': {'hero': photo('taika-itoigawa'),
        'points': ['原因は<strong>大型こんろの消し忘れ</strong>。強い南風と<strong>飛び火</strong>で10か所に同時に燃え広がった', '約4万㎡・<strong>147棟</strong>が焼け、17人がけが。亡くなった方はいない', 'その後、<strong>小さな飲食店にも消火器</strong>が義務に。まちには耐震性の防火水槽ができた'],
        'figs': {'概要と被害': fig(art_timeline([('10:20ごろ', '飲食店から出火', 'こんろの消し忘れ'), ('11:40', '最大瞬間風速27.2m/s', '飛び火で10か所に'), ('約11時間後', '鎮圧', '19の消防本部が応援'), ('約30時間後', '鎮火', '147棟が焼けた')], '糸魚川大火の時間の流れ（2016年12月22〜23日）'), '出典：新潟県 災害アーカイブ')},
        'warn': ['原因と、燃え広がった理由'], 'tip': ['家やお店でできること']},
    }
    st, ART['stats'] = stats_article(); G.append(st)
    for slug, title, h1, desc, lead, body, sources, related in G:
        pages[f'g-{slug}.html'] = guide_article(slug, title, h1, desc, lead, body, sources, related, ART.get(slug))
    items = ''.join(f'<li><a class="g-card" href="g-{esc(s_)}.html"><span class="g-thumb">{ART[s_]["hero"] or ""}</span><b>{esc(h1)}</b><span class="small muted">{esc(d_[:70])}…</span></a></li>' for s_, _t, h1, d_, *_ in G)
    # トップの「火事の調べ方・備え」に、新しい読み物6本をカードで出す（2026-12-08・AdSense の対応。build.py が index.html の <!--GUIDE_CARDS--> に入れる）
    global GUIDE_CARDS_HTML
    _new = sorted(G, key=lambda g_: GUIDE_DATES.get(g_[0], ('',))[0], reverse=True)[:6]
    GUIDE_CARDS_HTML = '<ul class="g-cards">' + ''.join(f'<li><a class="g-card" href="g-{esc(s_)}.html"><span class="g-thumb">{ART[s_]["hero"] or ""}</span><b>{esc(h1)}</b></a></li>' for s_, _t, h1, *_ in _new).replace('<img ', '<img loading="lazy" ') + '</ul>'
    pages['guide.html'] = page('guide', f'火事の調べ方・備え（ガイド）｜{SITE_NAME}', '近くで火事かどうかの調べ方、サイレンの見分け方、119番通報の伝え方、火事の原因と備えなど、火事にまつわる知識をまとめています。',
        f'''<section class="hero"><div class="wrap"><p class="crumb"><a href="index.html">トップ</a> ／ 火事の調べ方・備え</p><h1>火事の調べ方・備え</h1>
<p class="lead">サイレンや煙に気づいたときの調べ方と、火事に備えるための知識をまとめています。</p></div></section>
<div class="wrap"><section class="section"><p><a class="btn" href="quiz.html">火事・防災クイズに挑戦する（1回5問）</a>　<a class="btn" href="weekly.html">週の火事まとめ</a></p><ul class="g-cards">{items}</ul>
<p><a href="dial-list.html"><b>都道府県別 火災・災害の案内ダイヤル一覧</b></a><br><span class="small muted">出動中の火災を自動音声で案内する消防本部の電話番号</span></p></section></div>''',
        ld_extra=[bc_ld([('火事の調べ方・備え', None)])])
    pages.update(dial_pages())
    return pages

# ---------- 都道府県ごとの案内ダイヤル一覧 ----------
def dial_file(p): return f'dial-{p}.html'
def dial_pages():
    pages = {}
    by_pref = collections.defaultdict(list)
    for key, d in DIAL.items():
        p, c = key.split('|', 1)
        if d.get('tel') or d.get('web'): by_pref[p].append((c, d))
    order = [p for p in PREFS if p in by_pref]
    for p in order:
        rows = ''.join(
            f'<tr><td><a href="{esc(city_file(p, c))}">{esc(c)}</a></td><td>'
            + '<br>'.join(f'<a class="num" href="tel:{esc(t.replace("-", ""))}">{esc(t)}</a>' for t in d.get('tel', [])) + '</td><td>'
            + ' '.join(f'<a href="{esc(u)}" target="_blank" rel="noopener">公式ページ↗</a>' for u in d.get('web', [])[:2]) + '</td></tr>'
            for c, d in sorted(by_pref[p], key=lambda x: [n for n, _ in AREAS_RAW['prefs'][p]].index(x[0]) if x[0] in [n for n, _ in AREAS_RAW['prefs'][p]] else 999))
        n = len(by_pref[p])
        title = f'【一覧】{p}の火災・災害の案内ダイヤル（テレホンサービス）{n}市区町村｜{SITE_NAME}'
        desc = f'{p}の市区町村ごとの、消防本部の火災・災害の案内ダイヤル（いま出動している火災を自動音声で案内する電話番号）と、公式の出動情報ページの一覧（{n}市区町村）。'
        html = f'''<section class="hero"><div class="wrap"><p class="crumb"><a href="index.html">トップ</a> ／ <a href="guide.html">火事の調べ方・備え</a> ／ <a href="dial-list.html">案内ダイヤル一覧</a> ／ {esc(p)}</p>
<h1>{esc(p)}の火災・災害の案内ダイヤル</h1>
<p class="lead">サイレンが聞こえたとき、いまどこで火災が起きているかを自動音声で案内する、消防本部の電話番号です。<strong>確かめるための119番はやめてください。</strong></p></div></section>
<div class="wrap"><section class="section"><div class="tbl-wrap"><table class="tbl"><thead><tr><th>市区町村</th><th>案内ダイヤル</th><th>出動情報</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="small muted">番号・ページは各消防本部の公表をもとに集めたものです。変わることがあるため、つながらないときは各消防本部の公式サイトでご確認ください。</p>
<p class="small"><a href="{esc(pref_file(p))}">{esc(p)}の火事情報を見る →</a>　<a href="g-kajidoko.html">今どこで火事か調べる方法 →</a></p></section></div>'''
        pages[dial_file(p)] = page(dial_file(p)[:-5], title, desc, html, ld_extra=[bc_ld([('火事の調べ方・備え', 'guide.html'), ('案内ダイヤル一覧', 'dial-list.html'), (p, None)])])
    links = ''.join(f'<a href="{esc(dial_file(p))}">{esc(p)}<span class="cnt">{len(by_pref[p])}</span></a>' for p in order)
    pages['dial-list.html'] = page('dial-list', f'【都道府県別】火災・災害の案内ダイヤル（テレホンサービス）一覧｜{SITE_NAME}',
        f'全国{sum(len(v) for v in by_pref.values())}市区町村の、消防本部の火災・災害の案内ダイヤル（出動中の火災を自動音声で案内する電話番号）を都道府県別にまとめています。',
        f'''<section class="hero"><div class="wrap"><p class="crumb"><a href="index.html">トップ</a> ／ <a href="guide.html">火事の調べ方・備え</a> ／ 案内ダイヤル一覧</p>
<h1>火災・災害の案内ダイヤル一覧</h1><p class="lead">都道府県を選ぶと、市区町村ごとの番号が見られます。東京23区の番号と、119番との使い分けは「<a href="dial.html">サイレンが聞こえたら</a>」をご覧ください。</p></div></section>
<div class="wrap"><section class="section"><div class="town-grid">{links}</div></section></div>''', ld_extra=[bc_ld([('火事の調べ方・備え', 'guide.html'), ('案内ダイヤル一覧', None)])])
    return pages
