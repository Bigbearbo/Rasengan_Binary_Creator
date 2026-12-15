"""中文思考迴圈（Claude 中文主詞十任起，12-15；複述卡 12-15 總指揮核准）。

使用者 12-15 01:12：「思考迴圈可以搬過來」。英文 `語法模組\\思考迴圈.py` 的骨架：看手上有哪些工具 → 選下一步 → 說一句短句 → 讀回驗證。
- 是：讀者兩層（舊主路、通用讀法 讀轉移帳()）都拒答時的最後一個出口。格子取讀者停下前已讀懂的事實＋停住那幾句的數；
      工具、帳、選工具的迴圈都 import 英文 思考迴圈（帳／_想／工具表：率乘·求總、率乘·求底…），不複製邏輯。
- 不是：不另寫一套中文讀題、不另開一本帳。算出的那一格改寫成中文讀者最穩的說法，接回原題交 接力() 重讀；
      讀回的帳裡要真的有這筆數量、整題答得出來才採用，否則拒（0 錯優先）。
- 兩種帳：
  人的帳（十任）：停在 讀轉移帳()；主詞＝前文唯一的持有人；穩句「X又得到了 N 元／X又用掉了 N 張」。
  地點的帳（十一任）：停在 讀位置帳()（容器、地點、店家）；只有一個存放處；穩句「又放進去 N 個／又拿出 N 朵」；
      問句沒寫地點（還剩下幾朵）、題中沒有人、開頭是「X＋動詞＋N」的存放處 → 問句補上 X（標猜）。
- 停住的句子（最多連續兩句）要剛好是「一筆每量（每天存 15 元、每束用 8 朵）＋一筆件數（存了 6 天、包了 5 束）」，兩個數都要用到。
開關：環境變數 中文思考迴圈=0 關（新概念預設開）。
"""
from __future__ import annotations

import os
import re
import sys
from fractions import Fraction as F
from pathlib import Path

_語法模組 = Path(__file__).resolve().parents[3] / "專案" / "手搓算術" / "語法模組"
_英 = None
_進行中 = False


def 開():
    return os.environ.get("中文思考迴圈", "1") != "0"


def _英迴圈():
    global _英
    if _英 is None:
        if str(_語法模組) not in sys.path:
            sys.path.insert(0, str(_語法模組))
        import 思考迴圈 as 英          # noqa: E402  共用英文那份：帳、_想、工具表
        _英 = 英
    return _英


def _框(錯, 函式名):
    tb, 框 = 錯.__traceback__, None
    while tb is not None:
        if tb.tb_frame.f_code.co_name == 函式名:
            框 = tb.tb_frame
        tb = tb.tb_next
    return 框


def _停點(讀者, 題):
    """叫 讀轉移帳()，從例外的呼叫堆疊取它停下時的狀態；答得出或停在別處回 None。"""
    try:
        讀者.讀轉移帳(題)
    except ValueError as 錯:
        框 = _框(錯, "讀轉移帳")
        if 框 is None:
            return None
        區 = 框.f_locals
        if "問身" in 區 or not isinstance(區.get("序"), int) or not isinstance(區.get("已知"), list):
            return None
        return {"已知": list(區["已知"]), "序": 區["序"], "最近": 區.get("最近"), "初始人": set(區.get("初始人") or ())}
    return None


def _讀得懂(讀者, 句):
    try:
        讀者.角色動詞(句)
        return True
    except ValueError:
        return False


