# -*- coding: utf-8 -*-
r"""題目入口（主 agent 12-04；使用者 08:01「幫我做一個入口，可以吃題目文字檔，然後吐出結果和一些執行步驟，
例如拒絕題哪句有吃哪裡拒絕，弄成批次執行檔那種?可以吃固定檔名和題目格式(可連續題)」）

用法：雙擊 H:\Agent共用\解題入口\解題.bat
  讀  H:\Agent共用\解題入口\題目.txt
  寫  H:\Agent共用\解題入口\結果.txt（純文字，並用記事本打開；使用者 08:19 改 txt）

題目.txt 格式（可連續放很多題）：
  - 題和題之間空一行，或用一行 ---
  - 題目裡可以加一行「答案: 21」（或「標答: 21」），程式會幫你對答案；不加也可以
  - 開頭是 # 的行是註解，不讀
全程不呼叫任何模型，只跑本機引擎（引擎.解）和英文讀解逐句過程（英文讀解.解）。
也可指定別的檔：python -B -X utf8 工具\題目入口.py 某檔.txt [輸出.md]
"""
import re, sys, time
from fractions import Fraction
from pathlib import Path

MOD = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MOD))
夾 = Path(r"H:\Agent共用\解題入口")
預設入 = 夾 / "題目.txt"
預設出 = 夾 / "結果.txt"   # 使用者 08:19：md 會開怪程式、很醜 → 純文字 txt，記事本開

範例 = """# 題目檔：題和題之間空一行（或一行 ---）。可加「答案: N」讓程式幫你對。# 開頭是註解。

Natalia sold clips to 48 of her friends in April, and then she sold half as many clips in May. How many clips did Natalia sell altogether in April and May?
答案: 72

A crate holds 24 oranges. Noah adds 15 more oranges to the crate. How many oranges are in the crate now?
答案: 39
"""


def 切題(文):
    題們 = []
    for 塊 in re.split(r"\n\s*(?:-{3,}\s*)?\n|\n-{3,}\s*\n", 文.replace("\r\n", "\n")):
        行們 = [l.strip() for l in 塊.split("\n") if l.strip() and not l.strip().startswith("#")]
        if not 行們:
            continue
        答 = None
        正文 = []
        訂 = []
        for l in 行們:
            m = re.match(r"^(?:答案|標答|answer)\s*[:：]\s*(.+)$", l, re.I)
            if m:
                答 = m.group(1).strip()
            elif re.match(r"^訂正\s*[:：]", l):      # #385 訂正吸收器：「訂正: booked = occupied」
                訂.append(l)
            elif re.fullmatch(r"-{3,}", l):
                continue
            else:
                正文.append(l)
        if 正文:
            題們.append({"題": " ".join(正文), "答": 答, "訂正": 訂})
    return 題們


def _同(a, g):
    try:
        return Fraction(str(a)) == Fraction(str(g).replace(",", "").replace("$", ""))
    except Exception:
        return str(a).strip() == str(g).strip()


def _數(v):
    try:
        f = Fraction(str(v))
        return str(f.numerator) if f.denominator == 1 else f"{f}（≈{float(f):.4g}）"
    except Exception:
        return str(v)


def 跑一題(q):
    import 引擎
    import 英文讀解 as E
    t0 = time.time()
    try:
        r = 引擎.解(q)
    except Exception as ex:
        r = {"答": None, "欄": "拒", "拒因": f"引擎例外 {type(ex).__name__}: {ex}"}
    t1 = time.time()
    try:
        e = E.解(q)
    except Exception as ex:
        e = {"過程": [f"英文讀解例外 {type(ex).__name__}: {ex}"], "拒因": None}
    return r, e, t1 - t0


_英句 = re.compile(r"[^.?!]+[.?!]?")


