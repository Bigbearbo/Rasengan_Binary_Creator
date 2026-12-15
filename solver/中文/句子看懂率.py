"""句子看懂率：把每題切成子句，量讀者「看懂幾句」，不只看整題對錯（使用者 12-15 01:10「中文線…拆成句子看懂比例，
把驗收集拿去驗兩個不同的時間點」）。只印總數，不印題文／子句／標答，可用在不開封的驗收卷。

用法：
  python -B -X utf8 句子看懂率.py <題檔> [讀者 位置.py 路徑（預設＝本資料夾的 位置.py）] [--json 輸出.json]
  題檔：.jsonl（欄位 題目 或 題；標答 或 答；應拒 或 該拒答 可有可無）、.json（list，同欄位）、
        .txt（每行 概念|題|答，# 開頭略過；答寫 拒可／資訊不足／矛盾／None＝應拒）。
  舊版讀者：位置.py 會讀同資料夾的 字典補充.json，所以要連字典一起取出放同一個資料夾，例如（Bash，在 /h/Agent共用）：
        mkdir -p /tmp/舊 && git show <版本>:交換/中文原型/主線/位置.py > /tmp/舊/位置.py \
                          && git show <版本>:交換/中文原型/主線/字典補充.json > /tmp/舊/字典補充.json
     （位置.py 另外會讀 ..\..\中文字典\中文字典_候選.json；放 /tmp 時找不到會略過大字典類別，所以最好放在
       交換\中文原型\<任一子資料夾>\ 底下，例如 交換\中文原型\舊版量測\<版本>\。）

判法（每題）：
  子句＝讀者自己的切法：題目去掉句尾問號後，依 ，,。；; 切開；最後一段是問句，其餘是已知句（句尾 後／之後／以後 去掉）。
  1. 整題 接力() 有答案 → 每個已知句都算讀懂、問句讀懂。
  2. 接力() 拒答 → 另外叫通用讀法 讀轉移帳()，從例外的呼叫堆疊找它停在哪一句：
       - 停在已知句迴圈：之前處理過的句子（入帳或正確略過）＝讀懂；停的那句＝讀不懂（記拒因）；之後的句子＝沒讀到。
       - 已知句都過了、停在問句處理：已知句全讀懂，問句＝讀不懂。
       - 已知句和問句都過了、停在結算（帳不平、缺初始存量…）：已知句和問句都讀懂，題目層級是拒。
       - 讀轉移帳() 在切句前就拒（例如只有一句）：記「整題結構」，已知句全算沒讀到。
       - 讀轉移帳() 自己答得出來但 接力() 拒（主路先拒、不叫後備的舊版才會）：句子全算讀懂。
  題目層級：對／錯／拒；應拒題拒了＝對、答了＝錯。
  句子層核對（電腦Codex 口徑；題檔 jsonl／json 每題可選附）：
       "子句標註": [每個已知句一筆 {"人物": [..], "動作": "持有|得|失|給予", "物品": "..", "數量": N, "給出者": "..", "收到者": ".."}，
                    不核的句子放 null]，"問句標註": {"問誰": "..", "問什麼": ".."}
       只核答得出來的題（讀者輸出按 '原文' 行分段抽事實）；給出者／收到者對調＝讀錯：對調；其他欄不符＝讀錯：人物／動作／物品／數量；
       沒標註時只報「有完整事實（人物＋數量）」和「略過（背景）」的句數。
  讀不懂拒因只印抽象類別（去掉引號、括號內容和冒號前的具體人物物品）。
"""
from __future__ import annotations

import collections
import importlib.util
import json
import re
import sys
from pathlib import Path

讀者函式 = ("讀轉移帳", "_位置帳本體", "讀位置帳", "讀人群位置帳")
應拒標 = {"拒可", "資訊不足", "矛盾", "None", "", "拒"}


