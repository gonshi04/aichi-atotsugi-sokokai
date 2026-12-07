# 愛知県 壮行会 ― アトツギ甲子園 ― プレピッチ大会 告知サイト

- 開催：2027年1月18日（月）19:00〜21:00／デロイト トーマツ 名古屋事務所（JPタワー名古屋37階 セミナールームD）
- 本番：中部ブロック大会 2027年1月28日（木）中日ホール＆カンファレンス／決勝 2027年2月26日（金）
- 主催：愛知県アトツギ甲子園アンバサダー 中村慎吾／後援：愛知県、東京海上日動火災保険株式会社
- 確認用プレビュー（Claudeアーティファクト）：https://claude.ai/artifact/8acwbJC3hYEgRA4dAjpi4E

## フォルダ構成
| パス | 内容 |
|---|---|
| `src/template.html` | サイトの元テンプレート（デザイン・文言はここを編集） |
| `site/index.html` | 公開用の完成ファイル（build.py で生成。これをサーバーにアップロード） |
| `data/entrants.json` | 公式サイトから取得した愛知県のエントリー者情報（本文・写真つき） |
| `data/finalists.json` | 掲載する地方大会出場者の氏名リスト |
| `data/judges.json` | プレピッチ大会 審査員のプロフィール |
| `scripts/fetch_entrants.py` | 公式サイト https://atotsugi-koshien.go.jp/entrant/ から愛知県分を取得 |
| `scripts/build.py` | テンプレート＋出場者データ＋申込先URL → site/index.html |
| `gas/Code.gs` | 申込をGoogleスプレッドシートに保存する Apps Script |
| `config.json` | `{"form_endpoint": "Apps ScriptのウェブアプリURL"}`（未作成なら送信しないプレビュー版になる） |

## 更新手順
```
python3 scripts/fetch_entrants.py data/entrants.json 愛知
python3 scripts/build.py
```
出場者欄は **地方大会出場者のみ** を掲載する方針。公式発表（12月中旬予定）後、`data/finalists.json` の `names` に
愛知県の地方大会出場者の氏名を入れて build すると、写真・テーマ・本文つきで表示される（空の間は「発表後に掲載」）。
審査員は `data/judges.json`（写真は `data/photos/`、`crop` は [x, y, 一辺] の正方形切り抜き）。

## 申込フォーム → スプレッドシート
`gas/Code.gs` 冒頭の設置手順を参照。※Claudeアーティファクト版は外部送信ができないため、申込受付は自社公開版（site/index.html）で行う。
