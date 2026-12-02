"""テスト実行用の sys.path 準備 (ローカル開発用)。

パッケージをインストールせずに `python -m unittest discover -s tests`
で回せるよう、本リポジトリの src を sys.path へ足すだけの小物。
各テストモジュールの先頭で `import _bootstrap` する。
"""

import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))
