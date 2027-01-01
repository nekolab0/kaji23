// 火事速 — 目撃報告・口コミの受付サーバー（Cloudflare Workers + D1）。全国の市区町村に対応
//
// 報告（サイレン／煙・におい／火）を、同じ町・2時間以内なら同じ「火事」にまとめる。
// 火事ごと・町ごとに口コミを投稿でき、3人が「不適切」と通報すると非表示になる。
// /f/<火事ID> は共有用のページ。X や LINE に貼ると「どこで・何件」が見出しとして出る。
//
// POST /api/report   {pref, city, town?, kind}      → {ok, incident}   （東京23区は {ward} だけでも可）
// POST /api/comment  {inc? | pref+city+town?, body} → {ok, id, inc}   （火事を指定しなければ、同じ場所の進行中の火事に付く）
// POST /api/flag     {id}                           → {ok}
// GET  /api/live?hours=6                            → いま報告が上がっている火事（各火事に url・urlReady。&include=news で報道の火事も。改修 B の PR4）
// GET  /api/incident?id=                            → 火事1件（件数・口コミ）
// GET  /api/town?pref=&city=&town=                 → 町の火事（30日）と口コミ掲示板
// GET  /api/counts                                  → 場所ごとの火事の件数（365日）
// GET  /api/official?days=7                         → 消防本部の発表（サイト生成用）
// （/api/incident・/api/town の sns）                  → X の投稿のID（口コミ・未確認。X_BEARER 設定時）
// GET  /api/reports?hours=24                        → 区・町ごとの件数（旧形式）
// POST /api/contact  {body}                         → 削除依頼・問い合わせ
// GET  /f/<id>                                      → 共有用ページ
//
// 個人の特定を避けるため: 町名は丁目まで、番地・電話番号・URLは受け付けない。
// IPアドレスは保存しない（日替わりの塩付きハッシュを連投防止にだけ使う）。
import { AREAS } from './areas.js';
import { SOURCES, parseSource, robotsAllows, htmlText } from './official.js';
import { parseMail, mailText, decodeHeader } from './mail.js';
import { pollX, snsFor } from './xposts.js';
import { phoneTick, onRecording, onCallStatus, phoneLog, phoneKey } from './phone.js';
import { vapidKeys, subscribe, unsubscribe, myAreas, pushTick, pushStats } from './push.js';
import { enqueue as socialEnqueue, socialTick, socialStatus } from './social.js';

export const WARDS = ['足立区', '荒川区', '板橋区', '江戸川区', '大田区', '葛飾区', '北区', '江東区', '品川区', '渋谷区', '新宿区', '杉並区', '墨田区',
  '世田谷区', '台東区', '中央区', '千代田区', '豊島区', '中野区', '練馬区', '文京区', '港区', '目黒区'];
export const KINDS = ['siren', 'smoke', 'fire'];
const KIND_JA = { siren: 'サイレン', smoke: '煙・におい', fire: '火' };
// 場所は「都道府県＋市区町村（政令市は区）」。東京23区だけは区名だけでも受け付ける（旧形式）
export function areaOf(b) {
  let pref = String((b && b.pref) || ''), city = String((b && (b.city || b.ward)) || '');
  if (!pref && WARDS.includes(city)) pref = '東京都';
  return AREAS[pref] && AREAS[pref].includes(city) ? { pref, city } : null;
}
export const placeName = (pref, city, town) => (pref === '東京都' && WARDS.includes(city) ? '' : pref || '') + city + (town || '');
const REPORT_COOLDOWN_MIN = 10;   // 同じ人・同じ区の報告は10分に1回
const COMMENT_COOLDOWN_SEC = 60;  // 口コミは1分に1回
const MERGE_HOURS = 2;            // 最後の報告から2時間以内なら同じ火事
const KEEP_LISTED_HOURS = 3;      // 時刻のないページ：前に載っているのを見てから3時間以内なら、日付が変わっても同じ発表
const HIDE_AT_FLAGS = 3;          // 3人が通報したら非表示
const KEEP_REPORT_DAYS = 30;      // 報告の明細は30日で削除（火事の件数と口コミは残す）
const DEFAULT_SITE = 'https://kajisoku.jp';

// ---------- 町名 ----------
const Z2H = s => String(s).replace(/[０-９]/g, c => String.fromCharCode(c.charCodeAt(0) - 0xFEE0));
const KNUM = { 一: 1, 二: 2, 三: 3, 四: 4, 五: 5, 六: 6, 七: 7, 八: 8, 九: 9, 十: 10 };
const KD = ['', '一', '二', '三', '四', '五', '六', '七', '八', '九'];
export const toKanjiNum = n => n <= 0 || n > 99 ? String(n) : (n >= 20 ? KD[Math.floor(n / 10)] : '') + (n >= 10 ? '十' : '') + KD[n % 10];
export function cleanTown(t) {
  // 「赤羽西二丁目3番地」→「赤羽西2丁目」。番地・号は捨てる
  let s = Z2H(String(t || '').trim()).replace(/\s/g, '');
  s = s.replace(/([一二三四五六七八九十]+)丁目/, (_, k) => (k.length === 1 ? KNUM[k] : k === '十' ? 10 : k.length === 2 && k[0] === '十' ? 10 + KNUM[k[1]] : k) + '丁目');
  s = s.replace(/(\d+丁目).*$/, '$1');
  // 「北32条西」→「北三十二条西」（町名データは条・線の数字が漢数字）
  s = s.replace(/(\d{1,2})(?=条|線|軒)/g, (_, d) => toKanjiNum(+d));
  s = s.replace(/\d+(番地?|号|-|－|ー).*$/, '');
  return s.slice(0, 20);
}
export const baseTown = t => cleanTown(t).replace(/\d+丁目$/, '').replace(/\d+$/, '');
const TOWN_OK = /^[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}ー々ヶケ0-9・]+$/u;

// ---------- 口コミの中身の確認 ----------
const NG = /死ね|殺す|ころす|ガイジ|キチガイ|きちがい|在日|チョン|ゴキブリ|クズ|ブス|自殺|焼身|心中|放火犯は|犯人は/;
export function checkBody(body) {
  const b = String(body || '').trim().replace(/\s+/g, ' ');
  if (b.length < 2) return [null, '口コミを入力してください'];
  if (b.length > 200) return [null, '口コミは200文字までです'];
  if (/https?:|www\.|\.(com|jp|net|io)\b/i.test(b)) return [null, 'URLは書き込めません'];
  if (/\d{2,4}[-ー－]\d{2,4}[-ー－]\d{3,4}|\d{10,}/.test(Z2H(b))) return [null, '電話番号は書き込めません'];
  if (/\d+番地|\d+番\d+|\d+[-－]\d+[-－]\d+/.test(Z2H(b))) return [null, '番地までの住所は書き込めません（丁目まででお願いします）'];
  if (/[\w.+-]+@[\w-]+\.[\w.]+/.test(b)) return [null, 'メールアドレスは書き込めません'];
  if (NG.test(b)) return [null, '誹謗中傷・原因や人についての憶測は書き込めません'];
  return [b, null];
}

