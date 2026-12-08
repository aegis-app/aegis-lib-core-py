"""種別 (EventKind) と経路 (SourceId) の語彙。

Node 版 aegis-lib-core の types.ts の移植。Python 版では種別・
経路は文字列で表すため、共用体の代わりに全件タプルを正とする
(並び順も Node 版と一致させる)。封筒 (A2sEventBase) 自体は
ハブ側が付けるため、ここには含めない (SPLIT-PLAN §7.5 の
最小基盤方針)
"""

# 📦 イベント種別 (31種別)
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
    # 📳 地震感知情報 (P2P地震情報 9611 のユーザ報告集計。
    # aegis-lib-p2p-py。ハブ判断記録 58)
    "userquake",
    # 🌧️ 危険度分布 (気象庁キキクル: 土砂災害・浸水害・洪水害の
    # 1kmメッシュ危険度を都道府県へ集約。ハブ判断記録 62)
    "hazard-risk",
    # 交通量異常 (国土交通省 xROAD の交通量データを直近28日
    # 中央値と比較して検知する異常。要因の帰属を必須とする。
    # aegis-lib-xroad-py)
    "traffic-anomaly",
    # 🌫️ 大気環境 (環境省「そらまめ君」の PM2.5: 都道府県が
    # 実施した注意喚起と、暫定指針の判断値 (5–7時平均 85 /
    # 5–12時平均 80 µg/m³) の実測超過を都道府県単位で表す。
    # ハブ内蔵変換、ハブ判断記録 64)
    "air-quality",
)

# 📦 取り込み経路 (24経路)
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
    # 🌧️ 危険度分布 (気象庁キキクルのタイル。ハブ判断記録 62。
    # 取り込みは当面ハブ内蔵で、雷と同じ jmatile 基盤の risk 系)
    "jma-risk",
    # 🚒 消防庁「災害情報」(aegis-lib-fdma-py)
    "fdma",
    # 🛣️ 国土交通省「道路情報提供システム」+ NEXCO東日本発表 RSS
    # (aegis-lib-road-closure-py)
    "mlit-road",
    # 国土交通省 xROAD の交通量データ (交通量異常検知。
    # aegis-lib-xroad-py)
    "xroad",
    # 🌫️ 環境省大気汚染物質広域監視システム「そらまめ君」
    # (PM2.5 の測定値と注意喚起の実施状況。ハブ内蔵変換、
    # ハブ判断記録 64)
    "soramame",
    # 🌊 PTWC (太平洋津波警報センター、NOAA/NWS) の CAP 津波
    # 情報 (tsunami 種別へ取り込む国外経路。ハブ内蔵変換、
    # ハブ判断記録 65)
    "ptwc",
)
