# -*- coding: utf-8 -*-
"""Speaking Python: a rule-based program that reads an English math word problem and says what it read.

The solver is in ./solver (Python rules; the small spaCy model en_core_web_sm is used only as a dictionary / syntax lookup; no LLM or API calls).
"""
import html
import os
import re
import sys

import batch_workers as workers
if not workers.CHILD:
    import gradio as gr

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "solver"))
import run as SOLVER  # noqa: E402
import 題目入口 as ENTRY  # noqa: E402  (same splitter / answer check as the local batch entry)

MAX_CHARS = 2000         # 單題上限
MAX_PROBLEMS = 300       # 12-28 使用者 06:50「space的貼上版幫我改成最大300題」；12-21 使用者 03:11「space改成一次最多100題，上傳改500題」；12-15 使用者 02:00「space幫我改成可以放多一點題目，30題好了」（原 10）；總字數上限跟著變 60000
# 30 題一次跑完約數十秒～幾分鐘：解題按鈕改逐題串流（solve_ui_stream），每解完一題就更新畫面，不會等到最後才一次出來

INTRO = """
# Speaking Python · 會說話的 Python

**English**: a **Python rule program** — all solving logic and rules are plain Python; no LLM call, no API key.
It does use one small neural network, the spaCy model `en_core_web_sm`, as a **dictionary / syntax lookup**
(splitting sentences, part of speech, dependencies); every lookup is logged, to be slowly absorbed into its own dictionary.
It reads an English math word problem sentence by sentence, writes each sentence into a ledger, computes the answer,
and tells you what it read. When it cannot read a sentence, information is missing, or a check disagrees,
it says so: **"cannot do it yet"** when it is our gap, **"refused"** only when the problem itself leaves something out.

**中文**：**Python 規則程式**，解題邏輯和規則全部是程式、不呼叫大型語言模型；唯一用到的小型神經網路是 spaCy 小模型 `en_core_web_sm`，
只當**字典／句法查詢**（拆句、詞性、依存關係），每次查詢都記下來，打算慢慢吸收成自己的字典。一句一句讀英文應用題、記進帳本、算答案，
再說出每句讀成什麼；讀不懂就說**不會**，指出卡在哪一句；題目缺條件才說**拒答**，指出缺什麼。

📘 **訂正說明 / How to teach it (corrections)**：[CORRECTIONS.md](https://huggingface.co/spaces/Bigbearbo/speaking-python/blob/main/CORRECTIONS.md)
（線上版支援暫時訂正：在題目下加一行 `訂正: leased = occupied`，只在這次有效，不會變成規則；要變成規則請用本機版 /
temporary corrections: add a line like `訂正: leased = occupied` under a problem; it applies to this request only and never becomes a rule — use the local version for that）
"""

EXAMPLES = [
    "Sean has 223 whistles. He has 95 more whistles that Charles. How many whistles does Charles have?\nAnswer: 128 whistles\n\n"
    "A crate holds 24 oranges. Noah adds 15 more oranges to the crate. How many oranges are in the crate now?\nAnswer: 39 oranges\n\n"
    "Sherry wants to split 165 Pens among 4 friends. How many would each friend earn?\nAnswer: 41",
    "Maria and her sister want to buy a present for their mother. Maria has $17. Her sister has double that amount. They want to buy their mom a coat that costs $80. How much more money do they need?",
    "A painter needed to paint 12 rooms in a building. Each room takes 7 hours to paint. If he already painted 5 rooms, how much longer will he take to paint the rest?",
    "The hotel has 40 rooms. 25 rooms are leased. How many rooms are free?\nAnswer: 15\n訂正: leased = occupied",
]


def _lines(xs, empty):
    return "\n".join(xs) if xs else empty


FACT = "事實表 / Fact table"
# 「舊版對照 / Legacy」選項 12-28 拿掉（使用者 18:51「space舊版可以退役了」）；要看當時的程式走 git
# 12-19 使用者 22:41／22:43「SPACE更新，多一個版本，測試版，放新的概念，先放NEON在做的那些」：
#   先跑正式事實表；正式拒答的題才交 solver/beta 的新概念模組試答，答案標 Beta、不算正式成績
BETA = "Beta 新概念 / Beta new concepts"
OLD_TOO = BETA + "＋舊版讀法 / with the old reader"          # 使用者 01-01 16:17「舊版幫我變成開關，預設關，更舊的正式版不用了」：頁面只剩這兩個；FACT 只在沒裝 Beta 時墊底
BETA_TAG = "Beta experiment, not full-ruler tested / Beta 試驗、未過全尺"


MAX_SECONDS = int(os.environ.get("MAX_SECONDS_PER_PROBLEM", "20"))          # 使用者 12-31 12:36：最多 20 秒，載入暖機另算


class _TimeUp(BaseException):
    """這一題時間到。不是 Exception：解題程式裡很多 except Exception，會把它吃掉繼續繞。"""


def _english(q, version):
    """一題最多 MAX_SECONDS 秒。網頁一次只跑一題，有一題一直繞，後面的人全部卡住（12-31 12:22：一箱 10 袋、一袋 5 罐、一罐 2 箱，舊正式版永遠轉）。"""
    import ctypes
    import threading
    me, done, lock = threading.get_ident(), threading.Event(), threading.Lock()

    def ring():
        wait = MAX_SECONDS
        while not done.wait(wait):
            wait = 5          # 剛好在收尾的地方被接走，就再叫一次
            with lock:
                if not done.is_set():
                    ctypes.pythonapi.PyThreadState_SetAsyncExc(ctypes.c_ulong(me), ctypes.py_object(_TimeUp))

    threading.Thread(target=ring, daemon=True).start()
    try:
        try:
            return _english_run(q, version)
        finally:
            with lock:
                done.set()
    except _TimeUp:
        why = f"Time limit: no answer within {MAX_SECONDS} seconds. / 超過 {MAX_SECONDS} 秒還沒算完，先停下來"
        return dict(answered=False, answer=None, route=BETA_TAG if version != FACT else "—", seconds=MAX_SECONDS, refusal=why, fact_tables=[], sentences=[],
                    notices=[], ledger=[], thinking=["—"], triggers=[], extra=None, steps=[], raw={"判": "錯誤", "因": why}, beta=version != FACT)


