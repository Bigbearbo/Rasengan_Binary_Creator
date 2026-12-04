"""#351 讀題、事件橋與合判。英文讀解本身不變。"""
import contextlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


HERE = Path(__file__).resolve().parent
INFO = HERE / "資訊句"
NAME = "G1事件橋"
_頂層 = {"擁有", "移轉", "變化", "問題"}


def 開():
    if "--不要G1事件橋" in sys.argv:
        return False
    if NAME in os.environ:
        return os.environ[NAME] == "1"
    try:
        m = sys.modules.get("團隊參數")
        if m is None:
            path = HERE.parents[1] / "團隊系統" / "團隊參數.py"
            spec = importlib.util.spec_from_file_location("團隊參數", path)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            sys.modules["團隊參數"] = m
        return m.get(NAME, 0) == 1
    except (AttributeError, OSError, ImportError, ValueError):
        return False


def _分數(value):
    if value is None:
        return None
    try:
        return Fraction(str(value))
    except (ValueError, ZeroDivisionError):
        return None


def _拒(reason):
    return {"status": "拒", "value": None, "reason": reason}


def _讀(q, 原, 解析):
    卡 = 原.get("資訊句卡") or []
    if 卡 and all(isinstance(o, dict) and o.get("概念") in _頂層 and o.get("出處") == "逐字" for o in 卡):
        return 解析.render(卡, "英"), "英文讀解資訊句卡", ""
    import 逐句多路 as M
    r = M._讀(q, 求解=False)
    if r.get("status") != "未求解":
        return r.get("lines") or [], "逐句多路", r.get("拒因") or "讀題未完成"
    return r.get("lines") or [], "逐句多路", ""


_接帳開關 = "G1事件橋_帳本接讀"
_漏讀句 = {"第 1 句沒有一路讀出", "第 2 句沒有一路讀出"}
_量字 = r"(?:\$\s*\d+|\d+ [a-z]+)"
_期初句 = re.compile(rf"([A-Z][a-z]+) (?:has|had|owns|owned) ({_量字})\.")
_單事件句 = re.compile(rf"([A-Z][a-z]+) ([a-z]+) ({_量字})( on [a-z]+)?\.")
_問支出 = re.compile(r"how much (?:money )?did ([a-z]+) spend\b", re.I)
_問末帳 = re.compile(r"how (?:many|much) ([a-z]+) (?:does|did) ([a-z]+) (?:still )?have(?: left| now)?\?", re.I)


def _表量(node, params, sentences, index):
    return {"概念": node, "參數": params, "原文": sentences[index - 1], "句號": index, "出處": "逐字"}


def _帳本事實(sentences):
    import 英文讀解 as E

    facts = [E.EJ.數字詞(text) for text in sentences[:2]]
    opening = _期初句.fullmatch(facts[0])
    event = _單事件句.fullmatch(facts[1])
    if opening is None or event is None:
        return None
    who = opening[1].lower()
    if event[1].lower() not in (who, "he", "she"):
        return None
    if event[4] and (E._lem(event[2]) != "spend" or not event[3].startswith("$")):
        return None
    # 用現成讀帳本的名詞、實體及事件方向。逐句各需帶出一個原文字面量。
    w = E.世界()
    w.已見人.add(who)
    w.十三全文 = " ".join(sentences)
    if not E.讀帳本(w, facts[0]) or len(w.帳.初) != 1 or len(w.字) != 1 or w.帳.事:
        return None
    key = next(iter(w.帳.初))
    if key[0] != who or not re.fullmatch(r"[a-z]+", key[1]):
        return None
    n0 = next(iter(w.字))
    if not E.讀帳本(w, facts[1]) or len(w.帳.事) != 1 or len(w.字) != 2:
        return None
    e = w.帳.事[0]
    dn = next(n for n in w.字 if n != n0)
    if (set(w.帳.帳) != {key} or w.帳.毒 or e.get("對方") is not None or e["類"] not in ("+", "-")
            or (e["主"], e["物"]) != key or e["量"] != {dn: 1}
            or w.字[n0] < 0 or w.字[dn] <= 0
            or any("【推測】" in row or "【缺常識】" in row for row in w.過程)):
        return None
    item = "usd" if key[1] == "dollar" else key[1]
    delta = w.字[dn] if e["類"] == "+" else -w.字[dn]
    rows = [_表量("擁有", [who, item, str(w.字[n0]), "起"], sentences, 1),
            _表量("變化", [who, item, str(delta), "—"], sentences, 2)]
    return who, item, e["動"], delta, rows


