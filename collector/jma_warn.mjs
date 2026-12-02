// 気象庁の注意報・警報から、火事に関わるもの（乾燥・強風・暴風・暴風雪）を市区町村ごとに取り出す
// 火事のページの「今日の火事に関わる気象」欄に使う（site/build.py が data/risk.js を書く）。2026-12-02 運営者の依頼
//   出力：data/raw/jma_warn.json  { fetchedAt, reportAt, areas: { "1310100": ["乾燥注意報", ...] } }（該当なしの地域は書かない）
//   取得元：https://www.jma.go.jp/bosai/ の公開 JSON（気象庁のサイトの表示にも使われているもの）
//   失敗しても生成は止めない（前の回のファイルが残っていればそれを使い、古すぎれば build.py が欄を出さない）
import fs from 'node:fs';

const BASE = 'https://www.jma.go.jp/bosai';
// 気象庁の注意報・警報のコード（火事に関わるものだけ）。数字の小さいほうから並べる
export const FIRE_WARN = { '02': '暴風雪警報', '05': '暴風警報', '13': '風雪注意報', '15': '強風注意報', '21': '乾燥注意報' };
const OFF = new Set(['解除', '発表警報・注意報はなし']);

// 1つの府県予報区の JSON から、市区町村（class20）ごとに今出ている火事に関わる注意報・警報を取り出す
export function parseWarnings(j) {
  const out = {};
  const types = (j && j.areaTypes) || [];
  const t20 = types[1] || { areas: [] };   // [0] は一次細分区域、[1] が市区町村
  for (const a of t20.areas || []) {
    const names = [];
    for (const w of a.warnings || []) {
      if (!w || !FIRE_WARN[w.code] || OFF.has(w.status)) continue;
      if (!names.includes(FIRE_WARN[w.code])) names.push(FIRE_WARN[w.code]);
    }
    if (names.length) out[String(a.code)] = names.sort((x, y) => Object.values(FIRE_WARN).indexOf(x) - Object.values(FIRE_WARN).indexOf(y));
  }
  return out;
}

async function getJSON(url) {
  const r = await fetch(url, { headers: { 'User-Agent': 'kajisoku.jp (contact@kajisoku.jp)' }, signal: AbortSignal.timeout(15000) });
  if (!r.ok) throw new Error(url + ' HTTP ' + r.status);
  return r.json();
}

async function main() {
  const out = new URL('../data/raw/jma_warn.json', import.meta.url);
  const area = await getJSON(BASE + '/common/const/area.json');
  const offices = Object.keys(area.offices || {});
  const areas = {}; let ok = 0, ng = 0, reportAt = '';
  // 6本ずつ並べて取る（全部で約58ファイル）
  for (let i = 0; i < offices.length; i += 6) {
    await Promise.all(offices.slice(i, i + 6).map(async o => {
      try {
        const j = await getJSON(`${BASE}/warning/data/warning/${o}.json`);
        Object.assign(areas, parseWarnings(j)); ok++;
        if (j.reportDatetime && j.reportDatetime > reportAt) reportAt = j.reportDatetime;
      } catch (e) { ng++; console.log('気象庁の注意報・警報を読めませんでした:', o, e.message); }
    }));
  }
  if (!ok) throw new Error('気象庁の注意報・警報を1つも読めませんでした');
  // 区域の名前（政令市の区が区域にないとき、build.py が親の市を名前で探すのに使う）。出ている区域の分だけ
  const names = {};
  for (const c of Object.keys(areas)) { const a = (area.class20s || {})[c]; if (a && a.name) names[c] = a.name; }
  fs.writeFileSync(out, JSON.stringify({ fetchedAt: new Date().toISOString(), reportAt, offices: ok, failed: ng, areas, names }) + '\n');
  console.log(`気象庁の注意報・警報：${ok}区域を読み、火事に関わるものが出ている市区町村 ${Object.keys(areas).length}（読めなかった ${ng}）`);
}

if (import.meta.url === `file://${process.argv[1]}`) main().catch(e => { console.log('::warning::' + e.message); process.exit(0); });
