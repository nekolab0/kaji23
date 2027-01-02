// D1 を Node の組み込み SQLite で代用して、受付サーバーの動作を確認する
import { DatabaseSync } from 'node:sqlite';
import fs from 'node:fs';
import worker, { handle, pollKey, incCard, rewriteFirePage, shareClickOf, cleanTown, baseTown, checkBody, pollSources, ingestOfficial, receiveMail, isLoop, kickBuild, sourceDue, sourceWaitMs, liveUrl } from './src/index.js';
export function makeEnv() {
  const db = new DatabaseSync(':memory:');
  const D1 = { prepare: sql => { const st = db.prepare(sql); let args = []; const o = {
    bind: (...a) => { args = a; return o; }, first: async () => st.get(...args),
    run: async () => { const r = st.run(...args); return { meta: { changes: r.changes, last_row_id: Number(r.lastInsertRowid) } }; },
    all: async () => ({ results: st.all(...args) }) }; return o; } };
  // __fetch: サイトの data/live_pages.json などの外部への取得。既定は「ない」（テストから外に出ない）
  return { env: { DB: D1, ALLOW_ORIGIN: 'https://example.jp', SITE_URL: 'https://example.jp/kaji23', __fetch: async () => new Response('not found', { status: 404 }) }, db };
}
const isMain = import.meta.url === `file://${process.argv[1]}`;
if (isMain) {
  const { env, db } = makeEnv();
  const req = (method, path, body, ip = '1.2.3.4') => new Request('https://w.example' + path, { method, body: body && JSON.stringify(body), headers: { 'Content-Type': 'application/json', 'CF-Connecting-IP': ip } });
  const results = []; const ok = (name, cond, detail = '') => results.push({ name, ok: !!cond, detail: String(detail) });
  const t0 = new Date('2026-11-02T10:00:00Z'); const at = min => new Date(+t0 + min * 60e3);
  const J = async r => r.json();

  ok('町名の整形（札幌の条は漢数字にそろえる）', cleanTown('北32条西7丁目') === '北三十二条西7丁目' && baseTown('二十四軒1条') === '二十四軒一条' && cleanTown('本町5号') === '本町');
  ok('町名の整形（漢数字・番地）', cleanTown('赤羽西二丁目3番地') === '赤羽西2丁目' && cleanTown('白金１丁目5-3') === '白金1丁目' && baseTown('赤羽西2丁目') === '赤羽西', cleanTown('赤羽西二丁目3番地'));
  // 報告 → 火事にまとまる
  let r = await handle(req('POST', '/api/report', { ward: '北区', town: '赤羽西2丁目', kind: 'siren' }), env, t0); const a = await J(r);
  ok('報告を受け付けて火事IDを返す', r.status === 200 && a.incident, JSON.stringify(a));
  r = await handle(req('POST', '/api/report', { ward: '北区', town: '赤羽西3丁目', kind: 'smoke' }, '2.2.2.2'), env, at(5)); const b = await J(r);
  ok('同じ町・2時間以内は同じ火事', b.incident === a.incident, `${a.incident} / ${b.incident}`);
  r = await handle(req('POST', '/api/report', { ward: '北区', kind: 'fire' }, '3.3.3.3'), env, at(8)); const c = await J(r);
  ok('町名なしの報告は区内の直近の火事へ', c.incident === a.incident);
  r = await handle(req('POST', '/api/report', { ward: '北区', town: '王子', kind: 'siren' }, '4.4.4.4'), env, at(9)); const d = await J(r);
  ok('別の町は別の火事', d.incident && d.incident !== a.incident);
  r = await handle(req('POST', '/api/report', { ward: '北区', town: '赤羽西', kind: 'siren' }, '5.5.5.5'), env, at(200)); const e = await J(r);
  ok('2時間以上あくと別の火事', e.incident && e.incident !== a.incident);
  r = await handle(req('POST', '/api/report', { ward: '北区', town: '赤羽西', kind: 'smoke' }), env, at(1));
  ok('同じ人・同じ区は10分以内なら断る', r.status === 429, r.status);
  r = await handle(req('POST', '/api/report', { ward: '大阪市北区', kind: 'siren' }), env, t0);
  ok('都道府県なしで23区以外の名前は断る', r.status === 400);
  r = await handle(req('POST', '/api/report', { pref: '大阪府', city: '大阪市北区', town: '梅田1丁目', kind: 'smoke' }, '11.1.1.1'), env, at(2)); const osaka = await J(r);
  ok('全国: 大阪市北区の報告を受け付ける', r.status === 200 && osaka.incident && osaka.incident !== a.incident, JSON.stringify(osaka));
  r = await handle(req('POST', '/api/report', { pref: '北海道', city: '大阪市北区', kind: 'smoke' }, '11.1.1.2'), env, at(2));
  ok('全国: 都道府県と合わない市区町村は断る', r.status === 400);
  r = await handle(req('POST', '/api/report', { pref: '北海道', city: '泊村（国後郡）', kind: 'siren' }, '11.1.1.3'), env, at(2));
  ok('全国: 同名の村も区別して受け付ける', r.status === 200);
  r = await handle(req('POST', '/api/comment', { pref: '大阪府', city: '大阪市北区', town: '梅田', body: '梅田の方で煙が上がっています' }, '11.1.1.4'), env, at(3)); const oc = await J(r);
  ok('全国: 火事を指定しない口コミは同じ場所の火事に付く', r.status === 200 && oc.inc === osaka.incident, JSON.stringify(oc));
  r = await handle(req('POST', '/api/comment', { pref: '大阪府', city: '堺市堺区', body: '堺でもサイレンが聞こえる' }, '11.1.1.5'), env, at(4)); const sc = await J(r);
  ok('全国: 火事のない場所の口コミは掲示板へ', r.status === 200 && sc.inc === null);
  r = await handle(req('GET', '/f/' + osaka.incident), env, at(5));
  ok('全国: 共有ページに都道府県から表示', /大阪府大阪市北区梅田1丁目付近で火事の目撃報告｜火事速[\s\S]*目撃報告1件/.test(await r.text()));
  r = await handle(req('POST', '/api/report', { ward: '港区', kind: 'explosion' }), env, t0);
  ok('決められた種類以外は断る', r.status === 400);
  r = await handle(req('POST', '/api/report', { ward: '港区', town: '<script>', kind: 'siren' }, '9.9.9.9'), env, t0);
  ok('町名にタグなどは入れられない', r.status === 400);
  ok('IPアドレスをそのまま保存しない', db.prepare("SELECT COUNT(*) n FROM reports WHERE who LIKE '%1.2.3.4%'").get().n === 0);

  // 口コミ
  r = await handle(req('POST', '/api/comment', { inc: a.incident, body: '黒い煙が見えます。消防車5台くらい。119番は通報済み' }), env, at(10));
  const c1 = await J(r);
  ok('火事への口コミを受け付ける', r.status === 200 && c1.id, JSON.stringify(c1));
  r = await handle(req('POST', '/api/comment', { inc: a.incident, body: 'もう一件' }), env, at(10.5));
  ok('口コミは1分に1回まで', r.status === 429, r.status);
  const bad = [['https://example.com 見て', 'URL'], ['03-1234-5678に連絡', '電話'], ['赤羽西2-3-4の家', '番地'], ['3番地の家', '番地'], ['死ね', 'NG'], ['', '空']];
  const badRes = []; for (const [t] of bad) { const x = await handle(req('POST', '/api/comment', { ward: '北区', town: '赤羽西', body: t }, '7.7.7.' + badRes.length), env, at(20)); badRes.push(x.status); }
  ok('URL・電話番号・番地・中傷・空の口コミは断る', badRes.every(s => s === 400), badRes.join(','));
  ok('「119番」は番地とみなさない', checkBody('119番しました')[0] === '119番しました');
  r = await handle(req('POST', '/api/comment', { ward: '北区', town: '赤羽西1丁目', body: '先週も夜中にサイレンが続いていました' }, '8.8.8.8'), env, at(30));
  const c2 = await J(r);
  ok('町の掲示板への口コミ', r.status === 200 && c2.id);

  // 取得
  r = await handle(req('GET', '/api/incident?id=' + a.incident), env, at(31)); const inc = await J(r);
  ok('火事1件の件数と口コミ', inc.incident.counts.total === 3 && inc.incident.counts.siren === 1 && inc.incident.counts.smoke === 1 && inc.incident.counts.fire === 1 && inc.comments.length === 1 && inc.incident.town === '赤羽西2丁目', JSON.stringify(inc.incident));
  r = await handle(req('GET', '/api/live?hours=6'), env, at(210)); const live = await J(r);
  const la = live.incidents.find(x => x.id === a.incident);
  const tk = live.incidents.filter(x => x.pref === '東京都');
  ok('いまの火事の一覧（新しい順・最新口コミ付き・全国）', live.incidents.length === 5 && tk.length === 3 && live.incidents[0].id === e.incident && la && la.latest.length === 1, live.incidents.map(x => x.id).join(','));
  r = await handle(req('GET', '/api/live?hours=1'), env, at(600)); 
  ok('時間の範囲外は出さない', (await J(r)).incidents.length === 0);
  // 火事のページの対応（サイトの data/live_pages.json）と ?include=news（改修 B の PR4）
  ok('対応表がないとき: url は fire.html?id=・urlReady は false', live.incidents.every(x => x.urlReady === false && x.url === 'https://example.jp/kaji23/fire.html?id=' + encodeURIComponent(x.id)));
  { const pj = { generatedAt: '2026-11-02T13:00:00Z', official: { [a.incident]: 'f-o-' + a.incident + '.html', [d.incident]: 'https://evil.example/x.html' }, news: [
      { id: 'n-abc1234', pref: '東京都', city: '港区', town: '白金', first: at(100).toISOString(), last: at(150).toISOString(), building: '住宅', sources: 2, url: 'f-n-abc1234.html' },
      { id: 'n-old0001', pref: '東京都', city: '港区', town: '', first: at(-2000).toISOString(), last: at(-2000).toISOString(), url: 'f-n-old0001.html' },
      { id: 'n-bad0001', pref: '東京都', city: '港区', town: '', first: at(100).toISOString(), last: at(150).toISOString(), url: 'https://evil.example/f-n-x.html' },
      { id: 'n-bad0002', pref: '東京都', city: 'どこか市', town: '', first: at(100).toISOString(), last: at(150).toISOString(), url: 'f-n-bad0002.html' }] };
    const calls = []; const env2 = { ...env, __fetch: async u => { calls.push(u); return new Response(JSON.stringify(pj), { headers: { 'Content-Type': 'application/json' } }); } };
    let l = await J(await handle(req('GET', '/api/live?hours=6'), env2, at(210)));
    const la2 = l.incidents.find(x => x.id === a.incident), ld2 = l.incidents.find(x => x.id === d.incident);
    ok('url: ページを公開済みの火事は静的なページ・urlReady', la2.url === 'https://example.jp/kaji23/f-o-' + a.incident + '.html' && la2.urlReady === true && calls[0] === 'https://example.jp/kaji23/data/live_pages.json', JSON.stringify(la2.url));
    ok('url: ページのファイル名でないものは使わない（fire.html?id=・urlReady false）', ld2.url === 'https://example.jp/kaji23/fire.html?id=' + d.incident && ld2.urlReady === false);
    ok('報道の火事は既定では入れない', l.incidents.length === 5 && l.incidents.every(x => x.source !== 'news') && !('pagesAt' in l));
    l = await J(await handle(req('GET', '/api/live?hours=6&include=news'), env2, at(210.5)));
    const nw = l.incidents.filter(x => x.source === 'news');
    ok('include=news: 範囲内・正しい場所・ページのファイル名の報道だけ', nw.length === 1 && nw[0].id === 'n-abc1234' && nw[0].url === 'https://example.jp/kaji23/f-n-abc1234.html' && nw[0].urlReady === true && nw[0].place === '港区白金' && nw[0].news.building === '住宅' && l.incidents.length === 6 && l.pagesAt === pj.generatedAt, JSON.stringify(nw));
    ok('include=news: 発表と報道を合わせて新しい順', l.incidents.every((x, i, arr) => i === 0 || arr[i - 1].last >= x.last), l.incidents.map(x => x.last).join(','));
    ok('サイトの対応表は1分間使い回す', calls.length === 1);
    const env3 = { ...env, __fetch: async () => { throw new Error('down'); } };
    l = await J(await handle(req('GET', '/api/live?hours=6&include=news'), env3, at(212)));
    ok('対応表が取れなくても一覧は返す（url は fire.html?id=・報道なし）', l.incidents.length === 5 && l.incidents.every(x => x.urlReady === false && /fire\.html\?id=/.test(x.url)) && l.pagesAt === null);
    ok('liveUrl: 対応表がなければ fire.html?id=', liveUrl('https://s', null, 'x y').url === 'https://s/fire.html?id=x%20y'); }
  r = await handle(req('GET', '/api/town?ward=北区&town=赤羽西'), env, at(300)); const town = await J(r);
  ok('町ページ: その町の火事と掲示板', town.incidents.length === 2 && town.comments.length === 2, `火事${town.incidents.length} 口コミ${town.comments.length}`);
  r = await handle(req('GET', '/api/town?ward=北区&town=赤羽'), env, at(300)); const akabane = await J(r);
  ok('「赤羽」と「赤羽西」を混同しない', akabane.incidents.length === 0 && akabane.comments.length === 0);

  // 通報で非表示
  for (const ip of ['a', 'b', 'b', 'c']) await handle(req('POST', '/api/flag', { id: c1.id }, ip), env, at(40));
  r = await handle(req('GET', '/api/incident?id=' + a.incident), env, at(41));
  ok('3人の通報で非表示（同じ人の重複は数えない）', (await J(r)).comments.length === 0 && db.prepare('SELECT flags FROM comments WHERE id=?').get(c1.id).flags === 3);

  // 使われている機能の数（2026-12-11・E032）：表の中身と同じ数を返し、場所・本文・人は返さない
  { const u = await J(await handle(req('GET', '/api/usage?days=7'), env, at(60)));
    const since = new Date(+at(60) - 7 * 864e5).toISOString();
    const want = db.prepare('SELECT COUNT(*) n FROM reports WHERE at > ?').get(since).n, kinds = db.prepare("SELECT SUM(kind='siren') s, SUM(kind='smoke') m, SUM(kind='fire') f FROM reports WHERE at > ?").get(since);
    const cw = db.prepare('SELECT COUNT(*) n, SUM(hidden) h FROM comments WHERE at > ?').get(since), pw = db.prepare('SELECT COUNT(DISTINCT who) n FROM reports WHERE at > ?').get(since).n;
    ok('/api/usage: 報告・口コミの数が表と同じ（非表示の口コミも数える）', want > 0 && u.reports.total === want && u.reports.siren === kinds.s && u.reports.smoke === kinds.m && u.reports.fire === kinds.f && u.reporters === pw && u.comments.total === cw.n && u.comments.hidden === cw.h && cw.h >= 1, JSON.stringify(u));
    ok('/api/usage: 場所・本文・人の印は返さない', !/赤羽|梅田|堺|北区|煙が|who|endpoint/.test(JSON.stringify(u)), JSON.stringify(u));
    const old = await J(await handle(req('GET', '/api/usage?days=1'), env, new Date(+t0 + 3 * 864e5)));
    ok('/api/usage: 期間の外の報告は数えない・days は1〜30', old.reports.total === 0 && old.comments.total === 0 && old.days === 1 && (await J(await handle(req('GET', '/api/usage?days=999'), env, at(60)))).days === 30, JSON.stringify(old)); }

  // 共有ページ
  r = await handle(req('GET', '/f/' + a.incident), env, at(42)); const html = await r.text();
  ok('共有ページに場所と件数の見出し', /北区赤羽西2丁目付近で火事の目撃報告｜火事速/.test(html) && /目撃報告3件/.test(html) && /og:title/.test(html) && html.includes('https://example.jp/kaji23/fire.html?id=' + a.incident), html.match(/<title>.*?<\/title>/)[0]);
  ok('共有ページの見出しに投稿文を入れない（中身はエスケープ）', !/<script>alert/.test(html));
  r = await handle(req('GET', '/api/reports?hours=24'), env, at(42)); const old = await J(r);
  ok('旧形式の集計も動く', old.wards['北区'].total === 5);
  ok('他サイトからの読み込み許可（CORS）', r.headers.get('Access-Control-Allow-Origin') === 'https://example.jp');
  r = await handle(req('GET', '/api/counts'), env, at(60)); const cnt = (await J(r)).counts;
  ok('場所ごとの件数', cnt['東京都|北区|赤羽西'] === 2 && cnt['大阪府|大阪市北区|梅田'] === 1, JSON.stringify(cnt));
  r = await handle(req('POST', '/api/contact', { body: '赤羽西の口コミを削除してください' }), env, at(50));
  ok('削除依頼を受け付けて保存', r.status === 200 && db.prepare('SELECT COUNT(*) n FROM contact').get().n === 1);
  const salt = db.prepare("SELECT v FROM meta WHERE k='salt'").get();
  // 消防本部の出動情報: robots.txt を守り、火災だけを取り込み、利用者の報告と同じ火事にまとめる
  { const m = makeEnv(); const pnow = new Date('2026-11-03T00:00:00Z');
    // 先に利用者の報告（札幌市北区北32条西で 22:50）
    await handle(req('POST', '/api/report', { pref: '北海道', city: '札幌市北区', town: '北32条西7丁目', kind: 'smoke' }, '21.1.1.1'), m.env, new Date('2026-11-02T13:50:00Z'));
    const pages = {
      'https://www.119.city.sapporo.jp/robots.txt': [404, ''],
      'https://www.119.city.sapporo.jp/saigai/sghp.html': [200, '<h2>現在の災害出動</h2>〇札幌市<BR>　　現在出動中の災害はありません<BR><h2>現在の救急出動</h2><h2>過去の災害出動</h2><TABLE><TR><TD>本日（03日）</TD><TD>昨日（02日）</TD></TR><TR><TD COLSPAN=2>〇札幌市</TD></TR><TR><TD>●救助出動<BR>・東区北43条東3丁目（03時51分）<BR></TD><TD>●火災出動<BR>・北区北32条西7丁目（22時46分）<BR>●車両火災出動<BR>・南区澄川6条4丁目（06時54分）<BR></TD></TR></TABLE>'],
      'https://disif.city.kyoto.lg.jp/robots.txt': [200, 'User-agent: *\nDisallow: /annai/'],
    };
    const fetcher = async (u, opts = {}) => { new Headers(opts.headers || {}); /* 本番の fetch と同じく、見出しは英数字だけ（日本語が入ると読み取りが全部失敗する） */ const p = pages[u] || [404, '']; return new Response(p[1], { status: p[0], headers: { 'Content-Type': 'text/html; charset=utf-8' } }); };
    const rep = await pollSources(m.env, pnow, fetcher, 3);
    const sp = rep.find(r => r.id === 'sapporo'), ky = rep.find(r => r.id === 'kyoto');
    ok('出動情報: 札幌から火災2件（救助は捨てる）', sp && sp.status === 'ok' && sp.items === 2, JSON.stringify(rep));
    ok('出動情報: robots.txt で禁止されたページは読まない', ky && /robots/.test(ky.status), JSON.stringify(ky));
    const merged = m.db.prepare("SELECT * FROM incidents WHERE ward='札幌市北区'").all();
    ok('出動情報: 同じ場所の利用者の報告と同じ火事にまとめる', merged.length === 1 && merged[0].official === 1 && merged[0].n === 1 && merged[0].official_kind === '火災', JSON.stringify(merged));
    const car = m.db.prepare("SELECT * FROM incidents WHERE ward='札幌市南区'").get();
    ok('出動情報: 報告のない場所は新しい火事として作る', car && car.official === 1 && car.n === 0 && car.official_kind === '車両火災');
    const rep5 = await pollSources(m.env, new Date(+pnow + 300e3), fetcher, 3);
    ok('出動情報: 5分後には同じページを読まない（10分あける）', !rep5.some(r => r.id === 'sapporo'), JSON.stringify(rep5.map(r => r.id)));
    await pollSources(m.env, new Date(+pnow + 600e3), fetcher, 3);
    ok('出動情報: 同じ発表を二重に取り込まない', m.db.prepare('SELECT COUNT(*) n FROM official').get().n === 2);
    { const m2 = makeEnv(); const day1 = await pollSources(m2.env, pnow, fetcher, 3);   // 札幌だけを続けて読ませるため、別の環境で確かめる
      const night = await pollSources(m2.env, new Date('2026-11-03T15:05:00Z'), fetcher, 200);   // 日本時間 11/4 0:05。ページはまだ「本日（03日）」
      const ids = m2.db.prepare("SELECT id FROM official WHERE source='sapporo'").all();
      ok('出動情報: 札幌のページが0時すぎに前の日のままでも、翌日の火事を作らない', [day1, night].every(r => r.some(x => x.id === 'sapporo' && x.status === 'ok')) && ids.length === 2, JSON.stringify(ids)); }
    const inc = await (await handle(req('GET', '/api/incident?id=' + merged[0].id), m.env, pnow)).json();
    ok('出動情報: 火事のページに消防の発表と出典', inc.official.length === 1 && inc.official[0].name.includes('札幌市消防局') && inc.incident.official.kind === '火災', JSON.stringify(inc.official));
    const live = await (await handle(req('GET', '/api/live?hours=48'), m.env, pnow)).json();
    ok('出動情報: いまの火事の一覧に出る', live.incidents.filter(x => x.official).length === 2);
    // 「いま出動中」だけのページで、同じ火事が夜0時をまたいで載り続けても1件のまま（E047。11〜12月に仙台市・大村市などで二重になっていた）
    { const hk = makeEnv(), t0 = new Date('2026-12-28T13:00:00Z');   // 22:00 JST
      let body = '<ul><li>00月00日 00時00分頃 枚方市宮之阪２丁目 付近で一般建物火災が発生。</li></ul>', down = false;
      const f = async u => u === 'https://hnfd119.jp/saigai/saigaipc.html' ? new Response(down ? '' : body, { status: down ? 503 : 200, headers: { 'Content-Type': 'text/html; charset=utf-8' } }) : new Response('', { status: 404 });
      const poll = min => pollSources(hk.env, new Date(+t0 + min * 60e3), f, 500);
      const cnt = tb => hk.db.prepare(`SELECT COUNT(*) n FROM ${tb}`).get().n;
      for (let m = 0; m <= 300; m += 10) { down = m === 120; await poll(m); }   // 22:00〜翌3:00・0:00 に一度読めない
      ok('出動情報: 夜0時をまたいで載り続ける同じ火事は1件', cnt('official') === 1 && cnt('incidents') === 1, JSON.stringify([cnt('official'), cnt('incidents')]));
      body = '<p>現在発生している災害はありません</p>'; await poll(310);
      body = '<ul><li>00月00日 00時00分頃 枚方市宮之阪２丁目 付近で一般建物火災が発生。</li><li>00月00日 00時00分頃 枚方市池之宮２丁目 付近で一般建物火災が発生。</li></ul>'; await poll(300 + 600);
      ok('出動情報: いったん消えて10時間後にまた載った火事と、別の町の火事は新しく記録する', cnt('official') === 3 && cnt('incidents') === 3, JSON.stringify([cnt('official'), cnt('incidents')])); }
    // 町名から市の名前を外すように直しても、直す前に取り込んだ発表（48時間はページに残る）をもう1件にしない
    { const tr = makeEnv(), at = '2026-11-02T20:00:00.000Z', t1 = new Date('2026-11-03T00:00:00Z'), base = { source: 'sapporo', pref: '北海道', city: '千歳市', kind: '火災', at };
      await pollSources(tr.env, t1, async () => new Response('', { status: 404 }), 1);   // 表を作る
      const n = () => [tr.db.prepare('SELECT COUNT(*) n FROM official').get().n, tr.db.prepare('SELECT COUNT(*) n FROM incidents').get().n].join();
      await ingestOfficial(tr.env, [{ ...base, town: '千歳市富士' }], t1); const a = n();
      await ingestOfficial(tr.env, [{ ...base, town: '富士', idTown: '千歳市富士' }], t1); const b = n();
      await ingestOfficial(tr.env, [{ ...base, town: '美々', idTown: '千歳市美々' }], t1);
      const last = tr.db.prepare("SELECT town FROM official WHERE id LIKE '%美々%'").get();
      ok('出動情報: 町名の読み方を直しても、前に取り込んだ発表は1件のまま・新しい発表は市の名前なしで記録', a === '1,1' && b === '1,1' && n() === '2,2' && last.town === '美々', JSON.stringify([a, b, n(), last])); }
    // 読めないページの間引き: 3回続けて失敗したら30分あけ、失敗するたびに倍（最長6時間）。読めたら元に戻る
    { const t0 = new Date('2026-11-03T00:00:00Z'), at = ms => new Date(+t0 + ms);
      ok('間引き: 失敗2回までは10分ごとに読む', sourceDue({ fails: 2, last_try: t0.toISOString() }, at(10 * 60e3)));
      ok('どのページも、前に読んでから10分たつまでは読まない', !sourceDue({ fails: 0, last_try: t0.toISOString() }, at(60e3)) && !sourceDue({ fails: 0, last_try: t0.toISOString() }, at(9 * 60e3 + 59e3)) && sourceDue({ fails: 0, last_try: t0.toISOString() }, at(10 * 60e3)));
      ok('間引き: 3回失敗したら29分後は読まない', !sourceDue({ fails: 3, last_try: t0.toISOString() }, at(29 * 60e3)));
      ok('間引き: 3回失敗したら30分後に読む', sourceDue({ fails: 3, last_try: t0.toISOString() }, at(30 * 60e3)));
      ok('間引き: 4回なら1時間あける', !sourceDue({ fails: 4, last_try: t0.toISOString() }, at(59 * 60e3)) && sourceDue({ fails: 4, last_try: t0.toISOString() }, at(60 * 60e3)));
      ok('間引き: どれだけ失敗しても6時間で読む', sourceDue({ fails: 40, last_try: t0.toISOString() }, at(6 * 3600e3)));
      ok('間引き: 記録がなければ読む', sourceDue(undefined, t0));
      // 本番の監視（site/verify.js の M2）は「2時間＋sourceWaitMs」を過ぎたら止まっているとみなす。
      // 間引きで読む前に監視が error にならないこと（2026-11-18：kyoto だけで monitor が毎回失敗した）
      ok('間引き: 監視の「止まっている」より先に必ず読む', [0, 2, 3, 4, 5, 6, 7, 8, 12, 40].every(f => { const s = { fails: f, last_try: t0.toISOString() }; return sourceDue(s, at(2 * 3600e3 + sourceWaitMs(s))); }));
      ok('間引き: 失敗3回未満なら、時刻が未来・壊れていても読む', sourceDue({ fails: 2, last_try: at(3600e3).toISOString() }, t0) && sourceDue({ fails: 0, last_try: 'garbage' }, t0) && sourceDue({ last_try: 'garbage' }, t0));
      ok('間引き: 6時間より長くはあけない', sourceWaitMs({ fails: 99 }) === 6 * 3600e3 && sourceWaitMs({ fails: 2 }) === 0); }
    { const ky0 = m.db.prepare("SELECT fails FROM sources WHERE id='kyoto'").get(), sp0 = m.db.prepare("SELECT fails FROM sources WHERE id='sapporo'").get();
      ok('間引き: 読めないページは失敗の回数が増え、読めたページは0', ky0 && ky0.fails >= 1 && sp0 && sp0.fails === 0, JSON.stringify([ky0, sp0])); }
    const srcs = await (await handle(req('GET', '/api/sources'), m.env, pnow)).json();
    ok('出動情報: 読み取り状況を確認できる', srcs.sources.find(x => x.id === 'sapporo').status === 'ok');
    const nf = await handle(req('GET', '/api/incident?id=nothere&soft=1'), m.env, pnow); const nfj = await nf.json();
    ok('固定ページからの問い合わせは、見つからなくても200で incident: null', nf.status === 200 && nfj.incident === null && (await handle(req('GET', '/api/incident?id=nothere'), m.env, pnow)).status === 404);
    const ex = await (await handle(req('GET', '/api/official?days=7'), m.env, pnow)).json();
    ok('出動情報: サイト生成用に発表の記録を出す（町名まで・出典つき）', ex.items.length === 2 && ex.items.every(x => x.pref === '北海道' && x.source_name && x.kind) && ex.items.some(x => x.ward === '札幌市北区' && x.town === '北32条西7丁目'), JSON.stringify(ex.items));
  }
  // 23区だけの頃のデータ（都道府県なし）を東京都として引き継ぐ
  { const m = makeEnv(); const d = m.db;
    d.exec(`CREATE TABLE incidents (id TEXT PRIMARY KEY, ward TEXT NOT NULL, town TEXT, base TEXT, first_at TEXT NOT NULL, last_at TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, siren INTEGER NOT NULL DEFAULT 0, smoke INTEGER NOT NULL DEFAULT 0, fire INTEGER NOT NULL DEFAULT 0, comments INTEGER NOT NULL DEFAULT 0)`);
    d.exec(`INSERT INTO incidents (id, ward, town, base, first_at, last_at, n, siren) VALUES ('old1','北区','赤羽','赤羽','2026-11-02T09:00:00Z','2026-11-02T09:59:00Z',1,1)`);
    const x = await (await handle(req('POST', '/api/report', { ward: '北区', town: '赤羽', kind: 'smoke' }, '12.1.1.1'), m.env, t0)).json();
    ok('旧データを東京都として引き継ぎ、同じ火事にまとめる', x.incident === 'old1' && d.prepare("SELECT pref FROM incidents WHERE id='old1'").get().pref === '東京都', JSON.stringify(x)); }
  // 火災メールの受け取り
  { const m = makeEnv(); const b64 = s => Buffer.from(s, 'utf8').toString('base64'); const mnow = new Date('2026-11-04T08:00:00Z');
    const mk = (from, subj, body) => `From: ${from}\r\nSubject: =?UTF-8?B?${b64(subj)}?=\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n${b64(body)}`;
    const r1 = await receiveMail(m.env, mk('saitama.city-all@mpme.jp', 'さいたま市消防局　火災情報', '11月4日15時40分\n浦和区常盤6丁目付近で建物火災が発生しました。詳しくは https://example.jp/x?token=abc をご覧ください。問合せ info@example.jp'), mnow);
    ok('メール: 火災を取り込む', r1.added === 1, JSON.stringify(r1));
    await receiveMail(m.env, mk('x@mpme.jp', '登録完了', 'ご登録ありがとうございます。 https://example.jp/mypage?k=secret'), mnow);
    const srcs = await (await handle(req('GET', '/api/sources?debug=1'), m.env, mnow)).json();
    const smp = srcs.mailSamples || [];
    ok('メール: 受け取り状況と、改善用の本文（火災関係だけ・URLとアドレスは消す）', srcs.mails.some(x => x.id === 'mail-mpme.jp' && x.items === 1) && smp.length === 1 && !/token|info@/.test(smp[0].text) && smp[0].text.includes('[URL]'), JSON.stringify(srcs.mails) + JSON.stringify(smp));
    const H = o => ({ get: k => o[k.toLowerCase()] || null });
    ok('メール: 転送先から来たメールは送り返さない', isLoop({ from: 'Me@gmail.com', headers: H({}) }, 'me@gmail.com') && isLoop({ from: 'bounce@x.jp', headers: H({ 'x-forwarded-for': 'me@gmail.com alerts@kajisoku.jp' }) }, 'me@gmail.com') && !isLoop({ from: 'kasai@city.jp', headers: H({}) }, 'me@gmail.com') && isLoop({ from: 'kajisoku.mail@gmail.com', headers: H({ 'x-forwarded-to': 'alerts@kajisoku.jp' }) }, 'me@gmail.com'));
  }
  { let got = null; const st = await kickBuild({ GH_TOKEN: 'tok' }, async (u, o) => { got = { u, o }; return new Response(null, { status: 204 }); });
    ok('サイトの作り直しを GitHub に頼む（報道だけ・main）', st === 204 && /workflows\/daily\.yml\/dispatches$/.test(got.u) && JSON.parse(got.o.body).inputs.quick === 'true' && got.o.headers.Authorization === 'Bearer tok'); }
  ok('表と塩を自動で用意（塩はランダム48桁）', salt && /^[0-9a-f]{48}$/.test(salt.v));
  { const rb = await handle(new Request('https://api.example/robots.txt'), env); const top = await handle(new Request('https://api.example/'), env);
    const rbt = await rb.text();
    ok('受付サーバーは検索エンジンに読ませない（robots.txt）・トップはサイトへ移す', /Disallow: \//.test(rbt) && top.status === 301 && top.headers.get('Location') === 'https://kajisoku.jp/'); 
    ok('robots.txt：共有用ページ /f/ だけは X などのカード取得に開ける', /Allow: \/f\//.test(rbt) && rbt.indexOf('Allow: /f/') < rbt.indexOf('Disallow: /'), rbt);
    const fp = await handle(req('GET', '/f/' + a.incident), env, at(43));
    ok('共有用ページ /f/ は検索に出さない（X-Robots-Tag: noindex・canonical なし・og はページ自体に）', fp.headers.get('X-Robots-Tag') === 'noindex' && !/rel="canonical"/.test(await fp.clone().text()) && /og:title/.test(await fp.text())); }

  { // 火事ごとの SNS カード（2026-11-23）
    const now = new Date('2026-11-23T08:00:00Z');
    const off = incCard({ id: 'j92m28g', pref: '新潟県', ward: '新潟市江南区', town: '祖父興野', first_at: '2026-11-23T07:12:00Z', last_at: '2026-11-23T07:30:00Z', n: 0, comments: 0, official: 1, official_kind: '火災' }, 'https://kajisoku.jp', now);
    ok('カード：消防の出動がある火事は「場所で種別が発生」・日本時間・出動中', off.title === '新潟県新潟市江南区祖父興野で火災が発生｜火事速' && off.desc === '11月23日 16時12分ごろ発生。消防車が出動中。詳細は火事速で。' && off.url === 'https://kajisoku.jp/fire.html?id=j92m28g', JSON.stringify(off));
    const old = incCard({ id: 'x', pref: '新潟県', ward: '新潟市江南区', town: null, first_at: '2026-11-22T07:12:00Z', last_at: '2026-11-22T07:30:00Z', n: 2, comments: 1, official: 1, official_kind: '建物火災' }, 'https://kajisoku.jp', now);
    ok('カード：時間がたった火事に「出動中」と書かない', /出動しました。近所の人の目撃報告2件/.test(old.desc) && !/出動中/.test(old.desc), old.desc);
    const rep = incCard({ id: 'y', pref: '東京都', ward: '北区', town: '赤羽西2丁目', first_at: '2026-11-23T07:12:00Z', last_at: '2026-11-23T07:30:00Z', n: 3, comments: 1, official: 0 }, 'https://kajisoku.jp', now);
    ok('カード：報告だけの火事は未確認として「付近で火事の目撃報告」', rep.title === '北区赤羽西2丁目付近で火事の目撃報告｜火事速' && /目撃報告3件・口コミ1件/.test(rep.desc), JSON.stringify(rep));
    const src = '<title>火事の目撃情報｜火事速</title><meta name="description" content="汎用"><meta property="og:type" content="website"><meta property="og:title" content="火事の目撃情報｜火事速"><meta property="og:description" content="汎用"><meta property="og:url" content="https://kajisoku.jp/fire.html"><link rel="canonical" href="https://kajisoku.jp/fire.html">';
    const out = rewriteFirePage(src, { ...rep, title: 'A&B"<' });
    ok('fire.html の og だけ差し替え（title・description・canonical はそのまま・エスケープ）', out.includes('og:title" content="A&amp;B&quot;&lt;"') && out.includes('og:url" content="https://kajisoku.jp/fire.html?id=y"') && out.includes('<title>火事の目撃情報｜火事速</title>') && out.includes('name="description" content="汎用"') && out.includes('canonical" href="https://kajisoku.jp/fire.html"'), out);
    const saved = globalThis.fetch; globalThis.fetch = async () => new Response(src, { headers: { 'Content-Type': 'text/html; charset=utf-8' } });
    try {
      const page = await handle(new Request('https://kajisoku.jp/fire.html?id=' + a.incident), env, at(10));
      const html = await page.text();
      ok('kajisoku.jp/fire.html?id= は火事ごとの og を返す', /og:title" content="[^"]*赤羽西2丁目付近で火事の目撃報告｜火事速"/.test(html) && html.includes(`fire.html?id=${a.incident}`), html.slice(0, 300));
      const none = await (await handle(new Request('https://kajisoku.jp/fire.html?id=nosuchid'), env, at(10))).text();
      ok('ない ID は汎用のカードのまま', none === src);
      // X の投稿から来た人を数える（utm_source=x）。ボット・目印なしは数えない
      const now2 = new Date('2026-11-23T15:30:00Z');   // 日本時間 11/24 0:30
      const xu = `https://kajisoku.jp/fire.html?id=${a.incident}&utm_source=x&utm_medium=social&utm_campaign=fire_post`;
      ok('目印の読み取り：日本時間の日・小文字', JSON.stringify(shareClickOf(new Request(xu.replace('utm_source=x', 'utm_source=X'), { headers: { 'User-Agent': 'Mozilla/5.0 (iPhone) Twitter for iPhone' } }), now2)) === JSON.stringify({ day: '2026-11-24', inc: a.incident, src: 'x', campaign: 'fire_post' }));
      ok('目印の読み取り：Twitterbot・目印なしは数えない', shareClickOf(new Request(xu, { headers: { 'User-Agent': 'Twitterbot/1.0' } }), now2) === null && shareClickOf(new Request('https://kajisoku.jp/fire.html?id=' + a.incident), now2) === null);
      for (let i = 0; i < 2; i++) await handle(new Request(xu, { headers: { 'User-Agent': 'Mozilla/5.0' } }), env, now2);
      const xpage = await (await handle(new Request(xu, { headers: { 'User-Agent': 'Mozilla/5.0' } }), env, now2)).text();
      await handle(new Request(xu, { headers: { 'User-Agent': 'Twitterbot/1.0' } }), env, now2);
      ok('目印つきでも火事ごとの og を返す', /og:title" content="[^"]*赤羽西2丁目付近で火事の目撃報告｜火事速"/.test(xpage));
      const sc = await J(await handle(req('GET', '/api/share-clicks?days=7'), env, now2));
      ok('X から来た人の数（3回・ボットは除く）', sc.byDay.length === 1 && sc.byDay[0].n === 3 && sc.byDay[0].src === 'x' && sc.byDay[0].day === '2026-11-24' && sc.byInc[0].inc === a.incident, JSON.stringify(sc));
      const other = await handle(new Request('https://kajisoku.jp/index.html'), env, at(10));
      ok('サイトのほかのページはそのまま通す', (await other.text()) === src);
    } finally { globalThis.fetch = saved; }
  }
  // 例外で落ちても、ログを残して JSON の 500 を返す（2026-11-23。本番の Error rate 39.6% の調べ）
  {
    const se = console.error; const logged = []; console.error = m => logged.push(String(m));
    try {
      const bad = { DB: { prepare: () => { throw new Error('D1 が使えない'); } }, ALLOW_ORIGIN: '*' };
      const r = await worker.fetch(new Request('https://api.kajisoku.jp/api/town?pref=福島県&city=会津若松市&town=北会津町本田'), bad);
      const body = await r.json();
      ok('例外は 500 の JSON にして、URL とエラーの文をログに残す', r.status === 500 && body.error && logged.some(l => l.includes('/api/town') && l.includes('D1 が使えない')), logged[0]);
    } finally { console.error = se; }
  }
  // 前のリクエストの準備が終わっていなくても、次のリクエストはそれを待たずに自分で準備する（2026-12-24）
  // 本番では、前のリクエストで作った Promise を待つと handle_cross_request_promise_resolution で決して終わらず 500 になっていた
  {
    const { env: e2 } = makeEnv(); let first = true;
    const DB = { prepare: sql => { const st = e2.DB.prepare(sql); const o = { ...st,
      bind: (...a) => { st.bind(...a); return o; },
      run: () => { if (first) { first = false; return new Promise(() => {}); } return st.run(); } }; return o; } };
    const env3 = { ...e2, DB };
    handle(new Request('https://w.example/api/counts'), env3).catch(() => {});   // 1つ目は準備の途中で止まったまま
    const second = handle(new Request('https://w.example/api/counts'), env3).then(r => r.status, e => 'error: ' + e.message);
    const st = await Promise.race([second, new Promise(res => setTimeout(() => res('timeout'), 3000))]);
    ok('前のリクエストの準備を待たずに応える', st === 200, st);
  }
  // 毎分の cron が SELF（自分自身）を通して呼ぶ口：鍵がなければ 404、鍵があれば出動情報を読む（2026-12-28）
  { const { env: e4, db: d4 } = makeEnv();
    let r = await handle(new Request('https://internal.invalid/__poll', { method: 'POST' }), e4);
    ok('/__poll：鍵がなければ 404', r.status === 404, r.status);
    r = await handle(new Request('https://internal.invalid/__poll', { method: 'POST', headers: { 'X-Poll-Key': 'wrong' } }), e4);
    ok('/__poll：鍵が違えば 404', r.status === 404, r.status);
    const salt4 = d4.prepare("SELECT v FROM meta WHERE k='salt'").get().v;
    const g = globalThis.fetch; globalThis.fetch = async () => new Response('', { status: 404 });
    try { r = await handle(new Request('https://internal.invalid/__poll', { method: 'POST', headers: { 'X-Poll-Key': await pollKey(salt4) } }), e4); }
    finally { globalThis.fetch = g; }
    const body4 = await r.json();
    ok('/__poll：鍵が合えば出動情報を8ページ読む', r.status === 200 && body4.n === 8, JSON.stringify(body4));
    ok('/__poll：GET では動かない', (await handle(new Request('https://internal.invalid/__poll'), e4)).status !== 200);
  }
  // 相手が重くて読み取りが1分を超えても、次の回は同じページを読まない（読む前に時刻を書く・2026-12-28 検証役の指摘）
  { const { env: e5 } = makeEnv(); const t5 = new Date('2026-12-28T00:00:00Z'); let release; const gate = new Promise(r => { release = r; });
    const slow = async () => { await gate; return new Response('', { status: 404 }); };
    const run1 = pollSources(e5, t5, slow, 8);
    await new Promise(r => setTimeout(r, 50));
    const rep2 = await pollSources(e5, new Date(+t5 + 60e3), async () => new Response('', { status: 404 }), 8);
    release(); const rep1 = await run1;
    const ids1 = new Set(rep1.map(r => r.id));
    ok('読み取りが1分を超えても、次の回は同じページを読まない', rep1.length === 8 && rep2.length === 8 && !rep2.some(r => ids1.has(r.id)), JSON.stringify([rep1.map(r => r.id), rep2.map(r => r.id)]));
  }
  results.forEach(x => console.log(`${x.ok ? 'PASS' : 'FAIL'}  ${x.name}${x.detail !== '' ? ' — ' + x.detail : ''}`));
  fs.mkdirSync(new URL('../verify/', import.meta.url), { recursive: true });
  fs.writeFileSync(new URL('../verify/worker.json', import.meta.url), JSON.stringify({ at: new Date().toISOString(), results }));
  process.exit(results.some(x => !x.ok) ? 1 : 0);
}
