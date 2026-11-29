# X 以外の SNS への投稿キュー（自動で毎回作り直す）

`site/nation.py` の `social_queue` が作る。中身は `ops/social/queue.json` と同じで、受付サーバーが API で投稿する（`docs/growth.md`）。
受付サーバーの投稿の仕組み（G2）と各配信先の Secret が入るまで、ここに出ても**投稿はされない**。
町名まで分かった「目立つ火事」だけ。発生から12時間を過ぎた火事は外す。X の文は `ops/x_drafts/latest.md`。

Muse の手で投稿する TikTok・YouTube ショート・note・はてなブログの週の素材は、週のまとめ（G8）ができたら `ops/social/weekly/` に出る。

## 北海道札幌市南区澄川（11月29日 7:18・期限 11月29日 19:18）

**bsky**（リンク：https://kajisoku.jp/f-n-%E5%8C%97%E6%B5%B7%E9%81%93-%E6%9C%AD%E5%B9%8C%E5%B8%82%E5%8D%97%E5%8C%BA-%E6%BE%84%E5%B7%9D-2026-11-28.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】11月29日 7:18ごろ、北海道札幌市南区澄川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #札幌
```

**misskey**
```
【火事】11月29日 7:18ごろ、北海道札幌市南区澄川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E5%8C%97%E6%B5%B7%E9%81%93-%E6%9C%AD%E5%B9%8C%E5%B8%82%E5%8D%97%E5%8C%BA-%E6%BE%84%E5%B7%9D-2026-11-28.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #札幌
```

**mastodon**
```
【火事】11月29日 7:18ごろ、北海道札幌市南区澄川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E5%8C%97%E6%B5%B7%E9%81%93-%E6%9C%AD%E5%B9%8C%E5%B8%82%E5%8D%97%E5%8C%BA-%E6%BE%84%E5%B7%9D-2026-11-28.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #札幌
```

**threads**（リンク：https://kajisoku.jp/f-n-%E5%8C%97%E6%B5%B7%E9%81%93-%E6%9C%AD%E5%B9%8C%E5%B8%82%E5%8D%97%E5%8C%BA-%E6%BE%84%E5%B7%9D-2026-11-28.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】11月29日 7:18ごろ、北海道札幌市南区澄川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】11月29日 7:18ごろ、北海道札幌市南区澄川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #札幌
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E5%8C%97%E6%B5%B7%E9%81%93-%E6%9C%AD%E5%B9%8C%E5%B8%82%E5%8D%97%E5%8C%BA-%E6%BE%84%E5%B7%9D-2026-11-28.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】11月29日 7:18ごろ、北海道札幌市南区澄川で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```

## 岡山県倉敷市新田（11月29日 9:59・期限 11月29日 21:59）

**bsky**（リンク：https://kajisoku.jp/f-n-%E5%B2%A1%E5%B1%B1%E7%9C%8C-%E5%80%89%E6%95%B7%E5%B8%82-%E6%96%B0%E7%94%B0-2026-11-29.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】11月29日 9:59ごろ、岡山県倉敷市新田で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #倉敷
```

**misskey**
```
【火事】11月29日 9:59ごろ、岡山県倉敷市新田で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E5%B2%A1%E5%B1%B1%E7%9C%8C-%E5%80%89%E6%95%B7%E5%B8%82-%E6%96%B0%E7%94%B0-2026-11-29.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #倉敷
```

**mastodon**
```
【火事】11月29日 9:59ごろ、岡山県倉敷市新田で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E5%B2%A1%E5%B1%B1%E7%9C%8C-%E5%80%89%E6%95%B7%E5%B8%82-%E6%96%B0%E7%94%B0-2026-11-29.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #倉敷
```

**threads**（リンク：https://kajisoku.jp/f-n-%E5%B2%A1%E5%B1%B1%E7%9C%8C-%E5%80%89%E6%95%B7%E5%B8%82-%E6%96%B0%E7%94%B0-2026-11-29.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】11月29日 9:59ごろ、岡山県倉敷市新田で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】11月29日 9:59ごろ、岡山県倉敷市新田で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #倉敷
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E5%B2%A1%E5%B1%B1%E7%9C%8C-%E5%80%89%E6%95%B7%E5%B8%82-%E6%96%B0%E7%94%B0-2026-11-29.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】11月29日 9:59ごろ、岡山県倉敷市新田で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```

## 栃木県さくら市上阿久津（11月29日 7:31・期限 11月29日 19:31）

**bsky**（リンク：https://kajisoku.jp/f-n-%E6%A0%83%E6%9C%A8%E7%9C%8C-%E3%81%95%E3%81%8F%E3%82%89%E5%B8%82-%E4%B8%8A%E9%98%BF%E4%B9%85%E6%B4%A5-2026-11-28.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】11月29日 7:31ごろ、栃木県さくら市上阿久津で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #さくら市
```

**misskey**
```
【火事】11月29日 7:31ごろ、栃木県さくら市上阿久津で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E6%A0%83%E6%9C%A8%E7%9C%8C-%E3%81%95%E3%81%8F%E3%82%89%E5%B8%82-%E4%B8%8A%E9%98%BF%E4%B9%85%E6%B4%A5-2026-11-28.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #さくら市
```

**mastodon**
```
【火事】11月29日 7:31ごろ、栃木県さくら市上阿久津で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E6%A0%83%E6%9C%A8%E7%9C%8C-%E3%81%95%E3%81%8F%E3%82%89%E5%B8%82-%E4%B8%8A%E9%98%BF%E4%B9%85%E6%B4%A5-2026-11-28.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #さくら市
```

**threads**（リンク：https://kajisoku.jp/f-n-%E6%A0%83%E6%9C%A8%E7%9C%8C-%E3%81%95%E3%81%8F%E3%82%89%E5%B8%82-%E4%B8%8A%E9%98%BF%E4%B9%85%E6%B4%A5-2026-11-28.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】11月29日 7:31ごろ、栃木県さくら市上阿久津で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】11月29日 7:31ごろ、栃木県さくら市上阿久津で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #さくら市
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E6%A0%83%E6%9C%A8%E7%9C%8C-%E3%81%95%E3%81%8F%E3%82%89%E5%B8%82-%E4%B8%8A%E9%98%BF%E4%B9%85%E6%B4%A5-2026-11-28.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】11月29日 7:31ごろ、栃木県さくら市上阿久津で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```