def _english_run(q, version):
    if version in (BETA, OLD_TOO):
        import time
        import beta試答
        head_tag = beta試答.底版()
        if head_tag:
            start = time.monotonic()
            try:
                r = beta試答.試答(q, 舊版=version == OLD_TOO)
            except Exception as exc:     # noqa: BLE001
                r = {"判": "錯誤", "因": f"Beta 模組出錯（{type(exc).__name__}）"}
            ok = r.get("判") == "答" and r.get("答") is not None
            sec = round(time.monotonic() - start, 2)
            table = r.get("表")
            if not ok:
                return dict(answered=False, answer=None, route=f"🧪 {BETA_TAG} (HEAD {head_tag})",
                            seconds=sec, refusal=r.get("因") or "",
                            fact_tables=[str(table)] if table else [], sentences=[], notices=[],
                            ledger=[], thinking=["—"], triggers=[], extra=None, steps=[], raw=r, beta=True)
            mods = r.get("Beta") or []
            src = "、".join(mods) if mods else (f"答者 {r.get('答者') or '事實表'} · " + (r.get("來源") or f"主線 HEAD {head_tag}"))
            return dict(answered=True, answer=SOLVER._num(r["答"]),
                        route=f"🧪 {BETA_TAG} (HEAD {head_tag}) · {src}",
                        seconds=sec, refusal="",
                        fact_tables=[str(table)] if table else [], sentences=[],
                        notices=[f"🧪 {BETA_TAG}（底層主線 HEAD {head_tag}，未過全尺）"],
                        ledger=[], thinking=["—"], triggers=[], extra=None, steps=[], raw=r, beta=True)
        d = _english_run(q, FACT)
        if d["answered"]:
            return d
        start = time.monotonic()
        try:
            r = beta試答.試答(q)
        except Exception as exc:     # noqa: BLE001
            r = {"判": "錯誤", "因": f"Beta 模組出錯（{type(exc).__name__}）"}
        ok = r.get("判") == "答" and r.get("答") is not None
        if not ok:
            why = r.get("因") or ""
            d["refusal"] = f"{d['refusal']}\n\nBeta: {why}" if why else d["refusal"]
            return d
        table = r.get("表")
        return dict(answered=True, answer=SOLVER._num(r["答"]), route=f"🧪 {BETA_TAG} · " + "、".join(r.get("Beta") or ["Beta"]),
                    seconds=round(d["seconds"] + time.monotonic() - start, 2), refusal="",
                    fact_tables=[str(table)] if table else [], sentences=[], notices=[f"🧪 {BETA_TAG}（正式版拒答：{d['refusal'][:120]}）"],
                    ledger=[], thinking=["—"], triggers=[], extra=None, steps=[], raw=r, beta=True)
    import time
    if version != FACT:
        raise ValueError("Unknown version")
    start = time.monotonic()
    try:
        from 指揮前置 import 事實表答
        result = 事實表答(q)
    except Exception as exc:
        # Missing dependencies must never trigger a legacy answer.
        # 12-19 使用者「那個型別錯誤是不是我們自己輸出的」：是——舊訊息寫 unavailable 像是沒裝好，其實多半是解題程式自己丟例外；
        # 改成寫「程式出錯」＋最後一層的檔名:行號，回報時一眼看出是哪裡炸。
        import traceback
        tb = traceback.extract_tb(exc.__traceback__)
        where = f" @ {os.path.basename(tb[-1].filename)}:{tb[-1].lineno}" if tb else ""
        kind = "Fact engine import failed / 事實表載入失敗" if isinstance(exc, ImportError) else "Fact engine crashed / 事實表程式出錯（我們的 bug，不是題目問題）"
        result = {"判": "錯誤", "因": f"{kind} ({type(exc).__name__}{where})"}
    ok = result.get("判") == "答" and result.get("答") is not None
    table = result.get("表")
    return dict(answered=ok, answer=SOLVER._num(result["答"]) if ok else None,
                # 12-21 使用者 02:15「誰答的標記一下」：答者＝事實表（新路）／樹讀者、吸附卡（舊路後備），由 指揮前置.答者 給
                route=f"答者 {result.get('答者') or '事實表'}" + ("（舊路後備）" if result.get("答者") in ("樹讀者", "吸附卡") else "")
                      + " · " + (result.get("來源") or "—"),
                seconds=round(time.monotonic() - start, 2), refusal=result.get("因") or "",
                fact_tables=[str(table)] if table else [], sentences=[], notices=[], ledger=[],
                thinking=["—"], triggers=[], extra=None, steps=[], raw=result)


def solve(text, version=FACT):
    """解題入口規格（沿用 題目入口.切題／_同）：題和題之間空行或一行 ---；可加「答案: N」「標答: N」對答案；# 開頭是註解。
    每題：答案、欄（主／通報／拒）、拒因、對錯；最後一行總結。（一次回完整結果；介面用 _solve_steps 逐題串流）"""
    r = None
    for r in _solve_steps(text, version):
        pass
    return r


def _逐句拒因(raw):
    """哪一句看不懂、沒懂的地方（指揮前置 的 逐句拒因；12-22 使用者「直接說哪句，哪裡沒懂就行了」）。沒有 → []。
    新版卡在哪排前面、標「新：」；凍結的舊版說的標「舊：」（使用者 12-26 07:35「舊版說的話標一下"舊："這樣就知道了」）。"""
    raw = raw or {}
    乾 = lambda s: str(s).replace("|", "/").replace("$", "＄")
    新 = (raw.get("新路") or {}).get("因")
    if not 新 and raw.get("來源") in ("描述入口", "走新入口"):
        return [乾(s) for s in raw.get("逐句拒因") or []]
    return ([f"新：{乾(新)}"] if 新 else []) + [f"舊：{乾(s)}" for s in raw.get("逐句拒因") or []]