def 載入讀者(路徑: Path):
    規格 = importlib.util.spec_from_file_location("句子看懂率_讀者", 路徑)
    模組 = importlib.util.module_from_spec(規格)
    原 = sys.argv
    sys.argv = ["x"]
    try:
        規格.loader.exec_module(模組)
    finally:
        sys.argv = 原
    return 模組


def 讀題檔(路徑: Path):
    題們 = []
    if 路徑.suffix == ".txt":
        for 行 in 路徑.read_text(encoding="utf-8").splitlines():
            if not 行.strip() or 行.startswith("#") or "|" not in 行:
                continue
            標籤, 題, 答 = 行.strip().split("|")[:3]
            題們.append((題, 答, 答.strip() in 應拒標, (None, None), [標籤]))
        return 題們
    if 路徑.suffix == ".json":
        列 = json.loads(路徑.read_text(encoding="utf-8"))
    else:
        列 = [json.loads(行) for 行 in 路徑.read_text(encoding="utf-8").splitlines() if 行.strip()]
    for r in 列:
        題 = r.get("題目", r.get("題"))
        答 = r.get("標答", r.get("答"))
        應拒 = bool(r.get("應拒") or r.get("該拒答")) or 答 is None or (isinstance(答, str) and 答.strip() in 應拒標)
        概念 = r.get("概念", r.get("用到概念"))           # 十三任：概念欄（字串或清單）→ 交叉表用；沒有就 None
        概念 = [概念] if isinstance(概念, str) else (list(概念) if 概念 else None)
        題們.append((題, 答, 應拒, (r.get("子句標註"), r.get("問句標註")), 概念))
    return 題們


def 切句(文字: str):
    原子句 = [句.strip() for 句 in re.split(r"[，,。；;]", 文字.rstrip("？?")) if 句.strip()]
    if not 原子句:
        return [], ""
    *已知, 問 = 原子句
    return [re.sub(r"(?:之後|以後|後)$", "", 句) for 句 in 已知], 問


def 抽象拒因(因: str) -> str:
    # 十三任：吸附診斷拒因「句子缺持有或給予概念｜吸附：<子類>｜形：<詞性序列>」整段保留（子類＋形就是分布）
    if 診 := re.search(r"句子缺持有或給予概念｜吸附：[^｜]+｜形：[^｜]+", 因):
        return 診[0].removeprefix("句子缺持有或給予概念｜")[:60]
    因 = 因.split("｜")[-1]
    因 = re.sub(r"^(?:通用讀法|後備)：", "", 因)
    if "：" in 因:
        因 = 因.rsplit("：", 1)[-1] if re.search(r"'|（", 因.rsplit("：", 1)[0]) else 因
    因 = re.sub(r"'[^']*'|（[^）]*）|\{[^}]*\}", "", 因).strip(" ：")
    return 因[:40] or "（空）"


def 對應原句(片段: str, 已知: list[str]):
    for i, 句 in enumerate(已知):
        if 片段 == 句 or (片段 and (片段 in 句 or 句 in 片段)):
            return i
    return None


def 找停點(錯: BaseException, 已知: list[str]):
    """回 (處理過的原句序號集合, 停的原句序號或 None, 階段)；階段＝已知句／問句／結算／整題結構。"""
    框們 = []
    tb = 錯.__traceback__
    while tb is not None:
        框們.append(tb.tb_frame)
        tb = tb.tb_next
    有結算 = any(框.f_code.co_name == "結算存量" for 框 in 框們)
    for 框 in reversed(框們):
        if 框.f_code.co_name not in 讀者函式:
            continue
        區 = 框.f_locals
        讀者已知 = 區.get("已知")
        if not isinstance(讀者已知, list):
            continue
        if 框.f_code.co_name == "讀轉移帳" and "問身" in 區 or "問物" in 區 or "問地" in 區:
            return set(range(len(已知))), None, ("結算" if 有結算 else "問句")
        if 有結算 and 框.f_code.co_name != "讀轉移帳":
            return set(range(len(已知))), None, "結算"
        當前 = next((區[名] for 名 in ("句", "原") if isinstance(區.get(名), str) and 區[名] in 讀者已知), None)
        if 當前 is None:
            if 有結算:
                return set(range(len(已知))), None, "結算"
            continue
        位 = 讀者已知.index(當前)
        if 框.f_code.co_name == "讀轉移帳" and isinstance(區.get("序"), int):
            位 = 區["序"] - 1
        處理過 = {i for 片段 in 讀者已知[:位] if (i := 對應原句(片段, 已知)) is not None}
        停 = 對應原句(當前, 已知)
        處理過.discard(停)
        return 處理過, 停, "已知句"
    return set(), None, "整題結構"


