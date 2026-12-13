# RAINBOW RIVER の魚データ

`fish.glb` は、なちゃっと水族館の魚3Dモデル(CC0 1.0)から、RAINBOW RIVER(prototypes/rainbow-river.html)で使う分だけを軽くしてまとめたもの。

- 出典: https://cda-social.github.io/aquarium/models-gallery.html
- ライセンス: CC0 1.0(改変・再配布・商用利用可)
- 加工(2026-12-03 改訂): 各種を2つの形で入れた。遠く用=約1400面に間引き(ノード名そのまま、role: band)/近く用=元の形のまま(ノード名_hi、role: hi、Diveで近くに来た魚だけに使う)。テクスチャは横512pxのWebP(2つの形で共有)。独自の属性(_FIN/_PIV)は外し、EXT_meshopt_compression で圧縮(読むには assets/vendor/meshopt の MeshoptDecoder が要る。圧縮で位置が整数化されるので、ページ側でノードの変換を形に焼き戻している)。クロマグロは元の形、ぬいぐるみは約1800面。各ノードの extras に元の泳ぎの値(swim)、役割(role)、元の名前(base)、色相(hue、度)、帯での並び用の色相(hp)、匹数の目安(count)
- 色相: テクスチャの彩度×明るさが上位25%の画素の色相の平均(円の平均)。ネオンテトラ・カージナルテトラ・ニシキテグリ・ぬいぐるみのテトラは、赤と青の2色なので手で紫の側に置いた

## ひれの印 fins.bin(2026-12-03 追加)

`fish.glb` を作るときに外した元データの独自の属性(_FIN=部位・重み、_PIV=胸びれの付け根)を、`fish.glb` の各形の頂点ごとに写したもの(約0.58MB)。ページはこれで胸びれを羽ばたかせ、ほかのひれをはためかせる。
- 作り方: 元データ(なちゃっと水族館の魚GLB、おっちゃんが2026-12-03に添付したzip)から、`make-fins/dump.mjs` で `fish.glb` の頂点位置を書き出し(npm の @gltf-transform/core・extensions・meshoptimizer が要る)、`make-fins/build_fins.py`(numpy・scipy)で元データの一番近い点の印を写す。全163形で一番近い点とのずれは最大0.05mm
- 中身: [u32 JSONの長さ][JSON][頂点ごとに u8 種類, u8 重み]。種類 0=体 1=ひれ(はためく) 2=胸びれ(+Z側) 3=胸びれ(-Z側)。重みは、ひれ=体からの近さ(縁ほど1、体からの距離÷体長の12%)、胸びれ=元データの重み(付け根0〜先1)。JSONに形ごとの位置と左右の胸びれの付け根(pp/pn、模型の向き)
- 元データの _FIN の部位は 0体・1ひれ・4胸びれ・6目 だけで、胸びれ以外のひれには付け根が無い。_PIV は元データでは Z が上の向きなので (x, z, -y) に直して入れてある
- `fish.glb` を作り直したら、`fins.bin` も作り直すこと(頂点の数が合わない形は、ひれが動かないだけで壊れはしない)

## 入っている魚(色順、匹数の目安)

