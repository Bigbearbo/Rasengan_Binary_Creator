"""串接：新讀法先讀，「讀不懂」才問舊的 位置.py；「衝突」保留拒因，不准舊路蓋掉。主人：視窗Claude（視窗opus10號／Opus 5.6）2026-12-23
（分開讀不懂和衝突＝電腦Codex 12-23 11:28 的建議，Claude 同意）
兩路分記：{"答", "誰答", "新": (答, 說明), "舊": (答, 說明) 或 None}。開關 中文讀法＝串接（預設）｜新｜舊"""
import os, re, sys
_夾 = os.path.dirname(os.path.abspath(__file__))
if _夾 not in sys.path: sys.path.insert(0, _夾)
import 解題

_位置 = None


def _舊讀(題):
    """位置.py 的 接力；答案只取最後一行「答案」。"""
    global _位置
    if _位置 is None:
        路 = os.environ.get("中文舊讀法夾") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(解題.語法夾))), "交換", "中文原型", "主線")
        if 路 not in sys.path: sys.path.append(路)
        try: import 位置
        except Exception as e: return None, f"舊讀法載不進來：{type(e).__name__} {e}"
        _位置 = 位置
    try: 文 = _位置.接力(題)
    except Exception as e: return None, f"{type(e).__name__}：{str(e)[:90]}"
    行 = [x for x in 文.splitlines() if "答案'" in x and "答案來源" not in x]
    數 = re.findall(r"-?\d+(?:\.\d+)?(?:/\d+)?", 行[-1]) if 行 else []
    return (數[0] if 數 else None), (行[-1] if 行 else 文[-120:])


def 解(題):
    法 = os.environ.get("中文讀法", "串接")
    try: 題 = 解題.D.發生的(題)                                                       # 還沒發生的事不進現在的帳；新舊讀法看同一份
    except 解題.拒 as e: return {"答": None, "誰答": None, "新": (None, f"衝突：{e}"), "舊": None}
    新 = None if 法 == "舊" else 解題.解(題)
    if 新 and (新[0] is not None or 法 == "新" or 新[1].startswith("衝突：")):
        return {"答": 新[0], "誰答": "新" if 新[0] is not None else None, "新": 新, "舊": None}
    舊 = _舊讀(題)
    return {"答": 舊[0], "誰答": "舊" if 舊[0] is not None else None, "新": 新, "舊": 舊}


if __name__ == "__main__":
    for q in sys.argv[1:]: print(q, 解(q), sep="\n")
