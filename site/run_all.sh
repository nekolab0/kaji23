#!/bin/sh
# 生成 → OGP画像 → 検査 → 検査結果を「データの出典」ページに反映 → 再検査
# ONE_PASS=1（daily の公開）：生成と検査を1回ずつにする。検査（verify.js）は1回約24分かかり、2回だと新しい火事のページが
# 公開されるまで約50分かかっていた（改修 B の PR5・2026-12-07）。「データの出典」ページの検査結果は前の回の分
# （verify/report.json は毎回コミットされる）になる。PR の check は今までどおり2回（前の回の記録を引き継いだ生成も確かめる）
set -e
cd "$(dirname "$0")"
python3 build.py
node og.js
node weekly_social.js   # 週のまとめの SNS 用画像（ops/social/weekly/。まだないときだけ作る）
if [ "$ONE_PASS" != 1 ]; then
  node verify.js || true
  python3 build.py
fi
node verify.js
python3 check_social.py   # X 以外の SNS への投稿キューが文のきまりを守っているか（docs/growth.md）
node jukeiki_test.mjs   # 読み物 g-jukeiki の交換時期の道具の計算（月が分からないとき・年をまたいだ日付。2026-12-06〜）
