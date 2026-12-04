"""語形還原（Claude 子代理〈語形還原〉2026-11-25；使用者 11-25 21:08、21:09）

還原(句子)  → 每個詞 {原字, 原形, 詞性, 數, 形, 時態, 依據, 兩可}
句時態(句子) → {"時態": 過去/現在/未來/完成/過去完成/條件/兩可, "動詞組": [...], "依據": ...}

第一段（使用者 11-25 21:12「先加重要結構，之後再補上長尾」）：
  常見規則（-s/-es/-ies/-ves、-ed、-ing，本檔）＋WordNet 例外表（不規則字，語形表.json）
  ＋助動詞判時態（本檔）＋只看前一個詞的簡易名動判斷。長尾與完整消歧見 第二段_長尾草稿/。
純 Python、只讀 JSON，不依賴 nltk。
"""
import json, re
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ---- 封閉詞類（助動詞、be/have/do）：自己寫的唯一詞形部分 ----
BE = {"am": "現在", "is": "現在", "are": "現在", "'m": "現在", "'re": "現在",
      "was": "過去", "were": "過去", "be": "原形", "been": "過去分詞", "being": "進行"}
HAVE = {"have": "現在", "has": "現在", "'ve": "現在", "had": "過去", "having": "進行"}
DO = {"do": "現在", "does": "現在", "did": "過去"}
FUTURE = {"will", "shall", "'ll", "won't", "shan't"}
COND = {"would", "could", "might", "should", "'d", "wouldn't", "couldn't", "shouldn't"}
PRESENT_MODAL = {"can", "may", "must", "can't", "cannot", "mustn't"}
NEG = {"didn't": ("do", "過去"), "doesn't": ("do", "現在"), "don't": ("do", "現在"),
       "isn't": ("be", "現在"), "aren't": ("be", "現在"), "wasn't": ("be", "過去"),
       "weren't": ("be", "過去"), "hasn't": ("have", "現在"), "haven't": ("have", "現在"),
       "hadn't": ("have", "過去")}
# 名詞前的限定詞／數詞 → 後面是名詞；主語代名詞 → 後面是動詞
DET = {"a", "an", "the", "some", "many", "few", "several", "his", "her", "their", "my",
       "your", "our", "its", "these", "those", "all", "of", "each", "every", "more",
       "less", "fewer", "no", "any", "other", "both", "how", "per", "total", "remaining",
       "much", "half", "dozen", "and", "or", "in", "on", "for", "with", "from", "by", "at",
       "about", "into", "than", "as", "like", "into", "extra", "same", "new", "old"}
NUMW = {"one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
        "eleven", "twelve", "twenty", "thirty", "forty", "fifty", "hundred", "thousand",
        "million", "dozens", "hundreds", "thousands", "first", "second", "third", "last"}
SUBJ = {"i", "you", "he", "she", "it", "we", "they", "who", "which", "that", "and",
        "also", "then", "only", "still", "never", "always", "often", "usually", "each"}
TOKEN = re.compile(r"\d+(?:[.,]\d+)*|[A-Za-z]+(?:n['’]t|['’][a-z]+)?|['’][a-z]+|\S")   # 彎撇號 ’ 也收（W92 反例）
NOUN_WILL_PREV = {"a", "the", "his", "her", "their", "my", "your", "our", "its", "free"}
CONJ = {"and", "or", "but", "then"}
OBJ_START = {"a", "an", "the", "some", "his", "her", "their", "my", "your", "our", "its",
             "them", "it", "him", "me", "us", "$", "all", "each", "more", "another", "these", "those"}


VOWEL = set("aeiou")


動名詞複數開 = True   # #355 servings→serving；量測見 讀題整合研究\實驗_語形.py


def _undouble(stem):
    """stopped→stop、running→run：去重複子音"""
    if len(stem) >= 3 and stem[-1] == stem[-2] and stem[-1] not in VOWEL | {"l", "s"}:
        return stem[:-1]
    return None


