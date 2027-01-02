// 東京消防庁の件数を取り直してよいか（日本時間の年と、サイトの「今年」= site/build.py の THIS_YEAR が同じか）
// 年が変わった直後は、①「令和9年」の行がまだない署が多く、収集が「件数不足」で失敗して公開まで止まる
// ②そろったあとは、新しい年の件数を「2026年の火災」として出してしまう。サイトの年を切り替えるまでは取り直さず、
// 前の年の最後の記録のまま公開を続ける（2027-01-02）
// 使い方: node collector/tfd_year.mjs … 取り直してよければ ok、だめなら skip と出す（理由は標準エラーに出す）
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';

export const jstYear = now => new Date(now.getTime() + 9 * 3600e3).getUTCFullYear();
export function siteYear(src) {
  const m = src.match(/^THIS_YEAR = (20\d\d)\s*(?:#.*)?$/m);
  if (!m) throw new Error('site/build.py の THIS_YEAR が読めない');   // 黙って止めない。書き方を変えたらここも直す
  return +m[1];
}
export const canCollect = (src, now) => siteYear(src) === jstYear(now);

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const src = fs.readFileSync(new URL('../site/build.py', import.meta.url), 'utf8'), now = new Date();
  const ok = canCollect(src, now);
  if (!ok) console.error(`サイトの年は${siteYear(src)}年、今は${jstYear(now)}年。東京消防庁の件数は取り直さない`);
  console.log(ok ? 'ok' : 'skip');
}
