// 報道ニュースから全国の火事を抽出（Node／ブラウザ共通）
// 入力: RSSの item 配列 [{title, link, pubDate, source}] と、地名データ（buildGeo で作る）
// 出力: 火事ごとにまとめた配列。場所は「都道府県・市区町村（政令市は区）・町名（丁目を除く）・丁目」
// 方針: 見出しの文章は保存も表示もしない。場所・建物の種類・けが人の有無・報道元リンクだけを取り出す。

// areas: data/raw/areas.json、townsJP: data/raw/towns_jp.json の towns（コード→[[町名,緯度,経度],...]）
function buildGeo(areas, townsJP) {
  const prefs = Object.keys(areas.prefs);
  const entries = [];                     // {pref, city, code, parent?}
  for (const p of prefs) for (const [city, code] of areas.prefs[p]) entries.push({ pref: p, city, code });
  for (const p of Object.keys(areas.parents || {})) for (const [name, wards] of areas.parents[p]) entries.push({ pref: p, city: name, parent: true, wards });
  const byName = new Map();
  for (const e of entries) { const k = e.city.replace(/（.*）$/, ''); (byName.get(k) || byName.set(k, []).get(k)).push(e); }
  const names = [...byName.keys()].sort((a, b) => b.length - a.length);
  const codeOf = {}; for (const e of entries) if (e.code) codeOf[e.pref + '|' + e.city] = e.code;
  const towns = {};
  for (const [code, list] of Object.entries(townsJP)) towns[code] = list.map(t => t[0]).sort((a, b) => b.length - a.length);
  // 「名古屋・中区」「横浜 神奈川区」のような略し方を正式名にそろえる
  const aliases = [];
  for (const p of Object.keys(areas.parents || {})) for (const [name, wards] of areas.parents[p]) {
    const short = name.replace(/市$/, ''), sfx = wards.map(w => w.slice(name.length)).sort((a, b) => b.length - a.length);
    aliases.push([new RegExp(short + '(?:市)?[・ 　、]?(' + sfx.join('|') + ')'), name + '$1']);
  }
  // 見出しでは「市・町・村」を省くことが多い（「津の住宅火災」「下松の倉庫全焼」「珠洲で住宅全焼」）。省いた形 → 正式名
  const prefShort = new Set(prefs.map(p => p === '北海道' ? p : p.replace(/[都府県]$/, '')));
  const shorts = new Map();
  for (const n of names) {
    if (!/[市町村]$/.test(n)) continue;
    const s = n.slice(0, -1);
    if ((s.length < 2 && s !== '津') || prefShort.has(s) || SHORT_STOP.has(s) || byName.has(s)) continue;
    (shorts.get(s) || shorts.set(s, []).get(s)).push(n);
  }
  const shortNames = [...shorts.keys()].sort((a, b) => b.length - a.length);
  // 全国で1か所にしかない「○○町」（3文字以上）→ 市区町村（見出しが町名だけのとき: 「西立神町で住宅1棟が全焼」）
  const byCode = {}; for (const e of entries) if (e.code) byCode[e.code] = e;
  const townCount = new Map(), townAt = new Map();
  for (const [code, list] of Object.entries(townsJP)) for (const t of list) {
    const n = t[0]; if (n.length < 3 || !/町$/.test(n) || !byCode[code]) continue;
    townCount.set(n, (townCount.get(n) || 0) + 1); townAt.set(n, byCode[code]);
  }
  const uniqTowns = [...townCount].filter(([, c]) => c === 1).map(([n]) => n).sort((a, b) => b.length - a.length);
  // 政令市の区を、市の名前を省いて書く見出し（「南区西長住の住宅で火災」）。区の名前 → その名前の区の一覧
  const wardsByShort = new Map();
  for (const e of entries) {
    const m = !e.parent && e.code && e.city.match(/^.+市(.+区)$/); if (!m) continue;
    (wardsByShort.get(m[1]) || wardsByShort.set(m[1], []).get(m[1])).push(e);
  }
  return { prefs, byName, names, codeOf, towns, aliases, shorts, shortNames, uniqTowns, townAt, wardsByShort };
}
// 地名以外の意味でよく使う語・人の名字に多い語（省いた形では使わない）
const SHORT_STOP = new Set(['東北', '南部', '東海', '上野', '昭和', '朝日', '大和', '中山', '共和', '日高', '清水', '池田', '小野', '中島', '平田', '野田', '山田', '高山', '川内',
  '豊富', '大空', '小平', '美里', '大江', '河内', '太田', '吉岡', '中川', '村田', '柴田', '山元', '玉川', '金山', '富岡', '本宮', '西郷', '小国', '上川', '下川', '最上', '庄内', '中央',
  '大島', '三島', '高森', '大町', '美浜', '白鷹', '石井', '吉田', '松本', '森', '神田', '岡本', '和田', '原', '菊川', '長島', '大野', '上田', '吉川', '新宮', '中村', '小林', '加藤', '佐藤',
  '高田', '藤井', '三好', '香川', '岩田', '坂井', '松田', '竹田', '宮田', '有田', '平和', '大宮', '三郷', '美郷', '中野', '平野', '大川', '大和田', '高橋', '豊田', '前田', '石田', '日野',
  '多賀', '多治見', '大津', '新田', '神戸', '府中', '光', '北', '南', '東', '西', '那須', '日光', '白馬', '伊豆', '箱根', '軽井沢', '熱海', '草津', '湯沢', '平泉', '富士', '浦安', '舞浜',
  '国見', '白石', '長井', '天童', '鹿島', '神栖', '桜', '旭', '緑', '泉', '本町', '大東', '中津', '小山', '大山', '宮古', '古賀', '久米', '国分', '大口', '日南', '高千穂', '南国', '大洲']);

