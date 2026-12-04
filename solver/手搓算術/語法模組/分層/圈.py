r"""摘要：圈（誰是誰的子集）——「長號手、小提琴手都是人」「牛、豬都是動物」「紅筆、藍筆都是筆」。所求問一個大類、卡上只有小類時，用這裡判斷哪些行算在裡面（視窗Claude 11-30）。
使用者 11-30 02:54（主討論旁聽）：「我會把人，城鎮也當一個圈＝＝然後照句子，城鎮裡面有街區，程式只要知道城鎮，街區，是地圖上的區域概念，誰是子集就行」。
使用者 11-30 03:21：「例如問幾個人，那些人都是人的子集」。
使用者 11-30 03:35：「只要有集合概念，實際子集歸類可以問知識庫，目前有跑一個w開頭的工具」——集合怎麼加、怎麼守門是程式的事（方言.py 集合合計）；「誰是誰的子集」這裡只負責去問知識庫。
使用者 11-30 04:01：「有些概念可以裝到螺旋語層，例如人，工作，職業，動物，這些，不用完全用查的，該學的本來就該學」——v0.70 起先用學會的類別概念（知識庫\類別概念.json：人、職業、樂手、動物、水果、樂器…和它們的成員、類別之間的代稱），沒學過的詞才現查。
使用者 11-30 04:07：「那我們應該建立自己的版本，沒有才查wordnet」——v0.71 起最先查自己從正版卡學的（知識庫\類別概念_自學.json）。
知識來源（不叫模型、不上網），依序：
  ・自己從卡上學的：知識庫\類別概念_自學.json（題目裡真的把小類算進大類過；建法見 讀題統合v2_視窗Claude\自學類別\挖.py）。
  ・學會的類別概念：知識庫\類別概念.json（建法見 知識庫\建類別概念.py）。
  ・現查 WordNet（電腦上裝了 nltk 和 wordnet 資料就用；查小類前 3 個名詞義，一路往上的所有上位詞）。
  ・查不到 WordNet 時退回 知識庫\名詞類別_WordNet.json（11-26 建的快照：GSM 開發題出現過的名詞 → 類別＋is_a 鏈往上 4 層，只取第一義）。
依據，由強到弱：
  ① 同字頭：小類的最後一個字就是大類（black pen ⊂ pen、flower sticker ⊂ sticker）。
  ② WordNet 上位詞：小類往上找得到大類這個字（cow → … → animal、sailboat → … → vessel）。
  ③ 快照的 is_a 鏈（往上 4 層）。
  ④ 快照的類別：大類是泛稱（people／animal／plant…），小類的類別剛好是那一類（rose 類別＝植物）。
沒把握的地方：②查前 3 個義，多義詞可能從不相干的義連上（bat 的動物義和球棒義）；④比較鬆（flower 對到「植物」整類）；知識庫取的是 WordNet 第一義，多義詞會錯（trombone 是樂器不是人——題目常用樂器代指吹的人，這裡判不出來，回 None）。
用法：圈.是子集("cellist", "people") → "類別＝人"；不是或不知道 → None。python -B -X utf8 -m 分層.圈 → 印幾個例子。"""
import json
import re
from pathlib import Path
from .詞形 import 詞組單數
from .部分 import 同字頭      # #361 整理：①「同字頭」是「整體與部分」本體（部分.py）的共用判斷，是子集 與 連 都用它
from . import 詞網快照 as _網快
_庫檔 = Path(__file__).resolve().parent.parent / "知識庫" / "名詞類別_WordNet.json"
_快 = None
泛稱 = {"people": "人", "person": "人", "human": "人", "animal": "動物", "pet": "動物", "plant": "植物", "flower": "植物", "food": "食物"}      # 大類的字 → 知識庫的類別


def _庫():
    global _快
    if _快 is None:
        try:
            _快 = json.loads(_庫檔.read_text(encoding="utf-8"))["詞"]
        except Exception:
            _快 = {}
    return _快


