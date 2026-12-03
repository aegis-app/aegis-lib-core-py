"""共通ユーティリティ (Node 版 aegis-lib-core の util の Python 版)。

📌 本モジュールは Python 版種別ライブラリが必要とする分だけを
移植したもの。User-Agent と numOrNull (数値解釈) に加え、EEW の
経路 (Wolfx) の Python 版を作る段で、深さ解釈 (depthOrNull) と
同一視キーの規則 (roundedCoordKey / eewBaseKey) を追加した。
これらは P2P・DMDSS・Wolfx の複数経路で一致が必須の規則のため、
Node 版と同じく共有基盤に置く。
"""

from __future__ import annotations

import math
import re
from decimal import ROUND_HALF_UP, Decimal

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


def depth_or_null(v: object) -> float | None:
    """深さの正規化 (Node 版 depthOrNull と同一)。

    負値は震源未確定時の不明センチネルなので None にする。
    0 は「ごく浅い」を表す正当な値なので保持する。
    """
    n = num_or_null(v)
    return n if n is not None and n >= 0 else None


def _js_to_fixed_1(x: float) -> str:
    """JavaScript の Number.prototype.toFixed(1) と同じ文字列にする。

    JS の仕様は「正確な値に最も近い n/10 を選び、同点では大きい方
    (絶対値での四捨五入)」。Decimal(float) は二進値の正確な10進
    展開を与えるため、ROUND_HALF_UP で量子化すると JS と一致する。
    Python の書式化 (銀行丸め) では 32.25 → "32.2" となり、JS の
    "32.3" と食い違うため、ここで明示的に再現する。
    """
    q = Decimal(x).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return format(q, "f")


def rounded_coord_key(lat: float | None, lon: float | None) -> str:
    """EEW・地震の同一視キー用の震央座標の丸め (Node 版と同一)。

    小数1桁に丸め、震源名の表記変更があってもキーが崩れないように
    する。座標が取れない場合は空文字。
    """
    if lat is None or lon is None:
        return ""
    return f"@{_js_to_fixed_1(lat)},{_js_to_fixed_1(lon)}"


def eew_base_key(
    event_id: str | None,
    origin_time: str,
    coord_key: str,
    hypo_name: str,
) -> str:
    """EEW の同一視キー (baseKey) を作る (Node 版 eewBaseKey と同一)。

    JMA のイベント ID (P2P 556 の issue.eventId と Wolfx の
    EventID で同値) が取れる場合はそれを同一性の軸にする。
    eventId が無い場合のみ発生時刻+座標 (座標が無ければ震源名)
    へフォールバックする。
    """
    if event_id:
        return f"eew-id:{event_id}"
    if coord_key:
        return f"eew-{origin_time}{coord_key}"
    return f"eew-{origin_time}-{hypo_name}"


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """2点間の距離 (km、ヒュベニの公式。Node 版 haversineKm と同一)。

    📌 P2P 551 の複数報グルーピング (震央座標の近接判定) で使う
    ため、P2P 経路の Python 版を作る段で追加した。Node 版と同じく
    共有基盤に置く (計算式が経路ごとに食い違うと同一視が崩れる)。
    """
    r = 6371.0
    p1 = lat1 * math.pi / 180
    p2 = lat2 * math.pi / 180
    dp = (lat2 - lat1) * math.pi / 180
    dl = (lon2 - lon1) * math.pi / 180
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))
