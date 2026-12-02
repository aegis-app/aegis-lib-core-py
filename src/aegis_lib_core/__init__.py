"""aegis-lib-core (Python 版): Aegis 種別ライブラリの共有基盤。

Node 版 aegis-lib-core のうち、Python 版種別ライブラリが必要と
する最小限 (取得・ログ・数値解釈) だけを移植したもの。全体計画は
リポジトリ群の親にある SPLIT-PLAN.md を参照。
"""

from .fetch import FETCH_TIMEOUT_SECONDS, FetchError, fetch_json, fetch_text
from .log import LogLevel, format_log_line, format_log_time, log_error, log_info, log_warn
from .util import USER_AGENT, num_or_null

__all__ = [
    "FETCH_TIMEOUT_SECONDS",
    "FetchError",
    "LogLevel",
    "USER_AGENT",
    "fetch_json",
    "fetch_text",
    "format_log_line",
    "format_log_time",
    "log_error",
    "log_info",
    "log_warn",
    "num_or_null",
]

__version__ = "0.1.0"