def _solve_steps(text, version=FACT):
    """逐題產生：每解完一題 yield 一次「目前為止」的 7 格（第一格標進度），最後 yield 完整結果。"""
    text = (text or "").strip()
    if not text:
        yield ("Paste a problem first. / 請先貼一題英文應用題。",) + ("",) * 6
        return
    if len(text) > MAX_CHARS * MAX_PROBLEMS:
        yield (f"Too long: at most {MAX_CHARS * MAX_PROBLEMS} characters. / 一次最多 {MAX_CHARS * MAX_PROBLEMS} 字。",) + ("",) * 6
        return
    items = ENTRY.切題(text)
    if not items:
        yield ("No problem found (only comments?). / 沒有讀到題目（只有註解？）",) + ("",) * 6
        return
    if len(items) > MAX_PROBLEMS:
        yield (f"Too many problems: {len(items)} found, at most {MAX_PROBLEMS}, separated by a blank line or `---`. / 讀到 {len(items)} 題，一次最多 {MAX_PROBLEMS} 題（空行或 --- 分隔）。",) + ("",) * 6
        return
    rows, boxes, results, corrs = [], [[] for _ in range(6)], [], []
    answers = _batch_results(items, version, "paste")
    for i, it in enumerate(items, 1):
        if len(items) > 1:      # 逐題串流：先標進度，前面已解完的題先顯示
            yield ((f"⏳ Solving problem {i} of {len(items)}… / 解第 {i}／{len(items)} 題中…"
                    + "".join("\n\n---\n\n" + x for x in rows)),) + tuple("\n\n".join(b) for b in boxes)
        label = "中文版" if _is_zh(it["題"]) else version
        reply = next(answers)
        if reply is None:
            r = _solve_one(it["題"], version)
            d = _LAST.get("d") or {}
        elif "error" in reply:
            r, d = (reply["error"],) + ("",) * 6, {"refusal": reply["error"]}
        else:
            r, d = reply["render"], reply["data"]
        gold = it["答"]
        before = None
        if it.get("訂正") and d and label != "中文版":
            # 暫時訂正：照本機 題目入口 流程（訂正前 → 逐條吸收 → 訂正後），規則只活在這次請求的記憶體，不寫任何檔
            before = _col_ans(d)
            x = {"題": it["題"], "答": gold, "訂正": list(it["訂正"])}
            try:
                d1, x = ENTRY.暫時訂正(x, i, 解=lambda q: _english(q.replace("\n", " "), version))
            except Exception as ex:     # noqa: BLE001  訂正流程出錯：照訂正前的結果回，說明錯在哪
                d1 = d
                x["學"] = (x.get("學") or []) + [f"（訂正流程出錯 / correction failed: {type(ex).__name__}: {str(ex)[:160]}）"]
            if d1.get("answered") or not d.get("answered"):      # 本機同規則：訂正後有主答才換掉訂正前的主答
                d = d1
                r = _render(d1)
            c1, a1 = _col_ans(d1)
            after = (f"{c1} {a1}" if a1 is not None else "拒 / refused") + (f" → {_verdict(a1, gold)}" if gold is not None and a1 is not None else "")
            if a1 is None and d1.get("refusal"):
                after += f"（{str(d1['refusal'])[:160]}）"
            corrs.append((i, before, x.get("學") or [], after))
        col, ans = _col_ans(d)
        raw = d.get("raw") or {}
        verdict = _verdict(ans, gold, _state(raw))
        results.append((col, ans, gold, verdict, _state(raw)))
        why = "" if ans is not None and col == "主" else str(d.get("refusal") or raw.get("拒因") or "")[:400].replace("|", "/")
        bnote = ""
        if before is not None:
            bnote = f" (before correction / 訂正前 {before[0]} {before[1] if before[1] is not None else '—'})"
        # #450（使用者 12-10「改成表格切橫線就行，直線會讓文字站起來」）：不用直欄表格；一題一塊、欄位一行一個上下排、塊間橫線
        display, sentence = _answer_text(d) if col == "主" else (ans if ans is not None else "—", "")
        fields = [f"**Problem {i} / 第 {i} 題** · {label}",
                  f"Answer / 答案: **{display}**{bnote}" if ans is not None or not _state(raw) else f"**{_why(raw, why)[0]}**{bnote}",
                  f"Column / 欄: {col}"]
        if sentence:
            fields.insert(2, sentence)
        if gold is not None:
            fields += [f"Gold / 標答: {gold}", f"Result / 對錯: {verdict}"]
        if why:
            白 = [_why(raw, why)[1]] if _state(raw) else _逐句拒因(raw)
            fields += (["What is missing / 缺什麼:" if _state(raw) == "拒答" else "Stuck at / 卡在哪:"] if _state(raw) else ["Not understood / 看不懂:"]) + 白 if 白 else [f"Refusal / 拒因: {why}"]
        fields.append(f"Problem / 題目: {it['題'][:120]}{'…' if len(it['題']) > 120 else ''}")
        blk = "  \n".join(fields)
        rows.append(blk)
        for k in range(6):
            boxes[k].append(f"── Problem {i} / 第 {i} 題 ──\n{r[k + 1]}")
    n = len(items)
    main = sum(1 for c, a, g, v, *_ in results if c == "主")
    note = sum(1 for c, a, g, v, *_ in results if c == "通報")
    ref = n - main - note
    right = sum(1 for c, a, g, v, *_ in results if c == "主" and v.startswith("✅"))
    wrong = sum(1 for c, a, g, v, *_ in results if c == "主" and v.startswith("❌"))
    nright = sum(1 for c, a, g, v, *_ in results if c == "通報" and v.startswith("✅"))
    nwrong = sum(1 for c, a, g, v, *_ in results if c == "通報" and v.startswith("❌"))
    graded = sum(1 for c, a, g, v, *_ in results if g is not None)
    summ = (f"**Summary / 總結**: total / 總 {n}; answered / 答 {main + note}, refused / 拒 {ref}. "
            f"Main column / 主答欄: {main} answered, {right} right, {wrong} wrong"
            f"{'' if graded else ' (no gold given / 沒給答案)'}; "
            f"Notice column / 通報欄: {note} answered, {nright} right, {nwrong} wrong.")
    if any(it.get("卡") for it in items):
        summ += "\n\n(Sentence-card lines (`名:` / `當:` …) are not supported on this Space and were ignored. / 此 Space 不支援 句型卡 行，已略過。)"
    corr_md = "\n\n".join(_corr_md(i, b, learned, after, n) for i, b, learned, after in corrs)
    if corr_md:
        corr_md = "\n\n" + corr_md
    if n == 1:
        detail = _逐句拒因(raw) if why and not _state(raw) else []
        head = r[0] + ("\n\n" + "  \n".join(["**Not understood / 看不懂**"] + detail) if detail else "") + f"\n\nVersion / 版本 · {label}" + (f"\n\nGold / 標答: {gold} → {verdict}" if gold is not None else "") + corr_md + "\n\n" + summ
        yield (head,) + tuple(r[1:])
        return
    # 12-21 使用者 08:40「跑完題目，原本的跑題條那裡輸出整體成績，這樣我就不用往下拉」（規格：發布\Space頁面規格.md）
    if graded:
        總, 細 = _score_line([_kind(a, g, 態) for c, a, g, v, 態 in results], [_is_sealed(it["題"]) for it in items])
        top = f"### ✅ Done / 跑完：{總}（total / 共 {n}）\n\n{細}"
    else:
        top = f"### ✅ Done / 跑完：answered / 答 **{main + note}** · refused / 拒 **{ref}**（total / 共 {n}；no gold / 沒給答案）"
    head = top + "\n\n" + summ + "\n\n---\n\n" + "\n\n---\n\n".join(rows) + "\n\n---" + corr_md + "\n\n" + summ
    yield (head,) + tuple("\n\n".join(b) for b in boxes)


def _col_ans(d):
    """→ (欄, 答)：主答欄／通報欄／拒。"""
    raw = d.get("raw") or {}
    col = raw.get("欄") or "拒"
    if d.get("answered"):
        return "主", d["answer"]
    if col == "通報" and raw.get("答") is not None:
        return "通報", ENTRY._數(raw["答"])
    return "拒", None


def _may_refuse(gold):
    """標答寫「不該答」：Answer: refuse、3 & refuse、拒。"""
    from 工具.對答案 import 該拒
    return gold is not None and any(該拒(x) for x in str(gold).split("&"))


_KINDS = {"答對": "answered right / 答對", "該拒而拒": "rightly refused / 該拒絕而拒絕", "答錯": "answered wrong / 答錯",
          "該拒卻答": "should have refused / 該拒絕卻答了", "誤拒": "blamed the problem, but it has an answer / 有答案卻說題目沒說清楚",
          "不會": "could not answer / 不會答", "該拒說不會": "should be refused, but only said it cannot / 該拒絕，我們只說不會"}
_BLAME = "🚫 Refused: the problem does not say / 拒答：題目沒說清楚"
_CANNOT = "🤷 Cannot do it yet / 不會"


def _state(raw):
    """拒答＝讀懂了，是題目沒說；不會＝我們讀不懂或還沒學（使用者 12-26 07:05「拒答改成，拒答和不會，這樣就清楚了」）。舊的程式版本沒有這一格 → 空的。"""
    態 = (raw or {}).get("態")
    return 態 if 態 in ("拒答", "不會") else ""


def _why(raw, refusal):
    """→ (標題, 一句原因)。拒答講題目缺什麼，不會講卡在哪。"""
    raw, 態 = raw or {}, _state(raw)
    if not 態:
        return "Time limit / 時間到" if str(refusal or "").startswith("Time limit") else "Refused / 拒答", str(refusal or "")
    return (_BLAME, raw.get("缺什麼") or str(refusal or "")) if 態 == "拒答" else (_CANNOT, raw.get("卡在哪") or str(refusal or ""))


def _kind(ans, gold, state=""):
    """一題算哪一種（貼題和上傳檔案共用）。對＝答對＋該拒而拒；錯＝答錯＋該拒卻答＋誤拒；其他＝不會（使用者 12-26 06:46「把題目該拒絕的寫拒絕算對，輸出成績時再細分」、07:05 拒答和不會分開）。
    該拒的題只說「不會」不算對：那是看不懂，不是看出題目缺什麼。state 空的（沒回報、當掉）也不算對。"""
    if gold is None:
        return None
    if ans is None:
        if _may_refuse(gold):
            return "該拒而拒" if state == "拒答" else "該拒說不會"          # 沒有狀態＝沒說是題目缺條件，不算看出來（GPT 審查 12-29）
        return "誤拒" if state == "拒答" else "不會"
    if _same(ans, gold):
        return "答對"
    return "該拒卻答" if all(_may_refuse(x) for x in str(gold).split("&")) else "答錯"


