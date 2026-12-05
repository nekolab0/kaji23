# X 以外の SNS への投稿キュー（自動で毎回作り直す）

`site/nation.py` の `social_queue` が作る。中身は `ops/social/queue.json` と同じで、受付サーバーが API で投稿する（`docs/growth.md`）。
受付サーバーの投稿の仕組み（G2）と各配信先の Secret が入るまで、ここに出ても**投稿はされない**。
町名まで分かった「目立つ火事」だけ。発生から12時間を過ぎた火事は外す。X の文は `ops/x_drafts/latest.md`。

Muse の手で投稿する TikTok・YouTube ショート・note・はてなブログの週の素材は、週のまとめ（G8）ができたら `ops/social/weekly/` に出る。

## 鳥取県北栄町大谷（12月5日 14:42・期限 12月6日 2:42）

**bsky**（リンク：https://kajisoku.jp/f-n-%E9%B3%A5%E5%8F%96%E7%9C%8C-%E5%8C%97%E6%A0%84%E7%94%BA-%E5%A4%A7%E8%B0%B7-2026-12-05.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月5日 14:42ごろ、鳥取県北栄町大谷で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #北栄
```

**misskey**
```
【火事】12月5日 14:42ごろ、鳥取県北栄町大谷で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E9%B3%A5%E5%8F%96%E7%9C%8C-%E5%8C%97%E6%A0%84%E7%94%BA-%E5%A4%A7%E8%B0%B7-2026-12-05.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #北栄
```

**mastodon**
```
【火事】12月5日 14:42ごろ、鳥取県北栄町大谷で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E9%B3%A5%E5%8F%96%E7%9C%8C-%E5%8C%97%E6%A0%84%E7%94%BA-%E5%A4%A7%E8%B0%B7-2026-12-05.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #北栄
```

**threads**（リンク：https://kajisoku.jp/f-n-%E9%B3%A5%E5%8F%96%E7%9C%8C-%E5%8C%97%E6%A0%84%E7%94%BA-%E5%A4%A7%E8%B0%B7-2026-12-05.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月5日 14:42ごろ、鳥取県北栄町大谷で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月5日 14:42ごろ、鳥取県北栄町大谷で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #北栄
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E9%B3%A5%E5%8F%96%E7%9C%8C-%E5%8C%97%E6%A0%84%E7%94%BA-%E5%A4%A7%E8%B0%B7-2026-12-05.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月5日 14:42ごろ、鳥取県北栄町大谷で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```

## 江戸川区江戸川（12月5日 19:10・期限 12月6日 7:10）

**bsky**（リンク：https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%B1%9F%E6%88%B8%E5%B7%9D%E5%8C%BA-%E6%B1%9F%E6%88%B8%E5%B7%9D-2026-12-05.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月5日 19:10ごろ、江戸川区江戸川で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #江戸川
```

**misskey**
```
【火事】12月5日 19:10ごろ、江戸川区江戸川で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%B1%9F%E6%88%B8%E5%B7%9D%E5%8C%BA-%E6%B1%9F%E6%88%B8%E5%B7%9D-2026-12-05.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #江戸川
```

**mastodon**
```
【火事】12月5日 19:10ごろ、江戸川区江戸川で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%B1%9F%E6%88%B8%E5%B7%9D%E5%8C%BA-%E6%B1%9F%E6%88%B8%E5%B7%9D-2026-12-05.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #江戸川
```

**threads**（リンク：https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%B1%9F%E6%88%B8%E5%B7%9D%E5%8C%BA-%E6%B1%9F%E6%88%B8%E5%B7%9D-2026-12-05.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月5日 19:10ごろ、江戸川区江戸川で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月5日 19:10ごろ、江戸川区江戸川で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #江戸川
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E6%9D%B1%E4%BA%AC%E9%83%BD-%E6%B1%9F%E6%88%B8%E5%B7%9D%E5%8C%BA-%E6%B1%9F%E6%88%B8%E5%B7%9D-2026-12-05.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月5日 19:10ごろ、江戸川区江戸川で火事（共同住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```