def 我讀到(q, r, e):
    """#385「程式稍微能說話」：從英文讀解的逐句過程＋【可讀】生成 3～5 句白話；卡住就用一句話問具體的詞。不呼叫模型。"""
    說, 問 = [], None
    for s in (e.get("過程") or []):
        s = str(s)
        if s.startswith("短句：") and len(說) < 3:
            說.append("我讀到：" + s[3:])
        elif s.startswith("所求："):
            說.append("要算的是：" + s[3:])
    句們 = [x.strip() for x in _英句.findall(q) if x.strip()]
    for s in (e.get("過程") or []):
        m = re.search(r"【丟失】第 (\d+) 句讀不出.*?：(.+)$", str(s))
        if m and not 問:
            k, 句 = int(m.group(1)), m.group(2).strip()
            if 0 < k <= len(句們):
                句 = 句們[k - 1]          # 用使用者原句（自學規則可能已把句子換過字）
            詞 = _關鍵詞(句)
            if 詞 and _認得(詞):
                # 讀英文四一（視窗Claude 23:45 自測）：程式其實認得這個字（free／shortened／dropped），是這句的句子形狀沒對上 → 不問「X 是什麼意思」
                問 = (f"第 {k} 句「{句}」我讀不懂：「{詞}」我認得，但這句的句子形狀還沒對上我會的句型。"
                     f"可以加一行「訂正: 第{k}句 = 換成我會的說法」教我，或交給讀英文線補這種句型。")
            else:
                問 = (f"第 {k} 句「{句}」我讀不懂" + (f"；裡面的「{詞}」是什麼意思？" if 詞 else "。")
                     + (f"可以加一行「訂正: {詞} = 我已經會的說法」教我（例：訂正: {詞} = occupied），或「訂正: 第{k}句 = 這句的意思」。" if 詞 else f"可以加一行「訂正: 第{k}句 = 這句的意思」。"))
    拒因 = str(e.get("拒因") or r.get("拒因") or "")
    if not 問 and "問句" in 拒因 and 句們:
        qs = 句們[-1]
        詞 = _關鍵詞(qs, 問句=True)
        if 詞 and _認得(詞):
            問 = f"問句「{qs}」我不知道在問什麼：「{詞}」我認得，但前面的句子沒讀進帳、或問句形狀還沒對上，所以找不到要算的量。"
        else:
            問 = f"問句「{qs}」我不知道在問什麼" + (f"；「{詞}」是指什麼？可以加一行「訂正: {詞} = …」教我。" if 詞 else "。")
    自 = [str(s)[6:-1] for s in (e.get("過程") or []) if str(s).startswith("（訂正吸收：")]
    if 自:
        說.append("（我用了自學規則：" + "、".join(自) + "）")
    if 問:
        說.append("❓ " + 問)
    return 說[:6]


_常見 = set("a an the is are was were be been has have had of in on at to for with and or but each every how many much what more than less "
          "there their they them he she it his her its this that these those then now now? does do did will would can could by from into "
          "left total all some any one two three four five six seven eight nine ten per".split())


_認得源 = []


def _認得(詞):
    """讀英文四一：這個字有沒有出現在讀法程式（英文讀解.py、英文樣板_*.py）或 說法表 裡——有就是「認得、句子形狀沒對上」，不是生字。"""
    if not _認得源:
        字 = set()
        for p in [MOD / "英文讀解.py", *sorted(MOD.glob("英文樣板_*.py")), MOD / "英文階梯" / "說法表.jsonl"]:
            try:
                字 |= set(re.findall(r"[a-z]+", p.read_text(encoding="utf-8").lower()))
            except OSError:
                pass
        _認得源.append(字)
    return 詞.lower() in _認得源[0] and len(詞) > 3


def _關鍵詞(句, 問句=False):
    """句子裡最可能是生字的詞：先看 be 動詞後面的形容詞／分詞，再看 -ed 字，最後看最長的非數字非常見詞。"""
    w = re.findall(r"[A-Za-z][a-z'\-]*", 句)
    m = re.search(r"\b(?:is|are|was|were|be|been|get|got)\s+([a-z][a-z\-]+)", 句)
    if m and m.group(1).lower() not in _常見:
        return m.group(1).lower()
    for x in w:
        if x.lower().endswith("ed") and x.lower() not in _常見 and len(x) > 4:
            return x.lower()
    cand = [x.lower() for x in w if x.lower() not in _常見 and not x[0].isupper()]
    return max(cand, key=len) if cand else None