def _查(詞):
    """整個詞查不到就查最後一個字（flute player → player）。"""
    d = _庫(); t = 詞.strip().lower(); 單 = 詞組單數(t)
    for k in (t, 單, t.split()[-1] if t.split() else t, 單.split()[-1] if 單.split() else 單):
        if k in d:
            return d[k]
    return None


_類檔 = Path(__file__).resolve().parent.parent / "知識庫" / "類別概念.json"
_類快 = None


def _類():
    """學會的類別概念（知識庫\類別概念.json）：{"類別": {人: {en, 上, 成員}}, "關係": [...]}。讀不到回空的。"""
    global _類快
    if _類快 is None:
        try:
            _類快 = json.loads(_類檔.read_text(encoding="utf-8"))
        except Exception:
            _類快 = {"類別": {}, "關係": []}
        _類快["_en"] = {詞組單數(e): k for k, v in _類快["類別"].items() for e in v.get("en", [])}      # 英文說法 → 類別
        _類快["_員"] = {}
        for k, v in _類快["類別"].items():
            for m in v.get("成員", {}):
                _類快["_員"].setdefault(m.replace("_", " "), []).append(k)
    return _類快


def 類別們(詞):
    """這個詞學到屬於哪些類別（含往上的：cellist → 樂手、職業、人）。沒學過回 []。"""
    d = _類(); t = 詞組單數(str(詞).strip().lower())
    直 = d["_員"].get(t) or d["_員"].get(t.split()[-1] if t.split() else t) or ([d["_en"][t]] if t in d["_en"] else [])
    def 深(k, n=0):
        上 = d["類別"].get(k, {}).get("上")
        return 深(上, n + 1) if 上 else n
    出 = []
    for k in sorted(直, key=lambda k: -深(k)):             # 最細的類別排前面
        while k and k not in 出:
            出.append(k); k = d["類別"].get(k, {}).get("上")
    return 出


def 學過的線(小, 大):
    """v0.70 用學會的類別概念連線（不查 WordNet）：小 → 它的類別 → … → 大所指的類別。可以經過一次類別之間的「代稱」（樂器 → 樂手）。連不到回 None。"""
    d = _類(); a, b = 詞組單數(str(小).strip().lower()), 詞組單數(str(大).strip().lower())
    目 = d["_en"].get(b)
    if not 目 or a == b:
        return None
    def 往上(k):                                          # 類別 k 往上走到 目 的那串邊
        線 = []
        while k:
            if k == 目:
                return 線
            上 = d["類別"].get(k, {}).get("上")
            if 上:
                線.append((k, "是一種", 上))
            k = 上
        return None
    直 = d["_員"].get(a) or d["_員"].get(a.split()[-1] if a.split() else a) or []
    def 深(k, n=0):
        上 = d["類別"].get(k, {}).get("上")
        return 深(上, n + 1) if 上 else n
    直 = sorted(直, key=lambda k: -深(k))                   # 先走最細的類別（cellist：樂手 → 職業 → 人，不是直接跳到人）
    for k in 直:
        線 = 往上(k)
        if 線 is not None:
            return [(a, "是一種", k)] + 線
    for k in 直:
        for r in d.get("關係", []):
            if r["邊"] == "代稱":
                甲們 = []; x = k
                while x:
                    甲們.append(x); x = d["類別"].get(x, {}).get("上")
                if r["甲"] in 甲們:
                    線 = 往上(r["乙"])
                    if 線 is not None:
                        return [(a, "是一種", k), (k, "代稱", r["乙"])] + 線
    return None


_wn = None; _上快 = {}


def _載wn():
    global _wn
    if _wn is None:
        try:
            from nltk.corpus import wordnet as w
            w.synsets("cow"); _wn = w
        except Exception:
            _wn = False
    return _wn