- nishikigoi — 色相360° / 4匹
- koi_kohaku — 色相1° / 5匹
- koi_showa — 色相2° / 4匹
- kinmedai — 色相3° / 6匹
- cherrybarb — 色相5° / 6匹
- amadai — 色相6° / 4匹
- swordtail — 色相6° / 6匹
- discus_red — 色相9° / 6匹
- discus_turq — 色相9° / 4匹
- itoyori — 色相9° / 4匹
- nodoguro — 色相10° / 4匹
- piranha — 色相10° / 4匹
- houbou — 色相11° / 4匹
- guppy — 色相12° / 4匹
- platy — 色相12° / 4匹
- hatatate — 色相12° / 4匹
- asianarowana — 色相12° / 4匹
- comet — 色相13° / 4匹
- azumanishiki — 色相13° / 7匹
- ryukin — 色相16° / 7匹
- oranda — 色相16° / 4匹
- ranchu — 色相17° / 4匹
- shubunkin — 色相17° / 4匹
- wakin — 色相17° / 4匹
- akahata — 色相18° / 4匹
- minokasago — 色相18° / 4匹
- youkihi — 色相19° / 4匹
- kakurekumanomi — 色相20° / 4匹
- oscar — 色相20° / 4匹
- pearlgourami — 色相21° / 4匹
- ugui — 色相21° / 4匹
- budai — 色相22° / 4匹
- dwarfgourami — 色相22° / 4匹
- kijihata — 色相24° / 6匹
- espei — 色相25° / 14匹
- akanehanagoi — 色相30° / 15匹
- germanram — 色相32° / 10匹
- medaka — 色相35° / 6匹
- sumatra — 色相35° / 4匹
- clownloach — 色相37° / 6匹
- dojou — 色相38° / 4匹
- magoi — 色相38° / 6匹
- oyanirami — 色相41° / 8匹
- koi_ogon — 色相42° / 4匹
- royalgramma — 色相43° / 6匹
- electricyellow — 色相45° / 7匹
- togecho — 色相46° / 4匹
- somewake — 色相47° / 5匹
- kagokakidai — 色相48° / 9匹
- fueyakko — 色相51° / 7匹
- kiirohagi — 色相52° / 4匹
- abeny — 色相53° / 7匹
- shiira — 色相55° / 19匹
- kyusen — 色相62° / 32匹
- shimaaji — 色相70° / 24匹
- tatejima — 色相73° / 8匹
- kihada — 色相74° / 6匹
- hiramasa — 色相76° / 32匹
- buri — 色相103° / 34匹
- debasuzume — 色相164° / 32匹
- napoleon — 色相175° / 32匹
- discus_blue — 色相190° / 32匹
- maiwashi — 色相191° / 6匹
- saba — 色相193° / 7匹
- kibinago — 色相195° / 7匹
- urumeiwashi — 色相197° / 17匹
- nishin — 色相203° / 14匹
- katakuchi — 色相203° / 10匹
- neonrainbow — 色相208° / 15匹
- sawara — 色相210° / 7匹
- miyuki — 色相211° / 4匹
- honsomewake — 色相212° / 14匹
- managatsuo — 色相218° / 18匹
- katsuo — 色相220° / 13匹
- nanyouhagi — 色相224° / 12匹
- zebradanio — 色相226° / 9匹
- rurisuzume — 色相228° / 32匹
- mandarin — 色相248° / 32匹
- cardinal — 色相272° / 32匹
- neontetra — 色相282° / 21匹

ほか: kuromaguro(捕食者)、plush_tetra・plush_blue(隠しキャラ、各1匹)

## 模様の合わせ目の直し fix_seams.py(2026-12-03 追加・同日やり直し)

おっちゃん「下はヒレの線？がきになるね」(下から見ると、お腹のふちに白っぽい点線が出ていた)。原因は、体の模様が画像の上の帯(多くの種で0〜200行、不透明な行は203まで)に巻きつけて貼ってあり、その合わせ目で縁の透明が混ざっていたこと(帯の上端は画像の下端=透明へ回り込み、下端は遠くの小さく描く絵で透明と混ざる)。
- 最初は画像の帯の下を塗り広げたが、ひれは「四角い板に、形の外を透明にした絵」なので、四角の中の透明まで塗ってしまい、ひれに切れ端がくっ付いた(おっちゃん「ヒレに変なのがくっ付いたよ」)。画像を塗るやり方はやめた
- 今のやり方: 画像も頂点も元のまま。JSONだけ書き換え、サンプラーを CLAMP にし、各マテリアルの extras.bodyV に帯の下端(0..1)を入れる。ページは、帯の中を読む所だけ不透明として扱い、帯の端の半ドット内側までしか読まない(ひれの島は帯より下なので変わらない)
- 頂点は触っていないので fins.bin はそのまま使える。`fish.glb` を作り直したら、`python3 assets/rainbow-river/fix_seams.py 元.glb fish.glb` をもう一度かけること

## 魚キットの14種 fish2.glb / fins2.bin(2026-12-04 追加)

