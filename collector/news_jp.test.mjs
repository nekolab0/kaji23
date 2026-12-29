// 全国の報道抽出のテスト（見出しは検査用に作った架空のもの）
import { createRequire } from 'node:module'; import fs from 'node:fs';
const require = createRequire(import.meta.url);
const { buildGeo, extractFireNewsJP, pinKnownPubDates, rememberNews, dropReattributed, assignNewsIds, attachFollowups, fetchQueries, newsFailStreak } = require('./news_jp.js');
const areas = JSON.parse(fs.readFileSync(new URL('../data/raw/areas.json', import.meta.url)));
const towns = JSON.parse(fs.readFileSync(new URL('../data/raw/towns_jp.json', import.meta.url))).towns;
const geo = buildGeo(areas, towns);
const now = '2026-11-03T12:00:00Z', t = h => new Date(Date.parse(now) - h * 36e5).toUTCString();
const cases = [
  ['名古屋市中区栄で建物火災 けが人なし - 中京テレビ', ['愛知県', '名古屋市中区', '栄']],
  ['横浜市神奈川区三ツ沢下町で住宅火災 1人搬送 - tvk', ['神奈川県', '横浜市神奈川区', '三ツ沢下町']],
  ['東京・北区赤羽西の住宅で火事 - NHK', ['東京都', '北区', '赤羽西']],
  ['大阪市北区梅田のビルで火事 - 読売新聞', ['大阪府', '大阪市北区', '梅田']],
  ['広島県府中市で住宅全焼 - 中国新聞', ['広島県', '府中市', null]],
  // 市区町村の名前の一部を、同じ名前の町と読まない（2026-12-26・E044）。本当にその町のときは読む
  ['大阪府藤井寺市の施設で火災 - どこか', ['大阪府', '藤井寺市', null]],
  ['【速報】江戸川区で火事 建物2階 - どこか', ['東京都', '江戸川区', null]],
  ['千葉 木更津で住宅の小屋が全焼 - どこか', ['千葉県', '木更津市', null]],
  ['【茅ヶ崎】茅ヶ崎市の住宅で火災 - どこか', ['神奈川県', '茅ヶ崎市', null]],
  ['札幌市清田区の住宅で火事 - どこか', ['北海道', '札幌市清田区', null]],
  ['東京・江戸川区江戸川の住宅で火事 - どこか', ['東京都', '江戸川区', '江戸川']],
  ['江戸川区の住宅で火事 江戸川2丁目 - どこか', ['東京都', '江戸川区', '江戸川']],
  ['江戸川区の住宅で火事 現場は南小岩 - どこか', ['東京都', '江戸川区', '南小岩']],
  ['府中市で火事 - どこか', null],                                  // 東京都と広島県にあるので決めない
  ['札幌市北区で住宅火災 - HBC', ['北海道', '札幌市北区', null]],
  ['京都市伏見区で火事 - 京都新聞', ['京都府', '京都市伏見区', null]],
  ['東京都江東区大島で火事 - TBS', ['東京都', '江東区', '大島']],
  ['神奈川県小田原市で山林火災 - tvk', ['神奈川県', '小田原市', null]],
  ['消防団の訓練で火災を想定 - 新聞', null],
  ['北海道泊村で住宅火災 - HBC', ['北海道', '泊村', null]],
  // 見出しで「市・町・村」を省いた書き方
  ['三重・津の住宅火災 4人死亡 - 毎日新聞', ['三重県', '津市', null]],
  ['【火事】下松の事業所で倉庫全焼 - 中国新聞', ['山口県', '下松市', null]],
  ['珠洲で住宅全焼の火事 - HAB', ['石川県', '珠洲市', null]],
  ['兵庫 宍粟 住宅火災で1人死亡 - 神戸新聞', ['兵庫県', '宍粟市', null]],
  ['【速報】長岡駅近くで火災 - 新潟', ['新潟県', '長岡市', null]],
  ['西立神町で住宅1棟が全焼 けが人なし - KTN', ['長崎県', '長崎市', '西立神町']],
  ['山田さん宅で火事 - 新聞', null],                                  // 名字は地名にしない
  ['津波避難ビルで火災訓練 - 新聞', null],
  ['東北の山林火災 - 新聞', null],
  // 市の名前を省いた区（区のすぐ後ろの町名で市を決める）・よく知られた地区の呼び名（2026-11-22）
  ['「ストーブから出火」南区西長住の2階建て住宅で火災 - KBC', ['福岡県', '福岡市南区', '西長住']],
  ['南区で住宅火災 - どこか', null],
  ['中央区日本橋の雑居ビルで火事 - どこか', null],                    // 東京の中央区と大阪市中央区の両方にある（PR #51 の検証役の指摘）
  ['北区赤羽西の住宅で火事 - どこか', null],
  ['港区芝浦の倉庫で火災 - どこか', null],                                  // 町名がないと、どの市の南区か決めない
  ['【速報】大阪・心斎橋 商店街近くの6階建てビルで火事 - MBS', ['大阪府', '大阪市中央区', null]],
  ['「煙が充満」大阪・ミナミのビルで火事 - ABC', ['大阪府', '大阪市中央区', null]],
  ['東心斎橋のビルで火災 - 新聞', ['大阪府', '大阪市中央区', '東心斎橋']],
];
let ok = 0; const fails = [];
for (const [title, want] of cases) {
  const r = extractFireNewsJP([{ title, link: 'https://x/' + title, pubDate: t(1), source: 'テスト' }], geo, { now })[0];
  const got = r ? [r.pref, r.city, r.town] : null;
  if (JSON.stringify(got) === JSON.stringify(want)) ok++; else fails.push(`${title} → ${JSON.stringify(got)}（期待 ${JSON.stringify(want)}）`);
}
// 同じ火事をまとめる
const merged = extractFireNewsJP([
  { title: '名古屋市中区栄で建物火災', link: 'https://a', pubDate: t(3), source: '中京テレビ' },
  { title: '名古屋・中区栄のビル火災 けが人なし', link: 'https://b', pubDate: t(2), source: 'NHK' }], geo, { now });