// 市区町村の名前が出ない、よく知られた地区の呼び名 → 市区町村（全国で1か所だけを指すものに限る）
const LANDMARKS = [[/心斎橋|道頓堀|大阪・?ミナミ(?![ァ-ヶ])/, '大阪府', '大阪市中央区']];
// 「南区西長住」: 区の名前のすぐ後ろの町名で、どの市の区かを決める（候補が1つに決まるときだけ）
function wardTownHit(title, geo, prefHit) {
  const found = [];
  for (const [w, list] of geo.wardsByShort || []) {
    if (geo.byName.has(w)) continue;   // 東京の中央区・北区・港区と同じ名前の区は、市の名前なしでは決めない（「中央区日本橋」）
    let i = title.indexOf(w);
    while (i >= 0) {
      const prev = title[i - 1] || '';
      if (!/[一-龥ぁ-んァ-ヶ]/.test(prev)) {   // 「○○市南区」「港南区」の一部ではない
        const after = title.slice(i + w.length);
        for (const e of list) {
          if (prefHit.size && !prefHit.has(e.pref)) continue;
          const t = (geo.towns[e.code] || []).find(t => t.length >= 2 && after.startsWith(t));
          if (t) found.push({ ...e, at: i, name: w });
        }
      }
      i = title.indexOf(w, i + 1);
    }
  }
  return new Set(found.map(e => e.code)).size === 1 ? found[0] : null;
}

const KANJI_NUM = { 一: 1, 二: 2, 三: 3, 四: 4, 五: 5, 六: 6, 七: 7, 八: 8, 九: 9, 十: 10 };
const NOT_INCIDENT = /訓練|予防|啓発|呼びかけ|放送文化|時の話題|特集|振り返|判決|裁判|初公判|起訴|送検|再逮捕|年前|周年|統計|まとめ|ランキング|映画|ドラマ|イベント|消防団|表彰|防災週間|火災保険|山火事対策|クラウドファンディング|募金|支援金|寄付|再建|復興|READYFOR|CAMPFIRE|応援|バザー|コンサート|感謝状|販売再開|営業再開|教訓|防火設備|点検|閉鎖/;
// けが人・死者の読み取り（2026-11-23・E014 の検証役の指摘を4回受けて、否定の言い方を1つずつ足す直し方をやめた）。
// 見出しを「、」「。」・空白・「-」などで句に分け、否定（なし・ない・ず・ません・0人 など）を含む句は数えない。
// 否定のない句に、けが・死亡などの語があるときだけ「あり」にする。迷う見出しは「なし」側に倒す（トップの「主な火事」で重さを間違えて出さない）。
// 人の語だけの句（「けが人、死者ともになし」の「けが人」）は、次の句と1つにして読む。
const HARM_NOUN_ONLY = /^(?:けが人|ケガ人|怪我人|けが|ケガ|怪我|負傷者|重傷者|軽傷者|死傷者|死亡者|搬送者|死者|死亡|負傷)$/;
// 「有無を確認」「確認中」のように、わかっていない句も数えない
const HARM_NEG = /なし|無し|無い|無かった|無く|ない|なかった|なく|ません|(?<![0-9０-９])[0０]人|ゼロ|ず$|ず(?=に|も)|されず|られず|わず|出ず|せず|有無|確認中|調べ|調査中|不明/;
const INJ_WORD = /けが|ケガ|怪我|負傷|重傷|軽傷|重体|意識不明|搬送|運ばれ|やけど|煙を吸|煙吸|死傷/;
const DEAD_WORD = /死亡|死者|遺体|心肺停止|焼死|亡くな|亡くし/;
function harmClauses(title) {
  const raw = title.split(/[\s　、。，,／/｜|\-–—]+|(?=他に|ほかに|このほか)/).filter(Boolean), out = [];   // 「1人死亡し他にけが人はなし」も2つの句に
  for (let i = 0; i < raw.length; i++) {
    let c = raw[i];
    while (HARM_NOUN_ONLY.test(c) && i + 1 < raw.length) c += raw[++i];
    out.push(c);
  }
  return out.filter(c => !HARM_NEG.test(c));
}
function harmFlags(title) {
  const cs = harmClauses(title);
  return { injured: cs.some(c => INJ_WORD.test(c)), dead: cs.some(c => DEAD_WORD.test(c)) };
}
// 続報の見出しの語（身元・原因・逮捕など）。見出しは保存せず、attachFollowups が前の回の火事に添えてよいかの判断だけに使う（2026-12-13・PR #129 の検証役の指摘）
const FOLLOWUP_WORD = /身元|判明|その後|原因|逮捕|容疑|送検|書類送|出火元|現場検証|実況見分|遺体|亡くなったのは|死亡したのは|特定|続報|第[2-9２-９二三四五六七八九]報|一夜明け/;
// 新しい火事らしい見出しの語。続報の語がなくこの語がある記事は、前の火事から24時間未満でも添えない（2026-12-27・E045・SEO 担当の条件）
const FRESH_WORD = /速報|消火活動|延焼中|炎上中|現在も|再び|相次|連続/;
const SENSITIVE = /自殺|死のう|心中|自ら火|焼身/; // 文言は表示しない（事実の抽出だけに使う）
const BUILDING = [['共同住宅', /共同住宅|アパート|マンション|団地/], ['住宅', /住宅|民家|一軒家|戸建/], ['飲食店', /飲食店|店舗|ラーメン|居酒屋|レストラン/],
  ['ビル', /ビル|雑居/], ['工場・倉庫', /工場|倉庫|作業場/], ['車両', /車両|車が|乗用車|トラック|バス/], ['施設', /グループホーム|施設|病院|学校|寺|神社/],
  ['林野', /山林|山火事|林野|枯れ草|野焼き/]];