_SEALED = {"prints": None}


def _is_sealed(text):
    """這一題是不是封存題：只比指紋（題文的雜湊），這裡沒有、也看不回原題。指紋檔不在 → 都不是。算法跟 專案/團隊系統/封存指紋.指 同一個。"""
    import hashlib
    import json
    if _SEALED["prints"] is None:
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sealed_prints.json"), encoding="utf-8") as f:
                _SEALED["prints"] = frozenset(json.load(f)["prints"])
        except (OSError, ValueError, KeyError):
            _SEALED["prints"] = frozenset()
    words = " ".join(re.findall(r"[a-z0-9\u4e00-\u9fff]+", str(text or "").lower()))
    return hashlib.sha256(words.encode()).hexdigest()[:16] in _SEALED["prints"]


def _sealed_lines(kinds, sealed):
    """有封存題才多兩行：封存題、公開題各對幾成（使用者 01-02 15:35「有偵測到封存再額外多一個，分開成績」）。沒標答的題不算在內。"""
    if not any(k and s for k, s in zip(kinds, sealed)):
        return ""
    return _part_lines((("Sealed / 封存題", [k for k, s in zip(kinds, sealed) if s]), ("Open / 公開題", [k for k, s in zip(kinds, sealed) if not s])))


def _score_line(kinds, sealed=()):
    """成績一行：先總數，再細分。sealed＝每一題是不是封存題，跟 kinds 一樣長。"""
    n = {k: sum(1 for x in kinds if x == k) for k in _KINDS}
    return (f"right / 對 **{n['答對'] + n['該拒而拒']}** · wrong / 錯 **{n['答錯'] + n['該拒卻答'] + n['誤拒']}** · could not answer / 不會 **{n['不會'] + n['該拒說不會']}**",
            " · ".join(f"{_KINDS[k]} {v}" for k, v in n.items() if v or k not in ("誤拒", "該拒說不會")) + _odd_even(kinds) + _sealed_lines(kinds, sealed))


def _odd_even(kinds):
    """單數題、雙數題各對幾成（使用者 01-02 14:05「方便追蹤封存」）：照檔案裡第幾題算；沒標答的題不算在內，逾時、當掉的算不會。"""
    return _part_lines((("Odd-numbered / 單數題", kinds[0::2]), ("Even-numbered / 雙數題", kinds[1::2])))


def _part_lines(parts):
    """[(哪一半, 每題算哪一種)…] → 一半一行：對幾題／共幾題和百分比、錯、不會。"""
    lines = []
    for name, part in parts:
        part = [k for k in part if k]
        if not part:          # 這一半都沒標答：只寫另一半
            continue
        right = sum(k in ("答對", "該拒而拒") for k in part)
        wrong = sum(k in ("答錯", "該拒卻答", "誤拒") for k in part)
        lines.append(f"{name}: right / 對 **{right}/{len(part)}（{right / len(part):.1%}）** · wrong / 錯 {wrong} · could not answer / 不會 {len(part) - right - wrong}")
    return "\n\n" + "  \n".join(lines) if lines else ""


def _verdict(ans, gold, state=""):
    if gold is None:
        return "—"
    kind = _kind(ans, gold, state)
    if kind == "該拒說不會":
        return "🤷 不會（the problem lacks information; we only said we cannot / 題目缺條件，我們只說不會，不算對）"
    if kind == "誤拒":
        return f"❌ 錯（we blamed the problem; gold / 我們說題目沒說清楚，標答 {gold}）"
    if ans is None and _may_refuse(gold):
        return "✅ 對（refusal expected / 本來就不該答）"
    if ans is None:
        return "—（no answer / 未作答）"
    return "✅ 對" if _same(ans, gold) else f"❌ 錯（gold / 標答 {gold}）"


_GOLD_UNIT = re.compile(r"\s*(\$?-?\d[\d,]*(?:\.\d+)?(?:/\d+)?)\s*([^\d\s].*)?$")


def gold_split(gold):
    """12-21 使用者 21:21：標答可帶單位「Answer: 5 apples」「Answer: 90 km/h」（數字在前、單位在後、可省）→ (數字, 單位或 None)。
    後面還有數字（多答「23, 12」「23 chickens, 12 rabbits」）就不拆，原樣回。"""
    g = str(gold).strip()
    if "&" in g:          # 12-24 使用者 03:00：爭議題標答寫兩個「80 & 81 dollars」，哪個都給過
        parts = [gold_split(x) for x in g.split("&")]
        return "&".join(x for x, _ in parts), next((u for _, u in parts if u), None)
    m = _GOLD_UNIT.fullmatch(g)
    if not m or not m.group(2) or re.search(r"\d", re.sub(r"(?<=[A-Za-z])\^?[23](?![\d.])", "", m.group(2))):          # cm2、cm^3、m/s2 的 2、3 是單位的一部分（GPT 審查 12-29）
        return g, None
    return m.group(1), m.group(2).strip() or None


def _radical_key(text):
    """單值的符號及平方；數字只用有理數，避免浮點截尾。"""
    from fractions import Fraction
    s = str(text).strip().replace("−", "-")
    if len(s) > 128:
        return None
    number = r"[0-9]+(?:/[0-9]+|\.[0-9]+)?"
    root = re.fullmatch(rf"([+-]?)({number})?\s*√(?:([0-9]+)|\(({number})\))", s)
    try:
        if root:
            coefficient = Fraction(root[2] or 1)
            squared = coefficient ** 2 * Fraction(root[3] or root[4])
            return (root[1] == "-" and squared != 0, squared)
        if re.fullmatch(rf"[+-]?{number}", s):
            value = Fraction(s)
            return (value < 0, value ** 2)
    except (ValueError, ZeroDivisionError):
        return None
    return None


def _same(ans, gold):
    """12-16：分數答案寫成「544/5 (≈108.8)」（半形括號＋≈），舊版只切全形「（」→ 對的答案被判錯；分數本身與 ≈ 後的小數都拿去比。
    12-21：標答帶單位只比數字（單位另欄對，見 驗證.py）。"""
    gold = gold_split(gold)[0]
    if "&" in str(gold):
        return any(_same(ans, x) for x in str(gold).split("&") if not _may_refuse(x))
    s = str(ans)
    if "√" in s or "√" in str(gold):
        # 一個根式只有一個值，禁止回退到多答抽數字。
        left, right = s.strip(), str(gold).strip()
        if suffix := re.search(r"\s+[a-zA-Z]+$", right):
            if left.endswith(suffix[0]):
                left, right = left[:-len(suffix[0])], right[:suffix.start()]
        a = _radical_key(left)
        return a is not None and a == _radical_key(right)
    cands = {s.split("（")[0].strip(), s.split(" (")[0].strip()}
    m = re.search(r"≈\s*(-?[\d.,]+)", s)
    if m:
        cands.add(m.group(1))
    m = re.fullmatch(r"(-?\d+)/(\d+)", s.split(" (")[0].split("（")[0].strip())
    if m and int(m.group(2)):
        cands.add(repr(int(m.group(1)) / int(m.group(2))))
    if any(ENTRY._同(c, str(gold)) for c in cands if c):
        return True
    # 12-17：多個答案（雞兔「23 chickens, 12 rabbits」對標答「23, 12」）→ 依序抽數字逐一比
    分 = [bool(re.search(r"\d\s*/\s*\d", x)) for x in (str(gold), s)]
    if 分[0] != 分[1] and ":" not in str(gold):          # 1/2 和「1, 2」是不同的答案（GPT 審查 12-29）；標答 2:3、答 2/3 照舊算對
        return False
    num = re.compile(r"-?\d+(?:\.\d+)?")
    g, a = num.findall(str(gold).replace(",", ", ")), num.findall(s)
    return len(g) >= 2 and len(a) == len(g) and all(ENTRY._同(x, y) for x, y in zip(a, g))


