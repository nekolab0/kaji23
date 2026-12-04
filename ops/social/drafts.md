# X 以外の SNS への投稿キュー（自動で毎回作り直す）

`site/nation.py` の `social_queue` が作る。中身は `ops/social/queue.json` と同じで、受付サーバーが API で投稿する（`docs/growth.md`）。
受付サーバーの投稿の仕組み（G2）と各配信先の Secret が入るまで、ここに出ても**投稿はされない**。
町名まで分かった「目立つ火事」だけ。発生から12時間を過ぎた火事は外す。X の文は `ops/x_drafts/latest.md`。

Muse の手で投稿する TikTok・YouTube ショート・note・はてなブログの週の素材は、週のまとめ（G8）ができたら `ops/social/weekly/` に出る。

## 広島県広島市東区尾長東（12月5日 1:44・期限 12月5日 13:44）

**bsky**（リンク：https://kajisoku.jp/f-n-%E5%BA%83%E5%B3%B6%E7%9C%8C-%E5%BA%83%E5%B3%B6%E5%B8%82%E6%9D%B1%E5%8C%BA-%E5%B0%BE%E9%95%B7%E6%9D%B1-2026-12-04.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月5日 1:44ごろ、広島県広島市東区尾長東で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #広島
```

**misskey**
```
【火事】12月5日 1:44ごろ、広島県広島市東区尾長東で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E5%BA%83%E5%B3%B6%E7%9C%8C-%E5%BA%83%E5%B3%B6%E5%B8%82%E6%9D%B1%E5%8C%BA-%E5%B0%BE%E9%95%B7%E6%9D%B1-2026-12-04.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #広島
```

**mastodon**
```
【火事】12月5日 1:44ごろ、広島県広島市東区尾長東で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E5%BA%83%E5%B3%B6%E7%9C%8C-%E5%BA%83%E5%B3%B6%E5%B8%82%E6%9D%B1%E5%8C%BA-%E5%B0%BE%E9%95%B7%E6%9D%B1-2026-12-04.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #広島
```

**threads**（リンク：https://kajisoku.jp/f-n-%E5%BA%83%E5%B3%B6%E7%9C%8C-%E5%BA%83%E5%B3%B6%E5%B8%82%E6%9D%B1%E5%8C%BA-%E5%B0%BE%E9%95%B7%E6%9D%B1-2026-12-04.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月5日 1:44ごろ、広島県広島市東区尾長東で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月5日 1:44ごろ、広島県広島市東区尾長東で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #広島
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E5%BA%83%E5%B3%B6%E7%9C%8C-%E5%BA%83%E5%B3%B6%E5%B8%82%E6%9D%B1%E5%8C%BA-%E5%B0%BE%E9%95%B7%E6%9D%B1-2026-12-04.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月5日 1:44ごろ、広島県広島市東区尾長東で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```
