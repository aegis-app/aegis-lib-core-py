"""テスト: types の語彙 (Node 版 types.test.ts の鏡像)。

EVENT_KINDS / SOURCE_IDS の件数・一意性と、v0.2.0 の新規語彙
(海上・予報系4種別 + 消防庁被害報、経路 fdma) の収録を固定する。
"""

import unittest

import _bootstrap  # noqa: F401
from aegis_lib_core import EVENT_KINDS, SOURCE_IDS


class TestVocabulary(unittest.TestCase):
    def test_event_kinds_count_and_unique(self):
        self.assertEqual(len(EVENT_KINDS), 26)
        self.assertEqual(len(set(EVENT_KINDS)), len(EVENT_KINDS))

    def test_event_kinds_include_v020_additions(self):
        for kind in ("marine-warning", "marine-forecast", "forecast", "outlook", "fdma-report"):
            self.assertIn(kind, EVENT_KINDS)

    def test_source_ids_count_and_unique(self):
        self.assertEqual(len(SOURCE_IDS), 19)
        self.assertEqual(len(set(SOURCE_IDS)), len(SOURCE_IDS))

    def test_source_ids_include_fdma(self):
        self.assertIn("fdma", SOURCE_IDS)


if __name__ == "__main__":
    unittest.main()