def 寫一題(行, i, x, r, e, 秒):
    答 = r.get("答")
    主 = r.get("欄") == "主" and 答 is not None
    if 主:
        狀 = f"答 {_數(答)}"
        if x["答"] is not None:
            狀 += "　✅ 對" if _同(答, x["答"]) else f"　❌ 錯（你給的答案 {x['答']}）"
    else:
        狀 = "拒答" + (f"（你給的答案 {x['答']}）" if x["答"] is not None else "")
    行.append("=" * 60)
    行.append(f"第 {i} 題｜{狀}｜走 {r.get('路') or '—'}｜{秒*1000:.0f} 毫秒")
    行.append("-" * 60)
    行.append(f"題目：{x['題']}\n")
    說 = 我讀到(x["題"], r, e)
    if 說:
        行.append("我讀到（白話）：")
        行 += [f"  {s}" for s in 說]
        行.append("")
    if x.get("學"):
        行.append("訂正：")
        行 += [f"  {s}" for s in x["學"]]
        if x.get("訂後") is not None:
            行.append(f"  訂正後重解：{x['訂後']}")
        行.append("")
    行.append("逐句過程（英文讀解）：")
    for s in (e.get("過程") or [])[:40]:
        s = str(s)
        mark = "❌" if ("【丟失】" in s or "沒答" in s or "讀不出" in s) else (
            "⚠️" if ("【推測】" in s or "【缺常識】" in s or "【預設】" in s) else "✅")
        行.append(f"- {mark} {s[:400]}")
    for s in (e.get("通報") or []):
        s = str(s)
        行.append(f"- {'🔎' if s.startswith('【可讀】') else '📣'} {s[:400]}")
    因 = e.get("拒因") or r.get("拒因")
    if not 主 and 因:
        行.append(f"\n卡點（拒因）：{str(因)[:400]}")
    if not 主 and "【後備逾時】" in (r.get("標記") or []):     # 12-04 X 第十一任：後備總時限
        行.append(f"⏱ 英文讀解拒答後，舊程式的後備路超過總時限沒做完，當拒答（{r.get('拒因', '')[-60:]}；"
                  "時限＝團隊參數 後備總時限秒）")
    if 主 and r.get("路") and r.get("路") != "英文讀解":
        行.append(f"\n（答案來自「{r.get('路')}」這條路；上面的逐句過程是英文讀解自己的讀法，僅供參考）")
    行.append("")


