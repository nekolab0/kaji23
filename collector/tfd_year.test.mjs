import fs from 'node:fs';
import { canCollect, siteYear } from './tfd_year.mjs';
let bad = 0; const ok = (n, c) => { console.log((c ? 'PASS  ' : 'FAIL  ') + n); if (!c) bad++; };
const src = 'X = 1\nTHIS_YEAR = 2026\nY = THIS_YEAR\n';
ok('同じ年なら取り直す（日本時間 12/31 23:59）', canCollect(src, new Date('2026-12-31T14:59:00Z')));
ok('日本時間で年が変わったら取り直さない', !canCollect(src, new Date('2026-12-31T15:00:00Z')));
ok('サイトの年を切り替えたら、また取り直す', canCollect(src.replace('2026', '2027'), new Date('2027-01-02T00:00:00Z')));
let threw = false; try { siteYear('THIS_YEAR = calc()'); } catch (e) { threw = true; }
ok('年が読めないときは、黙って飛ばさず失敗にする', threw);
ok('今の site/build.py の年が読める', siteYear(fs.readFileSync(new URL('../site/build.py', import.meta.url), 'utf8')) >= 2026);
process.exit(bad ? 1 : 0);
