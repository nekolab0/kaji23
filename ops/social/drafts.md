# X 以外の SNS への投稿キュー（自動で毎回作り直す）

`site/nation.py` の `social_queue` が作る。中身は `ops/social/queue.json` と同じで、受付サーバーが API で投稿する（`docs/growth.md`）。
受付サーバーの投稿の仕組み（G2）と各配信先の Secret が入るまで、ここに出ても**投稿はされない**。
町名まで分かった「目立つ火事」だけ。発生から12時間を過ぎた火事は外す。X の文は `ops/x_drafts/latest.md`。

Muse の手で投稿する TikTok・YouTube ショート・note・はてなブログの週の素材は、週のまとめ（G8）ができたら `ops/social/weekly/` に出る。

## 長崎県新上五島町小串郷（11月30日 9:12・期限 11月30日 21:12）

**bsky**（リンク：https://kajisoku.jp/f-n-%E9%95%B7%E5%B4%8E%E7%9C%8C-%E6%96%B0%E4%B8%8A%E4%BA%94%E5%B3%B6%E7%94%BA-%E5%B0%8F%E4%B8%B2%E9%83%B7-2026-11-30.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】11月30日 9:12ごろ、長崎県新上五島町小串郷で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #新上五島
```

**misskey**
```
【火事】11月30日 9:12ごろ、長崎県新上五島町小串郷で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E9%95%B7%E5%B4%8E%E7%9C%8C-%E6%96%B0%E4%B8%8A%E4%BA%94%E5%B3%B6%E7%94%BA-%E5%B0%8F%E4%B8%B2%E9%83%B7-2026-11-30.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #新上五島
```

**mastodon**
```
【火事】11月30日 9:12ごろ、長崎県新上五島町小串郷で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E9%95%B7%E5%B4%8E%E7%9C%8C-%E6%96%B0%E4%B8%8A%E4%BA%94%E5%B3%B6%E7%94%BA-%E5%B0%8F%E4%B8%B2%E9%83%B7-2026-11-30.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #新上五島
```

**threads**（リンク：https://kajisoku.jp/f-n-%E9%95%B7%E5%B4%8E%E7%9C%8C-%E6%96%B0%E4%B8%8A%E4%BA%94%E5%B3%B6%E7%94%BA-%E5%B0%8F%E4%B8%B2%E9%83%B7-2026-11-30.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】11月30日 9:12ごろ、長崎県新上五島町小串郷で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】11月30日 9:12ごろ、長崎県新上五島町小串郷で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #新上五島
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E9%95%B7%E5%B4%8E%E7%9C%8C-%E6%96%B0%E4%B8%8A%E4%BA%94%E5%B3%B6%E7%94%BA-%E5%B0%8F%E4%B8%B2%E9%83%B7-2026-11-30.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】11月30日 9:12ごろ、長崎県新上五島町小串郷で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```
