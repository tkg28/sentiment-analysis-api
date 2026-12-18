# Sentiment Analysis API

日本語の文を受け取り、「ネガティブ」「ニュートラル」「ポジティブ」のどれかと確信度を返す API です。Flask で動きます。

判定には、日本語の BERT を微調整したモデルを使います。モデルの学習の処理は [sentiment-analysis-ml](https://github.com/tkg28/sentiment-analysis-ml) にあります。高校のチームで作ったアンケートアプリ Feedo で、自由記述の回答の感情を分ける部分を担当しました。この API は、その判定の部分だけを単独で動くように抜き出したものです。

## ファイル

| ファイル | 内容 |
| --- | --- |
| `app.py` | リクエストを受け取り、入力を確かめて `predict_sentiment` を呼ぶ |
| `model_utils.py` | モデルの読み込みと判定 |
| `preprocessing.py` | モデルに通さない回答（空、1文字、数字だけ）の判定 |
| `config.py` | 最大の長さなどの設定 |

## モデルの用意

モデルのファイル（約 440MB）はリポジトリに入れていません。[sentiment-analysis-ml](https://github.com/tkg28/sentiment-analysis-ml) の `train.py` で作った `model/` フォルダを、このフォルダの中に置きます。

```
sentiment-analysis-api/
├── app.py
├── model/
│   ├── config.json
│   ├── model.safetensors
│   ├── tokenizer_config.json
│   └── vocab.txt
└── ...
```

## 動かし方

Python 3.12 で確かめています。

```bash
python -m venv .venv
.venv\Scripts\activate        # macOS / Linux では source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

`http://127.0.0.1:5001` で待ち受けます。

## API

### `POST /predict`

リクエスト:

```json
{ "text": "朝食がおいしかったです" }
```

レスポンス:

```json
{ "sentiment": "ポジティブ", "confidence": 0.9522 }
```

値は、sentiment-analysis-ml の `train.py` で作ったモデルで試したときのものです。モデルを学習し直すと変わります。

`confidence` は、モデルが出した3つのクラスの確率のうち、一番大きいものです。

空、1文字、数字だけ（「5」など）の文は、モデルに通さずに `{"sentiment": "ニュートラル", "confidence": null}` を返します。モデルに通していないので、確信度はありません。

PowerShell から試すときは次のようにします。

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:5001/predict -Method Post -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes('{"text": "朝食がおいしかったです"}'))
```

### エラー

| 状況 | ステータス |
| --- | --- |
| `text` がない、または文字列でない | 400 |
| `text` が 2,000 文字を超える | 400 |
| リクエストが 16KB を超える | 413 |

## 設定（環境変数）

| 変数 | 既定 | 内容 |
| --- | --- | --- |
| `HOST` | `127.0.0.1` | 待ち受けるアドレス。コンテナなどで外から接続するときは `0.0.0.0` にする |
| `PORT` | `5001` | 待ち受けるポート |
| `ALLOWED_ORIGINS` | なし | ブラウザから直接呼ぶサイト（カンマ区切り）。未設定ならどのサイトにも CORS を許可しない。サーバーから呼ぶ場合は設定不要 |

## 判定の前の処理を変えた理由

前の版には、モデルに通す前の処理が2つありました。どちらも学習データで測ったうえで、次のように変えました。

- 短い回答の規則: 5文字以下で「最高」「最悪」「好き」「嫌い」を含まない文を、モデルに通さずにニュートラルにしていました。学習データの5文字以下の 23 行に当てると、20 行をニュートラルにし、そのうちラベルもニュートラルだったのは 5 行だけでした（「楽しかった」「また来たい」もニュートラルになります）。そこで、感情を読み取る中身がない回答（空、1文字、数字だけ）だけをモデルに通さないようにしました。
- 記号の置き換え: 「！」や「？」の連続を「!!!」「???」に置き換えていました。「！」か「？」を含む学習データの 192 文を、手元に残っている学習済みモデル（v4）に置き換えありとなしで通したところ、答えが変わった文はありませんでした。効果を確かめられなかったので外しました。ただし、この 192 文には v4 の学習に使った文が含まれます。

モデルに渡す長さは、学習と同じ 128 トークンにそろえています（`config.py` の `MAX_LENGTH`）。前の版はこの値を使っておらず、512 トークンまで読んでいました。
