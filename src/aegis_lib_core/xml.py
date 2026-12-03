"""最小 XML パーサと読み取りヘルパ (Python 版)。

Node 版 aegis-lib-core の xml.ts (汎用部) の移植。気象庁防災情報
XML (電文) の読み取りに必要な範囲 (要素・属性・テキスト・
CDATA・コメント・処理命令) だけを扱う、名前空間に依存しない
最小の防御的パーサ。電文は jmaxml の名前空間つきだが、要素の
同一性は接頭辞を除いたローカル名で判定する。壊れた XML では
例外にせず、読めた範囲のツリーを返す (取り込みを止めないため)。

📌 電文共通部の読み取り (parseTelegramParts 等) は気象庁電文
固有のため本モジュールには含めない (Node 版と同じ切り分け。
jma-xml 系パッケージの分離時にそちらへ置く)。
📌 文字列の数え方: Node 版は UTF-16 コードユニット、Python は
コードポイントで数える。電文のテキストは BMP の範囲のため
実データでは一致する。
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class XmlNode:
    """XML ツリーの要素。"""

    # 🏷️ ローカル名 (名前空間接頭辞を除いた要素名)
    name: str
    # 🏷️ 属性 (キーもローカル名に正規化する)
    attrs: dict[str, str] = field(default_factory=dict)
    children: list[XmlNode] = field(default_factory=list)
    # 📝 直下のテキスト (子要素のテキストは含まない)
    text: str = ""


def _local_name(raw: str) -> str:
    """名前空間接頭辞を除いたローカル名にする。"""
    idx = raw.find(":")
    return raw[idx + 1 :] if idx >= 0 else raw


_ENTITY_RE = re.compile(r"&(#x?[0-9a-fA-F]+|lt|gt|amp|quot|apos);")


def _decode_entities(s: str) -> str:
    """XML エンティティを復号する。"""

    def repl(m: re.Match[str]) -> str:
        body = m.group(1)
        if body == "lt":
            return "<"
        if body == "gt":
            return ">"
        if body == "amp":
            return "&"
        if body == "quot":
            return '"'
        if body == "apos":
            return "'"
        try:
            code = int(body[2:], 16) if body[1] in "xX" else int(body[1:], 10)
            return chr(code)
        except (ValueError, OverflowError):
            return m.group(0)

    return _ENTITY_RE.sub(repl, s)


_TAG_NAME_RE = re.compile(r"^([^\s/>]+)")
_ATTR_RE = re.compile(r"""([^\s=/>]+)\s*=\s*(?:"([^"]*)"|'([^']*)')""")


def parse_xml(xml: str) -> XmlNode | None:
    """XML 文字列をツリーへ変換する。ルート要素が無ければ None。"""
    root = XmlNode(name="#root")
    stack: list[XmlNode] = [root]
    i = 0
    n = len(xml)
    while i < n:
        lt = xml.find("<", i)
        if lt < 0:
            stack[-1].text += _decode_entities(xml[i:])
            break
        if lt > i:
            stack[-1].text += _decode_entities(xml[i:lt])
        if xml.startswith("<!--", lt):
            end = xml.find("-->", lt + 4)
            i = n if end < 0 else end + 3
            continue
        if xml.startswith("<![CDATA[", lt):
            end = xml.find("]]>", lt + 9)
            inner = xml[lt + 9 :] if end < 0 else xml[lt + 9 : end]
            stack[-1].text += inner
            i = n if end < 0 else end + 3
            continue
        if xml.startswith("<?", lt):
            end = xml.find("?>", lt + 2)
            i = n if end < 0 else end + 2
            continue
        if xml.startswith("<!", lt):
            end = xml.find(">", lt + 2)
            i = n if end < 0 else end + 1
            continue
        gt = xml.find(">", lt + 1)
        if gt < 0:
            break
        tag_body = xml[lt + 1 : gt]
        i = gt + 1
        if tag_body.startswith("/"):
            # 🔚 終了タグ: 対応する開始タグまで巻き戻す (不一致でも壊さない)
            name = _local_name(tag_body[1:].strip())
            for d in range(len(stack) - 1, 0, -1):
                if stack[d].name == name:
                    del stack[d:]
                    break
            continue
        self_closing = tag_body.endswith("/")
        inner = tag_body[:-1] if self_closing else tag_body
        name_match = _TAG_NAME_RE.match(inner)
        if not name_match:
            continue
        node = XmlNode(name=_local_name(name_match.group(1)))
        attr_src = inner[name_match.end(1) :]
        for am in _ATTR_RE.finditer(attr_src):
            node.attrs[_local_name(am.group(1))] = _decode_entities(
                am.group(2) if am.group(2) is not None else (am.group(3) or "")
            )
        stack[-1].children.append(node)
        if not self_closing:
            stack.append(node)
    return root.children[0] if root.children else None


def child_of(node: XmlNode, name: str) -> XmlNode | None:
    """子要素から名前で探す。"""
    for c in node.children:
        if c.name == name:
            return c
    return None


def child_text(node: XmlNode, name: str) -> str:
    """子要素のテキスト (前後の空白を除く)。無ければ ""。"""
    child = child_of(node, name)
    return child.text.strip() if child is not None else ""


def descendants(node: XmlNode, name: str, out: list[XmlNode] | None = None) -> list[XmlNode]:
    """子孫要素を名前で全て集める (文書順)。"""
    if out is None:
        out = []
    for c in node.children:
        if c.name == name:
            out.append(c)
        descendants(c, name, out)
    return out


def first_descendant(node: XmlNode, name: str) -> XmlNode | None:
    """子孫要素から名前で最初に一致するものを探す。"""
    for c in node.children:
        if c.name == name:
            return c
        hit = first_descendant(c, name)
        if hit is not None:
            return hit
    return None


_FULLWIDTH_DIGITS = str.maketrans("０１２３４５６７８９", "0123456789")


def to_half_digits(s: str) -> str:
    """全角数字を半角化する (雨量・レベル等の数値抽出用)。"""
    return s.translate(_FULLWIDTH_DIGITS)


def join_texts(nodes: list[XmlNode]) -> str:
    """テキスト要素群の本文を連結する (重複は除く)。"""
    parts: list[str] = []
    for nd in nodes:
        t = nd.text.strip()
        if t and t not in parts:
            parts.append(t)
    return "\n".join(parts)