def _方向(讀者, 窗, 地點=False):
    """停住句子的動詞方向：得（字典 取得／大字典 動作類＝得到）、失（失去）；兩種都有或都沒有 → None。
    人的帳：放入／取出（裝、放）是容器的方向，對人沒有意義（「每盒裝 6 塊，裝了 3 盒送人」不是阿姨多了），給予／送人也不收。
    地點的帳：放入＝得、取出＝失、送人／送去／運走＝東西離開這裡＝失；給予（給誰）仍不收。"""
    向 = set()
    for 類 in ("得", "失"):
        if (讀者.得失詞形[類] and 讀者.得失詞形[類].search(窗)) or (讀者.單字得失詞形[類] and 讀者.單字得失詞形[類].search(窗)):
            向.add(類)
    入 = bool(讀者.放入概念詞 and re.search(讀者.放入概念詞, 窗))
    取 = bool(讀者.取出概念詞 and re.search(讀者.取出概念詞, 窗))
    離 = bool(re.search(r"送人|送去|運走", 窗))
    if re.search(讀者.數量詞形["給予"].pattern, 窗):
        return None
    if not 地點 and (入 or 取 or 離):
        return None
    if 地點:
        if 離 and "得" not in 向:
            return "失"                 # 裝了 3 盒送人／裝箱運走：裝是包裝動作，送人／運走才是去向
        if 入 and 取:
            return None
        if 取:
            向.add("失")
        elif 入:
            向.add("得")
    if not 向:
        大 = Path(讀者.__file__).resolve().parents[2] / "中文字典" / "中文字典_候選.json"
        if 大.exists():
            import json
            屬 = json.loads(大.read_text(encoding="utf-8")).get("動詞.應用題動作", {}).get("詞屬性", {})
            for 字 in set(re.sub(r"[0-9每了]", "", 窗)):
                類們 = {a.get("動作類") for 詞, a in 屬.items() if 詞.startswith(字)}
                if 類們 == {"得到"}:
                    向.add("得")
                elif 類們 == {"失去"}:
                    向.add("失")
    return next(iter(向)) if len(向) == 1 else None


def _找窗(讀者, 已知, 序):
    """停在第 序 句（1 起算）：回 (窗句們, 窗起點)。每量和件數可能分在前後兩句。"""
    窗 = [已知[序 - 1]]
    # 停住那句有每量、下一句有同一個底的件數（「每天存 15 元，連續存了 6 天」）
    if 序 < len(已知) and (每 := re.search(r"每(?P<底>[一-鿿])", 窗[0])) and re.search(rf"[0-9]+{re.escape(每['底'])}", 已知[序]) \
            and not re.search(rf"[0-9]+{re.escape(每['底'])}", 窗[0]):
        窗.append(已知[序])
    elif 序 < len(已知) and re.search(r"每[一-鿿][一-鿿]{0,3}?[0-9]", 已知[序]) and not _讀得懂(讀者, 已知[序]):
        窗.append(已知[序])                             # 件數句先、每量句後（「包了 5 束花束，每束用 8 朵」）
    起 = 序 - 1
    # 每量那句被讀者當成一次事件先讀掉了（「每天吃 2 顆」→ 吃 2 顆），停在件數句（「吃了 3 天」）：把上一句一起收回來重算
    if len(窗) == 1 and 序 >= 2 and not re.search(r"每[一-鿿]", 窗[0]) and (前每 := re.search(r"每(?P<底>[一-鿿])", 已知[序 - 2])) \
            and re.search(rf"[0-9]+{re.escape(前每['底'])}", 窗[0]):
        窗, 起 = [已知[序 - 2], 窗[0]], 序 - 2
    return 窗, 起


def _每量件數(讀者, 窗文):
    量字 = 讀者.量詞字 + "元"
    率 = list(re.finditer(rf"每(?P<底>[一-鿿])[一-鿿]{{0,3}}?(?P<數>[0-9]+)(?P<單>[{量字}])", 窗文))
    數們 = list(re.finditer(r"[0-9]+", 窗文))
    if len(率) != 1 or len(數們) != 2 or re.search(rf"(?<!每)[一二兩三四五六七八九十][{量字}]", 窗文):
        return None
    率 = 率[0]
    底們 = [m for m in re.finditer(rf"(?P<數>[0-9]+){re.escape(率['底'])}", 窗文) if not (率.start() <= m.start() < 率.end())]
    return (率, 底們[0]) if len(底們) == 1 else None