動作對照 = {"給予": "轉移", "給": "轉移", "得": "增加", "取得": "增加", "失": "減少", "失去": "減少", "持有": "持有"}


def 抽句事實(輸出: str, 已知: list[str]):
    """接力() 輸出按 '原文' 行分段：每個已知句 → {人物, 動作, 物品, 數量, 給出者, 收到者}；問句 → {問誰, 問什麼}。"""
    句事實, 段 = {}, []
    問 = {}
    for 行 in 輸出.splitlines():
        if 行.startswith("'原文"):
            文 = re.sub(r"^'原文[^']*'\s*", "", 行)
            if (i := 對應原句(re.sub(r"(?:之後|以後|後)$", "", 文), 已知)) is not None and i not in 句事實:
                人 = set(re.findall(r"'(?:人|人集合|來源|去向)（([^）]+)）'", "\n".join(段)))
                動作 = ("轉移" if any("'轉移'" in x for x in 段) else "持有" if any("'持有'" in x for x in 段)
                      else "增加" if any("增加'" in x for x in 段) else "減少" if any("減少'" in x for x in 段)
                      else "比較" if any("比較" in x for x in 段) else "合計" if any("合計" in x for x in 段)
                      else "略過" if not 段 else "其他")
                物 = re.findall(r"'物體(?:集合)?（([^）]+)）'", "\n".join(段))
                數 = re.findall(r"'數量（(-?[0-9.]+)", "\n".join(段))
                給 = re.search(r"'來源（([^）]+)）' '去向（([^）]+)）'", "\n".join(段))
                句事實[i] = {"人物": 人, "動作": 動作, "物品": 物[0] if 物 else None, "數量": float(數[0]) if 數 else None,
                          "給出者": 給[1] if 給 else None, "收到者": 給[2] if 給 else None}
            段 = []
        elif 行.startswith("'所求' '新時間點'"):
            誰 = re.search(r"'(?:人集合|位置)（([^）]+)）'", 行)
            什 = re.search(r"'物體集合（([^）]+)）'", 行)
            問 = {"問誰": 誰[1].removesuffix("內部") if 誰 else None, "問什麼": 什[1] if 什 else None}
        else:
            段.append(行)
    return 句事實, 問


def 核句(讀: dict, 標: dict):
    """回 讀錯類別（None＝核對正確）。有產出事實但給出者／收到者對調＝讀錯（對調）。"""
    if 標.get("給出者") and 標.get("收到者") and (讀.get("給出者"), 讀.get("收到者")) == (標["收到者"], 標["給出者"]):
        return "對調"
    if 標.get("動作") and 動作對照.get(標["動作"], 標["動作"]) != 讀["動作"]:
        return "動作"
    if 標.get("人物") and not set(標["人物"] if isinstance(標["人物"], list) else [標["人物"]]) <= 讀["人物"]:
        return "人物"
    if 標.get("物品") and not (讀["物品"] and (標["物品"] in 讀["物品"] or 讀["物品"] in 標["物品"])):
        return "物品"
    if 標.get("數量") is not None and (讀["數量"] is None or abs(float(標["數量"]) - 讀["數量"]) > 1e-6):
        return "數量"
    return None