CORR_FORMAT = ("Format / 格式：`訂正: leased = occupied`（word or phrase = a wording it already knows / 說法 = 已會的說法）"
               " or / 或 `訂正: 第2句 = …`（rewrite sentence 2 / 改寫第 2 句）")


def _corr_md(i, before, learned, after, n):
    """暫時訂正的三段：訂正前／每條吃進去沒有／訂正後。"""
    head = ("**Temporary correction / 暫時訂正**" + (f" — Problem {i} / 第 {i} 題" if n > 1 else "")
            + "（this request only; not saved as a rule / 只在這次有效，不會變成規則）")
    b = f"{before[0]} {before[1]}" if before[1] is not None else "拒 / refused"
    lines = "\n".join(s.rstrip().replace("已上線", "這次請求內生效") for s in learned
                      if "外池全量兩臂" not in s) or "—"      # 本機用語「已上線／外池兩臂」在線上版不成立
    hint = f"\n\n{CORR_FORMAT}" if any("看不懂這行訂正" in s for s in learned) else ""
    return (f"{head}\n\n1. Before / 訂正前：{b}\n2. Corrections / 每條訂正：\n\n```text\n{lines}\n```{hint}\n\n"
            f"3. After / 訂正後：{after or '—'}")


_LAST = {}


# 12-14 使用者 04:06「中文版也一起放上去，偵測到中文就改跑中文版」：題目含漢字 → 中文程式（早期版本，solver/中文/位置.py）；
# 中文拒讀就照實說拒因，不退回英文。
_ZH = {}
_CJK = re.compile(r"[一-鿿]")
_LATIN = re.compile(r"[A-Za-z]")


def _is_zh(text):
    """12-15 Claude 筆記本：舊版「有任一漢字就走中文」會把夾中文字的英文題誤送中文版 →
    改成漢字占（漢字＋英文字母）過半才走中文。"""
    zh = len(_CJK.findall(text))
    en = len(_LATIN.findall(text))
    return zh > 0 and zh * 2 > zh + en


_ZH_LOCK = __import__("threading").Lock()


def _zh_ask(q, 秒=60):
    """問中文服務（solver/中文/…/服務.py，自己一個程序、只載一次）；程序死了或逾時 → 關掉、下一題重開。"""
    import json, subprocess, sys, threading
    根 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "solver")
    夾 = os.path.join(根, "中文", "交換", "中文原型", "主線")
    with _ZH_LOCK:
        p = _ZH.get("p")
        if p is None or p.poll() is not None:
            env = dict(os.environ, PYTHONIOENCODING="utf-8", 中文舊讀法夾=夾, 語法模組夾=os.path.join(根, "手搓算術", "語法模組"))
            p = _ZH["p"] = subprocess.Popen([sys.executable, "-B", "-X", "utf8", os.path.join(夾, "服務.py")], stdin=subprocess.PIPE,
                                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env, text=True, encoding="utf-8")
        鐘 = threading.Timer(秒, p.kill)
        鐘.start()
        try:
            p.stdin.write(json.dumps({"題": q}, ensure_ascii=False) + "\n")
            p.stdin.flush()
            行 = p.stdout.readline()
        finally:
            鐘.cancel()
        if not 行:
            _ZH.pop("p", None)
            raise RuntimeError("中文程式沒有回答（檔案不齊或逾時）")
    r = json.loads(行)
    if r.get("例外"):
        raise RuntimeError(r["例外"])
    return r


def _solve_zh(text):
    import time
    t0 = time.time()
    q = re.sub(r"(?<=[一-鿿\d])\s+(?=[一-鿿\d])", "", text.replace("\n", ""))   # 「有 8 張」→「有8張」，只去字與數字間空白
    r = _zh_ask(q)
    sec, ans, 說 = round(time.time() - t0, 2), r["答"], r["說明"] or ""
    d = {"answered": ans is not None, "answer": ans, "route": "中文版", "seconds": sec,
         "refusal": "" if ans is not None else "中文版還讀不懂：" + 說, "raw": {"欄": "主" if ans is not None else "拒"}}
    _LAST["d"] = d
    if ans is not None:
        head = f"### Answer / 答案: **{ans}**\n\nRoute / 走的路: `中文版` · {sec} s"
        return (head, _lines([text.strip()], "—"), _lines([x for x in 說.splitlines() if x.strip()], "—"), "—", "—", "—", "—")
    return (f"### Refused / 拒答\n\nReason / 原因: 中文版還讀不懂：{說}\n\n{sec} s", _lines([text.strip()], "—"), "—", "—", "—", "—", "—")


def _solve_one(text, version=FACT):
    _LAST.clear()
    if len(text) > MAX_CHARS:
        return (f"Too long: at most {MAX_CHARS} characters. / 一次最多 {MAX_CHARS} 字。",) + ("",) * 6
    if _is_zh(text):
        return _solve_zh(text)
    d = _english(text.replace("\n", " "), version)
    _LAST["d"] = d
    return _render(d)


def _answer_text(d):
    ans = d.get("answer")
    if not d.get("answered") or ans is None:
        return "—", ""
    raw = d.get("raw") or {}
    display = raw.get("答顯示") if raw.get("單位") else None
    sentence = raw.get("答句") if raw.get("答句自檢") != "不符" else None
    def plain(value):
        text = html.escape(" ".join(str(value).splitlines()), quote=False)
        for char in ("\\", "*", "_", "`", "[", "]", "|", "~"):
            text = text.replace(char, "\\" + char)
        return text
    return plain(display or ans), plain(sentence or "")


def _how(raw):
    """答案是真的讀題還是預測的；預測的寫是誰（使用者 01-01 13:50、17:15「這種零件都算預測，log再去細分誰預測了」）。舊的底沒有這一格就不寫。"""
    raw = raw or {}
    how = str(raw.get("怎麼答的") or "")
    if how.startswith("預測"):
        kind, _, who = how.removeprefix("預測：").rstrip("）").partition("（")
        why = {"換成像的題": "the problem was replaced by a similar one. / 沒有直接讀懂，是換成像的題來算的。",
               "只看數字": "guessed from the numbers and the words next to them. / 句子沒有全部讀懂，看每個數字旁邊的字猜的。",
               "整題零件": "one specialised part handled the whole problem. / 一支專門的零件自己包辦整題，沒有寫進共用的事實表。"}.get(kind, "")
        used = next((str(x).split("｜")[2] for x in (raw.get("換過") or []) if str(x).startswith("選｜") and str(x).count("｜") > 2), "") if kind == "換成像的題" else ""
        used = html.escape(used.replace("`", "'"), quote=False)[:400]
        return (f"🔮 **Prediction / 預測**: {why}" + (f" Part / 哪一支：`{html.escape(who, quote=False)}`" if who else "") + (f"\n\nUsed / 換成：`{used}`" if used else ""))
    return {"真讀題": "📖 Read from the problem itself / 真讀題", "舊版讀法": "🗄️ Answered by the older reader / 舊版讀法"}.get(how, "")