おっちゃんが2026-11-13にリポジトリへ入れた `assets/fish-kit/`(なちゃっと氏のFish Kit、CC0 1.0)から、`fish.glb` に無い14種を同じ作りでまとめたもの(約1.2MB)。ページは `fish.glb` と両方を読む(読めなければ今までの魚だけで動く)。
- 入っている種(色相/匹数の目安): madai 8.9/6・kasago 20.7/4・shibudai 23.5/5・mebaru 32.5/4・kurodai 35.3/4・isaki 36.1/4・magochi 36.2/4・isaki_young 37.0/4・kamasu 40.3/4・aji 53.7/4・suzuki 200/4・tachiuo 205/2・onagagure 212.4/4・kuchibuto 215/4
- 遠く用(role: band)はキットの `_lo.glb`(約700面)、近く用(`_hi`、role: hi)はキットの元の形(約5000面)。テクスチャは1024×640→512×320のWebP(2つの形で共有)。_FIN/_PIVは外し、EXT_meshopt_compressionで圧縮
- 色相は fish.glb と同じ測り方(彩度×明るさ上位25%の画素の色相の円平均)。スズキ・タチウオ・クチブト(灰色・銀で色がまとまらない)は手で青の側(イワシの群れのあたり)に置いた。オナガグレは測った値のまま(212°)
- 作り方: `make-fish2/prep.py`(色相を測り、テクスチャを縮める)→ `make-fish2/build2.mjs`(npm の @gltf-transform/core・extensions・functions・meshoptimizer)→ `python3 fix_seams.py fish2_raw.glb fish2.glb` → `node make-fins/dump.mjs fish2.glb m2.json m2.bin` → m2.json の遠く用の base を `<id>_lo` に書き換え → `python3 make-fins/build_fins.py m2.json m2.bin assets/fish-kit/fish fins2.bin`(遠く用は `_lo.glb`、近く用は元の形から写すので、ずれは最大0.05mm)

## タップしたときの名前と説明 notes.js(2026-12-04 追加)

潜っている間に魚をタップすると出す、和名とひとこと説明(98件: 帯の魚・ぬいぐるみ2つ・クロマグロ・アオリイカ)。キーはノード名。説明は図鑑で広く知られていることだけを短く書いた

## なちゃっと氏の新しい魚 fish3.glb / fins3.bin(2026-12-13 追加)

