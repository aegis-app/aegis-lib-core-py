"""JSON / テキスト取得 (User-Agent + タイムアウト)。

Node 版 aegis-lib-core の fetch-json に相当する最小移植。気象庁
bosai 系 JSON など「素の JSON を取るだけ」の経路向けで、作法は
Node 版と一致させる (User-Agent を名乗り、既定15秒で打ち切る)。

📌 Node 版 fetch-text にある curl フォールバック (403 時) や送信
プロキシ対応は本モジュールには追加しない。必要とした種別 (停電・
通信障害) の Python 版は既に存在し、curl フォールバックは
aegis-lib-telecom-outage-py が自パッケージ内に実装した。
本モジュールは urllib (標準ライブラリ) のみで実装し、
リダイレクト追従は urllib の既定動作に従う。
📌 エラーは FetchError に統一する。HTTP ステータスのメッセージ
形式 (``<label>が <status> を返しました (<url>)``) は Node 版と同一。
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from .util import USER_AGENT

# ⏱️ 取得タイムアウトの既定 (Node 版と同じ15秒)
FETCH_TIMEOUT_SECONDS = 15.0


class FetchError(Exception):
    """取得の失敗 (HTTP エラー・解釈失敗・通信エラー)。"""


def fetch_text(
    url: str,
    *,
    timeout: float = FETCH_TIMEOUT_SECONDS,
    label: str = "取得先",
    headers: dict[str, str] | None = None,
) -> str:
    """テキストを取得する。HTTP エラー・通信エラーは FetchError。"""
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, **(headers or {})},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            body: bytes = res.read()
    except urllib.error.HTTPError as e:
        raise FetchError(f"{label}が {e.code} を返しました ({url})") from e
    except urllib.error.URLError as e:
        raise FetchError(f"{label}の取得に失敗しました ({url}): {e.reason}") from e
    except TimeoutError as e:
        raise FetchError(f"{label}の取得がタイムアウトしました ({url})") from e
    return body.decode("utf-8")


def fetch_json(
    url: str,
    *,
    timeout: float = FETCH_TIMEOUT_SECONDS,
    label: str = "取得先",
    headers: dict[str, str] | None = None,
) -> Any:
    """JSON を取得して解釈する。HTTP エラー・解釈失敗は FetchError。"""
    text = fetch_text(url, timeout=timeout, label=label, headers=headers)
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise FetchError(f"{label}の応答を JSON として解釈できませんでした ({url}): {e}") from e
