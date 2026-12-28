# SEO担当の参照知識（2026-11-06 時点）

外部の一次情報（主に Google Search Central）から、火事速に関係するものだけを集めた。
**確認日を書いてあるので、3か月以上たった項目は出典を開き直してから使う。** 新しく確かめたことは日付つきで追記する。

---

## 1. 火事速にとって最大のリスク：大量の町ページとスパムポリシー
確認日 2026-11-06｜出典：[Spam policies for Google Web Search](https://developers.google.com/search/docs/essentials/spam-policies)

- **ドアウェイ**：似た検索語で上位に出すためだけに作られたページ。例として「特定の地域や都市を狙ったページを多数作り、1か所に誘導する」ことが挙げられている。分かりやすい階層ではなく、検索結果に近い似たページを大量に作ることも該当
- **大量生成コンテンツ（scaled content abuse）**：検索順位を操作する目的で多数のページを作ること。**作り方（人手・AI・自動）は問わない**。フィードやデータを変換して、利用者にとって価値の薄いページを大量に作ることも例に入っている
- **キーワードの詰め込み**：狙っている都市名・地域名を並べただけの文章ブロックも例に入っている

**火事速での読み替え**
- 町ページは「その町の火事の記録・報告・口コミ」という固有の中身があるから成り立つ。中身のない町は固定ページにしない（今の `STATIC_TOWNS` の方針）を守る
- 「近くの町」「同じ市のほかの町」のリンク集は、閲覧の導線として妥当な量（今は最大30件）にとどめ、町名を並べるだけの文章は書かない
- 都道府県 → 市区町村 → 町 の階層がはっきりしていることは、ドアウェイと区別される条件そのもの。パンくずと階層リンクを崩さない

## 2. 生成AI検索（AI Overviews・AI Mode）への対応
確認日 2026-11-06｜出典：[Google's Guide to Optimizing for Generative AI Features](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)（2026-07-10 更新）

- Google の立場は「AI向けの特別なSEOはない。通常のSEOと同じ」。AI Overviews・AI Mode も通常の順位付け・品質の仕組みを使う
- やること：独自の一次情報、見出しで整理された構成、インデックスされてスニペット表示が可能な状態、重複を減らす
- **やらなくてよいこと**：llms.txt などのAI専用ファイル（Google検索は使わない）、AI向けに文章を細切れにする、AI向けの書き直し、構造化データへの過度な期待
- AIの回答を操作する目的でページを量産するのは、大量生成コンテンツのポリシー違反になると明記されている

**クリックへの影響（日本）**
出典：[Web担当者Forum（Ahrefs調査）](https://webtan.impress.co.jp/n/2026/07/29/53036)
- 情報を調べる系のキーワードで、日本の検索1位のクリック率は、AI Overviews がなかった場合の予測 24.1% に対して実測 9.0%（2026年6月）
- **火事速への示唆**：「火事 調べ方」のような調べ方型はAIの回答で完結されやすい。一方「○○町 火事 今日」のような、いまの事実を確かめる検索は、リアルタイムの一次情報を持つページに分がある。投資の優先度は「いま型」＞「調べ方型」

**Search Console の生成AIレポート**
出典：[PPC Land](https://ppc.land/google-finally-gives-search-console-its-own-generative-ai-visibility-reports/)、[Google Search Central Blog 2026-06](https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports)
- 2026-06-03 発表。AI機能内での表示回数をページ・国・デバイス・日付で見られる。クリック数は含まれない
- 一部のサイトから順次提供。火事速の Search Console に表示されているか、データを受け取るたびに確認する

## 3. 速報性（freshness）
確認日 2026-11-06｜出典：[A guide to Google Search ranking systems](https://developers.google.com/search/docs/appearance/ranking-systems-guide)

- Google には「新しさが求められる検索」で新しい情報を優先する仕組みがあり、例として地震直後のニュースが挙げられている。「○○ 火事」は典型的にこれに当たる
- 災害時には公的機関の情報を出す「SOS アラート」の仕組みもある（大規模な災害が対象）
- **原本を優先する仕組み**：引用しているだけのページより、元の情報（独自の報道など）を出したページを上に出す。報道を要約するだけでは勝てない。消防本部の出動情報・近所の報告という一次情報が火事速の武器
- **同じサイトからは上位に原則2件まで**。町ページと火事のページが同じ検索で競合しても、両方が大量に並ぶことはない

## 4. クロールとインデックス
確認日 2026-11-06

**サイトマップ**｜出典：[Build and submit a sitemap](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap)
- `lastmod` は、実際の更新日と一貫して一致している場合だけ使われる。中身・構造化データ・リンクの意味のある変更の日にする
- `priority` と `changefreq` は Google が無視する
- 1ファイル5万URL・50MBまで。超えたらサイトマップ索引で分ける（火事速は4万件ずつで対応済み）
- **今の火事速の課題**：`build.py` は全URLの `lastmod` を生成日（毎回の今日）にしている。これは「実際の更新日と一致」しないため、Google に信用されず無視される可能性が高い。各ページの最新の火事の日付を `lastmod` にするのが正しい

**クロールの予算**｜出典：[Crawl budget management](https://developers.google.com/crawling/docs/crawl-budget)
- 気にすべき目安：1万ページ以上で毎日内容が変わるサイト、または Search Console に「検出 - インデックス未登録」が多いサイト。**火事速は全国版で該当しうる**
- 価値の低いURL（並べ替え・絞り込みの別URL）は robots.txt で止める。noindex では Google は取りに来続ける
- 削除したページは 404 か 410 を返す。ソフト404（中身がないのに200を返す）は直す
- サーバーの応答を速くする、304（変更なし）に対応する

**IndexNow**
出典：[blckalpaca（IndexNow FAQ を引用）](https://blckalpaca.at/en/knowledge-base/seo-geo/technical-seo/indexnow-35-billion-urls-daily-without-google)
- Bing・Yandex・Naver などが対応。**Google は対応していない**。火事速は IndexNow を送っているが、Google への速報には効かない。Google にはサイトマップの正確な `lastmod` と、内部リンク（トップ・市区町村ページから新しい火事への導線）で伝える

## 5. Google Discover
確認日 2026-11-06

出典：[Get on Discover](https://developers.google.com/search/docs/appearance/google-discover)
- 特別なタグは不要。インデックスされていてポリシーを守っていれば対象
- 画像は幅1200px以上、16:9推奨、`max-image-preview:large` を設定。ロゴや文字だらけの画像は避ける
- 誇張・釣りの見出し、好奇心や不安をあおる表現は避ける。**火事の話題は特に「不安をあおる」表現に注意**（例：「【衝撃】」のような言い回しは使わない）

出典：[Priority Pixels（2026年2月 Discover コアアップデート）](https://prioritypixels.co.uk/insights/googles-february-2026-discover-core-update-and-what-to-expect/)
- 2026-02-05 開始。まず米国英語から、全言語に広げる予定
- 利用者の国のサイトの地域情報を増やす、釣り見出しを減らす、専門性のあるサイトの詳しく独自でタイムリーな内容を増やす。専門性はサイト全体ではなく**話題ごと**に判断される
- 火事速は「火事」という1つの話題に特化しているので、話題ごとの専門性の判断では有利になりうる

## 6. 2026年のアップデート
確認日 2026-11-06｜出典：[Search Engine Land](https://searchengineland.com/google-may-2026-core-update-rolling-out-now-478430)
- 2026年2月 Discover コアアップデート、3月 コアアップデートとスパムアップデート、5月 コアアップデート
- 順位が大きく動いたときは、まず [Google 検索ステータス ダッシュボード](https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history) でアップデート期間と重なるか確かめる
- 2026年4月に「戻るボタンの乗っ取り（ブラウザ履歴の操作）」が新しいスパムポリシーに入った。戻るボタンで広告ページや別ページに飛ばす仕掛けは入れない

## 7. 競合 kaji.news の観察
確認日 2026-11-06｜トップページを読んで確認
- タイトル：「火事どこ速報 | 今どこで火事？ 全国の火事・火災をリアルタイム速報」。説明文の先頭に時刻と件数（例「【11/6 11:26時点】」）を入れている
- 都道府県・市区町村・町のページがあり、URLは日本語の地名をそのまま使っている
- 長い読み物はほとんどなく、防災情報のページが1つある程度
- 広告はトップに1か所程度
- **火事速が上回れる点**：読み物（調べ方・案内ダイヤル一覧）、出典の明示、町ごとの記録の厚み、Webプッシュ通知

## 8. 一般的に知られている考え方（出典なし・判断の補助）
- 検索結果でのクリック率は、タイトルの先頭の数文字（町名・「今日」・件数）で大きく変わる。スマホでは表示幅が短いので、大事な語を前に置く
- 新しいドメインは最初、トップページだけが表示される期間がある。下層ページは内部リンクと被リンクが増えるにつれて表示が増える
- SNS（X・LINE）で共有されたページは、被リンクや指名検索（「火事速」で検索）を通じて検索にも効く

## 9. 読み物の追加を決めたときに確かめたこと（2026-11-07）
確認日 2026-11-07

**kaji.news の地図・統計・防災ページ**（各ページを読んで確認）
- `/map`：タイトル「火事マップ｜今日の火事・火災はどこ？全国の発生場所を地図で」。町丁目の代表点に置き、市区町村ごとの件数の丸と種類別の色で表示。地図は国土地理院のタイル。**24時間・7日などの期間の切り替えとヒートマップは確認できなかった**。地図の下に47都道府県のリンクと長い説明文がある
- `/ranking/`：タイトル「全国の火事・火災 統計｜多い時期・時間帯・曜日・市区町村別ランキング」。収録48,241件をもとにした月別・時刻別・曜日別の件数を**文字の一覧で**並べている（グラフはない）。集計期間は書かれていない
- `/guide/`：タイトル「火事・火災から身を守る防災ガイド｜多い時期・初期消火・119番通報」。本文は1,000〜1,500字ほどと推定。消防車・過去の大火・警報器の記事はない
- 火事速が上回れる点：期間の切り替えと近所の報告を重ねた地図、グラフと出典つきの統計、図解した読み物

**公的な統計・報告書**
- 令和7年版消防白書（[出火状況](https://www.fdma.go.jp/publication/hakusho/r7/chapter1/section1/para1/69224.html)）：令和6年の出火は37,141件・1日当たり102件。春（3〜5月）と冬（12〜2月）で全体の56.5％。月別・時間帯別の件数はこのページには載っていない
- 糸魚川大火（[新潟県 災害アーカイブ](https://www.pref.niigata.lg.jp/site/saigai-archive/itoigawa-daikibokasai.html)）：2016-12-22 10:20ごろ出火、飲食店の調理機器の火の消し忘れ。強い南風と飛び火で10か所が同時に燃え広がった。約4万㎡、全焼120・半焼5・部分焼22棟、死者0。その後、耐震性の防火水槽、建物の準耐火化、電線の地中化などを進めた。**2026-12-22 で10年**
- 酒田大火（[内閣府 災害教訓の継承に関する専門調査会報告書](https://www.bousai.go.jp/kyoiku/kyokun/kyoukunnokeishou/rep/1976_sakata_taika/index.html)）：1976-10-29 17:40ごろ出火。強風・飛び火、アーケードを炎が走った、指揮の混乱。焼損1,774戸、死者1。復興で日本で初めて「セットバック方式」を採用し、防火水槽・消火栓、無線・指揮車を整えた
- 住宅用火災警報器（[パナソニック](https://www2.panasonic.biz/jp/densetsu/ha/residential-fire-alarm/replace/)）：交換の目安は10年（日本火災報知機工業会が推奨）。設置年月の記入か、本体の製造年月で確かめる。設置の義務化は東京都が2004-10-01、ほかが2006-06-01

**検索結果の顔ぶれ**（WebSearch で確認。検索ボリュームは取れていない）
- 「消防車 種類 見分け方」「はしご車 ポンプ車 化学車 救助工作車 違い」：上位は市の消防局の子ども向けページ・車両紹介（船橋市・名古屋市・熊本市・さいたま市・岡山市など）と辞書。民間の図鑑ページは見当たらなかった
- 「住宅用火災警報器 交換時期」：上位は消防本部・市のお知らせや PDF とメーカーのページ。設置年を入れて計算する道具は見当たらなかった
- 「糸魚川大火 原因」「酒田大火」「函館大火」：上位は内閣府・県・市・日本防火協会の報告書と、Wikipedia、報道
- Google のサジェストは、作業環境のプロキシで止められ取得できなかった（2026-11-07）

## リダイレクト（サーバー側の 301 が使えないとき）
確認日 2026-11-11｜出典：[Redirects and Google Search](https://developers.google.com/search/docs/crawling-indexing/301-redirects)、[Site moves with URL changes](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes)
- 0秒の meta refresh は恒久的なリダイレクト、秒数つきは一時的なリダイレクトとして扱われる
- リダイレクトはできるだけ長く、目安として1年以上残す
- 多数の旧URLを、関係のない1つのURL（トップページなど）へ送らない。利用者が混乱し、ソフト404として扱われることがある。複数ページを1ページにまとめた場合は、そのページへ送ってよい

## 10. クロールが来ない新しいサイト（2026-11-11）
確認日 2026-11-11

**クロールの予算**｜出典：[Crawl budget management](https://developers.google.com/crawling/docs/crawl-budget)
- すべてのサイトは同じ控えめなクロール量から始まる。需要があり、サーバーが健全なら、時間をかけて上がる。応答が遅い・5xx・429 だと下がる
- クロールの需要を決めるのは「把握しているURLの量（重複や不要なURLが多いと無駄になる）」「人気（ネット上でよく参照されるURLほどよく取りに来る）」「古さ（変更を拾う頻度）」
- 「Google は一度知ったURLを忘れない」。サイトマップから外しても取りに来ることはある。完全に消したページは 404／410 を返す
- 「Google はサイトマップを定期的に読む。クロールしてほしいページはすべて入れる」。新しいサイトについての記述はない

**ページのインデックス登録レポート**｜出典：[Page indexing report](https://support.google.com/webmasters/answer/7440203)
- 「検出 - インデックス未登録」＝見つけたがまだクロールしていない。Google はクロールしたかったが、サイトに負荷がかかりすぎると見込んで先送りした、と説明している。最終クロール日は空になる
- グラフの上の絞り込みで「すべての既知のページ／送信したページすべて／送信していないページのみ／特定のサイトマップ（またはサイトマップ索引）」を選べる。**型ごとにサイトマップを分ければ、型ごとの登録率が画面で見える**

**URL検査とページレポートの食い違い**｜出典：[Indexing Insight](https://indexinginsight.substack.com/p/how-google-search-console-misreports)（個人の調査。Google の公式見解ではない）
- ページレポートで「検出 - 未登録」のURLが、URL検査では「認識されていません」になる例が多い（その調査では94％）。火事速の 11/11 の状態もこれ。不具合とみなさない

**IndexNow**｜出典：[IndexNow FAQ](https://www.indexnow.org/faq)
- 追加・更新・削除のどれでも送ってよい。1回のリクエストは1万URLまで（超えると 422 など）。どの対応エンジンに送っても全エンジンに共有される
- 対応先として載っているのは Amazon・Bing・Naver・Seznam.cz・Yandex・Yep。Google は載っていない

**日本の検索エンジンのシェア**｜出典：[総務省 令和8年版 情報通信白書 検索サービス](https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r08/html/nd217300.html)（StatCounter、2026年3月）
- スマートフォン・タブレットは Google が7割以上。パソコンは Google 47.5％・Bing 46.9％で、Bing が伸びている
- Yahoo! JAPAN は 2010年に Google の検索エンジンの採用を発表している（[INTERNET Watch](https://internet.watch.impress.co.jp/docs/news/383638.html)）。今も同じかは公式ページで確かめていない。Yahoo! 経由の検索には IndexNow は効かず、Google 向けの対策がそのまま効く前提で考える

## 11. 週次の「外を見る」で確かめたこと（2026-11-16）
確認日 2026-11-16

**2026年11月コアアップデート**｜出典：[Google 検索ステータス ダッシュボード](https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history)
- 2026-11-10（米国太平洋時間）に開始。終わりの日は、確認した時点では載っていない
- 6章の一覧のあとに出たもの：6月スパムアップデート（6/24〜）、8月スパムアップデート（8/18〜）、9月スパムアップデート（9/24〜、約2週間）
- 火事速の表示回数が減りはじめたのは 11/6 で、開始より前。重なるのは 11/10 以降の「0回」の期間だけ。関係は不明

**サイトマップが読まれないとき**｜出典：[PPC Land（Google の番組 Search Off the Record 第114回・2026-10-01 の要約）](https://ppc.land/google-may-skip-sitemaps-on-sites-it-deems-low-quality/)
- John Mueller 氏の説明：サイトマップが取得されない理由は、XML の誤りとは限らない。サーバーの負荷の見込みと、クロールの需要の2つがある。クロールの需要は「サイトの質の見え方」に左右されることが多い
- `lastmod` は、日付が信頼できそうなときだけ使う。正しくなくても罰はない。`priority`・`changefreq` は使わない
- RSS フィードは短いサイトマップとして使え、Search Console に送信できる
- 記事の見出しの「質が低いと見たサイトのサイトマップは飛ばす」は、記事を書いた側のまとめ方。Mueller 氏がそう言い切ったわけではない

**フィードと WebSub**｜出典：[Build and submit a sitemap](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap)
- RSS 2.0・Atom 1.0 のフィードをサイトマップとして送信できる。Atom・RSS を使うなら、WebSub で Google を含む検索エンジンに変更を知らせられる
- `robots.txt` のサイトマップの行は何本でも書ける。索引と個別のサイトマップを両方送ってよい（サイトマップごとの成績を Search Console で見たいときに役立つ、とある）
- サイトマップの送信は「ヒント」で、Google が読むこと・使うことは保証されない

**優先するソース（Preferred Sources）**｜出典：[ウェブ パブリッシャー向けガイド](https://developers.google.com/search/docs/appearance/preferred-sources?hl=ja)（2026-09-26 更新）
- 利用者が、トップニュースの枠で優先して見たいサイトを選べる機能。Google 検索を使える地域のすべての言語で提供
- 対象は、設定の画面（ソース設定ツール）に出るサイトだけ。ドメイン・サブドメインの単位
- サイト側は `https://www.google.com/preferences/source?q=ドメイン名` のリンクやボタンを置ける。置くことは必須ではない
- 火事速が設定の画面に出るかは未確認（登録が1ページのうちは出ない見込み）

**速報と Discover**｜出典：[Press Gazette（2026-03-18。Define Media Group の集計）](https://pressgazette.co.uk/media-audience-and-business-data/us-publishers-see-traffic-boost-for-breaking-news-from-google-discover/)
- 米国の大手・地方の報道15社で、伸びたのは速報だけ。速報への Discover からの流入は 2024年11月から168%増。調べ方・解説などの長く読まれる記事への検索流入は40%減
- 別の集計（Chartbeat）では Discover からの流入は減っていて、数字は食い違う。米国の報道機関の話で、火事速にそのまま当てはまるとは言えない

**競合 kaji.news の観察**｜トップページを1ページだけ目で確認
- 説明文に「過去の火事 50,497件」。口コミは 2,387件と表示
- 「65の自治体がオープンデータの活用事例として掲載（室蘭市・郡山市など）」と表示している。**自治体のサイトからのリンクを集めている**
- メニュー：今日の火事速報・近くの火事・火事マップ・地域別・火事統計・案内ダイヤル・防災情報。「新しく記録が始まった地域（48時間）」の枠がある
- プッシュ通知の登録、SNS の共有ボタン、アプリの案内は、トップでは見当たらなかった（火事速にはプッシュ通知と共有ボタンがある）

**新しいドメインの登録**｜出典：[dev.to の実務者の記事](https://dev.to/mrtd/how-to-get-a-new-site-indexed-by-google-in-2026-what-works-whats-a-waste-8do)（個人の経験。数字の裏づけはない）
- 効くとされるもの：Search Console の登録リクエスト、よく巡回されるページからのリンク（nofollow でも見つけるきっかけになる、という主張）、正しい `lastmod`、内部リンク
- むだとされるもの：サイトマップの ping（Google が 2023年に廃止）、Indexing API を記事に使うこと（求人・ライブ配信だけが対象）、一括登録の代行サービス

## 12. サイトの品質の見え方とクロールの需要（2026-11-18）
確認日 2026-11-18｜出典：[PPC Land（Search Off the Record 第114回の要約）](https://ppc.land/google-may-skip-sitemaps-on-sites-it-deems-low-quality/)、[Google 有用なコンテンツの更新](https://developers.google.com/search/blog/2022/08/helpful-content-update?hl=ja)

- Mueller 氏（2026-10-01）：クロールの需要は「サイトの品質の見え方」に大きく左右される。全体の品質が低いと見られたサイトは、サイトマップがしばらく無視され、品質がよくなれば戻る
- Google：有用でないコンテンツを比較的多く含むサイトは、ほかのページの順位も下がる。有用でないコンテンツを外すと、ほかのページの順位がよくなる場合がある
- **火事速での読み替え**：サイトマップから外すだけでは、Google はリンクをたどって定型文のページも見る。外したページには noindex を付け、評価の対象をサイトマップに載せたページに寄せる（E009）。noindex は読みに来たページにしか効かないので、外からの入口づくりと組み合わせる

## 13. 週次の「外を見る」で確かめたこと（2026-11-23）
確認日 2026-11-23

**Google の変更**｜出典：[Search Engine Roundtable 2026年11月の月例まとめ（2026-11-02）](https://seroundtable.com/november-2026-google-webmaster-report-42431.html)
- 9月スパムアップデートは10月に終わった。11/2 の時点では「次のコアアップデートを待っている」とある（11章の 11/10 開始と食い違わない）
- 11月コアアップデートの終わりの日は、今回は確かめられなかった（**不明**）
- Search Console の検索パフォーマンスに、国の絞り込み（複数選択）が入った。日付は記事にない
- サイトマップ・登録の決まりの変更は、見出しの範囲では見当たらなかった

**X のリンク付き投稿**｜出典：[GIGAZINE（2026-04-10。Nieman Lab の18媒体の分析の紹介）](https://gigazine.net/news/20260410-x-post-with-link-low-engagement-with-link/)
- 反応の中央値：BBC（全投稿リンク付き）71、CNN（9割リンク付き）706、unusual whales（リンク付き11%）1,767、Globe Eye News（リンクなし）8,418
- 分析の結論は「投稿の中のリンクが反応を下げている」。X は公式には認めていない。リンクを返信に置く回避策は、マスク氏が示唆した程度
- 反対の立場：[Screenhance（2026-08-31 更新）](https://screenhance.com/blog/og-image-best-practices) は「確かめられていない規則に合わせてリンクを返信に隠すべきではない」とする
- **火事速での読み替え**：PV の大半が X からなので、投稿の形（本文にリンク／返信にリンク）を交互に試して t.co の PV で比べる（backlog）

**共有画像（OG 画像）**｜出典：[Screenhance](https://screenhance.com/blog/og-image-best-practices)
- 大きいカードの目安は 1.91:1・約1200×630。600×315 未満は小さいサムネイルになる。どれも出典の記載はない
- 「クリックを何倍にする決まった方法はない」と明記。A/B で測るよう勧めている

**国内の別分野：Yahoo!防災速報の写真投稿**｜出典：[LINEヤフー（2026-03-09）](https://www.lycorp.co.jp/ja/news/release/020171/)
- 災害マップに、利用者が現地の写真を投稿できる機能。投稿できるのは災害の発生時・警戒時の、決まった期間と地域だけ。虚偽などは削除・利用制限
- 2022年1月から、X の投稿を災害マップに出している（[AppBank](https://www.appbank.net/2026/03/09/iphone-news/2946042.php)）

**海外：Citizen と PulsePoint**
- Citizen：利用者900万人・通知100億回以上（2024年10月）。有料版は月 $5.99〜$19.99。特定の地域・利用者層に絞った入口づくり（[Contrary Research（2024-10-18）](https://research.contrary.com/report/citizen)。数字の一部は取得時の要約によるもので、原文で確かめていない）
- PulsePoint：米国アルバカーキ消防が契約をやめた。10年で、通知で現場に来たと報告されたのは2件。通報者の正確な住所が出るのもプライバシーの問題とした（[KRQE / Yahoo News（2025-04-25）](https://www.yahoo.com/news/platform-become-obsolete-albuquerque-fire-224331263.html)）。**火事速での読み替え**：町の単位で出す今の決まりは正しい。機能は使われているかを数える

**kaji.news**：今回はトップページを読み込めなかった（取得の許可が下りなかった）。変化は**不明**

## 14. フィードと WebSub（2026-11-25 確認）
- Google Discover の「フォロー」（フィードを使う。2021年に Chrome で始まった）の説明は、2025-11 に Google の文書から消えた（https://www.seroundtable.com/google-discover-drops-follow-feature-40463.html ）。今の Discover の説明（最終更新 2026-03-09）にもフィード・フォローの記述はない。フィードで Discover の入口を作る、という根拠はなくなった
- サイトマップの説明（https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap ）を開き直し、「RSS・Atom のフィードはサイトマップとして送れるが、新しい URL しか入らない」「Atom・RSS なら WebSub で Google を含む検索エンジンに変更を知らせられる」が今も書かれていることを確かめた

## 15. 週次の「外を見る」で確かめたこと（2026-11-30）
- **2026-11-03 の記事**：Mueller は、ホームページしか登録されないのは「一般的な品質の問題に聞こえる」と答えた（https://seroundtable.com/google-quality-issues-home-page-indexed-42439.html ）。火事速の今の状態（登録1件）にそのまま当てはまる
- **2026-11-10 の記事**：新しいサイトは、Google のシステムが独自の価値を理解するまで時間がかかる。量より質で、インデックス登録のリクエストにこだわらなくてよい（https://www.seroundtable.com/google-new-sites-time-value-42489.html ）
- **2026-11-11 の記事**：「検出／クロール済み - 未登録」が多いのは、たいてい品質システムがサイトに納得していないしるし。サイトを小さくしても全体の品質はあまり上がらない。品質への信頼とクロールバジェットは別もの（https://www.seroundtable.com/google-crawled-discovered-currently-not-indexed-42507.html ）
- **2026-08-18〜21**：スパムアップデート。新しいポリシーはなく、大量生成コンテンツ・サイトの評判の不正使用などの既存ポリシーの適用（https://status.search.google.com/incidents/LEubPCm2octf2uMqCFKE ）
- **2026-03-20**：Google のクローラーの一覧に Google-Agent が加わった（https://developers.google.com/crawling/docs/changelog?hl=ja ）。火事速の robots.txt は `User-agent: *` で全部許可しているので、止めてはいない
- **2026-05-01**：Google 検索の「優先するソース」が日本語でも使えるようになった（https://blog.google/intl/ja-jp/products/explore-get-answers/search-preferred-sources/ ）
- **2026-02-10**：Bing Webmaster Tools に「AI パフォーマンス」（Copilot などの AI 回答での引用数・引用のもとの検索語）が公開プレビューで入った（https://blogs.bing.com/webmaster/February-2026/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview ）
- **2026-02 の Discover のコアアップデート**：地域に関係する内容を増やし、扇情的な見出しを減らす方針。英語版から順に広げる（https://www.searchenginejournal.com/google-discover-update-early-data-shows-fewer-domains-in-us/568091/ ）

**kaji.news**（トップ・町ページ・写真のページの3枚を手で見た。自動取得はしていない）：トップに火事マップ・現在地から近くの火事・今日／昨日／30日の一覧・ワンタップの体感報告・統計とランキング・「70自治体の活用事例に掲載」。町ページは大半が定型文で、固有の情報は日時・サイレン報告の集計・近隣の履歴・最寄りの消防署と距離。住民の X 投稿を埋め込むページ（「消防の発表ではない」の注記つき）に広告枠が2か所。「NEW」などの新機能の表記はなかった

## 16. llms.txt（2026-11-30 確認）
- Google は AI 検索の最適化ガイドで、llms.txt や Markdown の版は Google 検索では使わず、置いても順位に良くも悪くも影響しないと明言している（https://searchengineland.com/google-says-llms-txt-files-wont-harm-or-help-your-search-rankings-480264 ）。AI 検索のクローラーもほとんど取りに来ていないという調査が複数ある（https://www.optimizely.com/field-notes/articles/does-llms-txt-work/ ）。火事速では作らない
- 日本語の検索語はスペースで区切られないので、「8語以上」を数える正規表現 `^(?:\S+\s+){7,}\S+$` は使えない。長い検索語は文字数（`^.{15,}$`）で絞る

## 17. 週次の「外を見る」で確かめたこと（2026-12-07）
- **2026-11-10〜11-29**：11月のコアアップデートが完了。あわせて Google は **12月のコアアップデートを事前に告知**した（長く複雑な質問への関連性と、パーソナライズの改善。全地域・全言語。開始日は未定）（https://www.seroundtable.com/google-december-2026-core-update-42615.html ・ https://www.optimixed.com/article/google-completes-november-2026-core-update-previews-december-update-14b62d ）。展開中は登録・表示の数字が揺れるので、同じ時期に SEO の変更を重ねると効果を切り分けられない
- **2026-12-01**：「優先するソース」と Discover の「フォロー」が **Google の「Favorites」に統合**された（検索の AI による概要・AI モード・Discover・ニュース・トップニュース）。Google の説明では今年この機能の利用は7倍超、指定したサイトは2倍の率でクリックされる（https://techcrunch.com/2026/12/01/google-expands-its-tools-for-publishers-as-search-traffic-dries-up/ ）。2026-12-04 のドキュメント更新で、ボタンの新しい属性は `google-favorites-btn`（旧 `google-add-preferred-source-btn` も動く）、`data-label` で「source／creator」の文言を選べる（https://seroundtable.com/google-updates-favorites-button-documentation-42685.html ）。パブリッシャーの「検索プロフィール」も全世界に広がった
- **2026-12-01**：Search Console の「生成 AI 機能」のレポートに、AI による概要・AI モードからの**クリック数と CTR**、話題ごとの「クエリグループ」、AI 回答に自サイトのリンクが入った割合（AI impression share）が加わった（https://seroundtable.com/google-search-console-generative-ai-data-42650.html ）。火事速は表示がほぼ0なので、段階2に入ってから見る
- **e-Stat ビッグデータ・ポータル**（総務省）の「データ紹介」に、kaji.news（火事どこ速報）のデータが 2026-09-15 から載っている。運営者の欄は「火事どこ速報運営者」で、個人名はない。タグ「火災」はこの1件だけ。掲載の申し込みは Microsoft Forms（https://www.e-stat.go.jp/bigdataportal/dataintro/359 ・ https://www.e-stat.go.jp/bigdataportal/application ）。申し込みのページには実名・法人の条件は書かれていない（フォームの中身は未確認）。kaji.news の「70自治体の活用事例」に続く、公的サイトからのリンクの例
- **地域ニュースの伸び方**（Nieman Lab 2026-11-23。Similarweb の推計）：警察の事件ログを週ごとにまとめた記事がトップ以外で最も読まれる（Philomath News）、件数を記録し続けた・自治体の発表を載せた（Oklahoma City Free Press）、山火事の報道で前月比71%増（This Is Reno）。検索から来た読者の滞在は平均26秒、自社のニュースレターから来た読者は3分30秒超（W42ST）（https://www.niemanlab.org/2026/11/newsletters-obits-and-the-worlds-longest-yard-sale-how-some-local-news-sites-saw-their-traffic-spike/ ）
- **Patch** の「PatchAM」は、郵便番号を入れると地域ごとの AI ニュースレターが届く。購読者1人から生成を始め、2026-03 時点で 14,000 地域・購読者約100万。課題は「別の Springfield」のような地名の取り違え（https://www.cjr.org/feature/hyperlocal-ai-patch-newsletter-million-subscribers.php ）
- **防災アプリ**：LA・PITA の「ソナエリスト for Life」（2026-11-25）は、地震・津波の警報で家族の安否確認が自動で始まり、備蓄の期限を通知する（https://www.bcnretail.com/news/detail/20261130_682191.html ）。BI Japan のコラム（2026-09-01）は、深夜の緊急地震速報のとき、X の検索より地域の LINE オープンチャット（約700人）のほうが早く反応が得られたと書く。LINE ヤフーによると地域のオープンチャットは数万以上（https://www.businessinsider.jp/article/2609-reiwa-bosai-newsletter/ ）
- PulsePoint の「What's New」は 2025-06 から更新がなく、新しい機能は確かめられなかった（https://www.pulsepoint.org/whats-new ）

**kaji.news**：今週はページを開かず、検索結果（上の e-Stat）だけで確かめた。

## 18. 週次の「外を見る」で確かめたこと（2026-12-14）
- **12月のコアアップデートは、12/11 の時点でまだ始まっていない**（11/24 に予告。Google の広報は「日付はまだない」「すぐではない」）。12/12〜12/14 の状態は**不明**。始まったら `docs/autopilot.md` 4章の「展開中の判定」に従う（https://www.searchenginejournal.com/google-december-2026-core-update/ ・ https://www.seroundtable.com/google-december-2026-core-update-preannounced-42615.html ）
- **2026-12-08 08:29 UTC に12月のスパムアップデートが始まった**（今年5回目・全言語。ダッシュボードは「最大1週間」、LinkedIn は「最大2週間」。対象のスパムの種類は非公開。1日で終わったという追記もあるが、公式の完了表示は確かめていない）。火事速の登録・表示の数字（12/8 以降）を読むときは、この期間を頭に入れる（https://seroundtable.com/google-december-2026-spam-update-42709.html ・ https://ppc.land/googles-december-spam-update-one-week-on-its-dashboard-two-on-linkedin/ ）
- **2026-12-17 から英国 CMA の規則**（ランキングの大きな変化を事前に知らせる）が適用される。今後のコアアップデートは事前の告知が増える見込み（同上の ppc.land）
- **12月の Google まとめ**（12/2）：11月のコアアップデートは完了。Search Console の生成 AI レポートにクリック、Search Analytics API にフィルタが増えた。11/9〜11/11 は Search Console のデータに不具合があった（火事速の表示0回が続いた時期と重なる）（https://seroundtable.com/december-2026-google-webmaster-report-42657.html ）
- **Discover のコアアップデート（2026-02-05）**：自国のサイトの「地域性の高い中身」を多く出し、センセーショナルな中身・クリックベイトを減らす。まず米国の英語から。火事速の火事のページ（町名・時刻・出典つき、煽らない文）は向きが合う。Discover に出る条件（大きい画像など）は backlog の行（https://developers.google.com/search/blog/2026/02/discover-core-update ）
- **Watch Duty**：自治体・消防の指揮システム（Tablet Command。1,500機関）から、確認済みの出動情報を Watch Duty の運営へ直接送れる連携（2026-02-19 発表・春から。機関が自分で有効にする）。Watch Duty は年間1,600万人超が使う（https://www.watchduty.org/blog/watch-duty-tablet-command-public-safety-information-emergencies ）。2026-06 には洪水の追跡（河川の水位計ごとのしきい値通知。無料は1か所）を足し、山火事の外へ広げた（https://www.androidauthority.com/watch-duty-flood-tracking-support-3676226/ ）
- **Yahoo!天気（2026-06-10）**：地震・津波の情報をアプリ内の地図にし、**現在地と「実家など登録した地点」を同じ地図に出す**（https://www.lycorp.co.jp/ja/news/release/020487/ ）。火事速の E029（家族の町も通知できます）と同じ向き
- **Threads のコミュニティ（2026-12-01 拡充）**：誰でも話題をコミュニティの候補に申請でき、For You・検索に出るようになった。2025-09 の開始からコミュニティは5倍超（https://socialmediatoday.com/news/threads-expands-communities-features/876079 ）
- **福岡市の消防団アプリ（2026-10-01 運用開始）**：出動の通知・最短ルート・消火栓・延焼区域の地図入力・現場の画像共有（https://www.city.fukuoka.lg.jp/shisei/kouhou-hodo/hodo-happyo/2026/documents/260925syobodanapuriunyokaishi.pdf ）。消防団向けで一般には公開されない
- **地域ニュースの伸び方（Nieman Lab 2026-07-27。Similarweb の推計）**：毎年の行事（L.A. Taco の Taco Madness で5月に51%増）、選挙の投票ガイド、4月1日の地元ネタ（Buckrail で96%増）など、**暦に合わせた定番の中身**で月の訪問が跳ねた（https://www.niemanlab.org/2026/07/tacos-elk-sheds-and-facebook-ads-how-some-local-news-sites-saw-their-traffic-spike/ ）

**kaji.news**：今週はページの取得が作業環境で許可されず、変化は**不明**。

## 19. 週次の「外を見る」で確かめたこと（2026-12-21）
- **12月のコアアップデートは 2026-12-02 に始まり、12-18 に完了していた**（16日間。Google が開始を公表したのは 12/16）。**18章の「12/11 の時点でまだ始まっていない」は、公表が遅れたための誤り**。公式の説明は全地域・全言語で、サイトの大きさや地域情報への影響は書かれていない（https://www.seroundtable.com/google-december-2026-core-update-done-42784.html ・ https://www.searchenginejournal.com/google-december-2026-core-update-complete/602140/ ）
- **12月のスパムアップデートは 12/8〜12/9 で完了**（同上）。18章で「はっきりしない」とした終わりの日はこれで決まり
- **1月のコアアップデートも 12/16 に予告された**（開始日は未発表）。比べ方は、完了から1週間以上あけ、その週を開始の前の週と比べる（https://www.searchenginejournal.com/google-december-2026-core-update-complete/602140/ が Google の案内として紹介。Google のページ自体は今回は読んでいない）。火事速の登録・表示の実験は **12/25 から判定できる**
- **Threads（2026-12-20 の記事）**：リンクつきの投稿の到達を伸ばすため、「開かれそうなリンクか」を投稿を絞り込む早い段階で見るようにした。質の低いリンクの検出も強めた。伸びた割合は書かれていない。同じ記事によると、Facebook ではページのリンク投稿が月2件までに制限される場合がある（有料の契約なしのとき）（https://www.socialmediatoday.com/news/threads-wants-to-improve-the-reach-of-link-posts/886390/ ）
- **特務機関NERV防災ライブ（2026-11-02）**：YouTube で24時間365日、天気・雨雲・地震・津波を自動生成の映像で流す。「全国の情報をまとめて見たい」「PC でも見たい」という声に応えたもので、研究・実験の位置づけ（https://www.watch.impress.co.jp/docs/news/2153151.html ）
- **Yahoo!天気「みんなの投稿」（2025-08-27 の記事）**：雨雲レーダーと同じ地図の上で投稿を見せるようにしてから、アクセスが数倍になった（倍率は書かれていない）。投稿は匿名・60文字まで・今いる場所からだけ（https://www.itmedia.co.jp/news/article/2508/27/1250827092/ ）
- **Yahoo!防災速報 災害マップ**：一定数の利用者の投稿が条件を満たすと「異常感知通知」を送る。件数と条件は非公開（https://notice.yahoo.co.jp/emg/sokuho/service/userreportmap.html ）
- **地域ニュースの伸び方（Nieman Lab 2026-11-16・11-17。Similarweb の推計など）**：週刊紙 Cape Coral Breeze は読者投票で8月の訪問が約139%増（https://www.niemanlab.org/2026/11/traffic-is-declining-for-local-newspapers-here-are-some-things-that-helped-small-publishers-make-gains/ ）。Votebeat は1本の記事の閲覧の17%が Reddit から（https://www.niemanlab.org/2026/11/seals-construction-and-midterms-drive-traffic-gains-at-massachusetts-nonprofit-news-outlets/ ）
- **交通アプリ Transit（2023-12 の記事・古い）**：検索流入が1年で1,134%増。路線ごとのページの量産と、交通事業者などからの多数のリンクが理由とされる（https://aioseo.com/trends/transit-seo-case-study/ ）。量産は、火事速では AdSense の不承認と Google の大量生成の扱いの点でまねしない。まねるのは「公的な機関からのリンク」のほう
- **Watch Duty・Citizen**：アプリのストアの更新の説明は「改善と修正」だけで、新しい機能は確かめられなかった（https://apps.apple.com/us/app/watch-duty-wildfire-floods/id1574452924 ・ https://play.google.com/store/apps/details?id=sp0n.citizen&hl=en_US ）

**kaji.news**：今週もページは開いていない（規約で自動取得が禁止）。検索で出たのは12月上旬に確かめた e-Stat の掲載だけで、変化は**不明**。

## 20. 週次の「外を見る」で確かめたこと（2026-12-28）
- **1月のコアアップデート**：12/16 22:51 UTC にダッシュボードで予告（「2027年1月に出す」・日はなし）。Google の説明は「新しさ（freshness）を含めて、内容の評価のしかたを良くする。とくに長く複雑な質問のとき」。12/27 のダッシュボードの写しでは「お知らせ」のままで、**まだ始まっていない**（12/28 の状態は**不明**）（https://www.seroundtable.com/google-preannounces-january-2027-core-update-42786.html ・ https://status.search.google.com/summary ）
- **新しさの評価（Google の文書。PPC Land・SEJ の引用）**：ランキングの仕組みの案内（12/1 更新）に「新しい情報が期待される検索には、新しい内容を出す仕組みがある」。評価ガイド（12/10 版）は「新しい情報が要る検索では、最新の情報のあるページだけが高い評価」、偽りの日付のページは Low／Lowest、「ページを更新しただけでは高い品質にならない」。中身が大きく変わらないのに日付を変えない（https://ppc.land/google-schedules-a-third-core-update-in-three-months-this-time-on-freshness/ ・ https://searchenginejournal.com/seo-pulse-two-core-updates-rank-check-wall-ga4-ai-report/602061 ）。火事速では、火事のページの lastmod・更新日が中身の変化のときだけ動くかを確かめる（backlog 4.5）
- **Search Console・GA4**：AI による概要・AI モードからのクリックが数えられるようになった（GA4 は 12/10・Search Console の API は 12/9。データは 2026-05-18 から）（同 SEJ）
- **検索結果の4ページ目以降**：12/16 から、ログインしていないと4ページ目以降が見られない（順位の計測の会社の報告。Google の発表ではない）（同 SEJ）。火事速の表示は平均40〜90位の語が多く、外の順位計測は当てにしない
- **Google の「お気に入り」（12/1）**：「優先するソース」と Discover の「フォロー」をまとめ、トップニュース・AI による概要・AI モード・Discover で上に出す。今年の利用は7倍以上、そのサイトを開く割合は2倍（Google の発表）。サイトの側の登録はなく、使う人が選ぶ（https://9to5google.com/2026/12/01/google-search-ai-favorites/ ）
- **ウェザーニュースの投稿（11/1 の記事）**：1年（2025/11〜2026/10）で 1,913万9,494通。「リポートは普通の空でOK」と、特別なことがなくても送れると書く。ハートを送り合う「ソラトモ」、毎日送った人の皆勤賞（https://weathernews.jp/news/202610/270141/ ）
- **Watch Duty（2026-02-19 の発表）**：消防の業務ソフト Tablet Command（1,500機関）から、機関が自分で選んで初動の情報を Watch Duty に送れる連携を春から。Watch Duty は年に1,600万人以上が使うと言う（https://www.watchduty.org/blog/watch-duty-tablet-command-public-safety-information-emergencies ）
- **PulsePoint**：「What's New」の最新は 2025-06（出動中の車両の位置を地図に出す v4.24）で、新しい機能は確かめられなかった（https://www.pulsepoint.org/whats-new ）
- **米国の地域ニュース（Nieman Lab 11/23・Similarweb の推計）**：7〜9月に訪問が5〜11割増えたサイトの理由は、1本の追悼記事、無料の訃報、警察の記録の週のまとめ、自治体の発表の転載、山火事の連続など。検索から来た人の滞在は平均26秒、ニュースレターからは3.5分以上（https://www.niemanlab.org/2026/11/newsletters-obits-and-the-worlds-longest-yard-sale-how-some-local-news-sites-saw-their-traffic-spike/ ）

**kaji.news**：今週もページは開いていない（規約で自動取得が禁止）。変化は**不明**。
