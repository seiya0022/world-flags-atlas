# 国名と国旗の地図帳 / Flags & Nations Atlas

地域ごとに番号付きの地図で、国名・国旗・首都・国旗の由来・覚えるコツを順番に確認できる学習ツールです。197か国（＋フランス領ギアナ）、14地域、日本語／英語切り替え、クイズモード付き。

ビルドすると、外部ファイルなしで動く HTML ファイルが1つできます（地図データと国旗は埋め込み、d3 と topojson-client は CDN から読み込み）。

## 構成

```
data/
  countries.json           国ごとの情報（1か国1か所、ja/en を並べて保管）
  regions.json             地域の名前・表示範囲・所属国と番号順
  translations.lock.json   英語訳がどの日本語から訳されたかの記録（自動生成）
src/template.html          ページ本体（HTML/CSS/JS）
vendor/                    地図データ（world-atlas）と国旗 SVG（flag-icons）
build.py                   データを検査して dist/index.html を作る
```

## ビルド

```bash
python3 build.py
```

出力は `dist/index.html`（git 管理外）。Python 3 だけで動き、追加パッケージは不要です。

`public/` の中身（共有用画像 `og.png`、Cloudflare 用の `_headers`）は `dist/` にそのままコピーされます。

## Web 公開（Cloudflare Workers）

GitHub と連携すると、`main` に push するたびに Cloudflare がビルドして公開します。公開するフォルダ（`dist`）は `wrangler.jsonc` に書いてあります。Cloudflare の Worker の設定画面（Settings → Build）では次のように設定します。

| 項目 | 値 |
|---|---|
| Build command | `python3 build.py --strict` |
| Deploy command | `npx wrangler deploy` |

Worker の名前は `wrangler.jsonc` の `name`（`world-flags-atlas`）と同じにします。

公開 URL は `build.py` の `SITE_URL` に書いてあり、SNS で共有したときのタイトル・説明・画像（OGP タグ）に使われます。独自ドメインに移ったらここを書き換えます（環境変数 `SITE_URL` でも上書きできます）。

公開中のサイト: https://world-flags-atlas.zy2gtm7mn8.workers.dev/

共有用画像を作り直すときは `python3 tools/make_og.py` で `tools/og.svg` を作り、ブラウザで 1200×630 の PNG にして `public/og.png` を置き換えます。

## データの編集

### 国の情報を直す

`data/countries.json` の該当国を編集します。各項目は日本語と英語が隣り合っています。

```json
"td": {
  "id": "148",
  "name":    { "ja": "チャド", "en": "Chad" },
  "capital": { "ja": "ンジャメナ", "en": "N'Djamena" },
  "flag":    { "ja": "…", "en": "…" },
  "tip":     { "ja": "…", "en": "…" }
}
```

- `id` は地図データ（ISO 3166-1 数字コード）との対応。コソボは `XK`。
- `"territory": true` は国ではない地域（フランス領ギアナ）。一覧やクイズには出るが、「◯か国」の数には入らない。
- `label_point` は番号を置く位置 `[経度, 緯度]`。省略すると国の最大の陸地の中心に置きます。

### 国を別の地域に移す・番号順を変える

`data/regions.json` の `countries` 配列だけを編集します。配列の順番がそのまま地図上の番号になります。

### 翻訳の更新チェック

日本語を元の言語としています。日本語を書き換えると、ビルド時に英語を見直すべき項目が表示されます。

```
English may be out of date (1): td.tip
```

英語を直したら、記録を更新します。

```bash
python3 build.py --accept-translations
```

`python3 build.py --strict` は、古い英語訳が残っているとエラーで止まります。

ビルドは、国がどこかの地域にちょうど1回だけ入っているか、全項目に ja/en がそろっているか、国旗ファイルがあるかも検査します。

## 出典・ライセンス

- 地図: [world-atlas](https://github.com/topojson/world-atlas) 2.0.2（Natural Earth 1:50m）、ISC License — `vendor/world-atlas/LICENSE`
- 湖: [Natural Earth](https://www.naturalearthdata.com/) 1:50m lakes 5.1.2、パブリックドメイン — `vendor/natural-earth/README.md`
- 国旗: [flag-icons](https://github.com/lipis/flag-icons) 7.2.3、MIT License — `vendor/flag-icons/LICENSE`
- 国の解説文は AI が作成したもので、内容は1件ずつ確認されていません。