if (merged.length === 1 && merged[0].sources.length === 2 && merged[0].town === '栄' && !merged[0].injured) ok++; else fails.push('同じ火事がまとまらない ' + JSON.stringify(merged.map(m => [m.city, m.town, m.sources.length])));
// 否定の見出しを、けが人・死者ありと読まない（2026-11-23・E014 の検証役の指摘）
const HARM_CASES = [['西立神町で住宅1棟が全焼 けが人なし - KTN', false, false], ['名古屋市中区栄で建物火災 死者はいない - NHK', false, false],
  ['横浜市神奈川区三ツ沢下町で住宅火災 1人搬送 - tvk', true, false], ['西立神町で住宅火災 1人死亡 - KTN', false, true], ['名古屋市中区栄で火災 けが人なし 1人死亡', false, true], ['西立神町で住宅火災 けが人はありませんでした', false, false],
  ['西立神町で住宅火災 けがはありません', false, false], ['西立神町で住宅火災 けが人がいない', false, false], ['西立神町で住宅火災 けが人は確認されず', false, false],
  ['西立神町で住宅火災 けが人は出ず', false, false], ['西立神町で住宅火災 けが人は確認されていません', false, false],
  ['西立神町で住宅全焼 死者、けが人なし', false, false], ['西立神町で住宅全焼 死者・けが人はいない', false, false], ['西立神町で住宅全焼 死亡者なし', false, false],
  ['西立神町で住宅全焼 けが人・死者なし', false, false], ['西立神町で住宅全焼 けが人や死者はいない', false, false], ['西立神町で住宅火災 男性けがなく', false, false],
  ['西立神町で住宅火災 1人死亡 けが人・重傷者なし', false, true], ['西立神町で住宅火災 女性1人が死亡 他にけが人はいない', false, true], ['西立神町で住宅火災 2人けが 死者は出ず', true, false], ['西立神町で住宅火災 2人けが、死者は出ず', true, false],
  ['西立神町で住宅火災 2人がけがをしたが、死者はいない', true, false], ['西立神町で住宅火災 死亡1人、けが人なし', false, true],
  ['西立神町で住宅全焼 けが人、死者ともになし', false, false], ['西立神町で住宅全焼 死者・けが人ともにいない', false, false], ['西立神町で住宅全焼 けが人・死者とも出ていない', false, false],
  ['西立神町で住宅全焼 けが人も死者もいない', false, false], ['西立神町で住宅火災 けが人はいなかった', false, false], ['西立神町で住宅全焼 けが人・死者は出なかった', false, false],
  ['西立神町で住宅火災 けが人は確認できていない', false, false], ['西立神町で住宅火災 負傷者や死者の情報はなし', false, false],
  ['西立神町で住宅火災 2人けが 1人死亡', true, true], ['西立神町で住宅火災 男性がけが、死者なし', true, false], ['西立神町で住宅火災 焼け跡から遺体', false, true],
  ['西立神町で住宅火災 3人が重傷', true, false], ['西立神町で住宅火災 1人が心肺停止', false, true], ['西立神町で住宅火災 2人がやけど', true, false],
  ['西立神町で住宅火災 死亡は確認されていない', false, false], ['西立神町で住宅火災 けが・死亡なし', false, false], ['西立神町で住宅火災 けがや死亡はなし', false, false], ['西立神町で住宅火災 けがも死亡もなし', false, false], ['西立神町で住宅火災 死亡や負傷はなかった', false, false], ['西立神町で住宅火災 1人も死亡していない', false, false], ['西立神町で住宅火災 1人の死亡確認されず', false, false], ['西立神町で住宅火災 遺体は見つかっていない', false, false], ['西立神町で住宅火災 心肺停止の人はいない', false, false], ['西立神町で住宅火災 死者0人', false, false], ['西立神町で住宅火災 けが人0人', false, false], ['西立神町で住宅火災 けがをしていない', false, false], ['西立神町で住宅火災 けがをした人はいない', false, false], ['西立神町で住宅火災 けがを負わず', false, false], ['西立神町で住宅火災 搬送されず', false, false], ['西立神町で住宅火災 搬送された人はいない', false, false], ['西立神町で住宅火災 やけどなし', false, false], ['西立神町で住宅火災 重傷はなし', false, false], ['西立神町で住宅火災 男性が負傷', true, false], ['西立神町で住宅火災 男性重体', true, false], ['西立神町で住宅火災 男性が亡くなる', false, true], ['西立神町で住宅火災 男性けが', true, false], ['西立神町で住宅火災 3人死傷', true, false], ['西立神町で住宅火災 1人が病院に運ばれる', true, false], ['西立神町で住宅火災 男性死亡 けが人なし', false, true], ['西立神町で住宅火災 2人けが 1人死亡 けが人なし', true, true],
  ['西立神町で住宅火災 けが人の有無を確認', false, false], ['西立神町で住宅火災 死傷者の有無確認中', false, false], ['西立神町で住宅火災 けが人は無かった', false, false],
  ['西立神町で住宅火災 10人が死亡', false, true], ['西立神町で住宅火災 20人搬送', true, false], ['西立神町で住宅火災 1人死亡し他にけが人はなし', false, true], ['西立神町で住宅火災 けが人がいるか確認中', false, false]];
