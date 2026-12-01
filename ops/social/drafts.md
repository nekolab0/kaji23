# X 以外の SNS への投稿キュー（自動で毎回作り直す）

`site/nation.py` の `social_queue` が作る。中身は `ops/social/queue.json` と同じで、受付サーバーが API で投稿する（`docs/growth.md`）。
受付サーバーの投稿の仕組み（G2）と各配信先の Secret が入るまで、ここに出ても**投稿はされない**。
町名まで分かった「目立つ火事」だけ。発生から12時間を過ぎた火事は外す。X の文は `ops/x_drafts/latest.md`。

Muse の手で投稿する TikTok・YouTube ショート・note・はてなブログの週の素材は、週のまとめ（G8）ができたら `ops/social/weekly/` に出る。

## 新潟県新発田市本町（12月1日 18:45・期限 12月2日 6:45）

**bsky**（リンク：https://kajisoku.jp/f-n-%E6%96%B0%E6%BD%9F%E7%9C%8C-%E6%96%B0%E7%99%BA%E7%94%B0%E5%B8%82-%E6%9C%AC%E7%94%BA-2026-12-01.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月1日 18:45ごろ、新潟県新発田市本町で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #新発田
```

**misskey**
```
【火事】12月1日 18:45ごろ、新潟県新発田市本町で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E6%96%B0%E6%BD%9F%E7%9C%8C-%E6%96%B0%E7%99%BA%E7%94%B0%E5%B8%82-%E6%9C%AC%E7%94%BA-2026-12-01.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #新発田
```

**mastodon**
```
【火事】12月1日 18:45ごろ、新潟県新発田市本町で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E6%96%B0%E6%BD%9F%E7%9C%8C-%E6%96%B0%E7%99%BA%E7%94%B0%E5%B8%82-%E6%9C%AC%E7%94%BA-2026-12-01.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #新発田
```

**threads**（リンク：https://kajisoku.jp/f-n-%E6%96%B0%E6%BD%9F%E7%9C%8C-%E6%96%B0%E7%99%BA%E7%94%B0%E5%B8%82-%E6%9C%AC%E7%94%BA-2026-12-01.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月1日 18:45ごろ、新潟県新発田市本町で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月1日 18:45ごろ、新潟県新発田市本町で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #新発田
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E6%96%B0%E6%BD%9F%E7%9C%8C-%E6%96%B0%E7%99%BA%E7%94%B0%E5%B8%82-%E6%9C%AC%E7%94%BA-2026-12-01.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月1日 18:45ごろ、新潟県新発田市本町で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```
