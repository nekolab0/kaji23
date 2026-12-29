// 報道からの火事速報（30分ごと・全国）: Googleニュースの検索RSSを取得 → 都道府県・市区町村・町名を抽出
//  - data/raw/news.json    … 直近30日の火事（サイトの一覧・火事のページ用）
//  - data/raw/news_archive.json … これまでの全件（場所と日付だけ。検索候補の「記録○件」に使う）
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url);
const { buildGeo, extractFireNewsJP, parseRSS, pinKnownPubDates, rememberNews, dropReattributed, assignNewsIds, attachFollowups, fetchQueries, newsFailStreak } = require('./news_jp.js');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const RAW = path.join(root, 'data', 'raw');
const areas = JSON.parse(fs.readFileSync(path.join(RAW, 'areas.json'), 'utf8'));
const townsJP = JSON.parse(fs.readFileSync(path.join(RAW, 'towns_jp.json'), 'utf8')).towns;
const geo = buildGeo(areas, townsJP);

const PREFS = Object.keys(areas.prefs);
const TOKYO23 = areas.prefs['東京都'].slice(0, 23).map(x => x[0]);
const queries = ['火事 when:1d', '火災 when:1d', '全焼 when:1d', '建物火災 when:1d',
  ...PREFS.map(p => `(火事 OR 火災) ${p} when:1d`),
  // 見出しに「火事・火災」が入らない報道（「住宅1棟全焼」「倉庫焼ける」など）も拾う
  ...PREFS.map(p => `(全焼 OR 半焼 OR 焼ける OR 燃える OR 焼損) ${p} when:1d`),
  ...TOKYO23.map(w => `(火事 OR 火災) "${w}" when:2d`)];
const fetchOne = async q => {
  const url = 'https://news.google.com/rss/search?q=' + encodeURIComponent(q) + '&hl=ja&gl=JP&ceid=JP:ja';
  const r = await fetch(url, { headers: { 'User-Agent': 'kaji23-news/1.0 (+https://github.com/nekolab0/kaji23)' } });
  if (!r.ok) throw new Error('HTTP ' + r.status);
  return parseRSS(await r.text());
};
// 検索ごとの記事数（100件＝Google ニュースの上限で頭打ち＝取りこぼしの疑い）と、その検索で初めて拾った記事の数。失敗した検索は最後に1回やり直す（E035）
const { items, perQuery, failed, failedFirst, retried } = await fetchQueries(queries, fetchOne);
for (const row of perQuery) if (row.err) console.error(row.q, row.err);
if (retried) console.log(`取得失敗のやり直し: ${retried}本 → ${retried - failed}本が取れた`);
// 検索ごとの記録（data/raw/news_queries.json）。「掲載件数が減った」とき、取りこぼし（頭打ち・取得失敗）か、火事そのものが少ないかを分ける
{
  const qfile = path.join(RAW, 'news_queries.json');
  const old = fs.existsSync(qfile) ? JSON.parse(fs.readFileSync(qfile, 'utf8')) : {};
  const at = new Date().toISOString();
  const saturated = perQuery.filter(x => x.n >= 100).map(x => x.q);
  const runs = [...(old.runs || []), { at, items: items.length, saturated: saturated.length, failed, failedFirst, retried }]
    .filter(x => Date.now() - new Date(x.at) < 14 * 864e5);
  const failStreak = newsFailStreak(runs, queries.length);
  fs.writeFileSync(qfile, JSON.stringify({ note: '報道の検索ごとの記事数（n）と初めて拾った記事数（added）。n が 100 は頭打ち。failStreak は半分を超えて失敗した回が続いた回数（3以上で verify.js の M5）。collector/news_run.mjs', at, saturated, perQuery, runs, failStreak }));
  console.log(`検索の頭打ち（100件）: ${saturated.length}本${saturated.length ? '（' + saturated.join('・') + '）' : ''}・取得失敗 ${failed}本`);
}
// 半分を超えて失敗した回（Google ニュースが一時的に HTTP 503 を返す回。12/5〜12/13 に1日1〜3回）は、報道のデータを前回のまま残し、
// サイトの生成・公開は続ける（2026-12-16。以前はここで止めていたので、その回は公開されず失敗のメールが届いていた）。
// 続いたときは verify.js の M5（3回）・M4（最終収集から3時間）が本番の監視として知らせる
if (failed > queries.length / 2) {
  console.log(`::warning::報道の検索の取得失敗が多いため、報道のデータは前回のまま公開を続けます（失敗 ${failed}/${queries.length}本）`);
  process.exit(0);
}