const PRI = /NHK|TBS|テレ朝|日テレ|FNN|フジ|テレビ東京|共同|時事|産経|読売|朝日新聞|毎日|東京新聞|ABEMA|新聞|放送|テレビ/;
const TOKYO_AMBIG = ['北区', '中央区', '港区'];

// 火事にまとめた記事（x.members・公開時刻の順）から、町名・建物・けが人などの欄と媒体・id を作る。
// 町名・丁目・建物は、最初にわかった記事のもの（まとめるときの決め方と同じ）。final のとき媒体を主な報道の順に3つまでにし、id を付ける
function summarizeIncident(x, final = false) {
  const ms = x.members;
  x.town = (ms.find(m => m.town) || {}).town || null;
  x.chome = (ms.find(m => m.chome) || {}).chome || null;
  x.building = (ms.find(m => m.building !== '建物不明') || ms[0]).building;
  x.injured = ms.some(m => m.injured); x.dead = ms.some(m => m.dead); x.sensitive = ms.some(m => m.sensitive);
  x.first = ms[0].pub; x.last = ms[ms.length - 1].pub;
  const sources = [];
  for (const m of ms) if (!sources.some(s => s.name === m.source)) sources.push({ name: m.source, link: m.link, pub: m.pub });
  x.sources = sources;
  if (!final) return x;
  x.sources.sort((a, b) => (PRI.test(b.name) ? 1 : 0) - (PRI.test(a.name) ? 1 : 0)); x.sources = x.sources.slice(0, 3);
  x.confidence = x.sources.length >= 2 || x.town ? 'high' : 'low';
  // key は場所と日付から作る「同じ火事か」の目印。id はページの URL（f-n-{id}.html）に使う固定の名前で、assignNewsIds が付け直す（2026-12-07・改修 B の PR2）
  x.key = `${x.pref}-${x.city}-${x.town || 'x'}-${x.first.slice(0, 10)}`;
  x.id = x.key;
  return x;
}
// 報道の火事に固定の id を付ける（2026-12-07・seo/decisions.md の改修 B の PR2）。
// 前の回に同じ key（場所と日付）の火事があればその id（今までの「地名-日付」の id もそのまま）を使い、なければ英小文字＋数字7文字の新しい id を作る。
// まとめ方（どの記事を同じ火事にするか）は変えない：前の回の id と同じ key なら同じ火事、という今までの扱いのまま、名前だけを固定する。
// id を付け終えた火事（x.id が x.key と違う）は付け直さないので、dropReattributed の前と後の2回呼んでよい。used は過去に使った id（news_archive.json の全件）
function assignNewsIds(fresh, prev, used = []) {
  const byKey = new Map();
  for (const p of prev) { if (!p.key) p.key = p.id; if (!byKey.has(p.key)) byKey.set(p.key, p.id); }
  const taken = new Set([...used, ...prev.map(p => p.id), ...fresh.map(x => x.id)]);
  const mine = new Map();
  let n = 0;
  // 同じ key（場所と日付）でも、まとめ方の判定で別の火事になったもの（建物が食い違う・例：同じ日の仙台市の「共同住宅」と「ビル」）は、
  // 前は同じ id になり news_run.mjs の byId で片方が消えていた（2026-12-08 に news_watch.json の「用途が変わった」49件で見つけた）。
  // 2つ目からは key に建物を足して別の id にする。前の回の id は、前の回と建物が同じ火事に先に渡す（公開中の URL の中身を入れ替えない）
  const prevBuilding = new Map(prev.map(p => [p.key || p.id, p.building]));
  const claimed = new Set(fresh.filter(x => x.key && x.id !== x.key).map(x => x.key));
  const todo = fresh.filter(x => { if (!x.key) x.key = x.id; return x.id === x.key; });
  todo.sort((a, b) => (prevBuilding.get(b.key) === b.building) - (prevBuilding.get(a.key) === a.building));
  for (const x of todo) {
    // 前の回に建物つきの key（`…~ビル`）で別の id を持っていた火事は、1件だけ残った回でもその key のまま（元の key の id を取らない）
    const alt = `${x.key}~${x.building || '建物不明'}`;
    if (byKey.has(alt) && prevBuilding.get(x.key) !== x.building) x.key = alt;
    if (claimed.has(x.key)) { const base = `${x.key}~${x.building || '建物不明'}`; x.key = base; for (let s = 2; claimed.has(x.key); s++) x.key = `${base}~${s}`; }
    claimed.add(x.key);
    let id = byKey.get(x.key) || mine.get(x.key);
    if (!id) {
      // newsLinkKey は ? から後ろを捨てるので、重なりを避ける番号 s を先頭に置く（後ろに置くと番号が効かず止まらない）
      const link = ((x.sources || [])[0] || {}).link || '';
      for (let s = 0; ; s++) {
        if (s > 1000) throw new Error(`報道の火事の id が作れない: ${x.key}`);
        id = newsLinkKey(`${s}|${x.key}|${link}`).slice(0, 7); if (/^[0-9a-z]{7}$/.test(id) && !taken.has(id)) break;
      }
      taken.add(id); n++;
    }
    mine.set(x.key, id); x.id = id;
  }
  return n;
}
function extractFireNewsJP(items, geo, opts = {}) {
  const now = opts.now ? new Date(opts.now) : new Date();
  const maxAgeH = opts.maxAgeHours || 72;
  const z2h = s => String(s).replace(/[０-９]/g, c => String.fromCharCode(c.charCodeAt(0) - 0xFEE0)).replace(/[･・]/g, '・').replace(/\s+/g, ' ');
  const out = [];
  for (const it of items) {
    let title = z2h(it.title || '').replace(/\s+-\s+[^-]+$/, '');
    for (const [re, rep] of geo.aliases) title = title.replace(re, rep);
    if (!/火事|火災|全焼|半焼|燃え|焼け/.test(title) || NOT_INCIDENT.test(title)) continue;
    const pub = new Date(it.pubDate);
    if (isNaN(pub) || (now - pub) / 36e5 > maxAgeH || pub > now) continue;
    // 都道府県（「東京都」の中の「京都」を拾わないよう、正式名を先に消してから略称を探す）
    let rest = title; const prefHit = new Set();
    for (const p of geo.prefs) if (rest.includes(p)) { prefHit.add(p); rest = rest.split(p).join('　'); }
    for (const p of geo.prefs) { const s = p === '北海道' ? p : p.replace(/[都府県]$/, ''); if (s.length >= 2 && rest.includes(s)) prefHit.add(p); }
    // 市区町村（長い名前を優先）。同じ名前が複数の都道府県にあるときは、見出しの都道府県で決める
    let hit = null;
    for (const name of geo.names) {
      const i = title.indexOf(name); if (i < 0) continue;
      let cands = geo.byName.get(name);
      if (cands.length > 1 && new Set(cands.map(c => c.pref)).size === 1) cands = [cands.find(c => !/（/.test(c.city)) || cands[0]];  // 北海道の泊村（古宇郡）を優先
      if (cands.length > 1 || (cands[0].pref === '東京都' && TOKYO_AMBIG.includes(name))) {
        const inPref = cands.filter(c => prefHit.has(c.pref));
        if (inPref.length === 1) cands = inPref;
        else if (TOKYO_AMBIG.includes(name) && /東京|都内/.test(title) && cands.some(c => c.pref === '東京都')) cands = cands.filter(c => c.pref === '東京都');
        else continue;
      } else if (prefHit.size && !prefHit.has(cands[0].pref)) continue;   // 見出しの都道府県と合わない
      if (i > 0 && /[市町村区]/.test(title[i - 1]) && !cands[0].parent && name.length <= 3) continue; // 「大阪市北区」の「北区」など
      hit = { ...cands[0], at: i, name }; break;
    }
    if (!hit) hit = shortHit(title, geo, prefHit);
    if (!hit && geo.uniqTowns) {
      const t = geo.uniqTowns.find(n => title.includes(n) && !/[一-龥ぁ-んァ-ヶ]/.test(title[title.indexOf(n) - 1] || ''));
      const e = t && geo.townAt.get(t);
      if (e && (!prefHit.size || prefHit.has(e.pref))) hit = { ...e, at: title.indexOf(t), name: '' };
    }
    if (!hit) hit = wardTownHit(title, geo, prefHit);
    if (!hit) for (const [re, pref, name] of LANDMARKS) {
      const m = title.match(re); const e = m && (geo.byName.get(name) || [])[0];
      if (e && (!prefHit.size || prefHit.has(pref))) { hit = { ...e, at: m.index, name: '' }; break; }
    }
    if (!hit) continue;
    // 町名: 市区町村名の直後、またはタイトル中の3文字以上の町名
    const after = title.slice(hit.at + hit.name.length);
    let city = hit.city, code = hit.code, town = null;
    const findTown = c => (geo.towns[c] || []).find(t => after.replace(/^[のでにな・ 　]/, '').startsWith(t)) || (geo.towns[c] || []).find(t => t.length >= 3 && townInTitle(title, t, hit)) || null;
    if (hit.parent) {   // 「横浜市」だけのとき: 町名から区を決める（決まらなければ市のまま）
      const found = hit.wards.map(w => ({ w, c: geo.codeOf[hit.pref + '|' + w] })).map(x => ({ ...x, t: (geo.towns[x.c] || []).find(t => after.startsWith(t)) })).filter(x => x.t);
      if (found.length === 1) { city = found[0].w; code = found[0].c; town = found[0].t; }
    } else town = findTown(code);
    let chome = null;
    if (town) {
      const m = title.slice(title.indexOf(town) + town.length).match(/^([0-9]+|[一二三四五六七八九十]+)丁目/);
      if (m) chome = /^\d+$/.test(m[1]) ? +m[1] : (m[1].length === 1 ? KANJI_NUM[m[1]] : (m[1] === '十' ? 10 : null));
    }
    const building = (BUILDING.find(([, re]) => re.test(title)) || ['建物不明'])[0];
    let source = (it.source || '').trim() || '報道';
    if (/^https?:\/\//.test(source)) { try { source = new URL(source).hostname.replace(/^www\./, ''); } catch (e) {} }
    out.push({ pref: hit.pref, city, parent: !code, town, chome, building,
      ...harmFlags(title), sensitive: SENSITIVE.test(title),
      pub: pub.toISOString(), source, link: it.link, followup: FOLLOWUP_WORD.test(title), fresh: FRESH_WORD.test(title) });
  }
  // 同じ火事をまとめる: 同じ市区町村で、町名が一致（または片方が不明）し、建物が矛盾せず、近い時刻
  out.sort((a, b) => a.pub.localeCompare(b.pub));
  const incidents = [];
  for (const n of out) {
    const hit = incidents.find(x => x.pref === n.pref && x.city === n.city && (!x.town || !n.town || x.town === n.town) &&
      (x.building === n.building || x.building === '建物不明' || n.building === '建物不明') && Math.abs(new Date(n.pub) - new Date(x.first)) / 36e5 < (x.town && n.town ? 72 : 36));
    if (hit) { hit.members.push(n); summarizeIncident(hit); }
    else {
      const x = { pref: n.pref, city: n.city, ward: n.city, parent: n.parent };
      Object.defineProperty(x, 'members', { value: [n], writable: true });   // 火事にまとめた記事（JSON には出ない。dropReattributed が作り直しに使う）
      summarizeIncident(x); incidents.push(x);
    }
  }
  incidents.forEach(x => summarizeIncident(x, true));
  incidents.reverse();
  // 取り出した記事（link・公開時刻）。news_run.mjs が「一度見た記事」の記録（data/raw/news_links.json）に使う。JSON には出ない
  Object.defineProperty(incidents, 'articles', { value: out.map(n => [n.link, n.pub]) });
  return incidents;
}
// 見出しの途中にある町名を探すとき、都道府県・市区町村の名前の一部を町名と読まない（2026-12-26・E044）。
// 市区町村と同じ名前の町があると、「藤井寺市で火災」が藤井寺市藤井寺、「江戸川区で火事」が江戸川区江戸川の火事になっていた。
// 地名の中にない場所に出てくるか、すぐ後ろに「○丁目」があるときだけ町名とする（「江戸川区江戸川で」のように市区町村名のすぐ後ろに続く町名は、findTown が先に読む）
function townInTitle(title, town, hit) {
  const words = new Set();
  const add = w => { words.add(w); if (w !== '北海道') words.add(w.replace(/[都府県市区町村]$/, '')); };
  const city = hit.city.replace(/（.*）$/, ''), ward = city.match(/^(.+市)(.+区)$/);
  [hit.pref, city, ...(ward ? [ward[1], ward[2]] : [])].forEach(add);
  for (let i = title.indexOf(town); i >= 0; i = title.indexOf(town, i + 1)) {
    if (/^(?:[0-9]+|[一二三四五六七八九十]+)丁目/.test(title.slice(i + town.length))) return true;
    const end = i + town.length;
    if (![...words].some(w => { for (let j = title.indexOf(w); j >= 0 && j <= i; j = title.indexOf(w, j + 1)) if (j + w.length >= end) return true; return false; })) return true;
  }
  return false;
}
// 「市・町・村」を省いた市町村名を探す。前は区切り（文頭・記号・空白）、後ろは助詞・記号・「市」「駅」・文末のときだけ
function shortHit(title, geo, prefHit) {
  for (const s of geo.shortNames) {
    let i = -1;
    while ((i = title.indexOf(s, i + 1)) >= 0) {
      const prev = title[i - 1] || '', next = title[i + s.length] || '';
      if (prev && !/[\s　、。・,，|｜【】「」（）()\[\]／/:：]/.test(prev)) continue;
      if (next && !/^[のでにはがや・、。 　|｜）)\]】／/:：]/.test(next) && !/^(駅|署)/.test(title.slice(i + s.length))) continue;
      let cands = geo.shorts.get(s).flatMap(n => geo.byName.get(n).map(c => ({ ...c, name: n })));
      if (cands.length > 1) {
        const inPref = cands.filter(c => prefHit.has(c.pref));
        if (inPref.length === 1) cands = inPref;
        else if (cands.filter(c => c.parent || /市$/.test(c.city)).length === 1 && !prefHit.size) cands = cands.filter(c => c.parent || /市$/.test(c.city));   // 市が1つだけなら市を採る（横浜市と青森の横浜町）
        else continue;
      } else if (prefHit.size && !prefHit.has(cands[0].pref)) continue;
      return { ...cands[0], at: i, name: s };
    }
  }
  return null;
}
function parseRSS(xml) {
  const dec = s => s.replace(/^<!\[CDATA\[|\]\]>$/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&');
  const out = [];
  for (const m of xml.matchAll(/<item>([\s\S]*?)<\/item>/g)) {
    const b = m[1];
    const g = t => { const x = b.match(new RegExp('<' + t + '[^>]*>([\\s\\S]*?)</' + t + '>')); return x ? dec(x[1].trim()) : ''; };
    out.push({ title: g('title'), link: g('link'), pubDate: g('pubDate'), source: g('source') });
  }
  return out;
}
// 一度見た記事の公開時刻を、最初に見た時刻に戻す（2026-11-18）。
// Google ニュースの RSS は、同じ記事（同じ link）の pubDate を、記事が更新されると新しい時刻に変えて返すことがある。
// そのままだと、数日前の火事が「今日の火事」として別のページ・別の件数になっていた（11/9〜11/17 で約35件。例：豊後高田市の 11/8 の記事が 11/11・11/12・11/16 に再び出た）。
// known は「link のキー → 最初に見た公開時刻（ISO）」。同じ記事なら古いほうの時刻を使うので、48時間より前の記事は取り込みの対象から外れ、
// 48時間以内なら元の火事（同じ id）にまとまる。戻した件数を返す
function newsLinkKey(link) {
  const s = String(link || '').replace(/[?#].*$/, '');
  let h1 = 0x811c9dc5, h2 = 0x01000193;   // FNV 系の簡単なハッシュ2本（64bit 相当）。記録のファイルを小さくするため link そのものは保存しない
  for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); h1 = Math.imul(h1 ^ c, 16777619) >>> 0; h2 = Math.imul(h2 ^ c, 2246822519) >>> 0; }
  return h1.toString(36) + h2.toString(36);
}
function pinKnownPubDates(items, known) {
  let n = 0;
  for (const it of items) {
    const was = known[newsLinkKey(it.link)];
    if (!was) continue;
    const pub = new Date(it.pubDate);
    if (!isNaN(pub) && pub - new Date(was) > 60e3) { it.pubDate = new Date(was).toUTCString(); n++; }
  }
  return n;
}
// 記録に足す（古いほうの時刻を残す）。keepDays より前の記録は消す
function rememberNews(known, pairs, now = new Date(), keepDays = 30) {
  for (const [link, pub] of pairs) { const k = newsLinkKey(link); if (!known[k] || pub < known[k]) known[k] = pub; }
  const cut = new Date(+new Date(now) - keepDays * 864e5).toISOString();
  for (const k of Object.keys(known)) if (known[k] < cut) delete known[k];
  return known;
}
// 前の回までに別の火事（別の id）に使った記事を、今回の火事から外す。外したら記事が残らない火事は捨てる。
// 続報の記事だけが検索結果に残った回に、その記事の公開日で同じ火事を別の日の火事として作っていた（2026-11-19 墨田区向島・11-20 山形市印役町。
// ops/metrics.py の「同じ記事が別の日の火事になっている」）。prev は news.json の火事、fresh は今回の extractFireNewsJP の結果。外した記事の数を返す。
// attached（link のキー → 火事の id）は attachFollowups が前の火事に添えた記事。媒体は3つまでしか残らないので、prev だけではわからない分をこれで補う（2026-12-27）
function dropReattributed(fresh, prev, attached = {}) {
  const owner = new Map();
  for (const x of prev) for (const s of x.sources || []) {
    const k = newsLinkKey(s.link); if (!owner.has(k)) owner.set(k, new Set()); owner.get(k).add(x.id);
  }
  for (const [k, id] of Object.entries(attached)) { if (!owner.has(k)) owner.set(k, new Set()); owner.get(k).add(id); }
  let n = 0;
  for (let i = fresh.length - 1; i >= 0; i--) {
    const x = fresh[i], ms = x.members || x.sources;
    const own = m => owner.get(newsLinkKey(m.link));
    const keep = ms.filter(m => { const o = own(m); return !o || o.has(x.id); });
    if (keep.length === ms.length) continue;
    n += ms.length - keep.length;
    if (!keep.length) { fresh.splice(i, 1); continue; }
    if (!x.members) { x.sources = keep; continue; }
    // 外した記事の時刻・町名・「死亡」などを残さないよう、残った記事から作り直す（2026-11-27。PR #49 の検証役の指摘）
    const oldId = x.id, oldKey = x.key, same = keep.some(m => (own(m) || new Set()).has(oldId)), town = x.town, chome = x.chome;
    x.members = keep; summarizeIncident(x, true);
    // 残った記事が前の回のこの火事のものなら、前の火事の更新として id（と町名）を変えない（変えると同じ火事が別の id で二重になる）
    // key も前の回のまま戻す（戻さないと次の回に前の id の key と合わず、新しい id が付いてしまう。2026-12-07・PR #109 の検証役の指摘）
    if (same) { x.id = oldId; x.key = oldKey; x.town = town; x.chome = chome; x.confidence = x.sources.length >= 2 || x.town ? 'high' : 'low'; }
  }
  return n;
}
// 報道の続報（身元判明・原因など）を、前の回の火事に添える（2026-12-13・E034・backlog 6.0）。
// 1回の取り込みの中では、同じ市区町村・同じ町名・建物が食い違わない・最初の記事から72時間以内の記事を1つの火事にまとめている。
// ところが前の火事の記事が検索結果から落ちた回に続報だけが来ると、続報の公開日で新しい火事（新しい id・新しいページ）になっていた
// （長崎市城山町の住宅が 12/7・8 に2件など。ops/metrics.py の「続報を別の火事にした疑い」）。同じ決め方を前の回の火事にも当てる。
// 添えるのは、今回新しい id になった町名つきの火事で、次のどちらか（reason）のもの（2026-12-27・E045 で②を足した）。
//   ① word：記事がすべて続報の見出し（前の火事の最初の時刻から72時間未満）
//   ② day：記事がすべて前の火事の最初の時刻から24時間未満で、「速報」など新しい火事らしい見出し（FRESH_WORD）が1つもない。翌朝の記事だけが残った回に、同じ火事の別ページができていた
// 前の火事も町名つきで、丁目がわかるなら同じで、今回の取り込みに前の火事が別に出ていないとき。
// 前の火事の id・key・最初の時刻を使い、けが人・死亡の印は前の火事のものを残す。添えた数を返す。
// log（配列）を渡すと、添えた組み合わせ（前の id・場所・建物・続報の最初の時刻）を足す（SEO 担当の条件・別の火事をまとめた疑いをあとで数える）
// attached（オブジェクト）を渡すと、添えた記事（link のキー → 前の火事の id）を足す。次の回に dropReattributed へ渡すと、同じ記事が新しい id にならない
function attachFollowups(fresh, prev, log = null, attached = null) {
  const prevIds = new Set(prev.map(p => p.id)), freshIds = new Set(fresh.map(x => x.id)), taken = new Set();
  const sameBuilding = (a, b) => a === b || a === '建物不明' || b === '建物不明';
  let n = 0;
  for (const x of fresh) {
    if (prevIds.has(x.id) || !x.town || !x.first) continue;
    // 24時間以上あいたら、記事がすべて続報の見出し（身元・原因など）のときだけ添える。「同じ町で2日後に別の住宅火災」を前の火事にまとめ、
    // 日付と死亡の印を前の火事のものにしてしまわないため（PR #129 の検証役の指摘）。members のない火事（JSON から読んだもの）は添えない
    const ms = x.members || [];
    if (!ms.length) continue;
    // 24時間は、まとめた記事の1本ずつで見る。最初の記事だけで見ると、同じ回にまとまった後ろの記事（最初から72時間まで）が、前の火事の64時間後の別の火事でも添えられてしまう（2026-12-28・PR #161 の検証役の指摘）
    const word = ms.every(m => m.followup), maxHours = word ? 72 : ms.some(m => m.fresh && !m.followup) ? 0 : 24;
    const cands = prev.filter(p => p.town && p.first && p.pref === x.pref && p.city === x.city && p.town === x.town &&
      !freshIds.has(p.id) && !taken.has(p.id) && sameBuilding(p.building, x.building) && !(p.chome && x.chome && p.chome !== x.chome) &&
      (word ? [x.first] : ms.map(m => m.pub)).every(d => Math.abs(new Date(d) - new Date(p.first)) / 36e5 < maxHours));
    if (!cands.length) continue;
    const p = cands.sort((a, b) => b.first.localeCompare(a.first))[0];
    taken.add(p.id);
    if (log) log.push({ id: p.id, pref: x.pref, city: x.city, town: x.town, building: x.building, prevFirst: p.first, first: x.first, reason: word ? 'word' : 'day', at: new Date().toISOString() });
    if (attached) for (const m of ms) attached[newsLinkKey(m.link)] = p.id;
    x.id = p.id; x.key = p.key || p.id;
    if (p.first < x.first) x.first = p.first;
    if (x.building === '建物不明') x.building = p.building;
    if (!x.chome && p.chome) x.chome = p.chome;
    x.injured = !!(x.injured || p.injured); x.dead = !!(x.dead || p.dead); x.sensitive = !!(x.sensitive || p.sensitive);
    x.confidence = 'high';
    n++;
  }
  return n;
}
// 報道の検索をまとめて取る（2026-12-14・E035）。失敗した検索（Google ニュースの HTTP 503 など）は、
// 全部を回ったあとで少しあけて1回だけやり直す。半分を超えて失敗した回は、やり直さない（止められているときに重ねて送らない）
async function fetchQueries(queries, fetchOne, { sleep = ms => new Promise(r => setTimeout(r, ms)), gapMs = 400, retryWaitMs = 5000 } = {}) {
  const perQuery = queries.map(q => ({ q, n: 0, added: 0 }));
  const items = []; const seen = new Set();
  const take = (row, got) => { row.n = got.length; for (const it of got) if (!seen.has(it.link)) { seen.add(it.link); items.push(it); row.added++; } };
  const errOf = e => String((e && e.message) || e).slice(0, 40);
  for (const row of perQuery) {
    try { take(row, await fetchOne(row.q)); } catch (e) { row.err = errOf(e); }
    await sleep(gapMs);
  }
  const first = perQuery.filter(r => r.err);
  let retried = 0;
  if (first.length && first.length <= queries.length / 2) {
    await sleep(retryWaitMs);
    for (const row of first) {
      retried++; row.retried = true;
      try { take(row, await fetchOne(row.q)); delete row.err; } catch (e) { row.err = errOf(e); }
      await sleep(gapMs * 2);
    }
  }
  return { items, perQuery, failed: perQuery.filter(r => r.err).length, failedFirst: first.length, retried };
}
// 報道の検索が半分を超えて失敗した回（Google ニュースの HTTP 503 など。前回のデータのまま公開を続ける回）が、直近で何回続いているか（2026-12-16）。
// runs は data/raw/news_queries.json の runs（古い順）。total は1回の検索の本数。3回続いたら verify.js の M5 で知らせる
function newsFailStreak(runs, total) {
  let n = 0;
  for (let i = (runs || []).length - 1; i >= 0; i--) { if ((runs[i].failed || 0) > total / 2) n++; else break; }
  return n;
}
if (typeof module !== 'undefined') module.exports = { buildGeo, extractFireNewsJP, parseRSS, newsLinkKey, pinKnownPubDates, rememberNews, dropReattributed, assignNewsIds, attachFollowups, fetchQueries, newsFailStreak };
