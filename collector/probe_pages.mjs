// 調査用: 指定したページを読み、本文の行（火災・日付を含むもの）とリンクを控える（読み取り方を作るための下調べ）
// 入力: verify/probe_pages_in.json（URLの配列）、出力: verify/probe_pages.json
import fs from 'node:fs';
import { htmlText, robotsAllows, parseSource } from '../worker/src/official.js';
import { decode } from './fetchutil.mjs';
const UA = 'kaji23-bot/1.0 (+https://kajisoku.jp/about.html; fire dispatch info by town)';
const urls = JSON.parse(fs.readFileSync(new URL('../verify/probe_pages_in.json', import.meta.url), 'utf8'));
const out = [];
const sleep = ms => new Promise(r => setTimeout(r, ms));
for (const it of urls) {
  const u = typeof it === 'string' ? it : it.url;
  const src = typeof it === 'string' ? { id: 'p', name: 'p', url: u, pref: '', type: 'sentence' } : { ...it, name: it.id };
  const o = { url: u };
  try {
    const origin = new URL(u).origin;
    let rb = ''; try { const r = await fetch(origin + '/robots.txt', { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(15000) }); rb = r.ok ? await r.text() : ''; } catch (e) {}
    if (!robotsAllows(rb, u)) { o.status = 'robots'; out.push(o); continue; }
    const r = await fetch(u, { headers: { 'User-Agent': UA, 'Accept-Language': 'ja' }, redirect: 'follow', signal: AbortSignal.timeout(25000) });
    o.status = r.status; o.final = r.url;
    const html = decode(await r.arrayBuffer(), r.headers.get('content-type'));
    o.size = html.length;
    const lines = htmlText(html);
    o.lines = lines.filter(l => /火災|火事|出動|鎮火|\d{1,2}[月/]\d{1,2}|\d{1,2}[時:]\d{2}/.test(l)).slice(0, 60).map(l => l.slice(0, 160));
    o.links = [...html.matchAll(/<a\s[^>]*href=["']([^"'#]+)["'][^>]*>([\s\S]*?)<\/a>/gi)].map(m => [m[1], m[2].replace(/<[^>]+>/g, '').trim().slice(0, 50)])
      .filter(([h, t]) => /火災|出動|災害|速報|info|saigai|kasai|fire|list/i.test(h + t)).slice(0, 40);
    o.tables = (html.match(/<table[\s\S]*?<\/table>/gi) || []).slice(0, 2).map(t => t.replace(/\s+/g, ' ').slice(0, 1500)); o.head = html.replace(/\s+/g, ' ').slice(0, 3000);
    try { const ps = parseSource(html, src, new Date(), { hours: 24 * 31 }); o.parsed = ps.length; o.sample = ps.slice(0, 8); } catch (e) { o.parsed = 'err'; }
  } catch (e) { o.status = 'error ' + String(e.message).slice(0, 60); }
  out.push(o); await sleep(1500);
}
fs.writeFileSync(new URL('../verify/probe_pages.json', import.meta.url), JSON.stringify(out, null, 1));
console.log(out.map(o => `${o.status} ${o.url} lines=${(o.lines || []).length}`).join('\n'));