def 量(題們, 讀者):
    統 = collections.Counter()
    拒因 = collections.Counter()
    題層 = collections.Counter()
    核 = collections.Counter()
    二欄 = collections.Counter()   # 十三任（總指揮 12-15）：(停處子類, 讀子句真正的詞性形, 接力整體拒因)
    每題 = []      # 十三任：(概念們, 停處子類, 停在第幾句)：概念交叉表與停句分布用，只記計數用的標籤不記原字
    for 題, 答, 應拒, *標註 in 題們:
        子句標註, 問句標註 = (標註[0] if 標註 else (None, None))
        概念們 = 標註[1] if len(標註) > 1 else None
        # 跟 接力() 一樣：數字與漢字間的空白（「28 顆」）先拿掉，否則直接叫 讀轉移帳() 會讀成缺量
        題 = re.sub(r"(?<=[0-9])\s+(?=[一-鿿])|(?<=[一-鿿])\s+(?=[0-9])", "", str(題)).strip()
        已知, 問 = 切句(題)
        統["題數"] += 1
        統["子句"] += len(已知)
        統["問句"] += 1
        try:
            出 = 讀者.接力(題)
            接力因 = None
        except Exception as 錯:                               # noqa: BLE001
            出 = None
            接力因 = 抽象拒因(str(錯).split("｜通用讀法：")[0]) + "／通用：" + 抽象拒因(str(錯))   # 十三任：接力整體（含位置帳等）真正的拒因
        if 出 is not None:
            數 = re.findall(r"'答案' '數量（(-?\d+(?:\.\d+)?)", 出)
            if len(數) != 1:
                層 = "拒"
            elif 應拒:
                層 = "錯"
            else:
                try:
                    層 = "對" if abs(float(數[0]) - float(答)) < 1e-6 else "錯"
                except (TypeError, ValueError):
                    層 = "錯"
            題層[層] += 1
            每題.append((概念們, f"〔答出〕{層}", "答出"))
            統["讀懂"] += len(已知)
            統["問句讀懂"] += 1
            句事實, 問事實 = 抽句事實(出, 已知)
            統["有完整事實句"] += sum(1 for 事 in 句事實.values() if 事["人物"] and 事["數量"] is not None)
            統["略過句"] += sum(1 for 事 in 句事實.values() if 事["動作"] == "略過")
            if 子句標註:
                for i, 標 in enumerate(子句標註[:len(已知)]):
                    if not 標:
                        continue
                    核["標註句"] += 1
                    類 = 核句(句事實[i], 標) if i in 句事實 else "沒產出事實"
                    核["核對正確" if 類 is None else f"讀錯：{類}"] += 1
            if 問句標註:
                核["標註問句"] += 1
                錯處 = [鍵 for 鍵 in ("問誰", "問什麼") if 問句標註.get(鍵) and not (
                    問事實.get(鍵) and (問句標註[鍵] in 問事實[鍵] or 問事實[鍵] in 問句標註[鍵]))]
                核["問句核對正確" if not 錯處 else "問句讀錯：" + "、".join(錯處)] += 1
            continue
        題層["對" if 應拒 else "拒"] += 1
        try:
            讀者.讀轉移帳(題)
        except Exception as 錯:                               # noqa: BLE001
            處理過, 停, 階段 = 找停點(錯, 已知)
            子類 = 抽象拒因(str(錯)).split("｜")[0]
            實 = re.search(r"｜實形：(.+)$", str(錯))
            二欄[(子類, 實[1] if 實 else "—", 接力因 or "—")] += 1
            每題.append((概念們, (f"〔{階段}〕" if 階段 != "已知句" else "") + 子類,
                       f"第{停 + 1}句" if 階段 == "已知句" and 停 is not None else
                       "已知句（對不上原句）" if 階段 == "已知句" else 階段))
            統["讀懂"] += len(處理過)
            if 階段 == "已知句":
                統["讀不懂"] += 1
                統["沒讀到"] += len(已知) - len(處理過) - 1
                統["問句沒讀到"] += 1
                拒因[抽象拒因(str(錯))] += 1
            elif 階段 == "問句":
                統["問句讀不懂"] += 1
                拒因["〔問句〕" + 抽象拒因(str(錯))] += 1
            elif 階段 == "結算":
                統["問句讀懂"] += 1
                統["結算拒"] += 1
                拒因["〔結算〕" + 抽象拒因(str(錯))] += 1
            else:
                統["沒讀到"] += len(已知)
                統["問句沒讀到"] += 1
                統["整題結構拒"] += 1
                拒因["〔整題結構〕" + 抽象拒因(str(錯))] += 1
        else:
            統["讀懂"] += len(已知)
            統["問句讀懂"] += 1
            每題.append((概念們, "〔接力拒、讀轉移帳過〕", "讀轉移帳過"))
    return 統, 拒因, 題層, 核, 每題, 二欄


