# X 以外の SNS への投稿キュー（自動で毎回作り直す）

`site/nation.py` の `social_queue` が作る。中身は `ops/social/queue.json` と同じで、受付サーバーが API で投稿する（`docs/growth.md`）。
受付サーバーの投稿の仕組み（G2）と各配信先の Secret が入るまで、ここに出ても**投稿はされない**。
町名まで分かった「目立つ火事」だけ。発生から12時間を過ぎた火事は外す。X の文は `ops/x_drafts/latest.md`。

Muse の手で投稿する TikTok・YouTube ショート・note・はてなブログの週の素材は、週のまとめ（G8）ができたら `ops/social/weekly/` に出る。

## 岐阜県岐阜市野一色（12月3日 7:25・期限 12月3日 19:25）

**bsky**（リンク：https://kajisoku.jp/f-n-%E5%B2%90%E9%98%9C%E7%9C%8C-%E5%B2%90%E9%98%9C%E5%B8%82-%E9%87%8E%E4%B8%80%E8%89%B2-2026-12-02.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月3日 7:25ごろ、岐阜県岐阜市野一色で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #岐阜
```

**misskey**
```
【火事】12月3日 7:25ごろ、岐阜県岐阜市野一色で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E5%B2%90%E9%98%9C%E7%9C%8C-%E5%B2%90%E9%98%9C%E5%B8%82-%E9%87%8E%E4%B8%80%E8%89%B2-2026-12-02.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #岐阜
```

**mastodon**
```
【火事】12月3日 7:25ごろ、岐阜県岐阜市野一色で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-%E5%B2%90%E9%98%9C%E7%9C%8C-%E5%B2%90%E9%98%9C%E5%B8%82-%E9%87%8E%E4%B8%80%E8%89%B2-2026-12-02.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #岐阜
```

**threads**（リンク：https://kajisoku.jp/f-n-%E5%B2%90%E9%98%9C%E7%9C%8C-%E5%B2%90%E9%98%9C%E5%B8%82-%E9%87%8E%E4%B8%80%E8%89%B2-2026-12-02.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月3日 7:25ごろ、岐阜県岐阜市野一色で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月3日 7:25ごろ、岐阜県岐阜市野一色で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #岐阜
```

**facebook**（リンク：https://kajisoku.jp/f-n-%E5%B2%90%E9%98%9C%E7%9C%8C-%E5%B2%90%E9%98%9C%E5%B8%82-%E9%87%8E%E4%B8%80%E8%89%B2-2026-12-02.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月3日 7:25ごろ、岐阜県岐阜市野一色で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```