def _上位現查(詞):
    if not _載wn():
        return None
    出 = set()
    for 試 in (詞, 詞.split()[-1] if 詞.split() else 詞):
        義們 = _wn.synsets(試.replace(" ", "_"), pos="n")[:3]
        for 義 in 義們:
            for h in 義.closure(lambda x: x.hypernyms() + x.instance_hypernyms()):
                出 |= {l.lower().replace("_", " ") for l in h.lemma_names()}
        if 義們:
            break
    return 出


def _上位(詞):
    """現查 WordNet：這個詞（前 3 個名詞義）所有上位詞的字。沒裝 nltk／沒有 wordnet 資料 → None（呼叫的人退回快照）。
    12-01：先查 詞網快照（知識庫\\WordNet查詢快照.json），沒命中才載 WordNet（每個程序省約 12 秒載入）。"""
    if 詞 not in _上快:
        _上快[詞] = _網快.查("上位", 詞, lambda: _上位現查(詞))
    return _上快[詞]


_自快 = None


def 自學過(小, 大):
    """自己從正版卡學到的（知識庫\類別概念_自學.json）：題目裡真的把「小」算進「大」過幾次。沒學過回 0。"""
    global _自快
    if _自快 is None:
        try:
            _自快 = {(r["小"], r["大"]): r["次"] for r in json.loads((_類檔.parent / "類別概念_自學.json").read_text(encoding="utf-8"))["關係"]}
        except Exception:
            _自快 = {}
    a, b = 詞組單數(str(小).strip().lower()), 詞組單數(str(大).strip().lower())
    return _自快.get((a, b), 0) or _自快.get((a, {"people": "person"}.get(b, b)), 0)


def 是子集(小, 大):
    """小 ⊂ 大 → 回依據（字串）；不是、或知識庫不知道 → None。同一個詞不算子集。"""
    a, b = 詞組單數(str(小).strip().lower()), 詞組單數(str(大).strip().lower())
    if not a or not b or a == b:
        return None
    if 同字頭(a, b):
        return "同字頭"
    if 自學過(a, b):
        return f"自己從卡上學的（{自學過(a, b)} 次）"
    學 = 學過的線(a, b)
    if 學 and not any(e == "代稱" for _, e, _ in 學):
        return "學過的類別：" + "→".join([學[0][0]] + [y for _, _, y in 學])
    上 = _上位(a)
    if 上 is not None and (b in 上 or ({"people": "person"}.get(b, b) in 上)):
        return "WordNet 上位詞"
    v = _查(a)
    if v:
        if any(str(s).split(".")[0].replace("_", " ") in (b, "edible " + b) for s in v.get("is_a", []) + [v.get("義", "")]):
            return "is_a 鏈"
        if 泛稱.get(b) and v.get("類別") == 泛稱[b]:
            if 兄弟類守 and b not in _整類詞:
                # A1 第五任 12-01（暫解）：flower／pet 不是整類詞，「類別＝植物」只說明 A、B 同在植物底下（可能是兄弟類：fern、grass、carrot 都不是 flower）。
                # 改問 常識.集合.屬於，只有回「是」而且方式＝類才算子集（rose、lily 已登記在 常識\集合_事實.json）。
                return _問集合類(a, b)
            return "類別＝" + 泛稱[b]
    return None


_整類詞 = {"people", "person", "human", "animal", "plant", "food"}   # 「類別＝X」只在 B 就是整類的字時直接算數（同 常識.集合._粗類根）
兄弟類守 = "--不要A1圈兄弟類" not in __import__("sys").argv          # A1 第五任 12-01：預設開；關＝舊行為（flower 吞下整個植物類）
_集合中 = False