def 印交叉(每題, 結果):
    """十三任（總指揮 12-15）：① 概念 × 停處子類；② 停在第幾句分布（全體＋分概念）。只印計數與標籤，不印題目原字。"""
    def 句序(鍵):
        m = re.fullmatch(r"第(\d+)句", 鍵)
        return (0, int(m[1])) if m else (1, 鍵)
    停句 = collections.Counter(句 for _, _, 句 in 每題)
    結果["停在第幾句"] = {k: 停句[k] for k in sorted(停句, key=句序)}
    print("停在第幾句（全體）：" + "｜".join(f"{k} {停句[k]}" for k in sorted(停句, key=句序)))
    if not any(概 for 概, _, _ in 每題):
        return
    交叉 = collections.defaultdict(collections.Counter)
    分句 = collections.defaultdict(collections.Counter)
    for 概們, 子類, 句 in 每題:
        for 概 in 概們 or ["（無概念）"]:
            交叉[概][子類] += 1
            分句[概][句] += 1
    結果["概念×停處子類"] = {概: dict(c.most_common()) for 概, c in 交叉.items()}
    結果["概念×停在第幾句"] = {概: {k: c[k] for k in sorted(c, key=句序)} for 概, c in 分句.items()}
    print("概念 × 停處子類（一題多概念時每個概念各算一次）：")
    for 概, c in sorted(交叉.items(), key=lambda x: -sum(x[1].values())):
        print(f"  {概}（{sum(c.values())} 題）：" + "｜".join(f"{k} {v}" for k, v in c.most_common()))
    print("概念 × 停在第幾句：")
    for 概, c in sorted(分句.items(), key=lambda x: -sum(x[1].values())):
        print(f"  {概}：" + "｜".join(f"{k} {c[k]}" for k in sorted(c, key=句序)))