def _求總(主, 率, 底):
    """交英文思考迴圈：格＝率(U1/U2)、底(U2)，目標＝U1 的量；回 (值, 用到的工具) 或 None。兩個數都要用到（資訊守恆）。"""
    英 = _英迴圈()
    帳 = 英.帳()
    率格, 底格 = (主, f"{率['單']}/{率['底']}", None), (主, 率["底"], None)
    帳.格[率格] = {"值": F(int(率["數"])), "來源": "題", "句": 0, "合計": False}
    帳.格[底格] = {"值": F(int(底["數"])), "來源": "題", "句": 0, "合計": False}
    帳.目標 = (主, 率["單"])
    迴 = 英._想(帳, None)
    值 = 迴.求(帳.目標)
    if 值 is None or F(值).denominator != 1 or not {率格, 底格} <= 迴.用:
        return None
    return int(值), list(迴.工具)


def _重讀(讀者, 新題, 值, 單, *, 只要答=False, 准迴圈=False):
    """讀回：改寫後的題交 接力() 重讀，帳裡要真的有這一筆（只要答＝只要答得出）。准迴圈＝讀回題本身可以再用一次迴圈（求底的讀回）。"""
    global _進行中
    舊 = _進行中
    _進行中 = not 准迴圈
    try:
        出 = 讀者._接力含迴圈(新題)        # 不補原文區間：區間要對原題算，由最外層 接力() 補
    except ValueError:
        return None
    finally:
        _進行中 = 舊
    return 出 if 只要答 or f"'數量（{值}{單}）'" in 出 else None


def _附說明(出, 步):
    行們 = 出.splitlines()
    答位 = next((i for i, 行 in enumerate(行們) if 行.startswith("'答案'")), len(行們))
    return "\n".join(行們[:答位] + 步 + 行們[答位:])        # 說明行放在 '答案' 前（答案仍是最後一行）


def _區間(題, 句們):
    """卡1：原句不再整段抄進標記（原題文字可能有括號、引號），改記原題字元區間；找不到就記「未對到」。"""
    起 = 題.find(句們[0])
    訖 = 題.find(句們[-1], max(起, 0))
    return f"區間 {起}-{訖 + len(句們[-1])}" if 起 >= 0 and 訖 >= 0 else "區間未對到"


def _步說明(工具們, 題, 窗, 值, 單, 穩句, 前說=()):
    return list(前說) + [f"'思考迴圈' '工具（{名}）' '原句（{_區間(題, 窗)}）' '算出（{值}{單}）'" for 名 in 工具們] + \
        [f"'思考迴圈' '讀回句（{穩句}）' '讀回一致'"]


def _人帳(讀者, 題):
    停 = _停點(讀者, 題)
    if not 停:
        return None
    已知, 序 = 停["已知"], 停["序"]
    主 = 停["最近"]
    if not 主 or 主 in ("他", "她") or len(停["初始人"] - {主}) > 0:
        return None                                    # 主詞要是前文唯一的持有人
    if 底 := _求底(讀者, 題, 停):
        return 底
    窗, 起 = _找窗(讀者, 已知, 序)
    窗文 = "，".join(窗)
    if _有人(讀者, [窗文.replace(主, "＿")]):
        return None                                    # 停住的句子明寫了別人（老闆每天吃 2 顆）：動作是誰的不猜
    對 = _每量件數(讀者, 窗文)
    向 = _方向(讀者, 窗文) if 對 else None
    算 = _求總(主, *對) if 向 else None
    if not 算:
        return None
    值, 工具們 = 算
    單 = 對[0]["單"]
    穩句 = f"{主}又{'得到了' if 向 == '得' else '用掉了'}{值}{單}"
    問 = [句.strip() for 句 in re.split(r"[，,。；;]", 題.rstrip("？?")) if 句.strip()][-1]
    出 = _重讀(讀者, "，".join(已知[:起] + [穩句] + 已知[起 + len(窗):]) + "。" + 問 + "？", 值, 單)
    return (_附說明(出, _步說明(工具們, 題, 窗, 值, 單, 穩句)), 穩句) if 出 else None


