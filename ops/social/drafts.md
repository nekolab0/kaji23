# X 以外の SNS への投稿キュー（自動で毎回作り直す）

`site/nation.py` の `social_queue` が作る。中身は `ops/social/queue.json` と同じで、受付サーバーが API で投稿する（`docs/growth.md`）。
受付サーバーの投稿の仕組み（G2）と各配信先の Secret が入るまで、ここに出ても**投稿はされない**。
町名まで分かった「目立つ火事」だけ。発生から12時間を過ぎた火事は外す。X の文は `ops/x_drafts/latest.md`。

Muse の手で投稿する TikTok・YouTube ショート・note・はてなブログの週の素材は、週のまとめ（G8）ができたら `ops/social/weekly/` に出る。

## 杉並区和田（12月3日 13:55・期限 12月4日 1:55）

**bsky**（リンク：https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%9D%89%E4%B8%A6%E5%8C%BA-%E5%92%8C%E7%94%B0-2026-12-03.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月3日 13:55ごろ、杉並区和田で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #杉並
```

**misskey**
```
【火事】12月3日 13:55ごろ、杉並区和田で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%9D%89%E4%B8%A6%E5%8C%BA-%E5%92%8C%E7%94%B0-2026-12-03.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #杉並
```

**mastodon**
```
【火事】12月3日 13:55ごろ、杉並区和田で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%9D%89%E4%B8%A6%E5%8C%BA-%E5%92%8C%E7%94%B0-2026-12-03.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #杉並
```

**threads**（リンク：https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%9D%89%E4%B8%A6%E5%8C%BA-%E5%92%8C%E7%94%B0-2026-12-03.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月3日 13:55ごろ、杉並区和田で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月3日 13:55ごろ、杉並区和田で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #杉並
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%9D%89%E4%B8%A6%E5%8C%BA-%E5%92%8C%E7%94%B0-2026-12-03.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月3日 13:55ごろ、杉並区和田で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```

## 静岡県静岡市清水区村松（12月3日 18:12・期限 12月4日 6:12）

**bsky**（リンク：https://kajisoku.jp/f-n-%E9%9D%99%E5%B2%A1%E7%9C%8C-%E9%9D%99%E5%B2%A1%E5%B8%82%E6%B8%85%E6%B0%B4%E5%8C%BA-%E6%9D%91%E6%9D%BE-2026-12-03.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月3日 18:12ごろ、静岡県静岡市清水区村松で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #静岡
```

**misskey**
```
【火事】12月3日 18:12ごろ、静岡県静岡市清水区村松で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E9%9D%99%E5%B2%A1%E7%9C%8C-%E9%9D%99%E5%B2%A1%E5%B8%82%E6%B8%85%E6%B0%B4%E5%8C%BA-%E6%9D%91%E6%9D%BE-2026-12-03.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #静岡
```

**mastodon**
```
【火事】12月3日 18:12ごろ、静岡県静岡市清水区村松で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E9%9D%99%E5%B2%A1%E7%9C%8C-%E9%9D%99%E5%B2%A1%E5%B8%82%E6%B8%85%E6%B0%B4%E5%8C%BA-%E6%9D%91%E6%9D%BE-2026-12-03.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #静岡
```

**threads**（リンク：https://kajisoku.jp/f-n-%E9%9D%99%E5%B2%A1%E7%9C%8C-%E9%9D%99%E5%B2%A1%E5%B8%82%E6%B8%85%E6%B0%B4%E5%8C%BA-%E6%9D%91%E6%9D%BE-2026-12-03.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月3日 18:12ごろ、静岡県静岡市清水区村松で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月3日 18:12ごろ、静岡県静岡市清水区村松で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #静岡
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E9%9D%99%E5%B2%A1%E7%9C%8C-%E9%9D%99%E5%B2%A1%E5%B8%82%E6%B8%85%E6%B0%B4%E5%8C%BA-%E6%9D%91%E6%9D%BE-2026-12-03.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月3日 18:12ごろ、静岡県静岡市清水区村松で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```