def 規則名詞(w):
    """常見複數規則 → [(候選原形, 規則)]（未驗證是不是真詞）"""
    out = []
    if w.endswith("men") and len(w) >= 5:
        return [(w[:-3] + "man", "-men→man")]   # women、firemen
    if len(w) < 3 or not w.endswith("s") or w.endswith(("ss", "us", "is")):
        return out
    out.append((w[:-1], "-s"))            # 先試 -s：cookies→cookie、pies→pie
    if w.endswith("es"):
        out.append((w[:-2], "-es"))
    if w.endswith("ies"):
        out.append((w[:-3] + "y", "-ies→y"))
    if w.endswith("ves"):
        out += [(w[:-3] + "f", "-ves→f"), (w[:-3] + "fe", "-ves→fe")]
    return out


def 規則動詞(w):
    """常見動詞規則 → [(候選原形, 形)]；規則名放在 _RULE"""
    out = []
    if len(w) < 4:
        return out
    if w.endswith("ing") and len(w) >= 5:
        st = w[:-3]
        out += [(st, "進行"), (st + "e", "進行")]
        u = _undouble(st)
        if u:
            out.append((u, "進行"))
    elif w.endswith("ed"):
        st = w[:-2]
        if w.endswith("ied"):
            out.append((w[:-3] + "y", "過去或過去分詞"))
        out += [(st, "過去或過去分詞"), (w[:-1], "過去或過去分詞")]
        u = _undouble(st)
        if u:
            out.append((u, "過去或過去分詞"))
    elif w.endswith("s") and not w.endswith(("ss", "us", "is")):
        if w.endswith("ies"):
            out.append((w[:-3] + "y", "現在三單"))
        if w.endswith("es"):
            out.append((w[:-2], "現在三單"))
        out.append((w[:-1], "現在三單"))
        out = out[::-1]                    # 同名詞：先試 -s
    return out


@lru_cache(maxsize=1)
def 表():
    d = json.loads((HERE / "語形表.json").read_text(encoding="utf-8"))
    d["_名原"] = set(d["名詞原形"])
    d["_動原"] = set(d["動詞原形"])
    d["_同形"] = set(d["單複同形"])
    d["_同過"] = set(d["原形同過去"])
    d["_功能"] = set(d["功能詞"])
    return d


def _tok(句子):
    return TOKEN.findall(句子)


def _候選(w):
    """回傳這個詞所有可能的讀法 [(詞性, 原形, 數或形, 依據)]"""
    t = 表()
    out = []
    seen = set()

    def add(pos, lemma, form, why):
        if (pos, lemma, form) not in seen:
            seen.add((pos, lemma, form))
            out.append((pos, lemma, form, why))

    # #355（Claude子代理-程式讀題整合研究 11-28）：動名詞複數 servings／earnings／paintings——「動詞＋ing＋s」不會是動詞形，
    # 只能是名詞複數 → 原形 serving（原本落到動詞規則還成 serve，速率單位因此對不回原文）。
    # brings／sings 這類（去 s 本身就是動詞原形）不算；kings／things 太短或詞幹不是動詞也不算。
    if 動名詞複數開 and w.endswith("ings") and len(w) > 6 and w[:-1] not in t["_動原"] and w not in t["名詞例外"]:
        st = w[:-4]
        if any(x and x in t["_動原"] for x in (st, st + "e", _undouble(st))):
            add("n", w[:-1], "複", "規則-ings（動名詞複數）")
            return out
    # 名詞：獨立名詞（clothes≠cloth 複數，W92 反例④）→ 例外表 → 單複同形 → 規則
    ind = t["獨立名詞"].get(w)
    if ind:
        add("n", w, ind["數"], "獨立名詞表")
        for l in ind["也可是"]:
            add("n", l, "複", "獨立名詞表:也可是複數")
    for l in ([] if ind else t["名詞例外"].get(w, [])):
        add("n", l, "複", "WordNet例外")
    if w in t["_同形"]:
        add("n", w, "單複同形", "單複同形表")
    if not any(x[0] == "n" for x in out):
        for l, rule in 規則名詞(w):
            if l in t["_名原"] and l != w:
                add("n", l, "複", "規則" + rule)
                break
    if w in t["_名原"] and w not in t["名詞例外"] and not ind:
        add("n", w, "單", "名詞原形")
    # 動詞：例外表 → 規則 → 原形
    for a in t["動詞例外"].get(w, []):
        add("v", a["原形"], a["形"], "WordNet例外")
    if not any(x[0] == "v" for x in out):
        for l, form in 規則動詞(w):
            if l in t["_動原"] and l != w:
                add("v", l, form, "規則-" + ("ing" if form == "進行" else "ed" if form.startswith("過去") else "s"))
                break
    if w in t["_同過"]:
        add("v", w, "過去或原形", "原形同過去表")
    elif w in t["_動原"]:
        add("v", w, "原形", "動詞原形")
    return out