def _求底(讀者, 題, 停):
    """十一任：問「幾袋／幾天」＝每量的底（每 4 顆裝成一袋、每袋裝 4 顆；問 裝了幾袋）。
    總量＝讀者讀到停住之前、這人手上這種東西的帳（交 接力() 問「X現在有幾顆」）；交英文 率乘·求底 算；
    讀回：「X有 t 顆，每袋用 r 顆，用了 v 袋。X還剩幾顆？」交中文讀者（含迴圈）要答 0。除不盡就拒。"""
    已知, 序 = 停["已知"], 停["序"]
    主 = 停["最近"]
    問 = [句.strip() for 句 in re.split(r"[，,。；;]", 題.rstrip("？?")) if 句.strip()][-1]
    問底 = re.search(r"幾(?P<底>[一-鿿])", 問)
    if not 問底 or 序 != len(已知):
        return None                                    # 停住的要是最後一句已知句（後面沒有別的事件）
    句 = 已知[序 - 1]
    if _有人(讀者, [句.replace(主, "＿")]):
        return None
    量字 = 讀者.量詞字 + "元"
    a = re.search(rf"每(?P<數>[0-9]+)(?P<單>[{量字}])[一-鿿]{{0,3}}?一(?P<底>[一-鿿])", 句)
    b = re.search(rf"每(?P<底>[一-鿿])[一-鿿]{{0,3}}?(?P<數>[0-9]+)(?P<單>[{量字}])", 句)
    率 = a or b
    if not 率 or (a and b) or len(re.findall(r"[0-9]+", 句)) != 1 or 率["底"] != 問底["底"] or 率["底"] == 率["單"]:
        return None
    全 = _重讀(讀者, "，".join(已知[:序 - 1]) + "。" + f"{主}現在有幾{率['單']}？", None, None, 只要答=True) if 序 > 1 else None
    if not 全:
        return None
    總 = re.findall(rf"'答案' '數量（([0-9]+){re.escape(率['單'])}）'", 全)
    if len(總) != 1:
        return None
    英 = _英迴圈()
    帳 = 英.帳()
    總格, 率格 = (主, 率["單"], None), (主, f"{率['單']}/{率['底']}", None)
    帳.格[總格] = {"值": F(int(總[0])), "來源": "題", "句": 0, "合計": False}
    帳.格[率格] = {"值": F(int(率["數"])), "來源": "題", "句": 0, "合計": False}
    帳.目標 = (主, 率["底"])
    迴 = 英._想(帳, None)
    值 = 迴.求(帳.目標)
    if 值 is None or F(值).denominator != 1 or not {總格, 率格} <= 迴.用:
        return None
    值 = int(值)
    物 = re.search(r"'所求' '新時間點' .*'物體集合（([^）]+)）'", 全)
    物 = 物[1] if 物 and 物[1] != "金錢" else ""
    讀回題 = f"{主}有{總[0]}{率['單']}{物}，每{率['底']}用{率['數']}{率['單']}，用了{值}{率['底']}。{主}還剩幾{率['單']}{物}？"
    回 = _重讀(讀者, 讀回題, None, None, 只要答=True, 准迴圈=True)
    if not 回 or not re.search(rf"'答案' '數量（0{re.escape(率['單'])}）'", 回):
        return None
    步 = [f"'思考迴圈' '工具（{名}）' '原句（{_區間(題, [句])}）' '總量（{總[0]}{率['單']}）' '算出（{值}{率['底']}）'" for 名 in 迴.工具]
    步.append(f"'思考迴圈' '讀回題（{讀回題.rstrip('？')}）' '讀回一致（剩 0{率['單']}）'")
    行們 = [行 for 行 in 全.splitlines() if not 行.startswith("'答案'")]
    return "\n".join(行們 + 步 + [f"'答案' '數量（{值}{率['底']}）'"]), 讀回題


_大字典人 = None


