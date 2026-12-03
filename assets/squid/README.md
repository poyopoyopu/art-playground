# RAINBOW RIVER のイカ

試作 RAINBOW RIVER(prototypes/rainbow-river.html)の「イカの見回り」で使うアオリイカ。

- 出典: Squid & Shrimp Kit(おっちゃんが2026-12-03に添付したzip)。ライセンスは CC0 1.0(LICENSE.txt)。three.js は含まない(ページの assets/vendor/three を使う。r187)
- 中身: `squid-kit.js`(キットのまま、手を加えていない)と `squid/aori.json`・`aori_dorsal/side/ventral.webp`(アオリイカの形と画像)だけ。コウイカ・エビ・エギ(餌木)は入れていない
- エギの画像が無いので、読み込むときに `egi/egi.json` が404になる。キットは見つからなければ何もしないので、そのままで動く(エギを使う動きは使っていない)
- イカは glb ではなく、読み込み時に画像と形の値から体を作り、毎フレーム頂点を動かす。数を増やすと重くなる(ページは既定3杯、`?sqn=` で最大6杯)
