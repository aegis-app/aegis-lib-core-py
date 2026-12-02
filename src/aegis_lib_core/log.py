"""ログ出力 (Aegis ファミリー共通形式。Node 版 log の Python 版)。

形式: ``2026-12-02 14:19:33 JST [WARN] [cwa] 本文``
- 時刻は JST の壁時計表記
- レベルタグ [INFO]/[WARN]/[ERROR]
- ソースタグ (任意)

Node 版は logInfo → stdout、logWarn / logError → stderr へ出す
(console.log / console.warn / console.error)。本移植もそれに揃える。
"""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from typing import Literal
from zoneinfo import ZoneInfo

_JST = ZoneInfo("Asia/Tokyo")

LogLevel = Literal["INFO", "WARN", "ERROR"]


def format_log_time(d: datetime | None = None) -> str:
    """JST 壁時計表記にする。naive な datetime は UTC として扱う。"""
    if d is None:
        d = datetime.now(timezone.utc)
    elif d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.astimezone(_JST).strftime("%Y-%m-%d %H:%M:%S") + " JST"


def format_log_line(
    level: LogLevel,
    msg: str,
    tag: str | None = None,
    date: datetime | None = None,
) -> str:
    return f"{format_log_time(date)} [{level}]{f' [{tag}]' if tag else ''} {msg}"


def log_info(msg: str, tag: str | None = None) -> None:
    print(format_log_line("INFO", msg, tag))


def log_warn(msg: str, tag: str | None = None) -> None:
    print(format_log_line("WARN", msg, tag), file=sys.stderr)


def log_error(msg: str, tag: str | None = None) -> None:
    print(format_log_line("ERROR", msg, tag), file=sys.stderr)
