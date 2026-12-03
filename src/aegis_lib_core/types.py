"""種別 (EventKind) と経路 (SourceId) の語彙。

Node 版 aegis-lib-core の types.ts の移植。Python 版では種別・
経路は文字列で表すため、共用体の代わりに全件タプルを正とする
(並び順も Node 版と一致させる)。封筒 (A2sEventBase) 自体は
ハブ側が付けるため、ここには含めない (SPLIT-PLAN §7.5 の
最小基盤方針)
"""

# 📦 イベント種別 (27種別)
EVENT_KINDS: tuple[str, ...] = (
    "quake",
    "eew",
    "tsunami",
    "warning",
    "typhoon",
    "flood",
    "sediment",
    "tornado",
    "record-rain",
    "linear-rain",
    "volcano",
    "river",
    "dam",
    "heat",
    "evacuation",
    "quake-advisory",
    "weather-info",
    "power-outage",
    "telecom-outage",
    "tide",
    "lightning",
    # 🚢 海上警報 (aegis-lib-jma-xml)
    "marine-warning",
    # 🚢 海上予報 (aegis-lib-jma-xml)
    "marine-forecast",
    # 🌤️ 天気予報 (aegis-lib-jma-xml)
    "forecast",
    # 🔭 長期見通し (aegis-lib-jma-xml)
    "outlook",
    # 🚒 消防庁被害報 (aegis-lib-fdma-py)
    "fdma-report",
    # 🛣️ 道路通行止め (aegis-lib-road-closure-py)
    "road-closure",
)

# 📦 取り込み経路 (20経路)
SOURCE_IDS: tuple[str, ...] = (
    "p2p",
    "wolfx-ws",
    "wolfx-http",
    "jma",
    "jma-xml",
    "kawabou",
    "wbgt",
    "evac-portal",
    "evac-yahoo",
    "dmdss",
    "usgs",
    "emsc",
    "bmkg",
    "cwa",
    "power-outage",
    "telecom-outage",
    "tide",
    "jma-nowcast",
    # 🚒 消防庁「災害情報」(aegis-lib-fdma-py)
    "fdma",
    # 🛣️ 国土交通省「道路情報提供システム」+ NEXCO東日本発表 RSS
    # (aegis-lib-road-closure-py)
    "mlit-road",
)