for (const [title, inj, dead] of HARM_CASES) {
  const r = extractFireNewsJP([{ title, link: 'https://h/' + title, pubDate: t(1), source: 'テスト' }], geo, { now })[0];
  if (r && r.injured === inj && r.dead === dead) ok++; else fails.push('けが人・死者の読み ' + title + ' ' + JSON.stringify(r && [r.injured, r.dead]));
}
// 更新された古い記事（同じ link・新しい pubDate）を、今日の火事にしない（2026-11-18。豊後高田市の 11/8 の記事が 11/16 に再び出た型）
let extra = 0;
{
  const known = rememberNews({}, [['https://news.google.com/rss/articles/OLD?oc=5', new Date(Date.parse(now) - 8 * 864e5).toISOString()],
    ['https://news.google.com/rss/articles/NEW2?oc=5', new Date(Date.parse(now) - 5 * 36e5).toISOString()]], new Date(now));
  const its = [{ title: '大分県豊後高田市で住宅全焼', link: 'https://news.google.com/rss/articles/OLD?oc=5', pubDate: t(1), source: 'A' },
    { title: '名古屋市中区栄で建物火災', link: 'https://news.google.com/rss/articles/NEW2?oc=5', pubDate: t(1), source: 'B' },
    { title: '札幌市北区で住宅火災', link: 'https://news.google.com/rss/articles/FRESH?oc=5', pubDate: t(1), source: 'C' }];
  const n = pinKnownPubDates(its, known);
  const r = extractFireNewsJP(its, geo, { now, maxAgeHours: 48 });
  const ids = r.map(x => x.city + ':' + (Date.parse(now) - Date.parse(x.first)) / 36e5).sort();
  extra++;
  if (n === 2 && JSON.stringify(ids) === JSON.stringify(['名古屋市中区:5', '札幌市北区:1'])) ok++; else fails.push('更新された古い記事の扱い ' + n + ' ' + JSON.stringify(ids));
  rememberNews(known, r.articles, new Date(now));
  extra++;
  if (Object.keys(known).length === 3 && JSON.parse(JSON.stringify(r)).articles === undefined && r.articles.length === 2) ok++; else fails.push('記事の記録 ' + Object.keys(known).length);
  rememberNews(known, [], new Date(Date.parse(now) + 25 * 864e5));   // 30日より前の記録は消える
  extra++;
  if (Object.keys(known).length === 2) ok++; else fails.push('古い記録の削除 ' + Object.keys(known).length);
}
{
  // 前の回に別の日の火事に使った続報の記事だけが残った回（2026-11-20 山形市印役町の型）。別の日の火事を作らない
  const L = 'https://news.google.com/rss/articles/FOLLOW?oc=5';
  const prev = [{ id: '山形県-山形市-印役町-2026-11-19', sources: [{ name: 'A', link: 'https://news.google.com/rss/articles/FIRST?oc=5' }, { name: 'B', link: L }] }];
  const its = [{ title: '山形市印役町の車両火災 けが人', link: L, pubDate: t(1), source: 'B' },
    { title: '札幌市北区で住宅火災', link: 'https://news.google.com/rss/articles/OTHER?oc=5', pubDate: t(1), source: 'C' }];
  const r = extractFireNewsJP(its, geo, { now, maxAgeHours: 48 });
  const n = dropReattributed(r, prev);
  extra++;
  if (n === 1 && r.length === 1 && r[0].city === '札幌市北区') ok++; else fails.push('続報の記事だけの火事 ' + n + ' ' + JSON.stringify(r.map(x => x.id)));
  // 同じ id の火事なら、記事は外さない（前の回と同じ火事の更新）
  const r2 = extractFireNewsJP(its.slice(0, 1), geo, { now, maxAgeHours: 48 });
  const n2 = dropReattributed(r2, [{ id: r2[0].id, sources: [{ name: 'B', link: L }] }]);
  extra++;
  if (n2 === 0 && r2.length === 1) ok++; else fails.push('同じ火事の更新 ' + n2 + ' ' + r2.length);
  // ほかの記事も持つ火事は、使用済みの記事だけ外して残す（2026-11-19 墨田区向島の型）
  const its3 = [{ title: '墨田区向島の共同住宅で火災 1人死亡', link: L, pubDate: t(3), source: 'B' },
    { title: '墨田区向島で火事 1人死亡', link: 'https://news.google.com/rss/articles/NEW3?oc=5', pubDate: t(2), source: 'D' }];
  const r3 = extractFireNewsJP(its3, geo, { now, maxAgeHours: 48 });
  const n3 = dropReattributed(r3, [{ id: '東京都-墨田区-向島-2026-11-01', sources: [{ name: 'B', link: L }] }]);
  extra++;
  if (n3 === 1 && r3.length === 1 && r3[0].sources.length === 1 && r3[0].sources[0].name === 'D') ok++; else fails.push('使用済みの記事だけ外す ' + n3 + ' ' + JSON.stringify(r3));
  // 外した記事の「死亡」・時刻・町名を残さない（2026-11-21 PR #49 の検証役の再現。2026-11-27 に直した）
  const LD = 'https://news.google.com/rss/articles/DEAD?oc=5';
  const its4 = [{ title: '墨田区向島で住宅火災 1人死亡', link: LD, pubDate: t(40), source: 'B' },
    { title: '墨田区で住宅火災 1人けが', link: 'https://news.google.com/rss/articles/INJ4?oc=5', pubDate: t(6), source: 'E' }];
  const r4 = extractFireNewsJP(its4, geo, { now, maxAgeHours: 48 });
  const before4 = r4.length === 1 && r4[0].dead && r4[0].town === '向島' && r4[0].id === '東京都-墨田区-向島-2026-11-01';
  const n4 = dropReattributed(r4, [{ id: '東京都-墨田区-向島-2026-10-31', sources: [{ name: 'B', link: LD }] }]);
  extra++;
  const x4 = r4[0] || {};
  if (before4 && n4 === 1 && r4.length === 1 && !x4.dead && x4.injured && x4.town === null && x4.first === new Date(t(6)).toISOString() &&
    x4.id === '東京都-墨田区-x-2026-11-03' && x4.sources.length === 1 && x4.sources[0].name === 'E' && x4.confidence === 'low' && JSON.parse(JSON.stringify(x4)).members === undefined) ok++;
  else fails.push('外した記事から作り直す ' + before4 + ' ' + n4 + ' ' + JSON.stringify(r4));
  // 残った記事が前の回のこの火事のものなら、id を変えない（前の火事の更新。別の id の二重を作らない）
  const LK = 'https://news.google.com/rss/articles/KEEP5?oc=5';
  const its5 = [{ title: '墨田区向島で住宅火災 1人死亡', link: LD, pubDate: t(40), source: 'B' },
    { title: '墨田区向島で住宅火災 けが人', link: LK, pubDate: t(6), source: 'F' }];
  const r5 = extractFireNewsJP(its5, geo, { now, maxAgeHours: 48 });
  const id5 = r5[0] && r5[0].id;
  const n5 = dropReattributed(r5, [{ id: '東京都-墨田区-向島-2026-10-31', sources: [{ name: 'B', link: LD }] }, { id: id5, sources: [{ name: 'F', link: LK }] }]);
  extra++;
  if (n5 === 1 && r5.length === 1 && r5[0].id === id5 && r5[0].town === '向島' && !r5[0].dead && r5[0].sources.map(s => s.name).join() === 'F') ok++;
  else fails.push('前の火事の更新は id を変えない ' + n5 + ' ' + JSON.stringify(r5));
}
// 報道の火事の固定の id（2026-12-07・seo/decisions.md の改修 B の PR2）
{
  const LS = 'https://news.google.com/rss/articles/SAPPORO6?oc=5';
  const its6 = [{ title: '札幌市北区で住宅火災', link: LS, pubDate: t(1), source: 'HBC' }];
  const K = '北海道-札幌市北区-x-2026-11-03';
  const mk = () => extractFireNewsJP(its6, geo, { now, maxAgeHours: 48 });
  // 新しい火事は英小文字＋数字7文字。key は場所と日付のまま。2回目の呼び出しでは変えない
  const a = mk(); const na = assignNewsIds(a, [], []); const ida = a[0] && a[0].id; const na2 = assignNewsIds(a, [], []);
  extra++;
  if (na === 1 && /^[0-9a-z]{7}$/.test(ida) && a[0].key === K && na2 === 0 && a[0].id === ida) ok++; else fails.push('新しい id ' + na + ' ' + na2 + ' ' + JSON.stringify(a.map(x => [x.id, x.key])));
  // 同じ材料なら同じ id、使用済みの id とは重ならない
  const b = mk(); assignNewsIds(b, [], []);
  const c = mk(); assignNewsIds(c, [], [ida]);
  extra++;
  if (b[0].id === ida && /^[0-9a-z]{7}$/.test(c[0].id) && c[0].id !== ida) ok++; else fails.push('id の重なり ' + b[0].id + ' ' + c[0].id);
  // 前の回に同じ場所・日付の火事があれば、その id を使う（今までの「地名-日付」の id も、新しい形式の id も）
  const d = mk(); assignNewsIds(d, [{ id: K, sources: [] }], []);
  const e = mk(); assignNewsIds(e, [{ id: 'abc1234', key: K, sources: [] }], []);
  extra++;
  if (d[0].id === K && e[0].id === 'abc1234') ok++; else fails.push('前の id を使う ' + d[0].id + ' ' + e[0].id);
  // 新しい形式の id の火事の続きの回でも、前の回の記事を外さない（dropReattributed の前に id を付ける）
  const f = mk(); const prevF = [{ id: 'abc1234', key: K, sources: [{ name: 'HBC', link: LS }] }];
  assignNewsIds(f, prevF, []); const nf = dropReattributed(f, prevF); assignNewsIds(f, prevF, []);
  extra++;
  if (nf === 0 && f.length === 1 && f[0].id === 'abc1234') ok++; else fails.push('新しい形式の id の続き ' + nf + ' ' + JSON.stringify(f.map(x => x.id)));
  // 別の火事の記事を外して日付が変わっても、前の回の続きなら id と key は前の回のまま（次の回も同じ id に当たる。PR #109 の検証役の指摘）
  const LD7 = 'https://news.google.com/rss/articles/DEAD7?oc=5', LK7 = 'https://news.google.com/rss/articles/KEEP7?oc=5';
  const g = extractFireNewsJP([{ title: '墨田区向島で住宅火災 1人死亡', link: LD7, pubDate: t(40), source: 'B' },
    { title: '墨田区向島で住宅火災 けが人', link: LK7, pubDate: t(6), source: 'F' }], geo, { now, maxAgeHours: 48 });
  const kg = g[0] && g[0].key;
  const prevG = [{ id: 'old7777', key: '東京都-墨田区-向島-2026-10-31', sources: [{ name: 'B', link: LD7 }] }, { id: 'abc7777', key: kg, sources: [{ name: 'F', link: LK7 }] }];
  assignNewsIds(g, prevG, []); const ng = dropReattributed(g, prevG); const ng2 = assignNewsIds(g, prevG, []);
  extra++;
  if (ng === 1 && ng2 === 0 && g.length === 1 && g[0].id === 'abc7777' && g[0].key === kg && g[0].first === new Date(t(6)).toISOString()) ok++;
  else fails.push('前の回の続きは key も変えない ' + ng + ' ' + ng2 + ' ' + kg + ' ' + JSON.stringify(g.map(x => [x.id, x.key, x.first])));
  // 同じ日・同じ市区町村・町名なしで建物が食い違う2件（別の火事）は、別の id にする（前は同じ id で片方が消えていた・2026-12-09）
  const its2 = [{ title: '仙台市でマンション火災', link: 'https://news.google.com/rss/articles/SDJ1?oc=5', pubDate: t(5), source: 'A' },
    { title: '仙台市でビル火災', link: 'https://news.google.com/rss/articles/SDJ2?oc=5', pubDate: t(2), source: 'B' }];
  const h = extractFireNewsJP(its2, geo, { now, maxAgeHours: 48 });
  const kh = '宮城県-仙台市-x-2026-11-03';
  assignNewsIds(h, [], []);
  const ids = new Set(h.map(x => x.id));
  extra++;
  if (h.length === 2 && ids.size === 2 && h.every(x => /^[0-9a-z]{7}$/.test(x.id)) && h.filter(x => x.key === kh).length === 1) ok++;
  else fails.push('建物の違う2件は別の id ' + JSON.stringify(h.map(x => [x.id, x.key, x.building])));
  // 次の回：前の回の id を建物の同じ火事に渡す（並び順が変わっても入れ替わらない）。前の回にあった1件だけの火事の id はその火事に残る
  const prevH = h.map(x => ({ id: x.id, key: x.key, building: x.building, sources: [] }));
  const h2 = extractFireNewsJP(its2, geo, { now, maxAgeHours: 48 }).reverse(); assignNewsIds(h2, prevH, []);
  const by = a => Object.fromEntries(a.map(x => [x.building, x.id]).sort());
  const prevOne = [{ id: 'sdj0001', key: kh, building: 'ビル', sources: [] }];
  const h3 = extractFireNewsJP(its2, geo, { now, maxAgeHours: 48 }); assignNewsIds(h3, prevOne, []);
  extra++;
  if (JSON.stringify(by(h2)) === JSON.stringify(by(h)) && by(h3)['ビル'] === 'sdj0001' && by(h3)['共同住宅'] && by(h3)['共同住宅'] !== 'sdj0001') ok++;
  else fails.push('次の回も同じ id ' + JSON.stringify([by(h), by(h2), by(h3)]));
  // 次の回にビルの火事だけが残っても、共同住宅の id（元の key の方）を取らず、自分の id のまま（SEO 担当の条件・2026-12-09）
  const h4 = extractFireNewsJP([its2[1]], geo, { now, maxAgeHours: 48 }); assignNewsIds(h4, prevH, []);
  extra++;
  if (h4.length === 1 && h4[0].id === by(h)['ビル'] && h4[0].id !== by(h)['共同住宅']) ok++;
  else fails.push('1件だけ残っても id を取り違えない ' + JSON.stringify([by(h), h4.map(x => [x.id, x.key])]));
  // 続報だけが来た回（前の火事の記事が検索結果から落ちた）：前の回の同じ町・同じ建物・72時間以内の火事に添える（2026-12-13・E034）
  {
    const prevF = [{ id: 'nag0001', key: '東京都-江東区-大島-2026-11-02', pref: '東京都', city: '江東区', town: '大島', chome: null, building: '住宅',
      first: new Date(t(30)).toISOString(), dead: true, injured: false, sources: [{ name: 'A', link: 'https://news.google.com/rss/articles/FU0?oc=5' }] }];
    const mkF = (title, h) => { const f = extractFireNewsJP([{ title, link: 'https://news.google.com/rss/articles/FU' + h + '?oc=5', pubDate: t(h), source: 'B' }], geo, { now, maxAgeHours: 48 });
      assignNewsIds(f, prevF, []); dropReattributed(f, prevF); assignNewsIds(f, prevF, []); return f; };
    const f1 = mkF('東京都江東区大島の住宅火災 死亡した人の身元判明', 6); const log1 = []; const n1 = attachFollowups(f1, prevF, log1);
    extra++;
    if (n1 === 1 && f1.length === 1 && f1[0].id === 'nag0001' && f1[0].key === prevF[0].key && f1[0].first === prevF[0].first && f1[0].dead === true && log1.length === 1 && log1[0].id === 'nag0001' && log1[0].town === '大島') ok++;
    else fails.push('続報は前の火事に添える ' + n1 + ' ' + JSON.stringify(f1.map(x => [x.id, x.key, x.first, x.dead])));
    // 建物が食い違う（住宅とビル）・別の町・72時間をこえる・前の火事も今回出ている、ときは添えない（本当に別の火事を消さない）
    // 同じ町・同じ建物でも、続報の見出しでない（別の火事の）記事は添えない。日付・死亡の印が前の火事のものにならない（PR #129 の検証役の指摘）
    const f0 = mkF('東京都江東区大島の住宅で火事 けが人なし', 6), n0 = attachFollowups(f0, prevF);
    extra++;
    if (n0 === 0 && f0.length === 1 && f0[0].id !== 'nag0001' && f0[0].dead === false && f0[0].first === new Date(t(6)).toISOString()) ok++;
    else fails.push('続報でない別の火事は添えない ' + n0 + ' ' + JSON.stringify(f0.map(x => [x.id, x.first, x.dead])));
    const f2 = mkF('東京都江東区大島のビル火災 原因は', 6), n2 = attachFollowups(f2, prevF);
    const f3 = mkF('東京都江東区亀戸の住宅火災 身元判明', 6), n3 = attachFollowups(f3, prevF);
    const prevOld = [{ ...prevF[0], first: new Date(t(80)).toISOString() }];
    const f4 = extractFireNewsJP([{ title: '東京都江東区大島の住宅火災 身元判明', link: 'https://news.google.com/rss/articles/FU7?oc=5', pubDate: t(6), source: 'B' }], geo, { now, maxAgeHours: 48 });
    assignNewsIds(f4, prevOld, []); const n4 = attachFollowups(f4, prevOld);
    const f5 = mkF('東京都江東区大島の住宅火災 原因は', 6); f5.push({ ...prevF[0] }); const n5 = attachFollowups(f5, prevF);
    extra++;
    if (n2 === 0 && n3 === 0 && n4 === 0 && n5 === 0 && f2[0].id !== 'nag0001' && f3[0].id !== 'nag0001' && f4[0].id !== 'nag0001') ok++;
    else fails.push('別の火事は添えない ' + JSON.stringify([n2, n3, n4, n5]));
    // 同じ回に続報が2件の別の火事として来ても、前の火事の id は1件にだけ渡す（同じ id が2つになって片方が消えないように）
    const f6 = extractFireNewsJP([{ title: '東京都江東区大島の住宅火災 原因は', link: 'https://news.google.com/rss/articles/FU8?oc=5', pubDate: t(10), source: 'B' }], geo, { now, maxAgeHours: 48 });
    const f6b = extractFireNewsJP([{ title: '東京都江東区大島の住宅火災 その後', link: 'https://news.google.com/rss/articles/FU9?oc=5', pubDate: t(2), source: 'C' }], geo, { now, maxAgeHours: 48 });
    const f6all = [...f6, ...f6b]; assignNewsIds(f6all, prevF, []); const n6 = attachFollowups(f6all, prevF);
    extra++;
    if (n6 === 1 && f6all.filter(x => x.id === 'nag0001').length === 1) ok++;
    else fails.push('前の火事の id は1件だけ ' + n6 + ' ' + JSON.stringify(f6all.map(x => x.id)));
    // 翌日の記事（2026-12-27・E045）：前の火事の最初の時刻から24時間未満なら、続報の語がなくても添える。24時間以上・「速報」などの見出し・建物の食い違いは添えない
    const day = (title, h) => { const f = mkF(title, h), log = []; const n = attachFollowups(f, prevF, log); return [n, f[0].id === 'nag0001', (log[0] || {}).reason || '']; };
    const DAY = [
      ['東京都江東区大島で住宅全焼 住民がやけど', 10, [1, true, 'day']],        // 20時間後
      ['東京都江東区大島で住宅全焼 住民がやけど', 6, [0, false, '']],            // 24時間ちょうど
      ['【速報】東京都江東区大島の住宅で火事', 10, [0, false, '']],              // 新しい火事らしい
      ['東京都江東区大島の住宅で火事 消火活動続く', 10, [0, false, '']],
      ['東京都江東区大島で再び住宅火災', 10, [0, false, '']],
      ['東京都江東区大島のビルで火事', 10, [0, false, '']],                      // 建物が食い違う
      ['東京都江東区亀戸の住宅で火事', 10, [0, false, '']],                      // 別の町
      ['東京都江東区の住宅で火事', 10, [0, false, '']],                          // 町名なし
      ['【続報】東京都江東区大島の住宅火災 現在も消火活動中', 2, [1, true, 'word']],   // 続報の語があれば72時間未満
      ['東京都江東区大島の住宅火災 一夜明けた現場', 2, [1, true, 'word']],
      ['【速報・第２報】東京都江東区大島の住宅で火事', 2, [1, true, 'word']],
    ];
    for (const [title, h, want] of DAY) {
      const got = day(title, h); extra++;
      if (JSON.stringify(got) === JSON.stringify(want)) ok++; else fails.push('翌日の記事 ' + title + ' ' + h + ' ' + JSON.stringify(got));
    }
    // 一度添えた記事は、早い記事が検索から落ちたあとの回でも新しい id の火事にならない（媒体は3つまでしか残らないので、attached の記録で外す）
    const full = [{ ...prevF[0], sources: ['A', 'C', 'D'].map((name, i) => ({ name, link: 'https://news.google.com/rss/articles/FUX' + i + '?oc=5' })) }];
    const art = (k, h, title = '東京都江東区大島で住宅全焼 住民がやけど') => ({ title, link: 'https://news.google.com/rss/articles/' + k + '?oc=5', pubDate: t(h), source: 'B' + k });
    const run = (its, attached, old = full) => { const f = extractFireNewsJP(its, geo, { now, maxAgeHours: 48 });
      assignNewsIds(f, old, []); dropReattributed(f, old, attached); assignNewsIds(f, old, []); const n = attachFollowups(f, old, null, attached); return [n, f.map(x => x.id)]; };
    const same = (got, want) => JSON.stringify(got) === JSON.stringify(want), isNew = r => r[0] === 0 && r[1].length === 1 && r[1][0] !== 'nag0001';
    // 続報の見出し：前の火事は80時間前。70時間後の記事と77時間後の記事がまとまって添えられ、次の回に77時間後の記事だけが残る
    const old80 = [{ ...full[0], first: new Date(t(80)).toISOString() }], W = '東京都江東区大島の住宅火災 原因を調べる';
    const att = {}, r1 = run([art('D1', 10, W), art('D2', 3, W)], att, old80), r2 = run([art('D2', 3, W)], att, old80), r3 = run([art('D2', 3, W)], {}, old80);
    extra++;
    if (same(r1, [1, ['nag0001']]) && Object.keys(att).length === 2 && r2[1].length === 0 && isNew(r3)) ok++;
    else fails.push('添えた記事は次の回も新しい火事にしない ' + JSON.stringify([r1, r2, r3, att]));
    // 24時間未満で添えた記事も同じ。添えていない記事が24時間を過ぎてから来たら、添えずに別の火事のまま（24時間は延ばさない）
    const attD = {}, d1 = run([art('D8', 10)], attD), d2 = run([art('D8', 10)], attD), d3 = run([art('D8', 10), art('D3', 2)], attD);
    extra++;
    if (same(d1, [1, ['nag0001']]) && d2[1].length === 0 && isNew(d3)) ok++;
    else fails.push('24時間は添えた記事の時刻から延ばさない ' + JSON.stringify([d1, d2, d3, attD]));
    // 同じ回に、24時間未満の記事と24時間以上あとの記事が1つにまとまったら、どれも添えない（2026-12-28・PR #161 の検証役の指摘）。どちらも24時間未満なら添える
    const att5 = {}, r5 = run([art('D4', 10), art('D5', 2)], att5), r6 = run([art('D6', 10), art('D7', 7)], {});
    extra++;
    if (r5[0] === 0 && r5[1].length === 1 && r5[1][0] !== 'nag0001' && !Object.keys(att5).length && r6[0] === 1) ok++;
    else fails.push('24時間は記事の1本ずつで見る ' + JSON.stringify([r5, r6, att5]));
  }
}
// 失敗した検索は最後に1回だけやり直す（E035）。同じ記事は1件にまとめ、半分を超えて失敗した回はやり直さない
{
  const nosleep = async () => {};
  const it = (l) => ({ title: 't', link: 'https://x/' + l, pubDate: t(1), source: 'S' });
  const calls = {};
  const fetchOne = async q => { calls[q] = (calls[q] || 0) + 1; if (q === 'b' && calls[q] === 1) throw new Error('HTTP 503'); if (q === 'c') throw new Error('HTTP 503'); return q === 'a' ? [it(1), it(2)] : [it(2), it(3)]; };
  const r = await fetchQueries(['a', 'b', 'c', 'd'], fetchOne, { sleep: nosleep });
  extra++;
  if (r.failedFirst === 2 && r.retried === 2 && r.failed === 1 && calls.b === 2 && calls.c === 2 && calls.a === 1 && r.items.length === 3 && !r.perQuery[1].err && r.perQuery[2].err === 'HTTP 503') ok++;
  else fails.push('検索のやり直し ' + JSON.stringify({ ...r, items: r.items.length, calls }));
  const calls2 = {};
  const r2 = await fetchQueries(['a', 'b', 'c'], async q => { calls2[q] = (calls2[q] || 0) + 1; if (q !== 'a') throw new Error('HTTP 429'); return [it(1)]; }, { sleep: nosleep });
  extra++;
  if (r2.failed === 2 && r2.retried === 0 && calls2.b === 1 && r2.items.length === 1) ok++;
  else fails.push('半分を超えた失敗はやり直さない ' + JSON.stringify({ ...r2, items: r2.items.length, calls2 }));
}
// 報道の検索が半分を超えて失敗した回が続いた回数（2026-12-16）。成功した回で数え直す
{
  const R = f => f.map(failed => ({ failed }));
  const got = [newsFailStreak(R([0, 121, 121, 121]), 121), newsFailStreak(R([121, 121, 0]), 121), newsFailStreak(R([0, 60, 61]), 121), newsFailStreak([], 121), newsFailStreak(undefined, 121)];
  extra++;
  if (JSON.stringify(got) === '[3,0,1,0,0]') ok++;
  else fails.push('報道の検索の失敗が続いた回数 ' + JSON.stringify(got));
}
console.log(`${ok}/${cases.length + 1 + HARM_CASES.length + extra} 合格`); fails.forEach(f => console.log('FAIL ' + f));
process.exit(fails.length ? 1 : 0);