def _render(d):
    display, sentence = _answer_text(d)
    if d["answered"] and d.get("beta"):
        head = f"### 🧪 Beta answer / Beta 答案: **{display}**\n\n⚠️ {BETA_TAG}\n\nRoute / 走的路: `{d['route']}` · {d['seconds']} s"
    elif d["answered"]:
        head = f"### Answer / 答案: **{display}**\n\nRoute / 走的路: `{d['route']}` · {d['seconds']} s"
    else:
        題頭, 因 = _why(d.get("raw"), d["refusal"])
        head = f"### {題頭}\n\n" + (f"{因}\n\n" if _state(d.get("raw")) else "" if _逐句拒因(d.get("raw")) else f"Reason / 原因: {因}\n\n") + f"{d['seconds']} s"
    if sentence:
        head += "\n\n" + sentence
    if d["answered"] and (how := _how(d.get("raw"))):
        head += "\n\n" + how
    extra = d["extra"] or "—"
    if d["extra"]:
        extra += f"  (main answer {d['answer']} already has the remainder removed / 主答已捨去餘數)"
    sentences = _lines(d["sentences"] + [("🔎 " if n.startswith("【可讀】") else "📣 ") + n for n in d["notices"]], "—")
    ledger = _lines(d["ledger"], "(no ledger lines / 沒有帳本行)")
    if d["fact_tables"]:
        ledger += "\n\nFact table / 事實表:\n" + "\n\n".join(d["fact_tables"])
    thinking = _lines(d["thinking"], "(the thinking loop did not run: it only starts when the normal reading refuses / 一般讀法沒拒答就不進思考迴圈)")
    triggers = _lines(d["triggers"], "—")
    steps = _lines(d["steps"], "—")
    return head, sentences, ledger, thinking, triggers, extra, steps


_TITLES = ("Each sentence read as / 每句讀成什麼", "Ledger / 帳本", "Thinking loop / 思考迴圈",
           "Rules fired / 觸發的規則", "Extra answer / 額外回答", "Steps / 步驟")


def solve_ui(text):
    """12-07 21:1x 使用者「題目輸入區增加清除按鈕，作答區增加複製按鈕」：多一格全部結果純文字（可一鍵複製）。"""
    return _with_all(solve(text))


def _with_all(r):
    # #441（12-09 Space發布四任）：暫時訂正的三段（訂正前／每條／訂正後）已在 r[0] 裡，這格把它跟各區塊併成一段，一次複製全部
    head = r[0].replace("```text\n", "").replace("\n```", "").replace("### ", "").replace("**", "").replace("`", "")
    body = "\n\n".join(f"【{t}】\n{x}" for t, x in zip(_TITLES, r[1:]) if x and x != "—")
    return tuple(r) + (head + "\n\n" + body,)


def solve_ui_stream(text, version=FACT):
    """12-15 使用者 02:00 放寬到 30 題：逐題串流，每解完一題畫面（含複製用的整段）就更新一次。"""
    from contextlib import closing
    with closing(_solve_steps(text, version)) as steps:
        for r in steps:
            yield _with_all(r)


# 12-15 使用者 02:00「解題按鈕附近增加輸出結果的一鍵複製扭，這樣不用拉到下面按」：複製「完整結果一整段」那格
COPY_JS = """(x) => {
  const btn = document.querySelector('#copy_result_btn');
  const say = (t) => { if (btn) { const o = btn.dataset.label || btn.innerText; btn.dataset.label = o;
                       btn.innerText = t; setTimeout(() => { btn.innerText = o; }, 1500); } };
  if (!x) { say('Nothing to copy yet / 還沒有結果'); return; }
  const fallback = () => { const ta = document.createElement('textarea'); ta.value = x; document.body.appendChild(ta);
                           ta.select(); let ok = false; try { ok = document.execCommand('copy'); } catch (e) {}
                           ta.remove(); say(ok ? 'Copied / 已複製 ✓' : 'Copy failed / 複製失敗'); };
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(x).then(() => say('Copied / 已複製 ✓'), fallback);
  } else { fallback(); }
}"""


# 12-12 使用者 11:3x「我們的引擎可以調整參數方便別人測試其他檔案?」：上傳題檔分頁（讀檔沿用 工具\跑檔.讀檔）
MAX_FILE_PROBLEMS = 5000  # 12-22 使用者 12:09「本來就只能一次500題，我們自己寫的程式，你可以去改高點」（原 500；全尺開發題 4,726）
# 12-16：四個實驗開關（四七零／拆解層／造表線_接主答_範圍／駁）連程式一起拿掉，一律照服務版預設（指揮圖「收起 4 個實驗開關」）


def _file_judge(d, gold):
    col, ans = _col_ans(d)
    if col == "拒" and gold is not None:      # 3&拒：答 3 或拒答都給過；標答寫 refuse：拒答才對，只說不會不算（使用者 12-26 07:05）
        return {"該拒而拒": "對", "誤拒": "錯"}.get(_kind(ans, gold, _state(d.get("raw"))), "拒"), col, ans
    if col != "主":
        return ("通報" if col == "通報" else "拒"), col, ans
    if gold is None:
        return "答", col, ans
    return ("對" if _same(ans, gold) else "錯"), col, ans


