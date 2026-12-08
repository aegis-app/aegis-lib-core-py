"""テスト: types の語彙 (Node 版 types.test.ts の鏡像)。

EVENT_KINDS / SOURCE_IDS の件数・一意性と、新規語彙 (v0.2.0:
海上・予報系4種別 + 消防庁被害報、経路 fdma。v0.3.0: 道路
通行止め、経路 mlit-road。v0.5.0: 地震感知情報・危険度分布、
経路 jma-risk — Node 版 v0.4.0 の userquake と v0.5.0 の
hazard-risk / jma-risk をまとめて移植。v0.8.0: 交通量異常・
大気環境、経路 xroad / soramame / ptwc — Node 版 v0.6.0 の
traffic-anomaly / xroad、v0.7.0 の air-quality / soramame、
v0.8.0 の ptwc をまとめて移植) の収録を固定する。
"""

import unittest

import _bootstrap  # noqa: F401
from aegis_lib_core import EVENT_KINDS, SOURCE_IDS


class TestVocabulary(unittest.TestCase):
    def test_event_kinds_count_and_unique(self):
        self.assertEqual(len(EVENT_KINDS), 31)
        self.assertEqual(len(set(EVENT_KINDS)), len(EVENT_KINDS))

    def test_event_kinds_include_v020_additions(self):
        for kind in ("marine-warning", "marine-forecast", "forecast", "outlook", "fdma-report"):
            self.assertIn(kind, EVENT_KINDS)

    def test_event_kinds_include_road_closure(self):
        self.assertIn("road-closure", EVENT_KINDS)

    def test_event_kinds_include_userquake_and_hazard_risk(self):
        for kind in ("userquake", "hazard-risk"):
            self.assertIn(kind, EVENT_KINDS)

    def test_event_kinds_include_traffic_anomaly(self):
        self.assertIn("traffic-anomaly", EVENT_KINDS)

    def test_event_kinds_include_air_quality(self):
        self.assertIn("air-quality", EVENT_KINDS)

    def test_source_ids_count_and_unique(self):
        self.assertEqual(len(SOURCE_IDS), 24)
        self.assertEqual(len(set(SOURCE_IDS)), len(SOURCE_IDS))

    def test_source_ids_include_fdma(self):
        self.assertIn("fdma", SOURCE_IDS)

    def test_source_ids_include_mlit_road(self):
        self.assertIn("mlit-road", SOURCE_IDS)

    def test_source_ids_include_jma_risk(self):
        self.assertIn("jma-risk", SOURCE_IDS)

    def test_source_ids_include_xroad(self):
        self.assertIn("xroad", SOURCE_IDS)

    def test_source_ids_include_soramame(self):
        self.assertIn("soramame", SOURCE_IDS)

    def test_source_ids_include_ptwc(self):
        self.assertIn("ptwc", SOURCE_IDS)


if __name__ == "__main__":
    unittest.main()
