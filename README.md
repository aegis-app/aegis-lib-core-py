# aegis-lib-core (Python 版)

Aegis ハブ (aegis-alert-system) の種別ライブラリ群が共有する小さな基盤の
Python 版。Node 版 `aegis-lib-core` のうち、Python 版種別ライブラリが
必要とする最小限だけを移植したもの (版数は Node 版と揃える)。

## 内容

| モジュール | 内容 |
|---|---|
| `fetch` | JSON / テキスト取得 (User-Agent + 15秒タイムアウト。Node 版 fetch-json 相当) |
| `log` | ファミリー共通ログ形式 (`JST [LEVEL] [tag] 本文`) の整形と出力 |
| `util` | User-Agent、num_or_null (JavaScript の Number() 意味論に揃えた数値解釈)、depth_or_null (深さ解釈)、rounded_coord_key / eew_base_key (EEW の同一視キー規則。Wolfx の移植段で追加)、haversine_km (2点間距離。P2P の移植段で追加) |
| `error` | describe_error (例外を原因チェーンまで1行に展開。避難情報の移植段で追加) |
| `xml` | 最小 XML パーサと走査ヘルパ (parse_xml / XmlNode。電文共通部は含まない。jma-xml の Python 版の移植段で追加し、aegis-lib-jma-xml-py が使用) |
| `types` | 種別 (EVENT_KINDS、31種別) と経路 (SOURCE_IDS、24経路) の語彙 (Node 版 types 相当。封筒型は含まない) |

## あえて入れていないもの (最小に保つ判断)

- `fetch-text` の curl フォールバック (403 時)・送信プロキシ対応:
  必要とした種別 (停電・通信障害) の Python 版は既に存在し、
  curl フォールバックは aegis-lib-telecom-outage-py が自パッケージ
  内に実装したため、本パッケージの fetch には追加しない (最小移植
  のまま据え置く)
- イベント封筒 (A2sEventBase) の型: Python では各種別パッケージが
  dataclass で自前のイベント型を持ち、`to_dict()` で Node 版と同一の
  フィールド名 (camelCase) の辞書を返す形にしている

## 使い方

```python
from aegis_lib_core import fetch_json, log_warn

data = fetch_json("https://www.jma.go.jp/bosai/tidelevel/data/tide/tide_time.json", label="気象庁")
log_warn("取得結果が想定と違います", "tide")
```

依存は Python 標準ライブラリのみ (Python 3.11+)。

## テスト

```sh
python -m unittest discover -s tests   # 31件
```
