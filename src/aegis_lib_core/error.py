"""エラーの1行展開 (Node 版 aegis-lib-core の error の Python 版)。

例外を原因チェーン (__cause__) まで1行に展開する。通信ライブラリ
の例外は本体の文面だけでは切り分けられない (DNS なのか接続
タイムアウトなのかが原因側にしか無い) ため、ログでは必ずこちらを
通す。例:
  取得に失敗しました ← TimeoutError: 制限時間内に接続できませんでした

📌 Node 版との対応: JavaScript の Error.name の役割は Python の
例外クラス名が担い、汎用名の扱いも揃える (JS の "Error" ⇔
Python の "Exception" は接頭辞を付けない)。code 属性 (文字列) が
あれば Node 版と同様に末尾へ付ける。
📌 本モジュールは避難情報 (aegis-lib-evacuation-py) の巡回ログが
例外の文面を必要とした段で追加した (SPLIT-PLAN §7 の「必要と
する種別の移植段で足す」方針)。
"""

from __future__ import annotations


def describe_error(err: object) -> str:
    """例外 (または任意の値) を原因チェーンまで1行に展開する。"""
    parts: list[str] = []
    cur: object = err
    for _ in range(4):
        if cur is None:
            break
        if isinstance(cur, BaseException):
            name = type(cur).__name__
            s = str(cur) or name
            if parts and name != "Exception" and not s.startswith(name):
                s = f"{name}: {s}"
            code = getattr(cur, "code", None)
            if isinstance(code, str) and code != "" and code not in s:
                s += f" ({code})"
            parts.append(s)
            cur = cur.__cause__
        else:
            parts.append(str(cur))
            break
    return " ← ".join(parts)
