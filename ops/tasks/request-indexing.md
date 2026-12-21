# インデックス登録のリクエストの記録

`docs/seo-search-plan.md` T2。Search Console の URL 検査から出したページを、1行1件で書く（日付・URL・出した人）。2週間後に `seo/gsc/api/inspection.csv` で登録されたかを見る。

| 日付 | URL | 出した人 | 2週間後の結果 |
|---|---|---|---|
| 2026-11-11 | トップ以外の9ページ（記録なし） | 運営者 | 11/29 時点でどれも未登録 |
| 2026-12-16〜12-19（推定・**未確認**） | 都道府県 13・23区 5・市区町村 7・g-cause（`inspection.csv` の読まれた時刻からの推定。誰がどれを出したかは記録なし） | 不明 | 12/21 時点で登録 28件。文京・千代田・中央・宮崎県は「クロール済み - 未登録」 |

## 次に出す10件（2026-12-21 の週次・上から順）
どれも 12/21 の検査で「検出 - 未登録」か「Google が URL を知らない」。

1. https://kajisoku.jp/map.html
2. https://kajisoku.jp/g-taika-itoigawa.html
3. https://kajisoku.jp/g-119.html
4. https://kajisoku.jp/g-siren.html
5. https://kajisoku.jp/g-kajidoko.html
6. https://kajisoku.jp/g-jukeiki.html
7. https://kajisoku.jp/g-stats.html
8. https://kajisoku.jp/p-東京都.html
9. https://kajisoku.jp/p-北海道.html
10. https://kajisoku.jp/c-北海道-札幌市.html
