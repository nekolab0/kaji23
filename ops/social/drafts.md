# X 以外の SNS への投稿キュー（自動で毎回作り直す）

`site/nation.py` の `social_queue` が作る。中身は `ops/social/queue.json` と同じで、受付サーバーが API で投稿する（`docs/growth.md`）。
受付サーバーの投稿の仕組み（G2）と各配信先の Secret が入るまで、ここに出ても**投稿はされない**。
町名まで分かった「目立つ火事」だけ。発生から12時間を過ぎた火事は外す。X の文は `ops/x_drafts/latest.md`。

Muse の手で投稿する TikTok・YouTube ショート・note・はてなブログの週の素材は、週のまとめ（G8）ができたら `ops/social/weekly/` に出る。

## 千葉県柏市増尾（12月18日 13:15・期限 12月19日 1:15）

**bsky**（リンク：https://kajisoku.jp/f-o-62wsreg.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月18日 13:15ごろ、千葉県柏市増尾で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #柏市
```

**misskey**
```
【火事】12月18日 13:15ごろ、千葉県柏市増尾で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-o-62wsreg.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #柏市
```

**mastodon**
```
【火事】12月18日 13:15ごろ、千葉県柏市増尾で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-o-62wsreg.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #柏市
```

**threads**（リンク：https://kajisoku.jp/f-o-62wsreg.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月18日 13:15ごろ、千葉県柏市増尾で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月18日 13:15ごろ、千葉県柏市増尾で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #柏市
```

**facebook**（リンク：https://kajisoku.jp/f-o-62wsreg.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月18日 13:15ごろ、千葉県柏市増尾で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```

## 愛媛県松山市小坂4丁目（12月18日 11:38・期限 12月18日 23:38）

**bsky**（リンク：https://kajisoku.jp/f-n-1w562qf.html?utm_source=bsky&utm_medium=social&utm_campaign=fire_post）（画像あり）
```
【火事】12月18日 11:38ごろ、愛媛県松山市小坂4丁目で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。
#火事 #松山
```

**misskey**
```
【火事】12月18日 11:38ごろ、愛媛県松山市小坂4丁目で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-1w562qf.html?utm_source=misskey&utm_medium=social&utm_campaign=fire_post
#火事 #松山
```

**mastodon**
```
【火事】12月18日 11:38ごろ、愛媛県松山市小坂4丁目で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
https://kajisoku.jp/f-n-1w562qf.html?utm_source=mastodon&utm_medium=social&utm_campaign=fire_post
#火事 #松山
```

**threads**（リンク：https://kajisoku.jp/f-n-1w562qf.html?utm_source=threads&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月18日 11:38ごろ、愛媛県松山市小坂4丁目で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報はリンクから #火事
```

**instagram**（画像あり）
```
【火事】12月18日 11:38ごろ、愛媛県松山市小坂4丁目で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報は、プロフィールのリンクから町名で検索できます。
#火事 #松山
```

**facebook**（リンク：https://kajisoku.jp/f-n-1w562qf.html?utm_source=facebook&utm_medium=social&utm_campaign=fire_post）
```
【火事】12月18日 11:38ごろ、愛媛県松山市小坂4丁目で火事（住宅）が報道されました。近くの方は煙や通行止めにご注意ください。町名ごとの情報・目撃の共有はこちら
```
