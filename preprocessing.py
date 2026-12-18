import re


def is_blank_or_number(text):
    """感情を読み取る中身がない回答（空、1文字、数字だけ）なら True を返す。

    「5」のような数字だけの回答は、何点満点かが分からないので良し悪しを決められない。
    これはモデルに通さず、ニュートラルとして扱う。
    """
    text = text.strip()

    if len(text) < 2:
        return True

    return re.fullmatch(r"\d+", text) is not None
