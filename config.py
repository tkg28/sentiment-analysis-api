# トークン化で読む最大の長さ。学習（sentiment-analysis-ml の train.py）と同じ値にする
MAX_LENGTH = 128

# 1回の判定で受け付ける文章の長さ（文字数）。長すぎる文章で処理が重くなるのを防ぐ
MAX_TEXT_CHARS = 2000

# 受け付けるリクエストの大きさ（バイト）
MAX_REQUEST_BYTES = 16 * 1024
