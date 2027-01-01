# X 以外の SNS への投稿キュー（自動で毎回作り直す）

`site/nation.py` の `social_queue` が作る。中身は `ops/social/queue.json` と同じで、受付サーバーが API で投稿する（`docs/growth.md`）。
受付サーバーの投稿の仕組み（G2）と各配信先の Secret が入るまで、ここに出ても**投稿はされない**。
町名まで分かった「目立つ火事」だけ。発生から12時間を過ぎた火事は外す。X の文は `ops/x_drafts/latest.md`。

Muse の手で投稿する TikTok・YouTube ショート・note・はてなブログの週の素材は、週のまとめ（G8）ができたら `ops/social/weekly/` に出る。

## 神奈川県横浜市南区六ツ川（1月1日 6:54・期限 1月1日 18:54）

**bsky**（リンク：https://kajisoku.jp/f-n-150wjfc.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】1月1日 6:54ごろ、神奈川県横浜市南区六ツ川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #横浜
```

**misskey**
```
【火事】1月1日 6:54ごろ、神奈川県横浜市南区六ツ川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-150wjfc.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #横浜
```

**mastodon**
```
【火事】1月1日 6:54ごろ、神奈川県横浜市南区六ツ川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-150wjfc.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #横浜
```

**threads**（リンク：https://kajisoku.jp/f-n-150wjfc.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】1月1日 6:54ごろ、神奈川県横浜市南区六ツ川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】1月1日 6:54ごろ、神奈川県横浜市南区六ツ川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #横浜
```

**facebook**（リンク：https://kajisoku.jp/f-n-150wjfc.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】1月1日 6:54ごろ、神奈川県横浜市南区六ツ川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```

## 北海道釧路市芦野（1月1日 0:19・期限 1月1日 12:19）

**bsky**（リンク：https://kajisoku.jp/f-n-cnws221.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】1月1日 0:19ごろ、北海道釧路市芦野で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #釧路
```

**misskey**
```
【火事】1月1日 0:19ごろ、北海道釧路市芦野で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-cnws221.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #釧路
```

**mastodon**
```
【火事】1月1日 0:19ごろ、北海道釧路市芦野で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-cnws221.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #釧路
```

**threads**（リンク：https://kajisoku.jp/f-n-cnws221.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】1月1日 0:19ごろ、北海道釧路市芦野で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】1月1日 0:19ごろ、北海道釧路市芦野で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #釧路
```

**facebook**（リンク：https://kajisoku.jp/f-n-cnws221.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】1月1日 0:19ごろ、北海道釧路市芦野で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```