def _助(w):
    """助動詞／be／have／do → (原形, 類, 時)"""
    if w in BE:
        return ("be", "be", BE[w])
    if w in HAVE:
        return ("have", "have", HAVE[w])
    if w in DO:
        return ("do", "do", DO[w])
    if w in NEG:
        b, s = NEG[w]
        return (b, b, s)
    if w in FUTURE:
        return ("will", "未來", "未來")
    if w in COND:
        return (w.replace("n't", "").replace("'d", "would"), "條件", "條件")
    if w in PRESENT_MODAL:
        return (w.replace("n't", "").replace("cannot", "can"), "情態", "現在")
    return None


def 還原(句子):
    toks = _tok(句子)
    out = []
    aux_open = None   # 這句目前開著的助動詞（並列動詞共用：will buy X and sell Y）
    for i, raw in enumerate(toks):
        w = raw.lower().replace("’", "'")
        prev = toks[i - 1].lower().replace("’", "'") if i else ""
        rec = {"原字": raw, "原形": w, "詞性": "其他", "數": None, "形": None,
               "時態": None, "極性": None, "依據": "", "兩可": []}
        if not re.match(r"[a-z']", w):
            rec["詞性"] = "數" if w[0].isdigit() else "符號"
            out.append(rec)
            continue
        if w in (".", "?", "!", ";"):
            aux_open = None
        a = _助(w)
        if a and not (w == "will" and prev in NOUN_WILL_PREV):
            aux_open = w
        if a and not (w == "will" and prev in NOUN_WILL_PREV):     # the will（遺囑）不算；and will 照算（W92 反例①）
            rec.update(原形=a[0], 詞性="助", 形=a[2], 依據="助動詞表:" + a[1])
            out.append(rec)
            continue
        if w in 表()["_功能"] or w in ("not", "to"):
            rec["依據"] = "功能詞"
            out.append(rec)
            continue
        c = _候選(w)
        if not c:
            rec["依據"] = "表中沒有（專名或生詞）" if raw[0].isupper() else "表中沒有"
            out.append(rec)
            continue
        ns = [x for x in c if x[0] == "n"]
        vs = [x for x in c if x[0] == "v"]
        pick, why = None, ""
        if ns and vs:
            nxt = toks[i + 1].lower() if i + 1 < len(toks) else ""
            if prev in CONJ and len(out) >= 2 and out[-2]["詞性"] == "v":
                pick, why = vs, f"語境:「{out[-2]['原字']} {prev}」動詞並列→動詞"
            elif (prev in CONJ and (nxt in OBJ_START or nxt in NUMW or nxt[:1].isdigit())
                  and any(x[2] != "進行" for x in vs)):
                pick, why = vs, f"語境:{prev}＋此詞＋受詞開頭「{nxt}」→並列動詞（前助動詞 {aux_open or '無'}）"
            elif prev in DET or prev in NUMW or prev[:1].isdigit() or prev == "$":
                pick, why = ns, f"語境:前詞「{prev}」→名詞"
            elif 動名詞複數開 and nxt in ("with", "of") and any(x[2] == "進行" for x in vs):
                pick, why = ns, f"語境:後接「{nxt}」→名詞（servings with／serving of；#355）"
            elif prev in SUBJ or prev in ("to", "not", "never") or _助(prev) or (i and toks[i - 1][:1].isupper() and prev not in 表()["_功能"]):
                pick, why = vs, f"語境:前詞「{prev}」→動詞"
            else:
                # 有變化的讀法優先於原形讀法；都有變化就兩可
                ni = [x for x in ns if x[2] != "單"]
                vi = [x for x in vs if x[2] not in ("原形", "過去或原形")]
                if ni and not vi:
                    pick, why = ns, "只有名詞讀法有變化"
                elif vi and not ni:
                    pick, why = vs, "只有動詞讀法有變化"
                else:
                    pick, why = ns + vs, "名詞／動詞兩可"
        else:
            pick = ns or vs
        best = pick[0]
        # 名詞：有複數讀法時優先（leaves→leaf/leave 都留在兩可）
        if best[0] == "n":
            pl = [x for x in pick if x[0] == "n" and x[2] != "單"]
            if pl:
                best = pl[0]
        else:
            inf = [x for x in pick if x[0] == "v" and x[2] != "原形"]
            if inf:
                best = inf[0]
        alts = [{"詞性": x[0], "原形": x[1], "形": x[2]} for x in c
                if (x[0], x[1], x[2]) != best[:3]]
        rec.update(原形=best[1], 詞性=best[0], 依據=best[3] + (("；" + why) if why else ""))
        if best[0] == "n":
            rec["數"] = "兩可" if best[2] == "單複同形" else best[2]
        else:
            rec["形"] = best[2]
        # 標兩可：同詞性不同原形（leaves: leaf/leave）、名動兩可、單複同形、過去/過去分詞未定
        rec["兩可"] = [x for x in alts if x["形"] not in ("單", "原形")]
        out.append(rec)
    _定時態(out)
    return out