def _已讀事實同意(objs, rows, *, 原已讀完):
    facts = [o for o in objs if o.get("概念") != "問題"]
    count = 2 if 原已讀完 else 1
    if len(facts) != count or (原已讀完 and [o.get("句號") for o in facts] != [1, 2]):
        return False
    for o in facts:
        i = o.get("句號")
        if i not in (1, 2):
            return False
        ref = rows[i - 1]
        if any(o.get(k) != ref[k] for k in ("概念", "參數", "原文", "出處")):
            return False
    return True


def _帳本接讀(sents, lines, reason, parser):
    """Require original facts to agree before using the ledger as a missing-reading source."""
    if not sents:
        return None
    question = sents[-1]
    spend = _問支出.match(question)
    if reason not in _漏讀句 and (reason or not spend):
        return None
    read = parser.parse(lines)
    if spend and not reason:
        asks = [o["參數"][0] for o in read if o.get("概念") == "問題" and len(o.get("參數", [])) == 1]
        if len(asks) == 1 and isinstance(asks[0], dict) and asks[0].get("概念") != "擁有":
            return None  # 既有事件所求保持原樣。
    no_spend_scope = ([], "英文讀解帳本", "支出所求未能綁定單筆支出") if spend else None
    if len(sents) != 3:
        return no_spend_scope
    content = _帳本事實(sents)
    if content is None:
        return no_spend_scope
    who, item, verb, delta, rows = content
    if not _已讀事實同意(read, rows, 原已讀完=not reason):
        return no_spend_scope
    current = {"概念": "擁有", "參數": [who, item, "？", "現在"]}
    if spend:
        if (question[spend.end():] != "?" or spend[1].lower() not in (who, "he", "she")
                or item != "usd" or verb != "spend" or delta >= 0):
            return no_spend_scope
        initial = {"概念": "擁有", "參數": [who, item, "？", "起"]}
        query = {"概念": "減", "參數": [initial, current]}
    else:
        import 英文讀解 as E

        ask = _問末帳.fullmatch(question)
        if ask is None or ask[2].lower() not in (who, "he", "she"):
            return None
        unit = E._物(ask[1].lower())
        if ("usd" if unit in ("dollar", "money") else unit) != item:
            return None
        query = current
    rows.append(_表量("問題", [query], sents, 3))
    return parser.render(rows, "英"), "英文讀解帳本", ""


def _入橋守門(q, lines, objs, sents):
    import v7守門 as G

    if (not objs or any(o.get("概念") not in _頂層 for o in objs)
            or not any(o["概念"] in ("移轉", "變化") for o in objs)
            or sum(o["概念"] == "問題" for o in objs) != 1):
        return "資訊句超出帳本事件或缺所求"
    原文 = " ".join(q.split()).casefold()
    for o in objs:
        src = " ".join((o.get("原文") or "").split()).casefold()
        if o.get("出處") != "逐字" or not src or src not in 原文:
            return "事件資訊句沒有可核對的原文"
    return next(iter(G.守門(sents, lines)), "")