def test_file(f, version=FACT):
    import collections
    import json
    import tempfile
    import 跑檔
    if f is None:
        return "Upload a text file first (JSON Lines, JSON, or plain text). / 請先上傳題檔。", None
    path = getattr(f, "name", f)
    try:
        items = 跑檔.讀檔(str(path))          # 看內容分 JSON Lines／JSON／純文字，不看副檔名；純文字跟貼題走同一個 切題
    except Exception as ex:     # noqa: BLE001
        print(f"[上傳檔讀不了] {os.path.splitext(str(path))[1]} {os.path.getsize(path)} bytes {type(ex).__name__}", flush=True)          # 只記副檔名、大小、錯誤名，不記內容：12-26 使用者說什麼檔都不吃，線上沒有半點紀錄可查
        return f"Could not read the file / 讀不了這個檔：{type(ex).__name__}: {str(ex)[:200]}", None
    if not items:
        print(f"[上傳檔沒讀到題目] {os.path.splitext(str(path))[1]} {os.path.getsize(path)} bytes", flush=True)
        return "No problems found (need a question / 題 field, or blank-line / --- separated text). / 沒讀到題目。", None
    note = ""
    if len(items) > MAX_FILE_PROBLEMS:
        note = f"\n\n(Only the first {MAX_FILE_PROBLEMS} of {len(items)} problems were run. / 只跑前 {MAX_FILE_PROBLEMS} 題。)"
        items = items[:MAX_FILE_PROBLEMS]
    count, by_type, wrong, rows = collections.Counter(), collections.defaultdict(collections.Counter), [], []
    for t, reply in zip(items, _batch_results(items, version, "file")):
        text = str(t["文"])[:MAX_CHARS]
        d = {}
        try:
            if reply is not None:
                if "error" in reply:
                    v, col, ans, kind = "例外", "例外", reply["error"], None
                else:
                    d = reply["data"]
            elif _is_zh(text):
                _solve_zh(text)
                d = _LAST["d"]
            else:
                d = _english(text.replace("\n", " "), version)
            if not reply or "error" not in reply:
                if d.get("raw", {}).get("判") == "錯誤":
                    raise RuntimeError(d["refusal"])
                v, col, ans = _file_judge(d, t["標"])
                kind = _kind(ans, t["標"], _state(d.get("raw"))) if col != "通報" else None
        except Exception as ex:     # noqa: BLE001
            v, col, ans, kind = "例外", "例外", "時間到" if isinstance(d, dict) and str(d.get("refusal") or "").startswith("Time limit") else f"{type(ex).__name__}", None
        if v == "例外" and t["標"] is not None:          # 逾時、當掉：跟貼題那邊一樣算「不會」，兩邊的分母才一樣（Dot 01-02 抓到：貼題 3/8、上傳 3/6）
            kind = _kind(None, t["標"])
        count[v] += 1
        by_type[str(t.get("類") or "")][v] += 1
        if v == "錯":
            wrong.append((t["號"], text, ans, t["標"]))
        rows.append({"version": "中文版" if _is_zh(text) else version, "id": t["號"], "verdict": v, "kind": kind, "column": col, "answer": None if ans is None else str(ans),
                     "gold": t["標"], "type": t.get("類") or "", "problem": text,
                     # 12-22 使用者 12:09「跑慢的再覆驗就行」：帶拒因，回歸端才分得出「逾時」和「真的拒答」
                     "refusal": str(_why(d.get("raw"), d.get("refusal"))[1])[:200] if ans is None and isinstance(d, dict) else "", "state": _state(d.get("raw")) if isinstance(d, dict) else "", "how": str((d.get("raw") or {}).get("怎麼答的") or "") if isinstance(d, dict) else "",
                     # 12-21 使用者 21:18「對數字和對單位分開對，回答句不用對」：帶單位給驗證.py 對單位
                     "unit": ((d.get("raw") or {}).get("單位") if col == "主" else None) if isinstance(d, dict) else None,
                     "display": ((d.get("raw") or {}).get("答顯示") if col == "主" else None) if isinstance(d, dict) else None,
                     "gold_unit": gold_split(t["標"])[1] if t["標"] is not None else None,
                     "seconds": d.get("seconds") if isinstance(d, dict) else None})          # 找跑特別久的（使用者 12-31 12:36）
    # 12-23：結果檔和摘要都寫清楚是哪一版程式（使用者 02:45 拿舊版結果當新版看）
    commit = _which_commit(version)
    prints = _which_rules(version)      # 12-27 使用者 05:03：版本號換了、解題程式沒換，看不出來
    for r in rows:
        r["commit"] = commit
        r["solver_rules"], r["wording_tables"] = prints
    names = {"對": "right / 對", "錯": "wrong / 錯", "拒": "refused / 拒", "通報": "notice column only / 只在通報欄",
             "答": "answered, no gold / 有答無標答", "例外": "engine exception / 例外"}
    md = (f"English / 英文 · {version} · code / 程式版本 `{commit}` · rules / 解題規則 `{prints[0]}` · wordings / 說法表 `{prints[1]}`\n\n**{len(items)} problems / 題** — " + " · ".join(f"{names[k]}: **{count[k]}**" for k in names if count[k]) + note)
    if any(r["kind"] for r in rows):
        md += "\n\n" + "  \n".join(_score_line([r["kind"] for r in rows], [_is_sealed(t["文"]) for t in items]))
    if len(by_type) > 1:
        md += "\n\n**By type / 分類小計**  \n" + "  \n".join(
            f"{k or '(no type / 無類)'}: " + ", ".join(f"{names[x].split(' /')[0]} {c[x]}" for x in names if c[x])
            for k, c in sorted(by_type.items()))
    if wrong:
        md += "\n\n**First wrong answers / 前 5 個錯例**"
        for i, (n, text, ans, gold) in enumerate(wrong[:5], 1):
            md += f"\n\n---\n\n{i}. `{n}` answer / 答 **{ans}**, gold / 標答 **{gold}**  \n{text[:300]}"
    out = tempfile.NamedTemporaryFile("w", suffix="_results.jsonl", delete=False, encoding="utf-8")
    out.write("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n")
    out.close()
    return md, out.name


def _which_commit(version):
    """這個版本選項用的解題程式編號（FROZEN_COMMIT.txt 前 9 碼）。"""
    sub = "solver_beta" if "Beta" in str(version) else "solver"
    try:
        return open(os.path.join(os.path.dirname(os.path.abspath(__file__)), sub, "FROZEN_COMMIT.txt"), encoding="utf-8").read().strip()[:9]
    except OSError:
        return "?"


_RULES = {}


def _which_rules(version):
    """（解題規則指紋, 說法表指紋）：內容沒變，指紋就不變。版本號會因為只加題目檔而換，要看程式有沒有真的更新就看這兩個。"""
    import hashlib
    sub = "solver_beta" if "Beta" in str(version) else "solver"
    if sub not in _RULES:
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), sub)
        code, words = [], []
        for d, ds, fs in os.walk(root):
            ds[:] = [x for x in ds if x not in ("__pycache__", "分層", "nltk_data")]
            for f in fs:
                if f.endswith(".py"):
                    code.append(os.path.join(d, f))
                elif f.endswith(".json") and f != "UPDATED.json" or "概念表_分" in d and f.endswith(".jsonl") and "帳" not in f:
                    words.append(os.path.join(d, f))
        if sub == "solver_beta":          # Beta 另外掛的新概念模組在 solver/beta，換了也要看得出來（GPT 審查 12-29）
            extra = os.path.join(os.path.dirname(root), "solver", "beta")
            for f in sorted(os.listdir(extra)) if os.path.isdir(extra) else []:
                (code if f.endswith(".py") else words if f.endswith(".json") else []).append(os.path.join(extra, f))
        def mark(files):
            h = hashlib.sha256()
            for x in sorted(files, key=lambda x: os.path.relpath(x, root).replace(os.sep, "/")):          # 視窗用 \、雲端用 /，照系統的路徑排，兩邊順序不同、指紋就不同（12-27：同一包 a7c85a53 對 fdd7dca5）
                h.update(os.path.relpath(x, root).replace(os.sep, "/").encode("utf-8"))
                h.update(open(x, "rb").read().replace(b"\r\n", b"\n"))
            return h.hexdigest()[:8] if files else "?"
        _RULES[sub] = (mark(code), mark(words))
    return _RULES[sub]


def _solve_tab(version):
    inp = gr.Textbox(label="Problem(s) / 題目（English；多題用空行、--- 或題號（1. ／(1)／Q1:／第1題）分隔，題號會自動拿掉，最多 300 題；每題可加一行「Answer: 21」或帶單位「Answer: 5 apples」「Answer: 90 km/h」（數字在前、單位在後、可省；數字和單位分開對，答句不對）讓程式對答案；可加「訂正: X = Y」暫時教它（只在這次有效）；# 開頭是註解）", lines=6, placeholder=EXAMPLES[0])
    with gr.Row():
        btn = gr.Button("Solve / 解題", variant="primary")
        stop_btn = gr.Button("Stop / 停止", variant="stop")
        copy_btn = gr.Button("Copy result / 複製結果", elem_id="copy_result_btn")
        clear = gr.ClearButton([inp], value="Clear / 清除")
    head = gr.Markdown()
    everything = gr.Textbox(label="Full result in one block (answer, corrections, every section) — one copy button / 完整結果一整段（答案＋訂正過程＋各區塊），按一次複製全部",
                            lines=12, max_lines=40, show_copy_button=True)
    with gr.Row():
        sentences = gr.Textbox(label="Each sentence read as / 每句讀成什麼（✅ read ❌ stuck ⚠️ guessed）", lines=10, show_copy_button=True)
        ledger = gr.Textbox(label="Ledger / fact table · 帳本／事實表", lines=10, show_copy_button=True)
    with gr.Row():
        thinking = gr.Textbox(label="Thinking loop / 思考迴圈的思考句", lines=5, show_copy_button=True)
        triggers = gr.Textbox(label="Rules fired / 觸發的規則", lines=5, show_copy_button=True)
    extra = gr.Textbox(label="Extra answer / 額外回答（remainder / 餘數）", lines=1, show_copy_button=True)
    with gr.Accordion("All steps / 全部步驟", open=False):
        steps = gr.Textbox(label="Steps / 步驟", lines=10, show_copy_button=True)
    outs = [head, sentences, ledger, thinking, triggers, extra, steps, everything]
    clear.add(outs)
    gr.Examples(EXAMPLES, inputs=inp, label="Examples: public MAWPS / SVAMP / ASDiv problems; the last one shows a temporary correction / 公開例題；最後一題示範暫時訂正")
    paste_event = btn.click(solve_ui_stream, inputs=[inp, version], outputs=outs, concurrency_limit=1, concurrency_id="engine", api_name="solve_version")
    # Keep the original single-input endpoint for existing clients.
    gr.Button(visible=False).click(solve_ui_stream, inputs=inp, outputs=outs, concurrency_limit=1, concurrency_id="engine", api_name="solve")
    enter_event = inp.submit(solve_ui_stream, inputs=[inp, version], outputs=outs, concurrency_limit=1, concurrency_id="engine")
    stop_btn.click(None, cancels=[paste_event, enter_event], queue=False, api_name=False)
    copy_btn.click(None, inputs=everything, outputs=None, js=COPY_JS, api_name=False)