def _問集合類(a, b):
    """常識.集合.屬於(a, b) 回 是＋方式＝類 → "類別＝集合屬於"；否則 None。
    集合.屬於 自己最後也會問 是子集（會繞回這裡）→ 重入時回 None（它對非整類詞的「類別＝」本來就不收）。"""
    global _集合中
    if _集合中:
        return None
    _集合中 = True
    try:
        import sys as _s
        根 = str(Path(__file__).resolve().parent.parent)
        if 根 not in _s.path:
            _s.path.insert(0, 根)
        from 常識 import 集合 as _集
        r = _集.屬於(a, b)
    except Exception:
        r = None
    finally:
        _集合中 = False
    if r and r.get("種") == "答" and r.get("值") == 1 and r.get("方式") == "類":
        return "類別＝集合屬於"
    return None


def 連(小, 大):
    """v0.68 把「小」連到「大」的那條線找出來，回一串 (起點, 邊, 終點)；連不到回 None。邊有三種：同字頭、是一種、代稱。
    使用者 11-30 03:42：「那就要畫圖了，長號是樂器或樂手的代稱，樂手是人，這樣連結起來」。
    代稱：東西代指用它的人（trombone → trombonist、bike → cyclist）。來源是 WordNet 的「衍生相關詞」裡屬於人的那個；最多走一次代稱，走完再接「是一種」。
    只有 WordNet 現查得到時才有完整的線；退回快照時只回一條邊（同字頭／快照依據）。
    沒把握：代稱很容易連過頭（3 輛 bike 不是 3 個人）。用的人要自己看場合——方言.py 集合合計只在同一張卡已經有確定是那個大類的成員時才收代稱。"""
    a, b = 詞組單數(str(小).strip().lower()), 詞組單數(str(大).strip().lower())
    if not a or not b or a == b:
        return None
    if 同字頭(a, b):
        return [(a, "同字頭", b)]
    學 = 學過的線(a, b)
    if 學:                                                # 先用學會的類別概念（含類別之間的代稱：樂器 → 樂手）
        return 學
    if _上位(a) is not None:                              # 沒學過 → 現查 WordNet（12-01：結果進詞網快照）
        線 = _網快.查("連", _網快.鍵(a, b), lambda: _連現查(a, b))
        if 線:
            return 線
    why = 是子集(a, b)
    return [(a, why, b)] if why else None


def _連現查(a, b):
    """連() 裡純 WordNet 的那段：沿上位詞路徑找 b，找不到再試一次代稱。連不到回 None。"""
    if not _載wn():
        return None
    目 = {b, {"people": "person"}.get(b, b)}
    if True:
        def 往上(義, 頭):
            for 路 in 義.hypernym_paths():
                名 = [x.lemma_names()[0].lower().replace("_", " ") for x in reversed(路)]      # 自己 → … → entity
                for k, x in enumerate(reversed(路)):
                    if 目 & {l.lower().replace("_", " ") for l in x.lemma_names()}:
                        鏈 = [頭] + 名[1:k + 1] if 名[0] == 頭 else [頭] + 名[:k + 1]
                        鏈[-1] = b if b in {l.lower().replace("_", " ") for l in x.lemma_names()} else 鏈[-1]
                        return [(鏈[i], "是一種", 鏈[i + 1]) for i in range(len(鏈) - 1)] or None
            return None
        for 試 in (a, a.split()[-1]):
            義們 = _wn.synsets(試.replace(" ", "_"), pos="n")[:3]
            for 義 in 義們:
                線 = 往上(義, a)
                if 線:
                    return 線
            for 義 in 義們:                               # 代稱：衍生相關詞裡的人
                for l in 義.lemmas():
                    for d in l.derivationally_related_forms():
                        if d.synset().pos() == "n":
                            人 = d.name().lower().replace("_", " "); 線 = 往上(d.synset(), 人)
                            if 線 and 人 != a:
                                return [(a, "代稱", 人)] + 線
            if 義們:
                break
    return None


時間鏈 = ["second", "minute", "hour", "day", "week", "month", "year"]      # 小的在大的裡面（常識）
_日內 = {"morning", "afternoon", "evening", "night", "noon", "lunch", "breakfast", "dinner"}


