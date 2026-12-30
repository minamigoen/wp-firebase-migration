# WordPressからFirebase Hostingへ、古いリンクを残す移行実習

一般社団法人 美波御塩 デジタル創生部

[法人noteで背景を読む](https://note.com/373goen/n/n9933228b9bf7) ｜ [実践記事](https://goen.or.jp/digital/blog/migration/) ｜ [移行設計](DESIGN.md) ｜ [AI作業手順](AGENTS.md) ｜ [入力例](routes.csv)

最初の目標は、古いパス2件に対して公開先のHTMLが存在することを確かめ、Firebase Hosting用の転送規則を作ることです。Python 3.10以上の標準ライブラリだけで動きます。ログインやネット接続、クラウド契約は不要です。

## 1. このフォルダーで実行する

~~~sh
python -m unittest -v
python build.py
~~~

テスト4件がOKになり、redirects.generated.json に302の規則が2件出れば成功です。既存ファイルを上書きしません。再実行時は --out review2.generated.json のように未使用の名前を指定します。

## 2. 自分のデータに置き換える

routes.csvを複製します。UTF-8、見出しは source,target,kind の順に固定します。1行目の例では /old/forms/ を /digital/blog/forms/ に転送します。public/digital/blog/forms/index.html が必要です。

| 列 | 意味 | 制約 |
|---|---|---|
| source | 旧パス | 先頭 /、重複不可。末尾の / の有無は区別 |
| target | 同一ホスト上の最終パス | 末尾 / が必要。複数記事の統合可 |
| kind | 編集方針 | revised は改訂、archive は記録保存 |

対象は英数字とピリオド、ハイフン、下線、スラッシュで構成された固定パスだけです。ルート、クエリ、URLエンコード、日本語、外部ドメイン、ワイルドカードは差し戻します。WordPressの ?p=123 などは別管理です。旧ホストを残す設計は [DESIGN.md](DESIGN.md) を参照してください。

~~~sh
python build.py --csv my-routes.csv --public my-public --out review.generated.json
~~~

## 3. 公開前に確認する

出力は設定の一部分です。既存のfirebase.jsonを置き換えず、対象サイトのhosting.redirectsへ差分を反映します。広いパターンの前に個別ルールを置きます。既存の規則との競合は自動検知しません。検証用のホストで最終ページまで確認します。承認後の301用ファイルは次のコマンドで別に作れます。

~~~sh
python build.py --permanent --out permanent.generated.json
~~~

これだけでは公開されません。本文の移植、DNS、独自ドメイン、アクセス権、認証、既存の転送は運用担当者が別途扱います。実データ、アカウント情報、アクセストークン、管理画面、非公開URLをこの公開リポジトリに置かないでください。

参考 [Firebase Hosting設定](https://firebase.google.com/docs/hosting/full-config?hl=ja) ・ [プレビューと公開](https://firebase.google.com/docs/hosting/test-preview-deploy?hl=ja)