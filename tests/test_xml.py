"""テスト: 汎用 XML パーサ (Node 版 aegis-lib-core の xml.ts の移植)。

DMDSS 移植段で初めて必要になったため、この段で core-py へ
追加した (SPLIT-PLAN §7.5)。気象庁電文の形 (名前空間つき・
属性・CDATA) と、壊れた XML でも例外にしない作法を固定する。
"""

import unittest

import _bootstrap  # noqa: F401
from aegis_lib_core import (
    child_of,
    child_text,
    descendants,
    first_descendant,
    join_texts,
    parse_xml,
    to_half_digits,
)

TELEGRAM = """<?xml version="1.0" encoding="UTF-8"?>
<Report xmlns="http://xml.kishou.go.jp/jmaxml1/">
  <Control><Title>緊急地震速報（予報）</Title><Status>通常</Status></Control>
  <Head><Title>緊急地震速報（予報）</Title><ReportDateTime>2026-11-26T08:57:19+09:00</ReportDateTime></Head>
  <Body><Earthquake><OriginTime>2026-11-26T08:56:40+09:00</OriginTime></Earthquake></Body>
</Report>
"""


class ParseXmlTest(unittest.TestCase):
    def test_要素と子要素とテキストを読む(self):
        root = parse_xml(TELEGRAM)
        self.assertIsNotNone(root)
        assert root is not None
        self.assertEqual(root.name, "Report")
        control = child_of(root, "Control")
        self.assertIsNotNone(control)
        assert control is not None
        self.assertEqual(child_text(control, "Title"), "緊急地震速報（予報）")
        self.assertEqual(child_text(control, "Status"), "通常")

    def test_名前空間つき要素もローカル名で読む(self):
        root = parse_xml('<jmx:Report xmlns:jmx="urn:x"><jmx:Head><jmx:Title>t</jmx:Title></jmx:Head></jmx:Report>')
        self.assertIsNotNone(root)
        assert root is not None
        self.assertEqual(root.name, "Report")
        head = child_of(root, "Head")
        self.assertIsNotNone(head)
        assert head is not None
        self.assertEqual(child_text(head, "Title"), "t")

    def test_属性はローカル名で復号して読む(self):
        root = parse_xml("""<Item type="a&amp;b" other='x'><Name>n</Name></Item>""")
        self.assertIsNotNone(root)
        assert root is not None
        self.assertEqual(root.attrs["type"], "a&b")
        self.assertEqual(root.attrs["other"], "x")

    def test_数値文字参照と_cdataとコメントと処理命令(self):
        root = parse_xml('<?xml version="1.0"?><A><!-- 注釈 --><B>&#x9707;&#x5EA6;</B><C><![CDATA[<生>]]></C></A>')
        self.assertIsNotNone(root)
        assert root is not None
        self.assertEqual(child_text(root, "B"), "震度")
        self.assertEqual(child_text(root, "C"), "<生>")

    def test_自己閉鎖要素と不一致な終了タグでも壊れない(self):
        root = parse_xml("<A><B/><C>text</D></A>")
        self.assertIsNotNone(root)
        assert root is not None
        self.assertEqual([c.name for c in root.children], ["B", "C"])
        self.assertEqual(child_text(root, "C"), "text")

    def test_ルートが無ければ_none(self):
        self.assertIsNone(parse_xml("plain text"))
        self.assertIsNone(parse_xml(""))

    def test_子孫探索と最初一致(self):
        root = parse_xml("<A><B><S>1</S></B><C><S>2</S></C></A>")
        self.assertIsNotNone(root)
        assert root is not None
        self.assertEqual([s.text for s in descendants(root, "S")], ["1", "2"])
        first = first_descendant(root, "S")
        self.assertIsNotNone(first)
        assert first is not None
        self.assertEqual(first.text, "1")

    def test_全角数字の半角化と本文連結(self):
        self.assertEqual(to_half_digits("震度５弱・１２"), "震度5弱・12")
        root = parse_xml("<A><T> 行1 </T><T>行1</T><T>行2</T></A>")
        self.assertIsNotNone(root)
        assert root is not None
        self.assertEqual(join_texts(descendants(root, "T")), "行1\n行2")


if __name__ == "__main__":
    unittest.main()