// 既存分とまとめる（同じidは新しい情報で上書き、媒体は合算）。23区だけだった頃の記録は東京都として引き継ぐ
const file = path.join(RAW, 'news.json');
const prev = (fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, 'utf8')).incidents : []).map(x => {
  if (x.pref) return x;
  const y = { ...x, pref: '東京都', city: x.ward };
  y.id = `東京都-${x.ward}-${x.town || 'x'}-${x.first.slice(0, 10)}`;
  return y;
});
// 一度見た記事は、最初に見た公開時刻で扱う（更新された古い記事を「今日の火事」にしない。news_jp.js の pinKnownPubDates）
const lfile = path.join(RAW, 'news_links.json');
const linkFile = fs.existsSync(lfile) ? JSON.parse(fs.readFileSync(lfile, 'utf8')) : {};
const known = linkFile.links || {}, attached = linkFile.attached || {};   // attached：前の火事に添えた記事（link のハッシュ → 火事の id・2026-12-27）
rememberNews(known, prev.flatMap(x => x.sources.map(s => [s.link, s.pub])));
const pinned = pinKnownPubDates(items, known);
const fresh = extractFireNewsJP(items, geo, { maxAgeHours: 48 });
rememberNews(known, fresh.articles);
const freshBefore = fresh.length;
// 固定の id（2026-12-07・改修 B の PR2）：前の回と同じ場所・日付の火事は前の id のまま、新しい火事だけ7文字の id（ページは f-n-{id}.html）
const afile = path.join(RAW, 'news_archive.json');
const archive = fs.existsSync(afile) ? JSON.parse(fs.readFileSync(afile, 'utf8')) : { note: '報道から取り出した火事の場所と日付（全期間）', fires: {} };
const usedIds = Object.keys(archive.fires);
let newIds = assignNewsIds(fresh, prev, usedIds);
const moved = dropReattributed(fresh, prev, attached);   // 前の回に別の火事に使った記事は、今回の火事に数えない
newIds += assignNewsIds(fresh, prev, usedIds);   // 記事を外して場所・日付が変わった火事の id を付け直す
const followLog = [];
const followups = attachFollowups(fresh, prev, followLog, attached);   // 前の火事の記事が落ちた回の続報は、前の火事に添える（新しいページにしない・2026-12-13）
newIds -= followups;
for (const k of Object.keys(attached)) if (!known[k]) delete attached[k];   // 記事の記録（30日分）から消えたら一緒に消す
fs.writeFileSync(lfile, JSON.stringify({ note: '一度見た火事の記事（link のハッシュ → 最初に見た公開時刻。30日分）。collector/news_jp.js の pinKnownPubDates。attached は前の火事に添えた記事（link のハッシュ → 火事の id）', links: known, attached }));
const byId = new Map(prev.map(x => [x.id, x]));
// 計測（2026-12-06・seo/decisions.md の改修 B の PR1）：町名なしの id（`-x-`）で、前の回と建物（用途）が食い違ったもの＝別の火事が混ざった疑い
const useChanged = [];
for (const x of fresh) {
  const o = byId.get(x.id);
  if (o && !x.town && o.building && x.building && o.building !== '建物不明' && x.building !== '建物不明' && o.building !== x.building)
    useChanged.push({ id: x.id, from: o.building, to: x.building, at: new Date().toISOString() });
  if (o) { const names = new Set(o.sources.map(s => s.name)); x.sources = [...o.sources, ...x.sources.filter(s => !names.has(s.name))].slice(0, 3); x.first = o.first < x.first ? o.first : x.first; }
  byId.set(x.id, x);
}
{
  const wfile = path.join(RAW, 'news_watch.json');
  let old = {}; try { old = JSON.parse(fs.readFileSync(wfile, 'utf8')); } catch {}
  const list = [...(old.useChanged || []), ...useChanged].filter(c => Date.now() - new Date(c.at) < 30 * 864e5);
  const fl = [...(old.followups || []), ...followLog].filter(c => Date.now() - new Date(c.at) < 30 * 864e5);
  fs.writeFileSync(wfile, JSON.stringify({ note: 'useChanged：町名なしの報道の火事（id が -x-）で、前の回と建物（用途）が食い違ったもの（30日分）。別の火事が同じ URL に混ざった疑い。followups：前の回の火事に添えた続報（30日分・2026-12-13〜。reason は word＝続報の見出し・day＝24時間未満（2026-12-27〜）。別の火事をまとめた疑いを見る）。collector/news_run.mjs・ops/metrics.py', useChanged: list, followups: fl }));
  if (followLog.length) console.log(`前の回の火事に添えた続報: ${followLog.map(c => `${c.id}（${c.city}${c.town}・${c.building}）`).join('・')}`);
  if (useChanged.length) console.log(`町名なしの火事で用途が変わった: ${useChanged.map(c => `${c.id}（${c.from}→${c.to}）`).join('・')}`);
}
const cutoff = Date.now() - 30 * 864e5;
const incidents = [...byId.values()].filter(x => new Date(x.first) > cutoff).sort((a, b) => b.first.localeCompare(a.first));
fs.writeFileSync(file, JSON.stringify({ collectedAt: new Date().toISOString(), window_hours: 48, queries: queries.length, items: items.length, incidents }));

// 全件の記録（id → [都道府県, 市区町村, 町名, 日付]）
for (const x of incidents) archive.fires[x.id] = [x.pref, x.city, x.town || '', x.first.slice(0, 10)];
fs.writeFileSync(afile, JSON.stringify(archive));
const byPref = {}; fresh.forEach(x => { byPref[x.pref] = (byPref[x.pref] || 0) + 1; });
console.log(`news: ${queries.length}本の検索・${items.length}件の記事（公開時刻を最初に見た時刻に戻した記事 ${pinned}件・前の回に別の火事に使った記事 ${moved}件、そのせいで外した火事 ${freshBefore - fresh.length}件・前の回の火事に添えた続報 ${followups}件） → ${fresh.length}件の火事（新しい id ${newIds}件）（保持 ${incidents.length}件・記録 ${Object.keys(archive.fires).length}件）`);
console.log('都道府県別:', Object.entries(byPref).sort((a, b) => b[1] - a[1]).map(([k, v]) => k + v).join(' '));
