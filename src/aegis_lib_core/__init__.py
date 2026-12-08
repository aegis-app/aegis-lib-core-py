"""aegis-lib-core (Python 版): Aegis 種別ライブラリの共有基盤。

Node 版 aegis-lib-core のうち、Python 版種別ライブラリが必要と
する最小限 (取得・ログ・数値解釈・エラー展開・種別/経路の語彙)
だけを移植したもの。全体計画はリポジトリ群の親にある
SPLIT-PLAN.md を参照。
"""

from .error import describe_error
from .types import EVENT_KINDS, SOURCE_IDS
from .fetch import FETCH_TIMEOUT_SECONDS, FetchError, fetch_json, fetch_text
from .log import LogLevel, format_log_line, format_log_time, log_error, log_info, log_warn
from .util import (
    USER_AGENT,
    depth_or_null,
    eew_base_key,
    haversine_km,
    num_or_null,
    rounded_coord_key,
)
from .xml import (
    XmlNode,
    child_of,
    child_text,
    descendants,
    first_descendant,
    join_texts,
    parse_xml,
    to_half_digits,
)

__all__ = [
    "EVENT_KINDS",
    "FETCH_TIMEOUT_SECONDS",
    "FetchError",
    "LogLevel",
    "SOURCE_IDS",
    "USER_AGENT",
    "XmlNode",
    "child_of",
    "child_text",
    "depth_or_null",
    "descendants",
    "describe_error",
    "eew_base_key",
    "fetch_json",
    "fetch_text",
    "first_descendant",
    "format_log_line",
    "format_log_time",
    "haversine_km",
    "join_texts",
    "log_error",
    "log_info",
    "log_warn",
    "num_or_null",
    "parse_xml",
    "rounded_coord_key",
    "to_half_digits",
]

__version__ = "0.5.0"
