# X 以外の SNS への投稿キュー（自動で毎回作り直す）

`site/nation.py` の `social_queue` が作る。中身は `ops/social/queue.json` と同じで、受付サーバーが API で投稿する（`docs/growth.md`）。
受付サーバーの投稿の仕組み（G2）と各配信先の Secret が入るまで、ここに出ても**投稿はされない**。
町名まで分かった「目立つ火事」だけ。発生から12時間を過ぎた火事は外す。X の文は `ops/x_drafts/latest.md`。

Muse の手で投稿する TikTok・YouTube ショート・note・はてなブログの週の素材は、週のまとめ（G8）ができたら `ops/social/weekly/` に出る。

## 神奈川県秦野市落合（12月2日 7:01・期限 12月2日 19:01）

**bsky**（リンク：https://kajisoku.jp/f-n-%E7%A5%9E%E5%A5%88%E5%B7%9D%E7%9C%8C-%E7%A7%A6%E9%87%8E%E5%B8%82-%E8%90%BD%E5%90%88-2026-12-01.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月2日 7:01ごろ、神奈川県秦野市落合で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #秦野
```

**misskey**
```
【火事】12月2日 7:01ごろ、神奈川県秦野市落合で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E7%A5%9E%E5%A5%88%E5%B7%9D%E7%9C%8C-%E7%A7%A6%E9%87%8E%E5%B8%82-%E8%90%BD%E5%90%88-2026-12-01.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #秦野
```

**mastodon**
```
【火事】12月2日 7:01ごろ、神奈川県秦野市落合で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E7%A5%9E%E5%A5%88%E5%B7%9D%E7%9C%8C-%E7%A7%A6%E9%87%8E%E5%B8%82-%E8%90%BD%E5%90%88-2026-12-01.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #秦野
```

**threads**（リンク：https://kajisoku.jp/f-n-%E7%A5%9E%E5%A5%88%E5%B7%9D%E7%9C%8C-%E7%A7%A6%E9%87%8E%E5%B8%82-%E8%90%BD%E5%90%88-2026-12-01.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月2日 7:01ごろ、神奈川県秦野市落合で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月2日 7:01ごろ、神奈川県秦野市落合で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #秦野
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E7%A5%9E%E5%A5%88%E5%B7%9D%E7%9C%8C-%E7%A7%A6%E9%87%8E%E5%B8%82-%E8%90%BD%E5%90%88-2026-12-01.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月2日 7:01ごろ、神奈川県秦野市落合で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```