def _事件橋(lines, runtime):
    # A86 會改 sys.path、載入同名模組，隔離到子程序，避免污染主解或其他讀題路。
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        r = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", __file__, "--g1-worker", str(runtime)],
                           input=json.dumps(lines, ensure_ascii=False), encoding="utf-8",
                           capture_output=True, timeout=15, creationflags=flags)
        if r.returncode != 0:
            return _拒(f"G1 隔離程序失敗（exit {r.returncode}）")
        reply = json.loads(r.stdout)
        if not isinstance(reply, dict) or not isinstance(reply.get("reason"), str):
            return _拒("G1 隔離程序回覆格式不符")
        events = reply.get("events")
        if type(events) is not int or events < 0:
            return _拒("G1 隔離程序回覆格式不符")
        if reply.get("status") == "ok":
            if events == 0 or not isinstance(reply.get("value"), str) or _分數(reply["value"]) is None:
                return _拒("G1 隔離程序回覆格式不符")
        elif reply.get("status") != "拒" or "value" not in reply or reply["value"] is not None:
            return _拒("G1 隔離程序回覆格式不符")
        return reply
    except subprocess.TimeoutExpired:
        return _拒("G1 隔離程序逾時")
    except (OSError, ValueError):
        return _拒("G1 隔離程序沒有有效回覆")


def 候選(q, 原):
    if str(原.get("拒因", "")).lstrip().startswith("【缺量："):
        return _拒("英文讀解已確認缺量")
    runtime = os.environ.get("G1_A86_目錄")
    if not runtime or not (Path(runtime) / "bootstrap86.py").is_file():
        return _拒("G1 A86 已驗封包目錄未設定")
    try:
        if str(INFO) not in sys.path:
            sys.path.append(str(INFO))
        import 解析 as J
        from 共用前處理 import sentences

        lines, 路, reason = _讀(q, 原, J)
        if os.environ.get(_接帳開關) == "1":
            rebuilt = _帳本接讀(sentences(q), lines, reason, J)
            if rebuilt is not None:
                lines, 路, reason = rebuilt
        if reason:
            r = _拒(reason)
        elif reason := _入橋守門(q, lines, J.parse(lines), sentences(q)):
            r = _拒(reason)
        else:
            r = _事件橋(lines, runtime)
            if r.get("status") == "ok":
                v = _分數(r.get("value"))
                # 沿用混合讀法的整數守門和帳本非負範圍。主解採自己的答案口徑。
                if v is None or v < 0 or v.denominator != 1:
                    r = _拒(f"G1 帳本答案未過非負整數守門：{r.get('value')}")
        return {**r, "讀法": 路}
    except Exception as e:
        return _拒(f"G1 讀卡例外 {type(e).__name__}: {str(e)[:100]}")


def 合判(主答, 橋):
    左 = _分數(主答)
    右 = _分數(橋.get("value")) if 橋.get("status") == "ok" else None
    if 左 is not None and 右 is not None:
        if 左 != 右:
            return "衝突", None, f"G1 雙解衝突：主解 {左}／G1 {右}"
        return "同解", 左, "兩路同值"
    if 左 is not None:
        return "單解", 左, "只有主解通過"
    if 右 is not None:
        return "單解", 右, "只有 G1 通過"
    return "兩拒", None, "兩路均無可採用答案"


def 外池解(q, 原):
    """保留外池既有評分輸出形狀，另附 G1 結果與通報。"""
    橋 = 候選(q, 原)
    主答 = 原.get("value") if 原.get("status") == "ok" else None
    判, 值, 因 = 合判(主答, 橋)
    r = {**原, "G1合判": 判, NAME: 橋}
    if 判 == "單解":
        r["通報"] = [*(原.get("通報") or []), f"【單解】{因}"]
        if 主答 is None:
            r.update(status="ok", value=值, 拒因="", 過程=[*(原.get("過程") or []), f"［G1事件橋］答 {值}"])
    elif 判 == "衝突":
        r.update(status="refused", value=None, 拒因=因)
    return r


if __name__ == "__main__" and len(sys.argv) == 3 and sys.argv[1] == "--g1-worker":
    case = json.load(sys.stdin)
    sys.path.insert(0, str(INFO / NAME))
    with contextlib.redirect_stdout(sys.stderr):
        import G1事件橋 as bridge
        result = bridge.答(case, bridge.載入(sys.argv[2], INFO))
    print(json.dumps(result, ensure_ascii=False))