def _version_line():
    """頁面第一行＝更新時間（到小時）。12-15 使用者 06:03「之後space寫一下更新時間」；12-21 08:40「第一行寫更新時間（到小時）」。
    打包時自動寫 solver/UPDATED.json（不手填）；沒有就退回 FROZEN_TIME.txt（月日_時）。規格：發布\\Space頁面規格.md。"""
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        import json
        v = json.load(open(os.path.join(here, "solver", "UPDATED.json"), encoding="utf-8"))
        return (f"🕒 **更新：{v.get('time', '?')}**（Updated）"
                + (f"｜Beta `{v['beta_commit']}`（規則 `{_which_rules('Beta')[0]}`）" if v.get("beta_commit") else ""))
    except Exception:       # noqa: BLE001
        pass
    try:
        t = open(os.path.join(here, "solver", "FROZEN_TIME.txt"), encoding="utf-8").read().strip()   # 例 1221_07
        return f"🕒 **更新：{t[:2]}-{t[2:4]} {t[5:7]} 時**（Updated）"
    except Exception:       # noqa: BLE001
        return "🕒 更新時間不明（Updated: unknown）"


def _warm_up():
    """開放前先把每一段叫起來（舊路、樹讀者那支子程式、Beta）：不然第一個碰到的人要等十幾秒（使用者 12-26 14:27「速度變慢」；量到 13.8～35.8 秒）。"""
    import time
    import beta試答
    for v in (BETA,):          # 正式版不在頁面上了，不用叫起來（使用者 01-01 16:17）
        for q in beta試答.暖身題們:
            t = time.monotonic()
            try:
                _english_run(q, v)          # 載入不限時
            except Exception as exc:     # noqa: BLE001 暖身失敗不擋開站
                print("warm-up", type(exc).__name__, flush=True)
            print(f"warm-up {v[:4]} {time.monotonic() - t:.1f}s", flush=True)


if workers.CHILD:
    workers.serve(_english, _render, _warm_up)
    sys.exit(0)


# Default: one engine. On a 2-CPU machine two workers each load their own engine, so the first batch after a
# restart took 231 s instead of 42 s and later batches were not faster (12-30, same 30 problems, fresh start each time).
_WORKERS = int(os.environ.get("BC2_WORKERS", "1"))
_BATCH = workers.Batch(__file__, count=_WORKERS) if _WORKERS > 1 else None


def _batch_results(items, version, mode):
    if _BATCH is None:
        return iter([None] * len(items))
    return workers.results(_BATCH, items, version, mode, _is_zh, MAX_CHARS, _english, _render)


with gr.Blocks(title="Speaking Python") as demo:
    gr.Markdown(_version_line())
    gr.Markdown(INTRO)
    version = gr.Radio([("關（預設）/ Off (default)", BETA), ("開 / On", OLD_TOO)], value=BETA, label="Old reader / 舊版讀法：新的讀不懂時，要不要再用舊的試一次（比較慢、比較容易錯；中文題不受影響）")          # 預設 Beta：使用者 01-01 08:32「預設按鈕是事實表，忘了按 beta 就跑到舊版了」；後面那個值不改，用程式呼叫的照舊
    gr.Markdown("🧪 **Beta 新概念 / Beta new concepts**: always the latest development version (not yet full-ruler verified). Each answer says whether it was read from the problem, predicted, or given by the old reader. "
                "Its answers are marked Beta and are not part of the official record. / 一律用最新的開發版（未過全尺）；每題會寫是真讀題、預測，還是舊版讀法答的。")
    with gr.Tab("Solve / 解題"):
        _solve_tab(version)
    with gr.Tab("Test a file / 上傳題檔"):
        gr.Markdown(
            f"Upload a problem file, at most **{MAX_FILE_PROBLEMS}** problems, to see right / wrong / refused. The format is detected from the content, not the file name.\n\n"
            "| Format | How to write it |\n|---|---|\n"
            "| Plain text | problems separated by a blank line, `---` or numbers (`1.` `Q1:`); add a line `Answer: 5 apples` under each |\n"
            "| JSON Lines | one problem per line: `{\"question\": \"…\", \"answer\": \"5 apples\"}` |\n"
            "| JSON | a list of the same objects |\n"
            "| CSV, TSV | first row = field names, e.g. `question,answer` |\n"
            "| Word (.docx), Markdown | same as plain text. No PDF or Excel. On a phone, rename `.jsonl` to `.txt` if you cannot pick it |\n\n"
            "Question field: `question`, `problem`, `text`, `題目` (or SVAMP `Body` + `Question`). Answer field: `answer`, `label`, `gold`, `標答` (optional; GSM8K `#### 42` works). `type` is optional.\n\n"
            "**Answers**: number first, unit after it (optional). `1/2` = `0.5`, `1 1/2`, `75%` = `0.75`, `$1,200`, `50 m2` = `50 m²` = `50 square meters`. "
            "Two acceptable answers: `80 & 81`. A question that asks for two numbers: `23, 12` (both needed). A problem that should not be answered: `refuse`. "
            "Number and unit are graded separately.\n\n"
            f"**中文**：最多 {MAX_FILE_PROBLEMS} 題，看內容認格式，不看副檔名。純文字：題目用空行、`---` 或題號分開，下面加一行 `Answer: 5 apples`；"
            "JSON Lines：一行一題；JSON：一整個清單。答案數字在前、單位在後（可省）；哪個都算對寫 `80 & 81`，兩個都要答寫 `23, 12`，不該答的題寫 `refuse`。數字和單位分開對。")
        up = gr.File(label="Problem file / 題檔（.txt .md .csv .docx .json .jsonl；手機選不到 .jsonl 就改名成 .txt）",
                     file_types=[".txt", ".md", ".csv", ".tsv", ".docx", ".json", ".jsonl"])      # 一定要寫 file_types：不寫的話 gradio 5.9.1 給瀏覽器 accept="file/*"，手機每個檔都選不到（使用者 12-26 07:34、07:40；12-25 08:44 拿掉就壞了）
        run_btn = gr.Button("Run file / 跑題檔", variant="primary")
        file_md = gr.Markdown()
        file_out = gr.File(label="Per-problem results / 逐題結果（.jsonl）")
        # show_api=False：gradio 5.9.1 的 gr.File schema（additionalProperties: true）會讓 /gradio_api/info 整個 500，
        # 連 /solve 的 API（Space回歸.py 用）都壞掉（12-12 上線實測）
        run_btn.click(test_file, inputs=[up, version], outputs=[file_md, file_out], concurrency_limit=1, concurrency_id="engine", api_name="test_file",
                      show_api=False)

if __name__ == "__main__":
    _warm_up()
    if _BATCH is not None:
        _BATCH.warm_in_background()
    demo.queue(max_size=20).launch()
