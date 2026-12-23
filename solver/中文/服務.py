"""中文題的服務：一行 JSON 進（{"題": …}）、一行 JSON 出（{"答", "誰答", "說明"}）。Space 和本機共用這一支。主人：終端機 Claude 2026-12-23
自己一個程序：這裡的 吸附／解題 和英文引擎同名，放同一個程序會互相蓋掉。jieba 只載一次。"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def 主():
    出口, sys.stdout = sys.stdout, sys.stderr            # 別的模組亂印的字不混進答案
    import 串接
    for 行 in sys.stdin:
        if not 行.strip():
            continue
        try:
            r = 串接.解(json.loads(行)["題"])
            說 = (r["新"] or (None, ""))[1] if r["誰答"] != "舊" else r["舊"][1]
            出 = {"答": r["答"], "誰答": r["誰答"], "說明": 說}
        except Exception as e:      # noqa: BLE001  一題壞掉只壞那題
            出 = {"答": None, "誰答": None, "說明": "", "例外": f"{type(e).__name__}：{e}"[:300]}
        出口.write(json.dumps(出, ensure_ascii=False) + "\n")
        出口.flush()


if __name__ == "__main__":
    主()