def _定時態(recs):
    """把動詞組（助動詞＋主要動詞）合起來定時態，寫回每個詞的 時態、極性。"""
    i = 0
    prev_t, prev_end, prev_neg, prev_aux = None, -9, False, False
    while i < len(recs):
        r = recs[i]
        if r["詞性"] not in ("v", "助"):
            i += 1
            continue
        grp = [i]
        j = i + 1
        while j < len(recs) and (recs[j]["詞性"] in ("v", "助") or
                                 recs[j]["原形"] in ("not", "never", "also", "just", "already", "still", "only", "going", "to")
                                 or (recs[j]["原形"] == "been")):
            if recs[j]["詞性"] == "v" and recs[grp[-1]]["詞性"] == "v" and recs[grp[-1]]["原形"] not in ("going",):
                break
            grp.append(j)
            j += 1
        words = [recs[k] for k in grp]
        t = _組時態(words)
        before = recs[i - 1]["原形"] if i else ""
        # 連詞承接：and sell／but then sell 沒有自己的助動詞、是原形 → 接前一組的 will／would（W92 反例①）
        k0 = i - 1
        while k0 >= 0 and recs[k0]["原形"] in CONJ | {","}:
            k0 -= 1
        # 並列動詞共用助動詞（Codex 22:24）：will／has／would／can／did＋V1 … and／or／but V2
        #   V2 沒有自己的助動詞、前面緊接連詞、同一句、形相容 → 繼承前一組的時態與極性
        inherit = False
        if (prev_t and prev_aux and not any(w["詞性"] == "助" for w in words)
                and t.get("主動詞") is not None and i >= 1 and recs[i - 1]["原形"] in CONJ
                and not any(recs[k]["原字"] in (".", "?", "!", ";") for k in range(prev_end + 1, i))):
            f = t["主動詞"]["形"]
            if prev_t["時態"] in ("完成", "過去完成"):
                ok = f in ("過去分詞", "過去或過去分詞", "過去", "過去或原形")
            else:
                ok = f in ("原形", "過去或原形")
            if ok:
                inherit = True
                form = "過去分詞" if prev_t["時態"] in ("完成", "過去完成") else "原形"
                t = dict(prev_t, 主動詞=t["主動詞"], 形=form, 註=None,
                         依據="並列動詞承接前一組：" + prev_t["依據"])
        neg = before in ("not", "never") or any(
            w["原形"] in ("not", "never") or re.search(r"n['’]t$", w["原字"].lower()) for w in words)
        if inherit:
            neg = prev_neg
        for k in grp:
            recs[k]["時態"] = t["時態"]
            recs[k]["極性"] = "否定" if neg else "肯定"
            if t.get("主動詞") is not None and recs[k] is t["主動詞"]:
                if t.get("形"):
                    recs[k]["形"] = t["形"]
                if t.get("註"):
                    recs[k]["註"] = t["註"]
        prev_aux = any(w["詞性"] == "助" for w in words) or (inherit and prev_aux)
        prev_t, prev_end, prev_neg = t, grp[-1], neg
        i = j


