// 調査用（このブランチだけ）: 同じ町名の火事が21日以内に続く組について、前後の報道の見出しを見て、続報を別の火事にしていないかを確かめる
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url);
const { parseRSS, newsLinkKey } = require('./news_jp.js');
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const L = JSON.parse(fs.readFileSync(path.join(root, 'data/raw/news.json'), 'utf8')).incidents.filter(x => x.town);
const g = {};
for (const x of L) (g[[x.pref, x.city, x.town].join('|')] ||= []).push(x);
const own = new Map(); for (const x of L) for (const s of x.sources) own.set(newsLinkKey(s.link), x.id);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const out = [];
for (const [k, v] of Object.entries(g)) {
  v.sort((a, b) => a.first.localeCompare(b.first));
  if (!v.some((x, i) => i && (new Date(x.first) - new Date(v[i - 1].first)) < 21 * 864e5)) continue;
  const [, city, town] = k.split('|');
  const c = city.replace(/^(.+市).+区$/, '$1');
  const row = { k, fires: v.map(x => [x.id, x.first.slice(5, 16), x.building, x.dead]), items: [] };
  try {
    const r = await fetch('https://news.google.com/rss/search?q=' + encodeURIComponent(`(火事 OR 火災 OR 全焼) ${c} ${town} when:30d`) + '&hl=ja&gl=JP&ceid=JP:ja', { headers: { 'User-Agent': 'kaji23-news/1.0 (+https://github.com/nekolab0/kaji23)' } });
    if (!r.ok) row.err = r.status;
    else row.items = parseRSS(await r.text()).filter(i => i.title.includes(town)).map(i => ({ p: new Date(i.pubDate).toISOString().slice(5, 16), t: i.title.slice(0, 90), id: own.get(newsLinkKey(i.link)) })).sort((a, b) => a.p.localeCompare(b.p));
  } catch (e) { row.err = String(e.message).slice(0, 40); }
  out.push(row); await sleep(500);
}
fs.mkdirSync(path.join(root, 'verify'), { recursive: true });
fs.writeFileSync(path.join(root, 'verify', 'probe_news.json'), JSON.stringify(out, null, 1));
console.log(out.length);