def 主(入=預設入, 出=預設出):
    # 12-04 23:5x 主 agent：只有用到預設檔時才建 解題入口 夾（視窗Claude 在 Linux 跑時，寫死的 H:\ 路徑被建成怪名空夾）
    if Path(入) == Path(預設入) or Path(出) == Path(預設出):
        夾.mkdir(parents=True, exist_ok=True)
    Path(出).parent.mkdir(parents=True, exist_ok=True)
    if not Path(入).exists():
        Path(入).write_text(範例, encoding="utf-8")
        print(f"還沒有題目檔，已放一個範例到 {入}，改好再執行一次。")
    題們 = 切題(Path(入).read_text(encoding="utf-8-sig"))
    if not 題們:
        print("題目檔裡沒有題目。")
        return 1
    print(f"讀到 {len(題們)} 題，載入引擎中（第一次約 10～30 秒）…", flush=True)
    行 = [f"解題結果（{time.strftime('%Y-%m-%d %H:%M')}；{len(題們)} 題；不呼叫模型）\n"]
    統 = {"對": 0, "錯": 0, "答": 0, "拒": 0}
    內容 = []
    學到 = []
    for i, x in enumerate(題們, 1):
        r, e, 秒 = 跑一題(x["題"])
        r2 = None
        if x.get("訂正"):          # #385 訂正吸收器：先照原樣解（上面的結果＝訂正前），再一條條吸收訂正
            import 訂正吸收 as 訂
            x["學"] = []
            for l in x["訂正"]:
                t = 訂.解析(l)
                if not t:
                    x["學"].append(f"（看不懂這行訂正：{l}；格式：訂正: 說法 = 已會的說法）")
                    continue
                print(f"  第 {i} 題：吸收訂正 {l[3:].strip()} …", flush=True)
                x["學"] += 訂.學(x["題"], x["答"], t, 排程="--不排程" not in sys.argv)
            r2, _e2, _s2 = 跑一題(x["題"])
            if r2.get("欄") == "主" and r2.get("答") is not None:
                x["訂後"] = f"答 {_數(r2['答'])}" + ("（" + ("✅ 對" if _同(r2["答"], x["答"]) else "❌ 錯") + "）" if x["答"] is not None else "")
            else:
                x["訂後"] = "還是拒答"
            學到.append(f"第 {i} 題：" + "｜".join(s.strip() for s in x["學"] if s.lstrip().startswith(("📘", "🔁", "⚔", "🧪", "🧩", "❓", "📝", "✅", "📍", "我把它放在", "小測試"))))
        try:      # #385 長期帳：用到自學規則的題，有答案就記 對／錯（答錯可追到哪一條哪一版）
            import 訂正吸收 as 訂
            用 = [s for s in (e.get("過程") or []) if str(s).startswith("（訂正吸收：")]
            if 用 and x["答"] is not None:
                主答0 = r.get("欄") == "主" and r.get("答") is not None
                訂.記帳([u for s in 用 for u in str(s)[6:-1].split("、")], ("對" if _同(r["答"], x["答"]) else "錯") if 主答0 else "拒")
            if x["答"] is not None:          # v2 衝突：同一說法兩個來源給不同答案 → 這題有答案就各試一次記帳
                衝 = 訂.判衝突(x["題"], x["答"])
                if 衝:
                    x.setdefault("學", []).extend(衝)
        except Exception:
            pass
        # 使用者 12-04 12:07：「答對包含訂正(自學規則)，然後再額外顯示訂正答對數」
        #   最終答案＝這次有訂正就用訂正後再解的結果；「訂正答對」＝答對且靠自學規則（引擎過程用到自學規則，或這次訂正才救回）
        主答0 = r.get("欄") == "主" and r.get("答") is not None
        終 = r
        if r2 is not None and r2.get("欄") == "主" and r2.get("答") is not None:
            終 = r2
        主答 = 終.get("欄") == "主" and 終.get("答") is not None
        if 主答:
            統["答"] += 1
            if x["答"] is not None:
                對 = _同(終["答"], x["答"])
                統["對" if 對 else "錯"] += 1
                靠自學 = any(str(s).startswith("（訂正吸收：") for s in (e.get("過程") or [])) or \
                    (終 is not r and not (主答0 and _同(r["答"], x["答"])))
                if 對 and 靠自學:
                    統["訂正對"] = 統.get("訂正對", 0) + 1
        else:
            統["拒"] += 1
        寫一題(內容, i, x, r, e, 秒)
        print(f"  第 {i} 題：{'答 ' + _數(r.get('答')) if 主答 else '拒答'}", flush=True)
    摘 = f"總結：作答 {統['答']} 題、拒答 {統['拒']} 題"
    if 統["對"] or 統["錯"]:
        摘 += f"；有給答案的題 對 {統['對']}（含訂正）、錯 {統['錯']}"
        摘 += f"\n　　其中靠訂正（自學規則）答對：{統.get('訂正對', 0)} 題"
    行 += [摘, "", "圖例：✅ 讀懂　❌ 卡住　⚠️ 推測／缺常識　🔎 卡住的句子裡其實讀得到的部分　📣 其他通報", ""] + 內容
    if 學到:      # #385：這次學到什麼
        行 += ["=" * 60, "這次學到（訂正吸收器；候選與驗收紀錄在 英文階梯\\訂正候選.jsonl）", "-" * 60] + 學到 + [""]
    Path(出).write_text("\r\n".join(行).replace("\n", "\r\n").replace("\r\r\n", "\r\n"), encoding="utf-8-sig")   # 記事本友善：BOM＋CRLF
    print(f"完成 → {出}")
    return 0


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    # 12-04 19:1x 主 agent（錯靠設計擋）：子代理兩次不帶參數／--help 跑，覆寫了使用者的 解題入口\結果.txt。
    # 使用者走 run.py（直接呼叫 主()），命令列一律要明寫 <題檔> <出檔>；要用預設檔得加 --預設檔。
    if len(a) < 2 and "--預設檔" not in sys.argv[1:]:
        print("用法：python -B -X utf8 工具\\題目入口.py <題檔> <出檔> [--不排程]\n"
              "（不帶兩個參數不跑，避免覆寫使用者的 解題入口\\結果.txt；真要跑預設檔加 --預設檔）")
        sys.exit(2)
    sys.exit(主(a[0] if a else 預設入, a[1] if len(a) > 1 else 預設出))