// ---------- 共通 ----------
function cors(env, res) {
  res.headers.set('Access-Control-Allow-Origin', env.ALLOW_ORIGIN || '*');
  res.headers.set('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
  res.headers.set('Access-Control-Allow-Headers', 'Content-Type');
  return res;
}
const json = (env, body, status = 200, extra = {}) =>
  cors(env, new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', ...extra } }));
export async function pollKey(salt) { return sha256('poll|' + salt); }
async function sha256(text) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('').slice(0, 32);
}
const newId = () => { const a = 'abcdefghjkmnpqrstuvwxyz23456789'; return [...crypto.getRandomValues(new Uint8Array(7))].map(b => a[b % a.length]).join(''); };
const escHtml = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// ---- 火事のページの対応（サイトの生成が出す data/live_pages.json。改修 B の PR4・seo/decisions.md 2026-12-06） ----
// /api/live の各火事に、送り先にできる静的なページの URL（url）と、そのページがもう公開されているか（urlReady）を付ける。
// ?include=news のときは、消防の発表がまだない報道の火事も同じ一覧に入れる（Muse が都内の火事を X に流せるように）。
// 取れないとき（サイトが落ちている・生成前）は null。そのときは url を fire.html?id= にし、報道の火事は入れない
let livePagesCache = null;
export async function livePages(env, now = new Date()) {
  const c = livePagesCache;
  if (c && c.env === env && now - c.at >= 0 && now - c.at < 60e3) return c.data;
  let data = null;
  try {
    const site = (env.SITE_URL || DEFAULT_SITE).replace(/\/$/, '');
    const r = await (env.__fetch || fetch)(site + '/data/live_pages.json', { cf: { cacheTtl: 60 }, signal: AbortSignal.timeout(3000) });
    if (r.ok) { const j = await r.json(); if (j && j.official && typeof j.official === 'object' && Array.isArray(j.news)) data = j; }
  } catch (e) {}
  livePagesCache = { env, at: +now, data };
  return data;
}
const PAGE_RE = /^f-[on]-[^/?#\\<>"']+\.html$/;
export function liveUrl(site, pages, id) {
  const fn = pages && Object.prototype.hasOwnProperty.call(pages.official, id) ? pages.official[id] : null;
  return typeof fn === 'string' && PAGE_RE.test(fn) ? { url: `${site}/${encodeURI(fn)}`, urlReady: true } : { url: `${site}/fire.html?id=${encodeURIComponent(id)}`, urlReady: false };
}
export function liveNews(site, pages, since) {
  if (!pages) return [];
  return pages.news.filter(n => n && typeof n.id === 'string' && typeof n.url === 'string' && n.url.startsWith('f-n-') && PAGE_RE.test(n.url)
      && typeof n.last === 'string' && n.last > since && AREAS[n.pref] && AREAS[n.pref].includes(n.city))
    .map(n => { const town = typeof n.town === 'string' ? n.town : '';
      return { id: n.id, source: 'news', pref: n.pref, city: n.city, ward: n.city, town, place: placeName(n.pref, n.city, town), first: n.first, last: n.last,
        counts: null, comments: 0, official: null, news: { building: String(n.building || ''), sources: Number(n.sources) || 0 }, latest: [],
        url: `${site}/${encodeURI(n.url)}`, urlReady: true }; });
}

// 初回アクセス時に表を作り、ハッシュ用の塩をランダムに作って保存する（手作業の設定を不要にする）
// 準備（表づくりと塩）の結果だけを覚える。Promise そのものは次のリクエストに持ち越さない。
// 前のリクエストで作った Promise を後のリクエストで待つと、Cloudflare の handle_cross_request_promise_resolution の
// 決まりで「決して終わらない」扱いになり、例外で 500 を返していた（2026-12-24・呼び出しの94%が500）
let ready = null;   // { env, salt }
async function ensureSetup(env) {
  if (ready && ready.env === env) return ready.salt;
  const salt = await setup(env);   // このリクエストの中で作って待つ（同時の初回が重なっても表づくりは何度でも安全）
  ready = { env, salt };
  return salt;
}
async function setup(env) {
  const run = sql => env.DB.prepare(sql).run();
  await run(`CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY AUTOINCREMENT, ward TEXT NOT NULL, town TEXT,
    kind TEXT NOT NULL CHECK (kind IN ('siren','smoke','fire')), at TEXT NOT NULL, who TEXT NOT NULL)`);
  // 旧版の表に列を足す（すでにあれば何もしない）
  for (const col of ['inc TEXT', 'base TEXT', 'pref TEXT']) { try { await run(`ALTER TABLE reports ADD COLUMN ${col}`); } catch (e) {} }
  await run('CREATE INDEX IF NOT EXISTS idx_reports_at ON reports(at)');
  await run('CREATE INDEX IF NOT EXISTS idx_reports_who ON reports(who, ward, at)');
  await run(`CREATE TABLE IF NOT EXISTS incidents (id TEXT PRIMARY KEY, ward TEXT NOT NULL, town TEXT, base TEXT, first_at TEXT NOT NULL, last_at TEXT NOT NULL,
    n INTEGER NOT NULL DEFAULT 0, siren INTEGER NOT NULL DEFAULT 0, smoke INTEGER NOT NULL DEFAULT 0, fire INTEGER NOT NULL DEFAULT 0, comments INTEGER NOT NULL DEFAULT 0)`);
  try { await run('ALTER TABLE incidents ADD COLUMN pref TEXT'); } catch (e) {}
  await run('CREATE INDEX IF NOT EXISTS idx_inc_last ON incidents(last_at)');
  await run('CREATE INDEX IF NOT EXISTS idx_inc_area ON incidents(pref, ward, base, last_at)');
  await run('CREATE INDEX IF NOT EXISTS idx_inc_place ON incidents(ward, base, last_at)');
  await run(`CREATE TABLE IF NOT EXISTS comments (id INTEGER PRIMARY KEY AUTOINCREMENT, inc TEXT, ward TEXT NOT NULL, town TEXT, base TEXT, body TEXT NOT NULL,
    at TEXT NOT NULL, who TEXT NOT NULL, flags INTEGER NOT NULL DEFAULT 0, hidden INTEGER NOT NULL DEFAULT 0)`);
  try { await run('ALTER TABLE comments ADD COLUMN pref TEXT'); } catch (e) {}
  await run('CREATE INDEX IF NOT EXISTS idx_com_inc ON comments(inc, at)');
  await run('CREATE INDEX IF NOT EXISTS idx_com_area ON comments(pref, ward, base, at)');
  // 23区だけだった頃のデータは東京都とみなす
  for (const t of ['reports', 'incidents', 'comments']) await run(`UPDATE ${t} SET pref = '東京都' WHERE pref IS NULL`);
  await run('CREATE INDEX IF NOT EXISTS idx_com_place ON comments(ward, base, at)');
  await run('CREATE INDEX IF NOT EXISTS idx_com_who ON comments(who, at)');
  await run('CREATE TABLE IF NOT EXISTS flags (comment INTEGER NOT NULL, who TEXT NOT NULL, PRIMARY KEY (comment, who))');
  await run('CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT NOT NULL)');
  // 消防本部の発表（出動情報）と、各ページの読み取り状況
  await run(`CREATE TABLE IF NOT EXISTS official (id TEXT PRIMARY KEY, source TEXT NOT NULL, pref TEXT NOT NULL, ward TEXT NOT NULL, town TEXT, base TEXT,
    kind TEXT NOT NULL, status TEXT, at TEXT NOT NULL, seen_first TEXT NOT NULL, seen_last TEXT NOT NULL, inc TEXT)`);
  await run('CREATE INDEX IF NOT EXISTS idx_off_inc ON official(inc)');
  await run('CREATE INDEX IF NOT EXISTS idx_off_at ON official(at)');
  await run(`CREATE TABLE IF NOT EXISTS sources (id TEXT PRIMARY KEY, last_try TEXT, last_ok TEXT, status TEXT, items INTEGER, robots TEXT, robots_at TEXT)`);
  try { await run('ALTER TABLE sources ADD COLUMN sample TEXT'); } catch (e) {}   // 読み取りの確認用: 火災・出動を含む行の見本
  try { await run('ALTER TABLE sources ADD COLUMN fails INTEGER NOT NULL DEFAULT 0'); } catch (e) {}   // 続けて失敗した回数（読めないページの間引き用。pollSources）
  for (const col of ['official INTEGER NOT NULL DEFAULT 0', 'official_kind TEXT', 'official_src TEXT']) { try { await run(`ALTER TABLE incidents ADD COLUMN ${col}`); } catch (e) {} }
  // X などの投稿から来た人の数（utm_source つきの fire.html を開いた回数。日本時間の日・火事ID・流入元ごと。2026-11-23）
  await run(`CREATE TABLE IF NOT EXISTS share_clicks (day TEXT NOT NULL, inc TEXT NOT NULL, src TEXT NOT NULL, campaign TEXT NOT NULL DEFAULT '', n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (day, inc, src, campaign))`);
  await run('CREATE TABLE IF NOT EXISTS contact (id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT NOT NULL, at TEXT NOT NULL, who TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)');
  if (env.SALT) return env.SALT;
  const rnd = [...crypto.getRandomValues(new Uint8Array(24))].map(b => b.toString(16).padStart(2, '0')).join('');
  await env.DB.prepare('INSERT OR IGNORE INTO meta (k, v) VALUES (?, ?)').bind('salt', rnd).run();
  return (await env.DB.prepare('SELECT v FROM meta WHERE k = ?').bind('salt').first()).v;
}

// 同じ場所（町名がなければ市区町村内の直近）で、指定時刻より後に報告がある火事
async function openIncident(DB, pref, ward, base, since) {
  return base
    ? DB.prepare('SELECT * FROM incidents WHERE pref = ? AND ward = ? AND (base = ? OR base IS NULL) AND last_at > ? ORDER BY (base = ?) DESC, last_at DESC LIMIT 1').bind(pref, ward, base, since, base).first()
    : DB.prepare('SELECT * FROM incidents WHERE pref = ? AND ward = ? AND last_at > ? ORDER BY last_at DESC LIMIT 1').bind(pref, ward, since).first();
}
const incOut = r => r && ({ id: r.id, pref: r.pref, city: r.ward, ward: r.ward, town: r.town, place: placeName(r.pref, r.ward, r.town), first: r.first_at, last: r.last_at,
  counts: { total: r.n, siren: r.siren, smoke: r.smoke, fire: r.fire }, comments: r.comments,
  official: r.official ? { kind: r.official_kind, source: r.official_src, name: (SOURCES.find(s => s.id === r.official_src) || {}).name || null } : null });
const comOut = r => ({ id: r.id, inc: r.inc, pref: r.pref, city: r.ward, ward: r.ward, town: r.town, body: r.body, at: r.at });

// ---- 火事ごとの SNS カード（og:title・og:description・og:url）。2026-11-23・運営者の依頼 ----
// 消防の出動がある火事は「{場所}で{種別}が発生」、近所の人の報告だけの火事は未確認なので「{場所}付近で火事の目撃報告」にする
const SITE_HOSTS = ['kajisoku.jp', 'www.kajisoku.jp'];
const jstAt = iso => { const t = new Date(new Date(iso).getTime() + 9 * 3600e3); return `${t.getUTCMonth() + 1}月${t.getUTCDate()}日 ${t.getUTCHours()}時${t.getUTCMinutes()}分`; };
export function incCard(inc, site, now = new Date()) {
  const place = placeName(inc.pref, inc.ward, inc.town);
  const at = jstAt(inc.first_at);
  const url = `${site}/fire.html?id=${encodeURIComponent(inc.id)}`;
  if (inc.official) {
    const fresh = now - new Date(inc.last_at) < MERGE_HOURS * 3600e3;   // 古くなった火事に「出動中」と書かない
    return { url, title: `${place}で${inc.official_kind || '火災'}が発生｜火事速`,
      desc: `${at}ごろ発生。${fresh ? '消防車が出動中。' : '消防車が出動しました。'}${inc.n ? `近所の人の目撃報告${inc.n}件。` : ''}詳細は火事速で。` };
  }
  return { url, title: `${place}付近で火事の目撃報告｜火事速`, desc: `${at}に最初の報告。目撃報告${inc.n}件・口コミ${inc.comments}件。詳細は火事速で。` };
}
// fire.html の HTML の og:title・og:description・og:url（と twitter:）だけを差し替える。<title>・description・canonical は変えない（SEO 担当の判断 2026-11-23）
export function rewriteFirePage(html, card) {
  const put = (h, prop, v) => h.replace(new RegExp(`(<meta (?:property|name)="${prop}" content=")[^"]*(")`), `$1${escHtml(v)}$2`);
  let h = put(put(put(html, 'og:title', card.title), 'og:description', card.desc), 'og:url', card.url);
  h = h.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">');
  return h;
}
// X などに貼った URL の目印（utm_source）を数える。カードを取りに来るボット（Twitterbot など）は数えない。
// 人の情報は残さず、日・火事ID・流入元・キャンペーンごとの回数だけを持つ
const BOT_UA = /bot|crawl|spider|slurp|facebookexternalhit|embedly|preview|curl|wget|python|headless|lighthouse/i;
export function shareClickOf(request, now = new Date()) {
  const u = new URL(request.url), ua = request.headers.get('User-Agent') || '';
  const src = (u.searchParams.get('utm_source') || '').toLowerCase().slice(0, 20);
  const inc = u.searchParams.get('id') || '';
  if (!src || !/^[a-z0-9_-]+$/.test(src) || !/^[a-z0-9-]{4,80}$/.test(inc) || BOT_UA.test(ua) || request.method !== 'GET') return null;
  const campaign = (u.searchParams.get('utm_campaign') || '').toLowerCase().replace(/[^a-z0-9_-]/g, '').slice(0, 40);
  const day = new Date(now.getTime() + 9 * 3600e3).toISOString().slice(0, 10);
  return { day, inc, src, campaign };
}
// 静的なページ（報道・消防の火事のページ f-n-/f-o-・読み物 g-・quiz.html など）は Cloudflare のルートを通らないので、
// ページの JavaScript（assets/site.js）が utm つきで開かれたときだけ POST /api/visit?p=<パス>&utm_source=…（sendBeacon）で知らせる（docs/growth.md の C5・G4）。
// fire.html は siteFirePage で数えているので数えない。数えるのは日・ページ・流入元・種類ごとの回数だけ（人の情報は残さない）
export function visitOf(request, now = new Date()) {
  const u = new URL(request.url), ua = request.headers.get('User-Agent') || '';
  const src = (u.searchParams.get('utm_source') || '').toLowerCase().slice(0, 20);
  let path = u.searchParams.get('p') || '';
  try { path = decodeURIComponent(path); } catch (e) { return null; }
  if (!src || !/^[a-z0-9_-]+$/.test(src) || BOT_UA.test(ua) || request.method !== 'POST') return null;
  if (!/^\/[^\s<>"'?#]{0,160}$/.test(path) || path === '/fire.html' || !(path === '/' || /\.html$/.test(path))) return null;
  const campaign = (u.searchParams.get('utm_campaign') || '').toLowerCase().replace(/[^a-z0-9_-]/g, '').slice(0, 40);
  const day = new Date(now.getTime() + 9 * 3600e3).toISOString().slice(0, 10);
  return { day, inc: 'p:' + (path.slice(1) || 'index.html'), src, campaign };
}
async function countShareClick(request, env, now) {
  const c = shareClickOf(request, now); if (!c) return;
  await ensureSetup(env);
  await env.DB.prepare('INSERT INTO share_clicks (day, inc, src, campaign, n) VALUES (?, ?, ?, ?, 1) ON CONFLICT(day, inc, src, campaign) DO UPDATE SET n = n + 1')
    .bind(c.day, c.inc, c.src, c.campaign).run();
}
async function siteFirePage(request, env, now) {
  const origin = await fetch(request);   // 同じゾーンへの取得は、この Worker を通らずに GitHub Pages へ行く
  try { await countShareClick(request, env, now); } catch (e) {}   // 数え損ねてもページは返す
  try {
    const id = new URL(request.url).searchParams.get('id') || '';
    if (!origin.ok || !/text\/html/.test(origin.headers.get('Content-Type') || '') || !/^[a-z0-9-]{4,80}$/.test(id)) return origin;
    const inc = await env.DB.prepare('SELECT * FROM incidents WHERE id = ?').bind(id).first();
    if (!inc) return origin;   // ない ID は汎用のカードのまま（偽の火事のカードを作らせない）
    const site = (env.SITE_URL || DEFAULT_SITE).replace(/\/$/, '');
    const html = rewriteFirePage(await origin.text(), incCard(inc, site, now));
    const headers = new Headers(origin.headers); headers.delete('Content-Length'); headers.delete('ETag');
    headers.set('Cache-Control', 'public, max-age=60');
    return new Response(html, { status: origin.status, headers });
  } catch (e) { return origin; }
}

export async function handle(request, env, now = new Date()) {
  const url = new URL(request.url);
  // サイト（kajisoku.jp）の fire.html に Cloudflare のルートで割り込み、SNS のカードを火事ごとにする
  if (SITE_HOSTS.includes(url.hostname)) return request.method === 'GET' && url.pathname === '/fire.html' ? siteFirePage(request, env, now) : fetch(request);
  if (request.method === 'OPTIONS') return cors(env, new Response(null, { status: 204 }));
  // 毎分の cron から、自分自身（Service Binding の SELF）を通して呼ぶ口。fetch の側は [placement] で日本の近くで動くので、
  // 消防本部のページを日本から読める（cron の scheduled は placement が効かない。Cloudflare の説明）。鍵がなければ 404
  if (request.method === 'POST' && url.pathname === '/__poll') {
    const salt0 = await ensureSetup(env);
    if (!salt0 || request.headers.get('X-Poll-Key') !== await pollKey(salt0)) return new Response('not found', { status: 404 });
    const rep = await pollSources(env, now);
    return new Response(JSON.stringify({ n: rep.length }), { headers: { 'Content-Type': 'application/json' } });
  }
  // 受付サーバー（api.kajisoku.jp）は検索結果に出す場所ではない。検索エンジンには読まないよう伝え、
  // トップ（/）に来た人はサイトへ移す（Search Console の「見つかりませんでした（404）」対策）
  // ただし共有用ページ /f/ は X などのカード取得（robots.txt に従う）が読めるように開ける。/f/ 自体は noindex で検索に出さない（2026-11-23）
  if (request.method === 'GET' && url.pathname === '/robots.txt') return new Response('User-agent: *\nAllow: /f/\nDisallow: /\n', { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
  if (request.method === 'GET' && url.pathname === '/') return new Response(null, { status: 301, headers: { Location: 'https://kajisoku.jp/', 'X-Robots-Tag': 'noindex' } });
  const salt = await ensureSetup(env);
  const DB = env.DB;
  const iso = now.toISOString();
  const ago = ms => new Date(now - ms).toISOString();
  const whoOf = async () => {
    const ip = request.headers.get('CF-Connecting-IP') || request.headers.get('X-Forwarded-For') || 'unknown';
    return sha256(`${ip}|${salt}|${iso.slice(0, 10)}`);
  };
  const body = async () => { try { return await request.json(); } catch { return null; } };
  const P = url.pathname;

  // ---- X 以外の SNS への自動投稿（docs/growth.md）。キューはサイトの生成が公開のあとに送る ----
  if (P === '/api/social/enqueue' && request.method === 'POST') {
    if (!env.SOCIAL_KEY) return json(env, { error: 'SOCIAL_KEY が設定されていません' }, 503);
    if (request.headers.get('Authorization') !== 'Bearer ' + env.SOCIAL_KEY) return json(env, { error: '認証できませんでした' }, 401);
    const r = await socialEnqueue(env, await body(), now);
    return json(env, r, r.status || 200);
  }
  if (P === '/api/social/status' && request.method === 'GET') return json(env, await socialStatus(env, Number(url.searchParams.get('days')) || 7, now));

  // ---- 目撃報告 ----
  if (P === '/api/report' && request.method === 'POST') {
    const b = await body(); if (!b) return json(env, { error: '送信内容を読み取れませんでした' }, 400);
    const area = areaOf(b), kind = String(b.kind || '');
    if (!area) return json(env, { error: '都道府県・市区町村を選んでください' }, 400);
    const { pref, city: ward } = area;
    if (!KINDS.includes(kind)) return json(env, { error: '報告の種類が正しくありません' }, 400);
    const town = cleanTown(b.town);
    if (town && !TOWN_OK.test(town)) return json(env, { error: '町名に使えない文字が含まれています' }, 400);
    const base = town ? baseTown(town) : null;
    const who = await whoOf();
    const dup = await DB.prepare('SELECT COUNT(*) AS n FROM reports WHERE who = ? AND pref = ? AND ward = ? AND at > ?').bind(who, pref, ward, ago(REPORT_COOLDOWN_MIN * 60e3)).first();
    if (dup && dup.n > 0) return json(env, { error: `同じ市区町村への報告は${REPORT_COOLDOWN_MIN}分に1回までです`, cooldown: true }, 429);
    // 同じ町（町名なしなら区内で直近）の、2時間以内に報告がある火事にまとめる
    const since = ago(MERGE_HOURS * 3600e3);
    let inc = await openIncident(DB, pref, ward, base, since);
    if (inc) {
      await DB.prepare(`UPDATE incidents SET last_at = ?, n = n + 1, ${kind} = ${kind} + 1, town = COALESCE(town, ?), base = COALESCE(base, ?) WHERE id = ?`)
        .bind(iso, town || null, base, inc.id).run();
    } else {
      inc = { id: newId() };
      await DB.prepare(`INSERT INTO incidents (id, pref, ward, town, base, first_at, last_at, n, ${kind}) VALUES (?, ?, ?, ?, ?, ?, ?, 1, 1)`)
        .bind(inc.id, pref, ward, town || null, base, iso, iso).run();
    }
    await DB.prepare('INSERT INTO reports (pref, ward, town, base, kind, at, who, inc) VALUES (?, ?, ?, ?, ?, ?, ?, ?)').bind(pref, ward, town || null, base, kind, iso, who, inc.id).run();
    return json(env, { ok: true, incident: inc.id });
  }

  // ---- 口コミ ----
  if (P === '/api/comment' && request.method === 'POST') {
    const b = await body(); if (!b) return json(env, { error: '送信内容を読み取れませんでした' }, 400);
    const [text, err] = checkBody(b.body);
    if (err) return json(env, { error: err }, 400);
    let pref, ward, town, base, incId = null;
    if (b.inc) {
      const inc = await DB.prepare('SELECT * FROM incidents WHERE id = ?').bind(String(b.inc)).first();
      if (!inc && !/^n-/.test(String(b.inc))) return json(env, { error: 'この火事は見つかりませんでした' }, 404);
      incId = String(b.inc).slice(0, 80);
      if (inc) { pref = inc.pref || '東京都'; ward = inc.ward; town = inc.town; }
      else { const area = areaOf(b); if (!area) return json(env, { error: '都道府県・市区町村を選んでください' }, 400); pref = area.pref; ward = area.city; town = cleanTown(b.town); }
    } else {
      const area = areaOf(b); if (!area) return json(env, { error: '都道府県・市区町村を選んでください' }, 400);
      pref = area.pref; ward = area.city; town = cleanTown(b.town);
    }
    if (town && !TOWN_OK.test(town)) return json(env, { error: '町名に使えない文字が含まれています' }, 400);
    base = town ? baseTown(town) : null;
    // 火事を指定していない口コミは、同じ場所で2時間以内に報告がある火事に付ける
    if (!incId) { const open = await openIncident(DB, pref, ward, base, ago(MERGE_HOURS * 3600e3)); if (open) incId = open.id; }
    const who = await whoOf();
    const dup = await DB.prepare('SELECT COUNT(*) AS n FROM comments WHERE who = ? AND at > ?').bind(who, ago(COMMENT_COOLDOWN_SEC * 1e3)).first();
    if (dup && dup.n > 0) return json(env, { error: '口コミは1分に1回までです', cooldown: true }, 429);
    const r = await DB.prepare('INSERT INTO comments (inc, pref, ward, town, base, body, at, who) VALUES (?, ?, ?, ?, ?, ?, ?, ?)').bind(incId, pref, ward, town || null, base, text, iso, who).run();
    if (incId) await DB.prepare('UPDATE incidents SET comments = comments + 1 WHERE id = ?').bind(incId).run();
    return json(env, { ok: true, id: r.meta && r.meta.last_row_id != null ? r.meta.last_row_id : r.lastInsertRowid, inc: incId });
  }

  // ---- 不適切な口コミの通報 ----
  if (P === '/api/flag' && request.method === 'POST') {
    const b = await body(); const id = b && parseInt(b.id, 10);
    if (!id) return json(env, { error: '対象が正しくありません' }, 400);
    const who = await whoOf();
    const r = await DB.prepare('INSERT OR IGNORE INTO flags (comment, who) VALUES (?, ?)').bind(id, who).run();
    const changed = r.meta ? r.meta.changes : r.changes;
    if (changed) await DB.prepare('UPDATE comments SET flags = flags + 1, hidden = CASE WHEN flags + 1 >= ? THEN 1 ELSE hidden END WHERE id = ?').bind(HIDE_AT_FLAGS, id).run();
    return json(env, { ok: true });
  }

  // ---- Web プッシュ通知（町・市区町村の火事を知らせる） ----
  if (P === '/api/push/key' && request.method === 'GET') return json(env, { key: (await vapidKeys(DB)).pub });
  if (P === '/api/push/subscribe' && request.method === 'POST') { const r = await subscribe(env, await body(), now); return json(env, r, r.status || 200); }
  if (P === '/api/push/unsubscribe' && request.method === 'POST') { const r = await unsubscribe(env, await body()); return json(env, r, r.status || 200); }
  if (P === '/api/push/stats' && request.method === 'GET') return json(env, { generatedAt: iso, ...(await pushStats(env)) }, 200, { 'Cache-Control': 'public, max-age=300' });
  if (P === '/api/push/areas' && request.method === 'POST') { const b = await body(); return json(env, { areas: b && b.endpoint ? await myAreas(env, b.endpoint) : [] }); }

  // ---- 削除依頼・問い合わせ（運営者だけが D1 のコンソールで読む） ----
  if (P === '/api/contact' && request.method === 'POST') {
    const b = await body(); const text = String((b && b.body) || '').trim().slice(0, 1000);
    if (text.length < 5) return json(env, { error: '内容を書いてください' }, 400);
    const who = await whoOf();
    const dup = await DB.prepare('SELECT COUNT(*) AS n FROM contact WHERE who = ? AND at > ?').bind(who, ago(10 * 60e3)).first();
    if (dup && dup.n >= 3) return json(env, { error: '短時間に送れるのは3件までです', cooldown: true }, 429);
    await DB.prepare('INSERT INTO contact (body, at, who) VALUES (?, ?, ?)').bind(text, iso, who).run();
    return json(env, { ok: true });
  }

  // ---- いまの火事 ----
  if (P === '/api/live' && request.method === 'GET') {
    const hours = Math.min(72, Math.max(1, parseInt(url.searchParams.get('hours') || '6', 10) || 6));
    const { results } = await DB.prepare('SELECT * FROM incidents WHERE last_at > ? ORDER BY last_at DESC LIMIT 40').bind(ago(hours * 3600e3)).all();
    const site = (env.SITE_URL || DEFAULT_SITE).replace(/\/$/, '');
    const pages = await livePages(env, now);
    let out = [];
    for (const r of results) {
      const c = await DB.prepare('SELECT * FROM comments WHERE inc = ? AND hidden = 0 ORDER BY at DESC LIMIT 2').bind(r.id).all();
      out.push({ ...incOut(r), latest: c.results.map(comOut), ...liveUrl(site, pages, r.id) });
    }
    // 報道の火事は ?include=news のときだけ（既定に含めるのは site.js の確認のあと。seo/decisions.md 2026-12-06）
    const withNews = (url.searchParams.get('include') || '').split(',').includes('news');
    if (withNews) out = out.concat(liveNews(site, pages, ago(hours * 3600e3))).sort((a, b) => (a.last < b.last) - (a.last > b.last));
    return json(env, { generatedAt: iso, hours, ...(withNews ? { pagesAt: pages ? pages.generatedAt || null : null } : {}), incidents: out }, 200, { 'Cache-Control': 'public, max-age=30' });
  }

  if (P === '/api/incident' && request.method === 'GET') {
    const id = String(url.searchParams.get('id') || '');
    const inc = /^n-/.test(id) ? null : await DB.prepare('SELECT * FROM incidents WHERE id = ?').bind(id).first();
    // 固定ページ（f-o-*.html）からの問い合わせ（soft=1）は、見つからなくても 200 で incident: null を返す
    // （ブラウザのコンソールに 404 を出さない。ページは書き込み済みの中身のまま表示される）
    if (!inc && !/^n-/.test(id)) return url.searchParams.get('soft') === '1' ? json(env, { generatedAt: iso, incident: null, comments: [], timeline: [], official: [], sns: [] }) : json(env, { error: 'この火事は見つかりませんでした' }, 404);
    const c = await DB.prepare('SELECT * FROM comments WHERE inc = ? AND hidden = 0 ORDER BY at ASC LIMIT 300').bind(id).all();
    const t = inc ? await DB.prepare("SELECT kind, strftime('%Y-%m-%dT%H:%M:00Z', at) AS m, COUNT(*) AS n FROM reports WHERE inc = ? GROUP BY kind, m ORDER BY m").bind(id).all() : { results: [] };
    const o = inc ? await DB.prepare('SELECT source, kind, status, at, town FROM official WHERE inc = ? ORDER BY at').bind(id).all() : { results: [] };
    const official = o.results.map(x => { const sc = SOURCES.find(s => s.id === x.source) || {}; return { ...x, name: sc.name || x.source, url: sc.url || null }; });
    const sns = inc ? await snsFor(env, { inc: id }) : [];
    return json(env, { generatedAt: iso, incident: incOut(inc), comments: c.results.map(comOut), timeline: t.results, official, sns }, 200, { 'Cache-Control': 'public, max-age=15' });
  }

  if (P === '/api/town' && request.method === 'GET') {
    const area = areaOf({ pref: url.searchParams.get('pref'), city: url.searchParams.get('city') || url.searchParams.get('ward') });
    const base = baseTown(url.searchParams.get('town') || '');
    if (!area || !base) return json(env, { error: '場所が正しくありません' }, 400);
    const i = await DB.prepare('SELECT * FROM incidents WHERE pref = ? AND ward = ? AND base = ? AND last_at > ? ORDER BY last_at DESC LIMIT 20').bind(area.pref, area.city, base, ago(30 * 864e5)).all();
    const c = await DB.prepare('SELECT * FROM comments WHERE pref = ? AND ward = ? AND base = ? AND hidden = 0 ORDER BY at DESC LIMIT 50').bind(area.pref, area.city, base).all();
    const sinceQ = url.searchParams.get('since'); const since = /^\d{4}-\d{2}-\d{2}/.test(sinceQ || '') ? new Date(sinceQ).toISOString() : ago(7 * 864e5);
    const sns = await snsFor(env, { pref: area.pref, ward: area.city, base, since });
    return json(env, { generatedAt: iso, incidents: i.results.map(incOut), comments: c.results.map(comOut), sns }, 200, { 'Cache-Control': 'public, max-age=30' });
  }

  // 消防本部のページの読み取り状況（運営の確認用）
  // 案内ダイヤルへの自動電話: Twilio からの知らせ（鍵つき）と、確認用の記録
  if ((P === '/api/phone/rec' || P === '/api/phone/status') && request.method === 'POST') {
    if (!env.TWILIO_SID || url.searchParams.get('k') !== await phoneKey(DB)) return json(env, { error: 'forbidden' }, 403);
    const form = await request.formData();
    return json(env, P === '/api/phone/rec' ? await onRecording(env, form, ingestOfficial, now, env.__fetch || fetch) : await onCallStatus(env, form));
  }
  if (P === '/api/phone' && request.method === 'GET') {
    return json(env, { generatedAt: iso, enabled: !!env.TWILIO_SID, calls: await phoneLog(env) });
  }
  if (P === '/api/sources' && request.method === 'GET') {
    const { results } = await DB.prepare('SELECT * FROM sources').all();
    const st = Object.fromEntries(results.map(r => [r.id, r]));
    const dbg = url.searchParams.get('debug') === '1';
    const mails = results.filter(r => /^mail-/.test(r.id)).map(r => ({ id: r.id, name: '消防メール（' + r.id.slice(5) + '）', last_ok: r.last_ok, items: r.items, ...(dbg ? { sample: r.sample } : {}) }));
    let samples = [];
    if (dbg) { try { samples = (await DB.prepare('SELECT at, src, subject, text, added FROM mail_samples ORDER BY id DESC LIMIT 50').all()).results; } catch (e) {} }
    return json(env, { generatedAt: iso, mails, ...(dbg ? { mailSamples: samples } : {}), sources: SOURCES.map(s => ({ id: s.id, name: s.name, url: s.url, pref: s.pref, ...(st[s.id] ? { last_try: st[s.id].last_try, last_ok: st[s.id].last_ok, status: st[s.id].status, items: st[s.id].items, fails: st[s.id].fails || 0, ...(dbg ? { sample: st[s.id].sample } : {}) } : {}) })) });
  }

  // 消防本部の発表の記録（サイトの生成時に読み、火事のページ・町のページ・件数に使う）。場所は町名まで
  if (P === '/api/official' && request.method === 'GET') {
    const days = Math.min(60, Math.max(1, parseInt(url.searchParams.get('days') || '7', 10) || 7));
    const { results } = await DB.prepare('SELECT source, pref, ward, town, base, kind, status, at, inc FROM official WHERE at > ? AND COALESCE(status, \'\') <> \'誤報\' ORDER BY at').bind(ago(days * 864e5)).all();
    return json(env, { generatedAt: iso, days, items: results.map(r => ({ ...r, source_name: (SOURCES.find(s => s.id === r.source) || {}).name || (/^mail-/.test(r.source) ? '自治体の火災情報メール（' + (r.ward || r.source.slice(5)) + '）' : /^tel-/.test(r.source) ? (r.ward || '') + 'の消防の案内ダイヤル（自動音声を文字起こし）' : r.source), source_url: (SOURCES.find(s => s.id === r.source) || {}).url || null })) }, 200, { 'Cache-Control': 'public, max-age=120' });
  }

  // 場所ごとの火事の件数（検索候補の「記録○件」用。直近365日）
  if (P === '/api/counts' && request.method === 'GET') {
    const { results } = await DB.prepare("SELECT pref, ward, COALESCE(base, '') AS base, COUNT(*) AS n FROM incidents WHERE last_at > ? GROUP BY pref, ward, base").bind(ago(365 * 864e5)).all();
    const counts = {}; for (const r of results) counts[`${r.pref || '東京都'}|${r.ward}|${r.base}`] = r.n;
    return json(env, { generatedAt: iso, counts }, 200, { 'Cache-Control': 'public, max-age=300' });
  }

  // X などの投稿から来た人の数（日ごと・流入元ごとの合計と、火事ごとの内訳）。X の投稿の表示回数と割ってクリック率を見る（2026-11-23）
  if (P === '/api/visit') {
    const c = visitOf(request, now);
    if (c) await DB.prepare('INSERT INTO share_clicks (day, inc, src, campaign, n) VALUES (?, ?, ?, ?, 1) ON CONFLICT(day, inc, src, campaign) DO UPDATE SET n = n + 1').bind(c.day, c.inc, c.src, c.campaign).run();
    return cors(env, new Response(null, { status: 204 }));
  }
  if (P === '/api/share-clicks' && request.method === 'GET') {
    const days = Math.min(60, Math.max(1, parseInt(url.searchParams.get('days') || '14', 10) || 14));
    const since = new Date(now.getTime() + 9 * 3600e3 - (days - 1) * 864e5).toISOString().slice(0, 10);
    const { results: byDay } = await DB.prepare('SELECT day, src, campaign, SUM(n) AS n FROM share_clicks WHERE day >= ? GROUP BY day, src, campaign ORDER BY day').bind(since).all();
    const { results: byInc } = await DB.prepare('SELECT day, inc, src, SUM(n) AS n FROM share_clicks WHERE day >= ? GROUP BY day, inc, src ORDER BY n DESC LIMIT 200').bind(since).all();
    return json(env, { generatedAt: iso, days, since, byDay, byInc }, 200, { 'Cache-Control': 'public, max-age=300' });
  }

  // 使われている機能の数（目撃報告・口コミ・通知の送信の合計だけ。場所・本文・人は返さない。2026-12-11・E032）
  if (P === '/api/usage' && request.method === 'GET') {
    const days = Math.min(30, Math.max(1, parseInt(url.searchParams.get('days') || '7', 10) || 7));   // 報告の明細は30日で消すので30日まで
    const since = ago(days * 864e5);
    const { results: rk } = await DB.prepare('SELECT kind, COUNT(*) AS n FROM reports WHERE at > ? GROUP BY kind').bind(since).all();
    const reports = { siren: 0, smoke: 0, fire: 0, total: 0 };
    for (const r of rk) { reports[r.kind] = r.n; reports.total += r.n; }
    const rp = await DB.prepare('SELECT COUNT(DISTINCT who) AS n FROM reports WHERE at > ?').bind(since).first();
    const cm = await DB.prepare('SELECT COUNT(*) AS n, COALESCE(SUM(hidden), 0) AS h FROM comments WHERE at > ?').bind(since).first();
    let pushSent24h = null;
    try { pushSent24h = (await DB.prepare('SELECT COUNT(*) AS n FROM push_sent WHERE at > ?').bind(ago(864e5)).first()).n; } catch (e) {}   // 送信の記録は2日で消すので24時間だけ
    return json(env, { generatedAt: iso, days, reports, reporters: rp ? rp.n : 0, comments: { total: cm ? cm.n : 0, hidden: cm ? cm.h : 0 }, pushSent24h }, 200, { 'Cache-Control': 'public, max-age=300' });
  }

  // 旧形式（区・町ごとの件数）
  if (P === '/api/reports' && request.method === 'GET') {
    const hours = Math.min(72, Math.max(1, parseInt(url.searchParams.get('hours') || '24', 10) || 24));
    const { results } = await DB.prepare('SELECT ward, town, kind, COUNT(*) AS n, MAX(at) AS last FROM reports WHERE at > ? GROUP BY ward, town, kind').bind(ago(hours * 3600e3)).all();
    const wards = {};
    for (const r of results) {
      const w = wards[r.ward] = wards[r.ward] || { siren: 0, smoke: 0, fire: 0, total: 0, last: null, towns: {} };
      w[r.kind] += r.n; w.total += r.n;
      if (!w.last || r.last > w.last) w.last = r.last;
      if (r.town) w.towns[r.town] = (w.towns[r.town] || 0) + r.n;
    }
    return json(env, { generatedAt: iso, hours, wards }, 200, { 'Cache-Control': 'public, max-age=60' });
  }

  // ---- 共有用ページ（X・LINE などが読む見出しと説明を、火事ごとに出す） ----
  const m = P.match(/^\/f\/([a-z0-9-]{4,80})$/);
  if (m && request.method === 'GET') {
    const site = (env.SITE_URL || DEFAULT_SITE).replace(/\/$/, '');
    const inc = await DB.prepare('SELECT * FROM incidents WHERE id = ?').bind(m[1]).first();
    const dest = `${site}/fire.html?id=${encodeURIComponent(m[1])}`;
    let title = '火事の目撃情報｜火事速', desc = '「近くで火事？」を町名で確かめられるサイトです。';
    if (inc) ({ title, desc } = incCard(inc, site, now));   // fire.html のカードと同じ文（2026-11-23）
    const html = `<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${escHtml(title)}</title><meta name="description" content="${escHtml(desc)}">
<meta property="og:type" content="article"><meta property="og:site_name" content="火事速"><meta property="og:title" content="${escHtml(title)}">
<meta property="og:description" content="${escHtml(desc)}"><meta property="og:url" content="${escHtml(dest)}"><meta property="og:image" content="${site}/og/live.png">
<meta name="twitter:card" content="summary_large_image">
<meta http-equiv="refresh" content="0;url=${escHtml(dest)}"></head><body><p><a href="${escHtml(dest)}">${escHtml(title)}</a></p>
<script>location.replace(${JSON.stringify(dest)})</script></body></html>`;
    // noindex だけにして canonical は付けない（共有専用で、どこかへまとめるページではない。SEO 担当の判断 2026-11-23）
    return new Response(html, { status: 200, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'public, max-age=60', 'X-Robots-Tag': 'noindex' } });
  }
  return json(env, { error: 'not found' }, 404);
}

// ---------- 消防本部の出動情報を取り込む ----------
const UA = 'kaji23-bot/1.0 (+https://kajisoku.jp/about.html; fire dispatch info by town)';
// 取り出した1件を保存し、同じ場所・近い時刻の「火事」にまとめる（なければ新しく作る）
// 発表の id。町名の読み方を直しても id が変わらないよう、直す前の町名（idTown）があればそれを使う（2027-01-01）
const officialId = x => x.key || `${x.source}|${x.ward || x.city}|${x.idTown || x.town || ''}|${x.at}`;
export async function ingestOfficial(env, items, now = new Date()) {
  const DB = env.DB; let added = 0;
  // 同じページの発表は毎回ほぼ同じなので、既存かどうかは1回の問い合わせでまとめて調べる（D1の問い合わせ回数を抑える）
  const ids = items.map(officialId);
  let known = null;
  if (ids.length) {
    known = new Map();
    for (let i = 0; i < ids.length; i += 80) {
      const part = ids.slice(i, i + 80);
      const { results } = await DB.prepare(`SELECT id, status FROM official WHERE id IN (${part.map(() => '?').join(',')})`).bind(...part).all();
      for (const r of results) known.set(r.id, r.status);
    }
  }
  for (const x of items) {
    const base = x.town ? baseTown(x.town) || null : null;
    if (x.status === '誤報') {   // 取り消し: 同じ場所・同じ時刻の発表を「誤報」にし、取り込まない
      await DB.prepare("UPDATE official SET status = '誤報' WHERE pref = ? AND ward = ? AND COALESCE(town, '') = ? AND at = ?").bind(x.pref, x.city, x.town || '', x.at).run();
      continue;
    }
    const id = officialId(x);   // 時刻のないページは「場所・種別・日付」で同じ発表とみなす
    if (known && known.has(id)) {   // すでにある発表は、状態（鎮火など）が変わったときだけ書き直す（時刻のないページは、載っているのを見た時刻も残す）
      const k = known.get(id);
      if (x.key || (x.status && x.status !== k)) await DB.prepare('UPDATE official SET seen_last = ?, status = COALESCE(?, status) WHERE id = ?').bind(now.toISOString(), x.status || null, id).run();
      continue;
    }
    if (x.key) {   // 「いま出動中」だけのページは key に日付が入る。夜0時をまたいで載り続けている発表を、別の火事にしない（E047）
      const pre = x.key.slice(0, -10);
      const run = await DB.prepare('SELECT id FROM official WHERE pref = ? AND ward = ? AND seen_last > ? AND substr(id, 1, ?) = ? ORDER BY seen_last DESC LIMIT 1')
        .bind(x.pref, x.city, new Date(now - KEEP_LISTED_HOURS * 3600e3).toISOString(), pre.length, pre).first();
      if (run) { await DB.prepare('UPDATE official SET seen_last = ?, status = COALESCE(?, status) WHERE id = ?').bind(now.toISOString(), x.status || null, run.id).run(); continue; }
    }
    if (!known) {
      const old = await DB.prepare('SELECT id, inc FROM official WHERE id = ?').bind(id).first();
      if (old) { await DB.prepare('UPDATE official SET seen_last = ?, status = COALESCE(?, status) WHERE id = ?').bind(now.toISOString(), x.status || null, id).run(); continue; }
    }
    const city = x.city;
    const t0 = new Date(x.at);
    let inc = await DB.prepare(`SELECT * FROM incidents WHERE pref = ? AND ward = ? AND (base = ? OR base IS NULL OR ? IS NULL) AND first_at > ? AND first_at < ? ORDER BY (base = ?) DESC, last_at DESC LIMIT 1`)
      .bind(x.pref, city, base, base, new Date(t0 - MERGE_HOURS * 3600e3).toISOString(), new Date(+t0 + MERGE_HOURS * 3600e3).toISOString(), base).first();
    if (inc) {
      await DB.prepare('UPDATE incidents SET official = 1, official_kind = ?, official_src = ?, town = COALESCE(town, ?), base = COALESCE(base, ?), last_at = MAX(last_at, ?) WHERE id = ?')
        .bind(x.kind, x.source, x.town || null, base, x.at, inc.id).run();
    } else {
      inc = { id: newId() };
      await DB.prepare('INSERT INTO incidents (id, pref, ward, town, base, first_at, last_at, n, official, official_kind, official_src) VALUES (?, ?, ?, ?, ?, ?, ?, 0, 1, ?, ?)')
        .bind(inc.id, x.pref, city, x.town || null, base, x.at, x.at, x.kind, x.source).run();
    }
    await DB.prepare('INSERT INTO official (id, source, pref, ward, town, base, kind, status, at, seen_first, seen_last, inc) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)')
      .bind(id, x.source, x.pref, city, x.town || null, base, x.kind, x.status || null, x.at, now.toISOString(), now.toISOString(), inc.id).run();
    added++;
  }
  return added;
}

// 続けて失敗しているページを、次に読むまであける時間（3回目までは0。そのあとは30分→1時間→…→最長6時間）
// 本番の監視（site/verify.js の M2）も、この時間を足して「止まっている」を判定する（2026-11-19）
export function sourceWaitMs(s) {
  const f = (s && s.fails) || 0;
  return f < 3 ? 0 : Math.min(30 * 60e3 * 2 ** (f - 3), 6 * 3600e3);
}

// 1つのページを読む間は、少なくとも10分あける（自治体・消防のサイトに迷惑をかけない。運営者の判断 2026-12-28）
export const SOURCE_MIN_MS = 10 * 60e3;

// 続けて失敗しているページを、今回読むかどうか
export function sourceDue(s, now) {
  if (s && s.last_try) {
    const gap = now - new Date(s.last_try);
    if (gap >= 0 && gap < SOURCE_MIN_MS) return false;   // 前に読んでから10分たっていない（時刻が未来・壊れているときは下へ）
  }
  if (!s || !s.last_try || ((s.fails || 0) < 3)) return true;   // 3回目までは時刻を見ずに毎回読む（時刻が壊れていても止まらない）
  return now - new Date(s.last_try) >= sourceWaitMs(s);
}

// 1回の実行で読むページ数を絞り、古い順に回す（各ページは10分に1回まで。79ページ÷8＝約10分）
export async function pollSources(env, now = new Date(), fetcher = fetch, perRun = 8) {
  await setup(env);
  const DB = env.DB;
  const { results } = await DB.prepare('SELECT * FROM sources').all();
  const st = Object.fromEntries(results.map(r => [r.id, r]));
  // 続けて読めないページ（HTTP 522・robots.txt で禁止など）は間引き、空いた枠を読めるページに回す（有事の速さ）。
  // 3回続けて失敗したら、次は30分あけ、失敗するたびに倍（最長6時間）。1回でも読めたら元に戻る
  const due = SOURCES.filter(src => sourceDue(st[src.id], now))
    .sort((a, b) => String((st[a.id] || {}).last_try || '').localeCompare(String((st[b.id] || {}).last_try || ''))).slice(0, perRun);
  const report = [];
  // 読む前に「読みに行った時刻」を書く。相手が重くて1回の読み取りが1分を超えても、次の回が同じページを読まない（10分に1回までを守る）
  for (const src of due) await DB.prepare('INSERT INTO sources (id, last_try) VALUES (?, ?) ON CONFLICT(id) DO UPDATE SET last_try = excluded.last_try').bind(src.id, now.toISOString()).run();
  for (const src of due) {
    const s = st[src.id] || {};
    let status = 'ok', items = 0, sample = null;
    try {
      // robots.txt は1日1回だけ取り直す
      let robots = s.robots, robotsAt = s.robots_at;
      if (!robotsAt || now - new Date(robotsAt) > 864e5) {
        try { const r = await fetcher(new URL('/robots.txt', src.url).href, { headers: { 'User-Agent': UA } }); robots = r.ok ? (await r.text()).slice(0, 20000) : ''; } catch (e) { robots = ''; }
        robotsAt = now.toISOString();
      }
      if (!robotsAllows(robots, src.url)) status = 'robots.txtで禁止';
      else {
        const r = await fetcher(src.url, { headers: { 'User-Agent': UA, 'Accept-Language': 'ja' } });
        if (!r.ok) status = 'HTTP ' + r.status;
        else {
          const buf = await r.arrayBuffer();
          let html = new TextDecoder('utf-8').decode(buf);
          const cs = (html.match(/charset=["']?([\w-]+)/i) || [])[1] || (r.headers.get('content-type') || '').split('charset=')[1] || 'utf-8';
          if (!/utf-?8/i.test(cs)) { try { html = new TextDecoder(cs.trim().toLowerCase().replace('shift-jis', 'shift_jis')).decode(buf); } catch (e) {} }
          const found = parseSource(html, src, now);
          sample = htmlText(html).filter(l => /火災|火事|出動|出場|災害|鎮火/.test(l)).slice(0, 12).map(l => l.slice(0, 120)).join('\n').slice(0, 1500);
          items = found.length;
          await ingestOfficial(env, found, now);
        }
      }
      const fails = status === 'ok' ? 0 : (s.fails || 0) + 1;
      await DB.prepare('INSERT INTO sources (id, last_try, last_ok, status, items, robots, robots_at, sample, fails) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET last_try = excluded.last_try, last_ok = COALESCE(excluded.last_ok, sources.last_ok), status = excluded.status, items = excluded.items, robots = excluded.robots, robots_at = excluded.robots_at, sample = COALESCE(excluded.sample, sources.sample), fails = excluded.fails')
        .bind(src.id, now.toISOString(), status === 'ok' ? now.toISOString() : null, status, items, robots || '', robotsAt, sample, fails).run();
    } catch (e) {
      status = 'エラー: ' + String(e && e.message || e).slice(0, 80);
      await DB.prepare('INSERT INTO sources (id, last_try, status, items, fails) VALUES (?, ?, ?, 0, ?) ON CONFLICT(id) DO UPDATE SET last_try = excluded.last_try, status = excluded.status, items = 0, fails = excluded.fails').bind(src.id, now.toISOString(), status, (s.fails || 0) + 1).run();
    }
    report.push({ id: src.id, status, items });
  }
  return report;
}

// 火災メールを受け取る（Cloudflare Email Routing で、このWorker宛に転送したメール）
export async function kickBuild(env, fetcher = fetch) {
  const repo = env.GH_REPO || 'nekolab0/kaji23';
  const r = await fetcher(`https://api.github.com/repos/${repo}/actions/workflows/daily.yml/dispatches`, { method: 'POST',
    headers: { Authorization: 'Bearer ' + env.GH_TOKEN, Accept: 'application/vnd.github+json', 'User-Agent': 'kaji23-reports', 'Content-Type': 'application/json' },
    body: JSON.stringify({ ref: 'main', inputs: { quick: 'true' } }) });
  return r.status;
}
export function isLoop(message, fwd) {
  const f = String(fwd || '').toLowerCase().trim(); if (!f) return false;
  const h = k => String((message.headers && message.headers.get && message.headers.get(k)) || '').toLowerCase();
  // Gmail などで自動転送されてきたメール（X-Forwarded-To / X-Forwarded-For つき）は、火事速用のアドレスから回したものなので送り返さない
  return String(message.from || '').toLowerCase() === f || h('x-forwarded-for').includes(f) || h('x-forwarded-to').includes(f) || /@kajisoku\.jp/.test(h('x-forwarded-to') + ' ' + h('x-forwarded-for'));
}
export async function receiveMail(env, raw, now = new Date()) {
  await setup(env);
  const r = parseMail(raw, now);
  const added = r.items.length ? await ingestOfficial(env, r.items, now) : 0;
  // 火災に関係しそうなメールは、読み取りの改善用に本文の頭を控える（URL・メールアドレスは消す。最新50通だけ）
  try {
    const body = mailText(raw).text;
    if (/火災|火事|出火|鎮火|消防/.test(r.subject + body)) {
      const clean = t => String(t).replace(/https?:\/\/\S+/g, '[URL]').replace(/[\w.+-]+@[\w.-]+/g, '[メール]');
      await env.DB.prepare('CREATE TABLE IF NOT EXISTS mail_samples (id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT, src TEXT, subject TEXT, text TEXT, added INTEGER)').run();
      await env.DB.prepare('INSERT INTO mail_samples (at, src, subject, text, added) VALUES (?, ?, ?, ?, ?)').bind(now.toISOString(), r.from || 'unknown', clean(r.subject).slice(0, 200), clean(body).slice(0, 1500), added).run();
      await env.DB.prepare('DELETE FROM mail_samples WHERE id NOT IN (SELECT id FROM mail_samples ORDER BY id DESC LIMIT 50)').run();
    }
  } catch (e) {}
  await env.DB.prepare('INSERT INTO sources (id, last_try, last_ok, status, items, sample) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET last_try = excluded.last_try, last_ok = excluded.last_ok, status = excluded.status, items = sources.items + excluded.items, sample = excluded.sample')
    .bind('mail-' + (r.from || 'unknown'), now.toISOString(), now.toISOString(), 'メール', added, (r.subject || '').slice(0, 200)).run();
  return { ...r, added };
}

// GitHub Pages の公開が毎晩この時間帯（日本時間 2:30〜3:10ごろ）に詰まって失敗し、エラーのメールが届くので、この2回は作り直しを頼まない
const QUIET_KICK = ['17:37', '18:07'];

export default {
  // 例外で落ちたときは、どの URL で何が起きたかをログ（Observability）に残し、JSON の 500 を返す（2026-11-23。Error rate 39.6% の原因を見るため）
  fetch: async (request, env) => {
    try { return await handle(request, env); }
    catch (e) {
      const u = new URL(request.url);
      console.error(JSON.stringify({ at: 'fetch', path: u.pathname, search: u.search.slice(0, 300), error: String(e && e.message || e).slice(0, 500), stack: String(e && e.stack || '').slice(0, 1500) }));
      return cors(env, new Response(JSON.stringify({ error: '一時的に読み込めませんでした' }), { status: 500, headers: { 'Content-Type': 'application/json; charset=utf-8' } }));
    }
  },
  email: async (message, env) => {
    const buf = new Uint8Array(await new Response(message.raw).arrayBuffer());
    let raw = ''; for (let i = 0; i < buf.length; i += 8192) raw += String.fromCharCode.apply(null, buf.subarray(i, i + 8192));
    const r = await receiveMail(env, raw);
    // 火災の発表でないメール（市の配信サービスの登録確認など）は、運営のアドレスへ転送する
    // MAIL_FORWARD は Email Routing の「転送先アドレス」で確認済みのアドレス（Cloudflare の変数に設定）
    // ただし Gmail などから転送されてきたメール（送り主が転送先そのもの）は送り返さない（行ったり来たりを防ぐ）
    if (!r.items.length && env.MAIL_FORWARD && !isLoop(message, env.MAIL_FORWARD)) { try { await message.forward(env.MAIL_FORWARD); } catch (e) {} }
  },
  scheduled: async (event, env) => {
    await setup(env);
    if (event.cron === '17 4 * * *') {
      // 毎日、古い報告の明細を削除（火事の件数・口コミは残す）
      await env.DB.prepare('DELETE FROM reports WHERE at < ?').bind(new Date(Date.now() - KEEP_REPORT_DAYS * 864e5).toISOString()).run();
      return;
    }
    // 毎分: 消防本部の出動情報。SELF があれば、日本の近くで動く fetch の側で読む（なければここで読む）
    if (env.SELF) {
      try {
        const r = await env.SELF.fetch('https://internal.invalid/__poll', { method: 'POST', headers: { 'X-Poll-Key': await pollKey(await ensureSetup(env)) } });
        console.log(JSON.stringify({ at: 'poll', status: r.status, placement: r.headers.get('cf-placement') || null }));
        if (r.status !== 200) await pollSources(env);
      } catch (e) { console.error(JSON.stringify({ at: 'poll', error: String(e && e.message || e).slice(0, 300) })); await pollSources(env); }
    } else await pollSources(env);
    try { await pollX(env); } catch (e) {}
    try { await phoneTick(env); } catch (e) {}
    try { await pushTick(env); } catch (e) {}
    try { await socialTick(env); } catch (e) { console.error(JSON.stringify({ at: 'socialTick', error: String(e && e.message || e).slice(0, 300) })); }   // X 以外の SNS への自動投稿（Secret のある先だけ・SOCIAL_PAUSE で止まる）
    // GitHub の定期実行は混雑で数時間あくことがあるため、30分ごとにこちらからサイトの作り直し（報道の取り直し）を頼む（GH_TOKEN を設定したときだけ）
    if (env.GH_TOKEN && [7, 37].includes(new Date().getUTCMinutes()) && !QUIET_KICK.includes(new Date().toISOString().slice(11, 16))) { try { await kickBuild(env); } catch (e) {} }   // Web プッシュ通知（登録がある地域の新しい火事）   // 案内ダイヤルへの自動電話（Twilio を設定したときだけ。1日の上限つき）   // X の投稿（X_BEARER を設定したときだけ。1日の上限つき）
  },
};
