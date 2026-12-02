"""共通ユーティリティ (Node 版 aegis-lib-core の util の Python 版)。

📌 本モジュールは Python 版種別ライブラリが必要とする最小限だけを
移植したもの。User-Agent と numOrNull (数値解釈) のみを持ち、
座標キー規則 (roundedCoordKey / eewBaseKey) などは、それを必要と
する種別 (地震系) の Python 版を作る段で追加する。
"""

from __future__ import annotations

import math
import re

# 📡 取得リクエストの User-Agent (提供元への名乗り。Node 版と同一文字列)
USER_AGENT = "aegis-alert-system/0.1 (+https://github.com/aegis-app)"

# 🔢 JavaScript の Number() が受け付ける10進表記の形
_JS_DECIMAL_RE = re.compile(r"^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$")
_JS_RADIX_RES = (
    (re.compile(r"^0[xX][0-9a-fA-F]+$"), 16),
    (re.compile(r"^0[bB][01]+$"), 2),
    (re.compile(r"^0[oO][0-7]+$"), 8),
)


def num_or_null(v: object) -> float | None:
    """数値に変換できる値だけを取り出し、それ以外は None にする。

    Node 版 numOrNull (JavaScript の Number() 意味論) と揃える:
    - 空文字・空白だけの文字列は未設定として None (Number("") === 0
      で 0 に化けるのを防ぐのは Node 版と同じ)
    - "0x10" のような基数表記も Number() と同様に解釈する
    - "1_000" や "1,000" は Number() が NaN にするため None
    - bool は JavaScript では数値でも文字列でもないため None
    """
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        try:
            n = float(v)
        except (OverflowError, ValueError):
            return None
        return n if math.isfinite(n) else None
    if isinstance(v, str):
        s = v.strip()
        if s == "":
            return None
        for pattern, base in _JS_RADIX_RES:
            if pattern.match(s):
                return float(int(s, base))
        if not _JS_DECIMAL_RE.match(s):
            return None
        try:
            n = float(s)
        except ValueError:
            return None
        return n if math.isfinite(n) else None
    return None
