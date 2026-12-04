"""語法模組總入口：外部（電腦Codex 的 pipeline、規則樹、#315 三層）只 import 這一支。

  import importlib.util; spec = importlib.util.spec_from_file_location("語法模組", r"H:\\Agent共用\\專案\\手搓算術\\語法模組\\api.py")
  gm = importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
  ctx = gm.units.UnitContext()
  gm.units.convert(2, "dollars", "cents", ctx)["prefix"]   # "乘 2 100"
  gm.fmt.render(Fraction(9, 4))                             # "2.25"
  gm.comparison.relate("add", {"target": 13, "quantity": 5}, "source")
  # {"value": Fraction(8), "prefix": "減 13 5", "status": "ok", ...}

各模組檔名都叫 模組.py，這裡用路徑分開載入，避免同名互蓋。
"""
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 核心  # noqa: E402,F401
from 核心 import INCONSISTENT, INSUFFICIENT, UNSUPPORTED, Refusal  # noqa: E402,F401


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


units = _load("語法模組_單位", HERE / "單位" / "模組.py")
fmt = _load("語法模組_輸出格式", HERE / "輸出格式" / "模組.py")
comparison = _load("語法模組_比較", HERE / "比較" / "模組.py")
transfer = _load("語法模組_移轉", HERE / "移轉" / "模組.py").create(comparison.solve)
partwhole = _load("語法模組_部分與整體", HERE / "部分與整體" / "模組.py").create(comparison.solve)
rates = _load("語法模組_速率", HERE / "速率" / "模組.py").create(units, comparison)
VERSION = "v0-20261125+comparison-v1+transfer-v1+partwhole-v1+linear-v1+rate-udg-v2"
