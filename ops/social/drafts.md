# X 以外の SNS への投稿キュー（自動で毎回作り直す）

`site/nation.py` の `social_queue` が作る。中身は `ops/social/queue.json` と同じで、受付サーバーが API で投稿する（`docs/growth.md`）。
受付サーバーの投稿の仕組み（G2）と各配信先の Secret が入るまで、ここに出ても**投稿はされない**。
町名まで分かった「目立つ火事」だけ。発生から12時間を過ぎた火事は外す。X の文は `ops/x_drafts/latest.md`。

Muse の手で投稿する TikTok・YouTube ショート・note・はてなブログの週の素材は、週のまとめ（G8）ができたら `ops/social/weekly/` に出る。

## 大阪府藤井寺市藤井寺（12月4日 16:42・期限 12月5日 4:42）

**bsky**（リンク：https://kajisoku.jp/f-n-%E5%A4%A7%E9%98%AA%E5%BA%9C-%E8%97%A4%E4%BA%95%E5%AF%BA%E5%B8%82-%E8%97%A4%E4%BA%95%E5%AF%BA-2026-12-04.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月4日 16:42ごろ、大阪府藤井寺市藤井寺で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #藤井寺
```

**misskey**
```
【火事】12月4日 16:42ごろ、大阪府藤井寺市藤井寺で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E5%A4%A7%E9%98%AA%E5%BA%9C-%E8%97%A4%E4%BA%95%E5%AF%BA%E5%B8%82-%E8%97%A4%E4%BA%95%E5%AF%BA-2026-12-04.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #藤井寺
```

**mastodon**
```
【火事】12月4日 16:42ごろ、大阪府藤井寺市藤井寺で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E5%A4%A7%E9%98%AA%E5%BA%9C-%E8%97%A4%E4%BA%95%E5%AF%BA%E5%B8%82-%E8%97%A4%E4%BA%95%E5%AF%BA-2026-12-04.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #藤井寺
```

**threads**（リンク：https://kajisoku.jp/f-n-%E5%A4%A7%E9%98%AA%E5%BA%9C-%E8%97%A4%E4%BA%95%E5%AF%BA%E5%B8%82-%E8%97%A4%E4%BA%95%E5%AF%BA-2026-12-04.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月4日 16:42ごろ、大阪府藤井寺市藤井寺で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月4日 16:42ごろ、大阪府藤井寺市藤井寺で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #藤井寺
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E5%A4%A7%E9%98%AA%E5%BA%9C-%E8%97%A4%E4%BA%95%E5%AF%BA%E5%B8%82-%E8%97%A4%E4%BA%95%E5%AF%BA-2026-12-04.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月4日 16:42ごろ、大阪府藤井寺市藤井寺で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```

## 秋田県三種町浜田（12月4日 18:22・期限 12月5日 6:22）

**bsky**（リンク：https://kajisoku.jp/f-n-%E7%A7%8B%E7%94%B0%E7%9C%8C-%E4%B8%89%E7%A8%AE%E7%94%BA-%E6%B5%9C%E7%94%B0-2026-12-04.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月4日 18:22ごろ、秋田県三種町浜田で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #三種
```

**misskey**
```
【火事】12月4日 18:22ごろ、秋田県三種町浜田で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E7%A7%8B%E7%94%B0%E7%9C%8C-%E4%B8%89%E7%A8%AE%E7%94%BA-%E6%B5%9C%E7%94%B0-2026-12-04.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #三種
```

**mastodon**
```
【火事】12月4日 18:22ごろ、秋田県三種町浜田で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E7%A7%8B%E7%94%B0%E7%9C%8C-%E4%B8%89%E7%A8%AE%E7%94%BA-%E6%B5%9C%E7%94%B0-2026-12-04.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #三種
```

**threads**（リンク：https://kajisoku.jp/f-n-%E7%A7%8B%E7%94%B0%E7%9C%8C-%E4%B8%89%E7%A8%AE%E7%94%BA-%E6%B5%9C%E7%94%B0-2026-12-04.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月4日 18:22ごろ、秋田県三種町浜田で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月4日 18:22ごろ、秋田県三種町浜田で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #三種
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E7%A7%8B%E7%94%B0%E7%9C%8C-%E4%B8%89%E7%A8%AE%E7%94%BA-%E6%B5%9C%E7%94%B0-2026-12-04.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月4日 18:22ごろ、秋田県三種町浜田で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```

## 新潟県柏崎市岩上（12月4日 11:58・期限 12月4日 23:58）

**bsky**（リンク：https://kajisoku.jp/f-n-%E6%96%B0%E6%BD%9F%E7%9C%8C-%E6%9F%8F%E5%B4%8E%E5%B8%82-%E5%B2%A9%E4%B8%8A-2026-12-04.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月4日 11:58ごろ、新潟県柏崎市岩上で火事が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #柏崎
```

**misskey**
```
【火事】12月4日 11:58ごろ、新潟県柏崎市岩上で火事が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E6%96%B0%E6%BD%9F%E7%9C%8C-%E6%9F%8F%E5%B4%8E%E5%B8%82-%E5%B2%A9%E4%B8%8A-2026-12-04.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #柏崎
```

**mastodon**
```
【火事】12月4日 11:58ごろ、新潟県柏崎市岩上で火事が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E6%96%B0%E6%BD%9F%E7%9C%8C-%E6%9F%8F%E5%B4%8E%E5%B8%82-%E5%B2%A9%E4%B8%8A-2026-12-04.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #柏崎
```

**threads**（リンク：https://kajisoku.jp/f-n-%E6%96%B0%E6%BD%9F%E7%9C%8C-%E6%9F%8F%E5%B4%8E%E5%B8%82-%E5%B2%A9%E4%B8%8A-2026-12-04.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月4日 11:58ごろ、新潟県柏崎市岩上で火事が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月4日 11:58ごろ、新潟県柏崎市岩上で火事が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #柏崎
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E6%96%B0%E6%BD%9F%E7%9C%8C-%E6%9F%8F%E5%B4%8E%E5%B8%82-%E5%B2%A9%E4%B8%8A-2026-12-04.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月4日 11:58ごろ、新潟県柏崎市岩上で火事が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```