def 包住(大標, 小標們):
    """v0.69 一個標籤是不是把另外幾個標籤「包起來」（three days 包住 friday、saturday、sunday；that week 包住四個星期幾；so far this year 包住 january、february；day 包住 morning、afternoon）。
    用在所求的標籤：包得住 → 所求是那幾筆合起來。回依據（字串）或 None。判斷只靠結構和知識庫，不列片語清單：
      ① 列舉：大標籤裡把每個小標籤都寫出來了（wednesday and thursday）。
      ② 同類：大標籤的中心詞是複數的 N（days、weeks），每個小標籤裡都有一個字就是 N 或是 N 的一種（first week 的 week）。單數的（third day、this year）是同輩，不算。
      ③ 時間包含：每個小標籤的時間單位比 N 小（星期幾是 day、day 在 week 裡；月份是 month、month 在 year 裡；morning 在 day 裡）。
    沒把握：②不檢查數量（three days 對四筆也算包住）；中心詞取最後一個字，片語倒裝（days of the week）會取錯。"""
    大 = str(大標).strip().lower(); 小們 = [str(t).strip().lower() for t in 小標們]
    if not 大 or not 小們 or any(not t for t in 小們):
        return None
    if all(re.search(r"\b" + re.escape(t) + r"\b", 大) for t in 小們):
        return "列舉"
    字們 = re.findall(r"[a-z]+", 大)
    if not 字們:
        return None
    N = 詞組單數(字們[-1]); 複 = 字們[-1] != N              # 中心詞是複數（days、weeks）才算「好幾個同類的合起來」；third day、this year 是同輩不是合計
    def 單位(w):                                          # 這個字屬於哪個時間單位
        w1 = 詞組單數(w)
        if w1 in 時間鏈:
            return w1
        if w1 in _日內:
            return "日內"
        上 = _上位(w1) or set()
        for u in ("day", "month", "week", "year", "hour"):      # friday 的上位詞是 weekday、day of the week、calendar day（沒有單獨的 day）→ 看上位詞的頭尾字
            if u in 上 or any(l.split()[-1] == u or l.split()[0] == u for l in 上):
                return u
        return None
    def 一個(t):
        ws = re.findall(r"[a-z]+", t)
        if 複 and any(詞組單數(w) == N or 單位(w) == N or (是子集(w, N) and N not in 泛稱) for w in ws):
            return "同類"
        if N in 時間鏈:
            for w in ws:
                u = 單位(w)
                if u == "日內" and 時間鏈.index(N) >= 時間鏈.index("day"):
                    return "時間包含"
                if u in 時間鏈 and 時間鏈.index(u) < 時間鏈.index(N):
                    return "時間包含"
        return None
    依 = [一個(t) for t in 小們]
    return ("同類" if all(x == "同類" for x in 依) else "時間包含") if all(依) else None


def 畫(線們, 標題=""):
    """把幾條線合成一張 Mermaid 圖的文字（貼到支援 Mermaid 的地方就是圖）。代稱用虛線。"""
    點 = {}; 出 = ["graph LR"] + ([f"  %% {標題}"] if 標題 else []); 已 = set()
    def 號(w):
        return 點.setdefault(w, f"n{len(點)}")
    for 線 in 線們:
        for x, 邊, y in 線 or []:
            if (x, y) not in 已:
                已.add((x, y)); 出.append(f'  {號(x)}["{x}"] {"-.->" if 邊 == "代稱" else "-->"}|{邊}| {號(y)}["{y}"]')
    return "\n".join(出)


if __name__ == "__main__":
    for 小, 大 in [("trombone", "people"), ("cellist", "people"), ("cow", "animal"), ("black pen", "pen"), ("bike", "people"), ("marble", "people")]:
        線 = 連(小, 大); print(f"{小} → {大}：", " ".join(f"{x} —{e}→" for x, e, _ in 線) + " " + 線[-1][2] if 線 else "連不到")
