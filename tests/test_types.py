"""テスト: types の語彙 (Node 版 types.test.ts の鏡像)。

EVENT_KINDS / SOURCE_IDS の件数・一意性と、新規語彙 (v0.2.0:
海上・予報系4種別 + 消防庁被害報、経路 fdma。v0.3.0: 道路
通行止め、経路 mlit-road) の収録を固定する。
"""

import unittest

import _bootstrap  # noqa: F401
from aegis_lib_core import EVENT_KINDS, SOURCE_IDS


class TestVocabulary(unittest.TestCase):
    def test_event_kinds_count_and_unique(self):
        self.assertEqual(len(EVENT_KINDS), 27)
        self.assertEqual(len(set(EVENT_KINDS)), len(EVENT_KINDS))

    def test_event_kinds_include_v020_additions(self):
        for kind in ("marine-warning", "marine-forecast", "forecast", "outlook", "fdma-report"):
            self.assertIn(kind, EVENT_KINDS)

    def test_event_kinds_include_road_closure(self):
        self.assertIn("road-closure", EVENT_KINDS)

    def test_source_ids_count_and_unique(self):
        self.assertEqual(len(SOURCE_IDS), 20)
        self.assertEqual(len(set(SOURCE_IDS)), len(SOURCE_IDS))

    def test_source_ids_include_fdma(self):
        self.assertIn("fdma", SOURCE_IDS)

    def test_source_ids_include_mlit_road(self):
        self.assertIn("mlit-road", SOURCE_IDS)


if __name__ == "__main__":
    unittest.main()