def _組時態(ws):
    aux = [w for w in ws if w["詞性"] == "助"]
    vs = [w for w in ws if w["詞性"] == "v" and w["原形"] != "go" or
          (w["詞性"] == "v" and w["原形"] == "go" and w["原字"].lower() != "going")]
    main = vs[-1] if vs else None
    low = [w["原字"].lower() for w in ws]
    if any(a["依據"].endswith("未來") for a in aux):
        return {"時態": "未來", "主動詞": main, "依據": "will/shall"}
    if "going" in low and "to" in low and any(a["原形"] == "be" for a in aux):
        return {"時態": "未來", "主動詞": main, "依據": "be going to"}
    if any(a["依據"].endswith("條件") for a in aux):
        return {"時態": "條件", "主動詞": main, "依據": "would/could/might/should"}
    hv = [a for a in aux if a["原形"] == "have"]
    if hv and main and main["形"] in ("過去", "過去分詞", "過去或過去分詞", "過去或原形"):
        if main["形"] == "過去" and not any(x.get("形") == "過去分詞" and x["原形"] == main["原形"] for x in main["兩可"]):
            t = "過去完成" if hv[0]["形"] == "過去" else "完成"   # has ate：原形照 eat，形不覆填（W92 反例③）
            return {"時態": t, "主動詞": main, "註": "原文詞形不合文法（have＋過去式，應為過去分詞）",
                    "依據": "have＋過去式（當完成）"}
        if hv[0]["形"] == "過去":
            return {"時態": "過去完成", "主動詞": main, "形": "過去分詞", "依據": "had+過去分詞"}
        return {"時態": "完成", "主動詞": main, "形": "過去分詞", "依據": "has/have+過去分詞"}
    if hv and any(w["原字"].lower() == "been" for w in ws):
        return {"時態": "過去完成" if hv[0]["形"] == "過去" else "完成", "主動詞": main, "依據": "have been"}
    if aux:
        first = aux[0]["形"]
        if first in ("過去", "現在"):
            form = None
            if main and aux[0]["原形"] == "be" and main["形"] in ("過去", "過去分詞", "過去或過去分詞", "過去或原形"):
                form = "過去分詞"           # 被動
            if main and aux[0]["原形"] == "do" and main["形"] == "過去或原形":
                form = "原形"
            return {"時態": first, "主動詞": main, "形": form, "依據": aux[0]["原形"] + "＋…"}
    if main:
        f = main["形"]
        if f == "過去或原形":   # put/read/cost/cut 原形與過去同形
            return {"時態": "兩可", "主動詞": main, "依據": "原形與過去同形（put/read/cost…）"}
        if f in ("過去", "過去或過去分詞"):
            return {"時態": "過去", "主動詞": main, "形": "過去", "依據": "動詞過去式（前面沒有 have/be）"}
        if f == "過去分詞":
            return {"時態": "過去", "主動詞": main, "依據": "過去分詞單用（多半是形容／被動省略）"}
        if f == "進行":
            return {"時態": None, "主動詞": main, "依據": "-ing 前面沒有 be（動名詞／分詞，不定時態）"}
        if f in ("現在三單", "原形"):
            return {"時態": "現在", "主動詞": main, "依據": "動詞" + f}
    return {"時態": None, "主動詞": main, "依據": ""}


def 句時態(句子):
    recs = 還原(句子)
    groups = []
    cur = None
    for r in recs:
        if r["時態"] is not None and r["詞性"] in ("v", "助"):
            if cur is None:
                cur = {"詞": [], "時態": r["時態"], "極性": r["極性"]}
            cur["詞"].append(r["原字"])
        elif cur is not None and r["原形"] not in ("not", "never", "also", "just", "already", "to", "going"):
            groups.append(cur)
            cur = None
    if cur:
        groups.append(cur)
    tenses = [g["時態"] for g in groups if g["時態"]]
    has_if = any(r["原形"] in ("if", "suppose", "imagine") for r in recs)
    if has_if:
        main = "條件"
        why = "句中有 if／suppose → 假設"
    elif not tenses:
        main, why = None, "沒有動詞"
    else:
        sure = [x for x in tenses if x != "兩可"]
        main = sure[0] if sure else "兩可"
        why = "第一個確定時態的動詞組"
    return {"時態": main, "動詞組": groups, "依據": why}


if __name__ == "__main__":
    import sys
    s = " ".join(sys.argv[1:]) or "Tom has eaten 3 apples and will sell the leaves."
    for r in 還原(s):
        print(r)
    print(句時態(s))