def _是人(讀者, 詞):
    global _大字典人
    if _大字典人 is None:
        大 = Path(讀者.__file__).resolve().parents[2] / "中文字典" / "中文字典_候選.json"
        _大字典人 = set()
        if 大.exists():
            import json
            表 = json.loads(大.read_text(encoding="utf-8"))
            for 類 in ("名詞.職業", "名詞.人物身分", "名詞.親屬稱謂", "名詞.人名"):
                _大字典人 |= set(表.get(類, {}).get("詞", []))
    return bool(讀者.讀人物稱謂(詞) or 讀者.字典.get(詞, {}).get("名詞") == "人" or 詞 in _大字典人)


def _有人(讀者, 句們):
    """句子裡有沒有人（稱謂、字典人名、大字典 職業／人物身分：老闆、店員、工友…）。"""
    return any(_是人(讀者, 句[i:i + 長]) for 句 in 句們 for 長 in (2, 3) for i in range(len(句) - 長 + 1))


def _地點帳(讀者, 題):
    子 = [句.strip() for 句 in re.split(r"[，,。；;]", 題.rstrip("？?")) if 句.strip()]
    if len(子) < 2:
        return None
    已知, 問 = [re.sub(r"(?:之後|以後|後)$", "", 句) for 句 in 子[:-1]], 子[-1]
    前說 = []
    問身 = 讀者.略過時間(問.removeprefix("請問"))
    if re.match(r"(?:現在|最後)?(?:一共|共|總共)?(?:還)?(?:剩下?|有|剩下有)(?:幾|多少)", 問身):
        # 問句沒寫地點：題中沒有人、開頭是「存放處＋動詞＋N」（花店準備了 60 朵）→ 問的就是那個存放處（標猜）
        量片 = rf"(?P<數>[0-9]+|[一二兩三四五六七八九十])(?P<單位>{讀者.量詞片})(?P<物>(?:新)?[^\W\d到進從把裡內]+?)?"
        開頭 = 讀者.地點起始存量(讀者.略過狀語(讀者.略過時間(已知[0])), 量片)
        if not 開頭 or _有人(讀者, 子):
            return None
        問 = 開頭[0] + 問身
        前說 = [f"'猜' '問句省略地點＝開頭的存放處（{開頭[0]}）'"]
    try:
        讀者.讀位置帳(已知, 問, 不讓位=True)
        return None                                    # 不用想就讀得出（或問句不是地點）：不是迴圈的事
    except ValueError as 錯:
        框 = _框(錯, "_位置帳本體")
    if 框 is None:
        return None
    區 = 框.f_locals
    原, 存量 = 區.get("原"), 區.get("存量") or {}
    處們 = {位 for 位, 單, _ in 存量 if 單 != "位"}
    if not isinstance(原, str) or 原 not in 已知 or len(處們) != 1 or "問物" in 區:
        return None
    窗, 起 = _找窗(讀者, 已知, 已知.index(原) + 1)
    窗文 = "，".join(窗)
    if _有人(讀者, [窗文]) and 前說:
        return None                                    # 問句補地點是猜的：停住的句子又有人，不猜
    對 = _每量件數(讀者, 窗文)
    if not 對 or not any(位 in 處們 and 單 == 對[0]["單"] for 位, 單, _ in 存量):
        return None
    向 = _方向(讀者, 窗文, 地點=True)
    算 = _求總(next(iter(處們)), *對) if 向 else None
    if not 算:
        return None
    值, 工具們 = 算
    單 = 對[0]["單"]
    穩句 = f"又{'放進去' if 向 == '得' else '拿出'}{值}{單}"
    出 = _重讀(讀者, "，".join(已知[:起] + [穩句] + 已知[起 + len(窗):]) + "。" + 問 + "？", 值, 單)
    return (_附說明(出, _步說明(工具們, 題, 窗, 值, 單, 穩句, 前說)), 穩句) if 出 else None


def 想(讀者, 題):
    """回 (帳輸出, 讀回句) 或 None。讀者＝位置.py 的全域（SimpleNamespace）。先試人的帳，再試地點的帳。"""
    if _進行中 or not 開():
        return None
    return _人帳(讀者, 題) or _地點帳(讀者, 題)
