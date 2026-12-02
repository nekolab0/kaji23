// 気象庁の注意報・警報の読み取りのテスト（中身は検査用に作った架空のもの）
import assert from 'node:assert/strict';
import { parseWarnings } from './jma_warn.mjs';

const j = { reportDatetime: '2026-12-02T10:00:00+09:00', areaTypes: [
  { areas: [{ code: '130010', warnings: [{ code: '21', status: '継続' }] }] },
  { areas: [
    { code: '1310100', warnings: [{ code: '21', status: '継続' }, { code: '15', status: '発表' }, { code: '14', status: '発表' }] },
    { code: '1310200', warnings: [{ code: '21', status: '解除' }] },
    { code: '1310300', warnings: [{ status: '発表警報・注意報はなし' }] },
    { code: '1310400', warnings: [{ code: '05', status: '発表' }, { code: '15', status: '解除' }] },
  ] },
] };
assert.deepEqual(parseWarnings(j), { 1310100: ['強風注意報', '乾燥注意報'], 1310400: ['暴風警報'] });
assert.deepEqual(parseWarnings({}), {});
assert.deepEqual(parseWarnings({ areaTypes: [{ areas: [] }] }), {});
console.log('jma_warn: ok');
