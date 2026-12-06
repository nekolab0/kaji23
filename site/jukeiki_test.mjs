// g-jukeiki の「交換の目安を調べる」道具の計算（jkCalc）を、生成した dist/g-jukeiki.html から取り出して確かめる。
// 2026-12-06：月が分からないときに6月として数えていたため、1〜5月に今年の年を選ぶと「まだ来ていない年月です」と出ていた（E025 の検証役の指摘）。
// その型の失敗を、年をまたいだ日付でも止める。run_all.sh から生成のあとに動く。
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const html = readFileSync(fileURLToPath(new URL('../dist/g-jukeiki.html', import.meta.url)), 'utf8');
const m = html.match(/\/\*jk-calc\*\/([\s\S]*?)\/\*jk-end\*\//);
if (!m) { console.error('jukeiki_test: dist/g-jukeiki.html に jkCalc が見つかりません'); process.exit(1); }
const jkCalc = new Function(m[1] + '; return jkCalc;')();

let fail = 0;
const t = (name, got, cls, re) => {
  const ok = got[0] === cls && re.test(got[1]);
  if (!ok) { fail++; console.error(`NG ${name}: [${got[0]}] ${got[1]}`); }
};
const at = (y, mo, d = 15) => new Date(y, mo - 1, d, 12);
const NOT_YET = /まだ来ていない/;

// 月が分からない・今年の年：どの月に調べても「まだ来ていない」にならない（1〜12月）
for (let mo = 1; mo <= 12; mo++) {
  const r = jkCalc('2027', '', at(2027, mo));
  t(`2027年・月不明・2027-${mo}`, r, 'ok', /1年未満.*2037年ごろ/);
  if (NOT_YET.test(r[1])) fail++;
}
// 月が分かる・今年のこれからの月は「まだ来ていない」
t('2027年3月・2027-01', jkCalc('2027', '3', at(2027, 1)), '', NOT_YET);
// 去年・月不明（1月に調べる）
t('2026年・月不明・2027-01', jkCalc('2026', '', at(2027, 1)), 'ok', /1年未満.*2036年ごろ/);
// これまでの結果（2026-12-03 に手で確かめたもの）が変わらない
t('2026年1月・2026-12', jkCalc('2026', '1', at(2026, 12)), 'ok', /1年未満.*2036年1月ごろ/);
t('2018年6月・2026-12', jkCalc('2018', '6', at(2026, 12)), 'soon', /約8年.*2028年6月ごろ（あと約1年）/);
t('2016年12月・2026-12', jkCalc('2016', '12', at(2026, 12)), 'over', /2026年12月ごろ）になりました/);
t('2010年・月不明・2026-12', jkCalc('2010', '', at(2026, 12)), 'over', /2020年ごろ）を過ぎています/);
t('old', jkCalc('old', '', at(2026, 12)), 'over', /25年以上/);
t('年なし', jkCalc('', '', at(2026, 12)), '', /製造年を選んで/);

if (fail) { console.error(`jukeiki_test: ${fail}件 不合格`); process.exit(1); }
console.log('jukeiki_test: 合格');
