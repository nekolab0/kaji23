# X 以外の SNS への投稿キュー（自動で毎回作り直す）

`site/nation.py` の `social_queue` が作る。中身は `ops/social/queue.json` と同じで、受付サーバーが API で投稿する（`docs/growth.md`）。
受付サーバーの投稿の仕組み（G2）と各配信先の Secret が入るまで、ここに出ても**投稿はされない**。
町名まで分かった「目立つ火事」だけ。発生から12時間を過ぎた火事は外す。X の文は `ops/x_drafts/latest.md`。

Muse の手で投稿する TikTok・YouTube ショート・note・はてなブログの週の素材は、週のまとめ（G8）ができたら `ops/social/weekly/` に出る。

## 江戸川区江戸川（12月7日 7:41・期限 12月7日 19:41）

**bsky**（リンク：https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%B1%9F%E6%88%B8%E5%B7%9D%E5%8C%BA-%E6%B1%9F%E6%88%B8%E5%B7%9D-2026-12-06.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月7日 7:41ごろ、江戸川区江戸川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #江戸川
```

**misskey**
```
【火事】12月7日 7:41ごろ、江戸川区江戸川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%B1%9F%E6%88%B8%E5%B7%9D%E5%8C%BA-%E6%B1%9F%E6%88%B8%E5%B7%9D-2026-12-06.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #江戸川
```

**mastodon**
```
【火事】12月7日 7:41ごろ、江戸川区江戸川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%B1%9F%E6%88%B8%E5%B7%9D%E5%8C%BA-%E6%B1%9F%E6%88%B8%E5%B7%9D-2026-12-06.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #江戸川
```

**threads**（リンク：https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%B1%9F%E6%88%B8%E5%B7%9D%E5%8C%BA-%E6%B1%9F%E6%88%B8%E5%B7%9D-2026-12-06.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月7日 7:41ごろ、江戸川区江戸川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月7日 7:41ごろ、江戸川区江戸川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #江戸川
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%B1%9F%E6%88%B8%E5%B7%9D%E5%8C%BA-%E6%B1%9F%E6%88%B8%E5%B7%9D-2026-12-06.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月7日 7:41ごろ、江戸川区江戸川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```

## 北海道釧路市芦野（12月6日 23:13・期限 12月7日 11:13）

**bsky**（リンク：https://kajisoku.jp/f-n-%E5%8C%97%E6%B5%B7%E9%81%93-%E9%87%A7%E8%B7%AF%E5%B8%82-%E8%8A%A6%E9%87%8E-2026-12-06.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月6日 23:13ごろ、北海道釧路市芦野で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #釧路
```

**misskey**
```
【火事】12月6日 23:13ごろ、北海道釧路市芦野で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E5%8C%97%E6%B5%B7%E9%81%93-%E9%87%A7%E8%B7%AF%E5%B8%82-%E8%8A%A6%E9%87%8E-2026-12-06.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #釧路
```

**mastodon**
```
【火事】12月6日 23:13ごろ、北海道釧路市芦野で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E5%8C%97%E6%B5%B7%E9%81%93-%E9%87%A7%E8%B7%AF%E5%B8%82-%E8%8A%A6%E9%87%8E-2026-12-06.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #釧路
```

**threads**（リンク：https://kajisoku.jp/f-n-%E5%8C%97%E6%B5%B7%E9%81%93-%E9%87%A7%E8%B7%AF%E5%B8%82-%E8%8A%A6%E9%87%8E-2026-12-06.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月6日 23:13ごろ、北海道釧路市芦野で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月6日 23:13ごろ、北海道釧路市芦野で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #釧路
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E5%8C%97%E6%B5%B7%E9%81%93-%E9%87%A7%E8%B7%AF%E5%B8%82-%E8%8A%A6%E9%87%8E-2026-12-06.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月6日 23:13ごろ、北海道釧路市芦野で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```

## 福岡県糸島市波多江（12月6日 20:24・期限 12月7日 8:24）

**bsky**（リンク：https://kajisoku.jp/f-n-%E7%A6%8F%E5%B2%A1%E7%9C%8C-%E7%B3%B8%E5%B3%B6%E5%B8%82-%E6%B3%A2%E5%A4%9A%E6%B1%9F-2026-12-06.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月6日 20:24ごろ、福岡県糸島市波多江で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #糸島
```

**misskey**
```
【火事】12月6日 20:24ごろ、福岡県糸島市波多江で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E7%A6%8F%E5%B2%A1%E7%9C%8C-%E7%B3%B8%E5%B3%B6%E5%B8%82-%E6%B3%A2%E5%A4%9A%E6%B1%9F-2026-12-06.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #糸島
```

**mastodon**
```
【火事】12月6日 20:24ごろ、福岡県糸島市波多江で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E7%A6%8F%E5%B2%A1%E7%9C%8C-%E7%B3%B8%E5%B3%B6%E5%B8%82-%E6%B3%A2%E5%A4%9A%E6%B1%9F-2026-12-06.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #糸島
```

**threads**（リンク：https://kajisoku.jp/f-n-%E7%A6%8F%E5%B2%A1%E7%9C%8C-%E7%B3%B8%E5%B3%B6%E5%B8%82-%E6%B3%A2%E5%A4%9A%E6%B1%9F-2026-12-06.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月6日 20:24ごろ、福岡県糸島市波多江で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月6日 20:24ごろ、福岡県糸島市波多江で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #糸島
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E7%A6%8F%E5%B2%A1%E7%9C%8C-%E7%B3%B8%E5%B3%B6%E5%B8%82-%E6%B3%A2%E5%A4%9A%E6%B1%9F-2026-12-06.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月6日 20:24ごろ、福岡県糸島市波多江で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```
