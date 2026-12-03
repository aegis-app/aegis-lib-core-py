"""テスト: aegis-lib-core (Python 版) の最小基盤。

数値解釈は Node 版 numOrNull (JavaScript の Number() 意味論) との
一致を固定する。取得は urlopen を差し替えて検証する。
"""

import io
import json
import unittest
import urllib.error
from datetime import datetime, timezone
from unittest import mock

import _bootstrap  # noqa: F401
from aegis_lib_core import (
    USER_AGENT,
    FetchError,
    depth_or_null,
    describe_error,
    eew_base_key,
    fetch_json,
    format_log_line,
    haversine_km,
    num_or_null,
    rounded_coord_key,
)


class NumOrNullTest(unittest.TestCase):
    def test_数値と文字列の解釈が_number_意味論と一致する(self):
        self.assertEqual(num_or_null(5), 5.0)
        self.assertEqual(num_or_null(-2.5), -2.5)
        self.assertEqual(num_or_null("12"), 12.0)
        self.assertEqual(num_or_null(" 1.5e2 "), 150.0)
        self.assertEqual(num_or_null("0x10"), 16.0)
        self.assertEqual(num_or_null("0b101"), 5.0)
        self.assertEqual(num_or_null(".5"), 0.5)

    def test_解釈できない値は_none(self):
        self.assertIsNone(num_or_null(""))
        self.assertIsNone(num_or_null("   "))
        self.assertIsNone(num_or_null("abc"))
        self.assertIsNone(num_or_null("1_000"))  # Number() は NaN
        self.assertIsNone(num_or_null("1,000"))
        self.assertIsNone(num_or_null(None))
        self.assertIsNone(num_or_null(True))  # bool は対象外
        self.assertIsNone(num_or_null(float("inf")))
        self.assertIsNone(num_or_null("Infinity"))  # 有限でないため
        self.assertIsNone(num_or_null([1]))


class LogFormatTest(unittest.TestCase):
    def test_ファミリー共通形式になる(self):
        line = format_log_line(
            "WARN",
            "本文",
            "cwa",
            datetime(2026, 12, 2, 5, 19, 33, tzinfo=timezone.utc),
        )
        self.assertEqual(line, "2026-12-02 14:19:33 JST [WARN] [cwa] 本文")

    def test_タグなしはタグを出さない(self):
        line = format_log_line(
            "INFO", "本文", None, datetime(2026, 12, 2, 0, 0, 0, tzinfo=timezone.utc)
        )
        self.assertEqual(line, "2026-12-02 09:00:00 JST [INFO] 本文")


class _FakeResponse:
    def __init__(self, body: bytes):
        self._body = body

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> "_FakeResponse":
        return self

    def __exit__(self, *exc: object) -> None:
        return None


class FetchJsonTest(unittest.TestCase):
    def test_jsonを取得し_uaを名乗る(self):
        seen = {}

        def fake_urlopen(req, timeout=None):
            seen["ua"] = req.get_header("User-agent")
            seen["timeout"] = timeout
            return _FakeResponse(json.dumps({"time": "x"}).encode())

        with mock.patch("urllib.request.urlopen", fake_urlopen):
            value = fetch_json("https://example.invalid/x.json", label="気象庁")
        self.assertEqual(value, {"time": "x"})
        self.assertEqual(seen["ua"], USER_AGENT)
        self.assertEqual(seen["timeout"], 15.0)

    def test_httpエラーは_node版と同じ文面の_fetch_error(self):
        def fake_urlopen(req, timeout=None):
            raise urllib.error.HTTPError(req.full_url, 503, "err", None, io.BytesIO(b""))

        with mock.patch("urllib.request.urlopen", fake_urlopen):
            with self.assertRaises(FetchError) as ctx:
                fetch_json("https://example.invalid/x.json", label="気象庁")
        self.assertEqual(
            str(ctx.exception), "気象庁が 503 を返しました (https://example.invalid/x.json)"
        )

    def test_jsonでない応答は_fetch_error(self):
        with mock.patch(
            "urllib.request.urlopen", lambda req, timeout=None: _FakeResponse(b"<html>")
        ):
            with self.assertRaises(FetchError):
                fetch_json("https://example.invalid/x.json", label="気象庁")


class DescribeErrorTest(unittest.TestCase):
    def test_単一の例外は文面だけ(self):
        self.assertEqual(describe_error(ValueError("形式を認識できませんでした")), "形式を認識できませんでした")

    def test_原因チェーンは矢印でつなぎ_後段に型名を付ける(self):
        try:
            try:
                raise ValueError("形式変更の疑い")
            except ValueError as e:
                raise RuntimeError("取得に失敗しました") from e
        except RuntimeError as e:
            self.assertEqual(
                describe_error(e), "取得に失敗しました ← ValueError: 形式変更の疑い"
            )

    def test_文字列の_code_属性は末尾に付ける(self):
        err = OSError("接続が切れました")
        err.code = "ECONNRESET"  # type: ignore[attr-defined]
        self.assertEqual(describe_error(err), "接続が切れました (ECONNRESET)")

    def test_例外でない値はそのまま文字列化(self):
        self.assertEqual(describe_error("文字列エラー"), "文字列エラー")
        self.assertEqual(describe_error(None), "")


if __name__ == "__main__":
    unittest.main()


class DepthOrNullTest(unittest.TestCase):
    def test_負値は不明センチネルとして_none_0は保持(self):
        self.assertIsNone(depth_or_null(-1))
        self.assertIsNone(depth_or_null("ごく浅い"))
        self.assertEqual(depth_or_null(0), 0)
        self.assertEqual(depth_or_null(10), 10)
        self.assertEqual(depth_or_null("60"), 60)


class CoordKeyTest(unittest.TestCase):
    def test_座標キーは_js_tofixed_の丸めで作る(self):
        # 📌 32.25 は二進で正確な同点値。JS の toFixed は "32.3"、
        # Python の書式化 (銀行丸め) は "32.2" になるため、JS 側へ
        # そろえた実装でなければキーが経路間で分裂する
        self.assertEqual(rounded_coord_key(32.25, 130.5), "@32.3,130.5")
        self.assertEqual(rounded_coord_key(24.65, 45.05), "@24.6,45.0")
        self.assertEqual(rounded_coord_key(None, 130.5), "")
        self.assertEqual(rounded_coord_key(32.3, None), "")

    def test_eew_base_keyは_event_id優先でフォールバックを持つ(self):
        self.assertEqual(
            eew_base_key("20261119022225", "2026/11/19 02:22:25", "@32.3,130.5", "熊本県"),
            "eew-id:20261119022225",
        )
        self.assertEqual(
            eew_base_key(None, "2026/11/19 02:22:25", "@32.3,130.5", "熊本県"),
            "eew-2026/11/19 02:22:25@32.3,130.5",
        )
        self.assertEqual(
            eew_base_key("", "2026/11/19 02:22:25", "", "熊本県"),
            "eew-2026/11/19 02:22:25-熊本県",
        )


class HaversineTest(unittest.TestCase):
    def test_node版と同値になる(self):
        # 📌 期待値は Node 版 haversineKm の実測 (35,135)-(36,136)
        self.assertAlmostEqual(haversine_km(35, 135, 36, 136), 143.38265213187307, places=9)
        self.assertEqual(haversine_km(32.3, 130.4, 32.3, 130.4), 0.0)