ムーちゃんが2026-12-13になちゃっと水族館(https://cda-social.github.io/aquarium/models-gallery.html 、CC0 1.0)から取った新しい97種のうち、33種を帯に、4つをまぎれこみ(1匹ずつ)に入れたもの(約2.9MB、fins3.binは約0.23MB)。ページは3つ目として読む(読めなければ今までの魚だけで動く)。作りは fish2.glb と同じ(帯=`_lo`、近く用`_hi`=元の形、512×320 WebP共有、meshopt圧縮)。まぎれこみは元の細かい形1つだけ(role: plush)。
- 帯に入れた33種(色相/匹数の目安、*は手で置いた色相): demekin 16・kinki 10・betta 360・nenbutsu 17・nijimasu 19・ramynose 11・glowlight 23・oikawa_male 23・baratanago 300*・akahire 32・apisto 43・yamame 40・amago 44・iwana 42・kawamutsu 40・ayu 50・oikawa_female 51・yaritanago 39・motsugo 41・hakofugu 52*/3・tsunodashi 53/3・mongara 39/3・blackbass 80*・oikawa_male2 150*・congotetra 185*・sayori 195*・wakasagi 198*・ginbuna 200*・konoshiro 202*・sanma 205*・penguintetra 207*・tobiuo 215*・angelfish 235*/3(ほかは4匹)
- 選び方: 新しい97種の多くは茶色〜オレンジ(色相20〜50°)で、もう帯に多い色だった。全部入れると帯の暖色の所ばかり伸び、ファイルも約8MB増えるので、①帯に少ない色(紫・黄緑〜緑・青)を埋める種 ②川の魚とテトラ ③赤のはっきりした種 ④銀の魚(fish2と同じく青の側)に絞った
- 手で置いた色相: タイリクバラタナゴ(体の紫がかった光り方→紫の空きへ)、ブラックバス(黄緑)、オイカワ青緑(緑)、コンゴテトラ(虹色の体の青い所)、ハコフグ(黄色)、銀の魚とエンゼルフィッシュ(青の側)
- まぎれこみ(role: plush、1匹ずつ): taiyaki(たい焼き)・plush_turq(ぬいぐるみのディスカス赤。idはturqだが中身は赤)・rakugaki(落書きのマダイ)・chibidai(ちびのマダイ)。ページの plushHue で置く場所、PLUSH_CHIP で📖の色
- 入れていない種と理由: チンアナゴ・ニシキアナゴ・ゲーミングチンアナゴ(砂から体を出す魚で群れで泳がない)、タツノオトシゴ(立って泳ぐ。ひれの作りも別)、アカエイ・ヒラメ・マコガレイ(平たく、帯では板に見える)、ウナギ・マアナゴ・ウツボ(細長く、帯の動きに合わない)、ハリセンボン・ディスカス(丸く見える。今の帯でもディスカスは0匹にしている)、レッドビーシュリンプ(色の絵が無く、関節で動く別の作り)、コウイカ(形のデータが無い)、ほかの茶色・灰色の魚(色が帯に足されない)
- 作り方: `python3 make-fish3/prep3.py <元のGLBのフォルダ> <作業フォルダ>`(全種の色相を測りテクスチャを縮める)→ `node make-fish3/build3.mjs <元のGLBのフォルダ> <作業フォルダ> fish3_raw.glb` → `python3 fix_seams.py fish3_raw.glb fish3.glb` → `node make-fins/dump.mjs fish3.glb m3.json m3.bin` → m3.json の role が band の base を `<id>_lo` に書き換え → `python3 make-fins/build_fins.py m3.json m3.bin <元のGLBのフォルダ> fins3.bin`(ずれは最大0.02mm)
- 元のGLB(97種の .glb と _lo.glb)は、Googleドライブ「なちゃっと新しい魚」フォルダの nachat-part01〜09.zip

## 帯に入れなかった魚 fish4.glb / fins4.bin(2026-12-13 追加)

fish3.glb に入れなかった、なちゃっと氏の新しい魚の残りを使うためのファイル(約3.9MB、fins4.binは約0.27MB)。おっちゃん「2でやって」(形の変わった魚を潜ったときの脇役に)と「せっかくデータあるなら使いたいよねー」(残りの茶色・灰色の魚も)を受けて作った。ページは最初の表示に使わず、イカ・エビを読んだあとで後から読む(読めなければ今までどおり)。
- role: band(47種、帯に混ぜる)= aigo ainame blackmolly bluegill bora bristlenose donko gar garra gonzui hatahata hatchet herabuna hokke ikanago ishidai ishigakidai itou kamatsuka kamuruchi kanpachi kawahagi kobudai kue kuromutsu kusafugu madara mahata mahaze matoudai namazu otocinclus pandacory polypterus shimadojou shirogisu shiroguchi shirozake shishamo silverarowana sterbai suketoudara suzumedai torafugu tsubameuo umazurahagi yoshinobori。体長が30cm以上の種だけ近く用 `_hi`(元の形)も入れた(全部入れると約4.7MB)
- 帯の置き場所: 測った色相のままだと茶色の所ばかりに集まるので、灰色・銀の魚は青の側(ヘラブナ160°〜シログチ220°)、ほかの何種かは緑・紫の側へ手で置いた(build4.mjs の HUE_FIX)。ページでは帯の総数を増やさず、色の近い種(6匹以上いるもの、近い4種)から1匹ずつ譲ってもらって1〜3匹にする(体長10cm以下は3匹、50cm以上は1匹、ほかは2匹)。体の薄い色の所は、ほかの魚と同じくその場所の帯の色に少し染まる
- 入れていない種: グラスキャット(体のテクスチャがほとんど半透明で、帯の魚の描き方(alphaTest)では体が欠けて骨だけのように見える)、レッドビーシュリンプ(色の絵が無い)、コウイカ(形のデータが無い)
- role: side(12種、潜ったときの砂地の脇役)= chinanago nishikianago gamingchinanago(砂から顔を出す)・hirame makogarei(砂の上に寝る。模型の+Zが目のある側)・akaei(砂の上で輪を描く)・tatsunootoshigo(立って漂う)・unagi maanago utsubo(くねって泳ぐ)・harisenbon discus_pigeon(上の方を漂う)。匹数はページの SIDE_DEF
- 作り方: fish3 と同じ prep3.py の作業フォルダを使い `node make-fish4/build4.mjs <元のGLBのフォルダ> <作業フォルダ> fish4_raw.glb` → `python3 fix_seams.py fish4_raw.glb fish4.glb` → `node make-fins/dump.mjs fish4.glb m4.json m4.bin` → m4.json の role が band の base を `<id>_lo` に書き換え → `python3 make-fins/build_fins.py m4.json m4.bin <元のGLBのフォルダ> fins4.bin`(ずれは最大0.05mm)。node のスクリプトは @gltf-transform と meshoptimizer の入ったフォルダに置いて動かす