def 主程式(參數):
    if not 參數 or 參數[0] in ("-h", "--help"):
        print(__doc__)
        return
    題檔 = Path(參數[0])
    輸出 = None
    if "--json" in 參數:
        i = 參數.index("--json")
        輸出 = Path(參數[i + 1])
        參數 = 參數[:i] + 參數[i + 2:]
    讀者檔 = Path(參數[1]) if len(參數) > 1 else Path(__file__).with_name("位置.py")
    讀者 = 載入讀者(讀者檔.resolve())
    統, 拒因, 題層, 核, 每題, 二欄 = 量(讀題檔(題檔), 讀者)
    子 = 統["子句"] or 1
    結果 = {
        "讀者": str(讀者檔), "題數": 統["題數"],
        "子句總數": 統["子句"], "讀懂": 統["讀懂"], "讀懂率": round(統["讀懂"] / 子, 3),
        "讀不懂": 統["讀不懂"], "沒讀到": 統["沒讀到"],
        "問句讀懂率": round(統["問句讀懂"] / (統["問句"] or 1), 3),
        "問句讀不懂": 統["問句讀不懂"], "問句沒讀到": 統["問句沒讀到"],
        "讀到的問句讀懂率": round(統["問句讀懂"] / ((統["問句"] - 統["問句沒讀到"]) or 1), 3),
        "結算拒": 統["結算拒"], "整題結構拒": 統["整題結構拒"],
        "題目層級": dict(題層), "讀不懂拒因": dict(拒因.most_common()),
        "答出題的句子：有完整事實（人物＋數量）": 統["有完整事實句"], "答出題的句子：略過（背景）": 統["略過句"],
        "句子層核對": dict(核),
    }
    print(f"讀者 {讀者檔}")
    print(f"題數 {統['題數']}｜題目層級 對 {題層['對']}／錯 {題層['錯']}／拒 {題層['拒']}")
    print(f"子句 {統['子句']}｜讀懂 {統['讀懂']}（{結果['讀懂率']:.1%}）｜讀不懂 {統['讀不懂']}｜沒讀到 {統['沒讀到']}")
    print(f"問句讀懂 {統['問句讀懂']}/{統['問句']}（{結果['問句讀懂率']:.1%}；讀到的問句裡 {結果['讀到的問句讀懂率']:.1%}）"
          f"｜問句讀不懂 {統['問句讀不懂']}｜問句沒讀到 {統['問句沒讀到']}｜結算拒 {統['結算拒']}｜整題結構拒 {統['整題結構拒']}")
    print(f"答出題的句子：有完整事實（人物＋數量）{統['有完整事實句']}｜略過（背景）{統['略過句']}")
    if 核:
        print("句子層核對（題檔有 子句標註／問句標註 才有）：" + "｜".join(f"{k} {v}" for k, v in sorted(核.items())))
    print("讀不懂拒因：")
    for 因, 次 in 拒因.most_common():
        print(f"  {次:4d}  {因}")
    子類 = collections.Counter()
    for 因, 次 in 拒因.items():
        if 因.startswith("吸附："):
            子類[因.split("｜")[0]] += 次
    if 子類:
        結果["吸附子類"] = dict(子類.most_common())
        print("吸附子類合計（句子缺持有或給予概念 拆開）：")
        for 因, 次 in 子類.most_common():
            print(f"  {次:4d}  {因}")
    印交叉(每題, 結果)
    print("停處子類 ‖ 實形（讀子句真正的 詞性() 序列；卡〔字類〕＝切到這裡切不下去）‖ 接力整體拒因：")
    for (子類, 實, 接), 次 in 二欄.most_common():
        print(f"  {次:4d}  {子類} ‖ {實} ‖ {接}")
    結果["停處子類‖實形‖接力拒因"] = {" ‖ ".join(鍵): 次 for 鍵, 次 in 二欄.most_common()}
    # 十三任（總指揮 12-15）：卡〔漢〕的卡住原因合計（退路沒接的類別）＋卡段 jieba 詞性序列
    因計, 段計 = collections.Counter(), collections.Counter()
    for (_, 實, _), 次 in 二欄.items():
        if m := re.search(r"｜卡住原因：(.+)$", 實):
            因計[m[1]] += 次
        if m := re.search(r"｜卡段：([^｜]+)", 實):
            段計[m[1]] += 次
    if 因計:
        結果["卡住原因"], 結果["卡段詞性"] = dict(因計.most_common()), dict(段計.most_common())
        print("卡〔漢〕卡住原因合計：")
        for 因, 次 in 因計.most_common():
            print(f"  {次:4d}  {因}")
        print("卡段 jieba 詞性序列合計：")
        for 段, 次 in 段計.most_common():
            print(f"  {次:4d}  {段}")
    if 輸出:
        輸出.write_text(json.dumps(結果, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    主程式(sys.argv[1:])
