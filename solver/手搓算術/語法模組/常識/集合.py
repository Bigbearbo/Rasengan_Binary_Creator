r"""集合層常識工具（提案 19 概念虛擬化＋常識庫、20 名詞分類、51 人／地點也當圈；Claude子代理-集合分類常識，2026-12-01）。

使用者 12-01 09:19：「該學集合分類嗎？白馬＝馬，動物有幾支腳，這些是常識也是集合」。
使用者 12-01 09:24：「我覺得『屬於』是最安全的詞，這樣就不用像你例子那樣，不同類型還有不同的介系詞」。
使用者 12-01 09:22：「這種問題問得好的話，小模型都知道，前提是程式知道怎麼問，就像之前出現過的樂器手」。

## 一個詞：屬於(A, B)
讀題器和卡只寫 屬於(A, B)（英文的 is a／a kind of／part of／in／of／among／one of 全部對到它）。
「方式」由程式查，寫成內部欄位：屬於(A, B, 方式=類|部分|成員|未定)。
  類   ＝A 是 B 的一種（white horse、beagle → dog），或個體是這一類的一個（題目裡的 Rex 是 dog）。屬性只沿著「類」往下傳。
  部分 ＝A 是 B 的一部分（wheel → bicycle、block → town、day → week）。不傳屬性：輪子不會繼承腳踏車的「2 個輪子」。
  成員 ＝A 是一個群體 B 的成員（player → team）。不傳屬性：球員不會繼承球隊的「11 人」。
  未定 ＝查不到方式。只做加總／子集計數時用不到方式；要繼承時才回 (疑 方式 A B) 或去問小模型。

## 三個查詢（回螺旋語回話句，積木螺旋語.md 十八節）
  屬於(A, B)       → (答 屬於 ant insect 是 方式 類 依據 (…))／(答 屬於 spider insect 否 依據 (上位 spider arachnid))
                     ／(缺 屬於 A B)／(疑 類 chicken 候選 動物 食物)
  屬性(類, 名)     → (答 腳數 dog 4 依據 (屬性 dog))；繼承時多一段 (屬於 beagle dog 方式 類)
                     ／(缺 屬性 腳數 物 crab)／(疑 屬性 腳數 物 animal 候選 0 2 4 6 8)（這一類沒有統一值）／(疑 方式 A B)
  方式(A, B)       → "類"／"部分"／"成員"／"未定"
  例外優先：子類有寫就用子類的（penguin 會飛＝否 蓋過 bird 會飛＝是）；沒寫就沿上位鏈往上找最近的母類。
  「X of Y」（box of donut、pair of shoe）的中心詞是 X：box of donut 不屬於 donut（是容器裝 donut），屬於 box。

## 資料（全部是現成的，只讀；這裡不重抄）
  分層\圈.py 是子集()（同字頭／自學類別／類別概念／WordNet 上位／名詞快照）＝「類」的主判斷
  詞分類\庫.json（類、上位鏈、歧義）、知識庫\名詞類別_WordNet.json（is_a）、知識庫\類別概念.json（經 圈.類別們）＝上位鏈
  知識庫\換算.json 語境 腳數／輪數／腕數／邊數／面數、分層\常識工具._表 ＝個別物種的數
  常識\集合_事實.json ＝本工具自己的小表：類別層的值與例外（insect 6、animal 不統一、penguin 不會飛）、部分／成員關係（town ⊃ block）
  WordNet 部分詞（part_holonyms，經 分層\詞網快照）＝最後才查
## 查不到 → 問小模型（問模型()）
  問句照關係走（屬性／屬於），兩個不同的免費模型答案一致（或其中一個失敗時，同一模型換問法一致）→ 寫進 知識庫\集合_候選.json；
  不一致 → (疑 …)。每次回答先錄音（常識\集合_錄音.jsonl，格式同 倉鼠\詞層\外呼.py 的外呼錄音：工具、鍵、值／拒），
  重播只讀錄音；連網只走 閱讀測驗v2\或呼叫.py（OpenRouter 免費模型、送前過隱私篩、不碰金鑰）。
  順序：本機資料 → WordNet 部分詞（nltk wordnet 本機已裝）→〔ConceptNet 子集，待接〕→ 候選 → 問小模型。外部來的都要過雙向確認。
## 交接
  ・倉鼠 CALL_EXT（不改 F 線檔）：F 線在 倉鼠\詞層\外呼.py 的 工具表 加兩行即可——
      "常識.屬於": (集合.宣告["常識.屬於"], True, 集合.外呼_屬於)、"常識.屬性": (集合.宣告["常識.屬性"], True, 集合.外呼_屬性)
    （外呼.py 已把 語法模組 放進 sys.path；import 用 `from 常識 import 集合`）。兩個都只讀正式資料、不用候選、不問模型 → 確定性，重播穩定。
    拒答句 (缺 屬性 …)、(缺 屬於 …)、(疑 類 …)、(疑 方式 …) 的種類「屬性／屬於／類／方式」還沒登記在 積木螺旋語_規則.py 句種類表（那是別人的檔），要用 回話協定檢查 前先補登。
  ・ConceptNet：使用者同意下載，另一個子代理在抽 H:\Agent共用\知識庫\ConceptNet\子集_屬於.jsonl（查.py）。12-01 交件時還沒有檔案；
    接法：在 屬於() 的 _部分現查 之後、候選 之前加一段，PartOf／HasA／IsA／MemberOf 都要正反兩邊對得上（A PartOf B 且 B HasA A）才收，收進來標 (ConceptNet …) 通常。
  ・量測只量，沒接主鏈：常識\量_集合.py。
用法：python -B -X utf8 常識\集合.py                 例子＋反例
      python -B -X utf8 常識\集合.py 查 "(屬性 dog 腳數)"
程式：from 常識 import 集合 as S；S.屬於("ant","insect")、S.屬性("beagle","腳數")、S.方式("wheel","bicycle")、S.查("(屬於 ant insect)")
"""
import json
import re
import sys
import time
from fractions import Fraction as F
from pathlib import Path

這裡 = Path(__file__).resolve().parent
語法 = 這裡.parent
if str(語法) not in sys.path:
    sys.path.insert(0, str(語法))
from 分層 import 圈                       # noqa: E402
from 分層 import 常識工具 as _T           # noqa: E402
from 分層.部分 import 同字頭              # noqa: E402
from 分層.詞形 import 詞組單數            # noqa: E402

事實檔 = 這裡 / "集合_事實.json"
錄音檔 = 這裡 / "集合_錄音.jsonl"
候選檔 = 語法 / "知識庫" / "集合_候選.json"
或呼叫檔 = 語法 / "讀題整合研究" / "A方向" / "閱讀測驗v2" / "或呼叫.py"
模型們 = ["nvidia/nemotron-3-ultra-550b-a55b:free", "nvidia/nemotron-3.5-super-vl:free"]   # 12-01 實測 gemma-4-31b 免費一直 429，換成 super-vl

屬性單位 = {"腳數": ("leg",), "輪數": ("wheel", "tire"), "腕數": ("arm",), "邊數": ("side",), "面數": ("face",), "會飛": ()}
屬性複數 = {"腳數": "legs", "輪數": "wheels", "腕數": "arms", "邊數": "sides", "面數": "faces"}
_屬性別名 = {"leg": "腳數", "legs": "腳數", "wheel": "輪數", "wheels": "輪數", "tire": "輪數", "tires": "輪數", "tyre": "輪數",
          "arm": "腕數", "arms": "腕數", "tentacle": "腕數", "side": "邊數", "sides": "邊數", "face": "面數", "faces": "面數",
          "fly": "會飛", "can fly": "會飛",
          "foot": "腳數", "feet": "腳數",          # 讀英文二二（asdiv-0532：鳥的 feet＝腳數）
          "ear": "耳數", "ears": "耳數",           # 讀英文二二（asdiv-0554：105 puppies → ears；事實在 集合_事實.json 耳數）
          "wing": "翅數", "wings": "翅數"}         # 讀英文三五（NIM 腳耳 ducks → wings；事實在 集合_事實.json 翅數）
是否屬性 = {"會飛"}
_粗類根 = {"people", "person", "human", "animal", "plant", "food"}   # 圈「類別＝X」只在 B 就是那一整類的字時才算數（flower、pet 不是）
_容器類 = {"容器", "量測單位", "時間單位", "貨幣單位"}
_量詞 = {"pair", "piece", "slice", "bunch", "set", "pack", "packet", "group", "dozen", "half", "quarter", "third", "stack",
       "pile", "row", "batch", "load", "bundle", "bag", "box", "jar", "can", "bottle", "cup", "bowl", "plate", "basket",
       "bucket", "carton", "crate", "case", "tray", "loaf", "bar", "sheet", "roll", "stick", "pot", "glass"}
_信得過 = ("同字頭", "自己從卡上學的", "學過的類別")      # 圈 的這幾種依據是「題目語境裡」學到的，不再做多義檢查


# ---------- 小工具 ----------
def 正(w):
    """小寫、單數、底線當空白（white_horses → white horse；boxes of donuts → box of donut）。"""
    return 詞組單數(str(w).replace("_", " ").strip().lower())


def 字(w):
    """螺旋語的一個字：空白換底線。"""
    return str(w).strip().replace(" ", "_")


def _值字(v):
    if isinstance(v, F):
        return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"
    return str(v)


def 屬性名(名):
    n = str(名).strip().lower()
    return _屬性別名.get(n, str(名).strip())


_快 = {}


def _json(鍵, 路, 欄=None):
    if 鍵 not in _快:
        try:
            d = json.loads(Path(路).read_text(encoding="utf-8"))
            _快[鍵] = d[欄] if 欄 else d
        except Exception:
            _快[鍵] = {}
    return _快[鍵]


def _詞庫():
    return _json("詞庫", 語法 / "詞分類" / "庫.json", "詞")


def _名庫():
    return _json("名庫", 語法 / "知識庫" / "名詞類別_WordNet.json", "詞")


def _事實():
    return _json("事實", 事實檔)


def _換算():
    return _json("換算", 語法 / "知識庫" / "換算.json", "換算")


def _候選():
    if "候選" not in _快:
        try:
            _快["候選"] = json.loads(候選檔.read_text(encoding="utf-8")).get("候選", [])
        except Exception:
            _快["候選"] = []
    return _快["候選"]


def 認得(w):
    """這個詞在現成的詞庫裡（詞分類庫、名詞快照、類別概念）。"""
    return bool(_詞庫().get(w) or _名庫().get(w) or 圈.類別們(w))


def 上位鏈(w):
    """w 往上的類（最近的先），回 [(祖先, 來源)]。中心詞（white horse → horse）排第一；X of Y 用 X。"""
    出, 見 = [], {w}

    def 加(x, 源):
        x = 正(x.split(".")[0])
        if x and x not in 見:
            見.add(x); 出.append((x, 源))
    m = re.fullmatch(r"(.+?) of (.+)", w)
    if m:
        加(m.group(1), "中心詞")
        for x, 源 in 上位鏈(正(m.group(1))):
            加(x, 源)
        return 出
    ws = w.split()
    if len(ws) > 1:
        加(ws[-1], "同字頭")
        for x, 源 in 上位鏈(ws[-1]):
            加(x, 源)
    v = _詞庫().get(w)
    for x in (v or {}).get("上位鏈", []):
        加(x, "詞分類庫")
    v = _名庫().get(w)
    for x in (v or {}).get("is_a", []):
        加(x, "名詞快照")
    類們 = 圈._類()["類別"]
    for k in 圈.類別們(w):
        en = 類們.get(k, {}).get("en") or []
        if en:
            加(en[0], "類別概念")
    return 出


# ---------- 世界（題內設定，優先於常識） ----------
class 世界:
    """一題的世界：題目自己說的值（Rex 只有 3 隻腳）與題目裡的「屬於」（Rex 屬於 dog）。題內設定優先於常識，但不會往上改類別（Rex 3 隻腳，dog 還是 4）。"""

    def __init__(self):
        self.設值 = {}      # (物, 屬性名) → 值
        self.屬 = {}        # 物 → [(B, 方式)]
        self.否 = set()     # 題目原句說不屬於／拆掉了：(A, B)

    def 不屬於(self, A, B):
        """題目原句和常識衝突時以原句為準（這輛車拆掉了輪子 → 世界.不屬於("wheel", "car")）。"""
        self.否.add((正(A), 正(B)))
        return self

    def 設(self, 物, 名, 值):
        self.設值[(正(物), 屬性名(名))] = 值
        return self

    def 屬於(self, A, B, 方式="未定"):
        self.屬.setdefault(正(A), []).append((正(B), 方式))
        return self


def _句(種, *字們):
    return "(" + " ".join([種] + [str(x) for x in 字們 if x != ""]) + ")"


def _回(種, 句, 值=None, 方式=None, **多):
    """常識庫答出來的關係一律是「通常」（Codex 反例：這輛車拆掉了輪子）→ 句子裡標 通常；題目原句（題內）優先，不標。"""
    if 種 == "答" and "(題內" not in 句 and "(同詞)" not in 句 and " 依據 " in 句:
        句 = 句.replace(" 依據 ", " 通常 依據 ", 1)
    return dict(種=種, 句=句, 值=值, 方式=方式, 強度=("題內" if "(題內" in 句 else "通常"), **多)


def _依圈(why):
    """圈.是子集 的中文依據 → 螺旋語依據字。"""
    s = re.sub(r"[（）()\s]", "", str(why)).replace("自己從卡上學的", "自學").replace("學過的類別：", "學過 ").replace("次", "")
    return "(圈 " + 字(s) + ")"


# ---------- 屬於（一個詞；方式由這裡查） ----------
def _屬於表(a, b):
    for r in _事實().get("屬於", []):
        if r["A"] == a and r["B"] == b:
            return r["方式"], r.get("來源", "")
    return None


def _部分現查(a, b):
    """WordNet：a 的前 3 個名詞義的 part_holonyms 有沒有 b 或 b 的上位類；或 b 的 part_meronyms 中心詞是 a。查不到／沒裝 nltk → None。"""
    try:
        from 分層 import 詞網快照 as Q
    except Exception:
        return None

    def 算():
        try:
            from nltk.corpus import wordnet as wn
        except Exception:
            return None
        目 = {b} | {x for x, _ in 上位鏈(b)}
        for s in wn.synsets(a.replace(" ", "_"), pos="n")[:3]:
            for 式, hs in (("部分", s.part_holonyms()), ("成員", s.member_holonyms())):
                for h in hs:
                    名 = {l.lower().replace("_", " ") for l in h.lemma_names()}
                    if 名 & 目:
                        return (式, "holonym " + h.name())
        for s in wn.synsets(b.replace(" ", "_"), pos="n")[:1]:
            for 式, ms in (("部分", s.part_meronyms()), ("成員", s.member_meronyms())):
                for m in ms:
                    if m.lemma_names()[0].lower().replace("_", " ").split()[-1] == a:
                        return (式, "meronym " + m.name())
        return None
    try:
        r = Q.查("集合部分", Q.鍵(a, b), 算)
        return tuple(r) if r else None
    except Exception:
        return None


def _候選查(關係, 參):
    for r in _候選():
        if r["關係"] == 關係 and r["參"] == list(參):
            return r
    return None


def _關了(e, 預=None):
    """事實列的「開關」欄（環境變數名）設成 0 → 這列不算（兩臂量測用；A1 第五十三任起）。"""
    k = e.get("開關", 預) if isinstance(e, dict) else None
    return bool(k) and __import__("os").environ.get(k) == "0"


def _上位類是(a, b):
    """A1 第五十三任：集合_事實.json「上位類」（baked good／writing tool／toy 這類題目常用的總稱）。
    b 是某總稱（或其同義寫法）且 a 在 通常 名單、a 的中心詞在名單、a 的上位鏈走到 上位鏈認、或 a＝『前綴 X』→ 回依據字串；認不到 → None（不判否）。"""
    for 名, e in _事實().get("上位類", {}).items():
        if 名.startswith("_") or not isinstance(e, dict) or _關了(e, "A1五十三"):
            continue
        if b != 名 and b not in {正(x) for x in e.get("同義", [])}:
            continue
        通 = {正(x) for x in e.get("通常", [])}
        ws = a.split()
        if a in 通 or (len(ws) > 1 and ws[-1] in 通):
            return f"{名} 通常"
        if len(ws) > 1 and ws[0] in e.get("前綴", []):
            return f"{名} 前綴 {ws[0]}"
        認 = {正(x) for x in e.get("上位鏈認", [])}
        if any(正(x) in 認 for x, 源 in 上位鏈(a) if 源 != "類別概念"):
            return f"{名} 上位鏈"
        return None
    return None


def 屬於(A, B, 世=None, 用候選=True, 問=False):
    """A 屬於 B 嗎？回 {種, 句, 值(1／0／None), 方式}。計數只看 值；要繼承才看 方式。"""
    a, b = 正(A), 正(B)
    if not a or not b:
        return _回("缺", _句("缺", "屬於", 字(a) or "?", 字(b) or "?"))
    if 世 is not None:
        if (a, b) in 世.否:
            return _回("答", _句("答", "屬於", 字(a), 字(b), "否", "依據", "(題內)"), 0, None)
        for 母, 式 in 世.屬.get(a, []):
            if 母 == b:
                if 式 == "未定":                         # 題目說了屬於，方式交給常識庫查；個體（題目裡的名字）屬於群體＝成員、屬於一類＝類
                    式 = _個體方式(A, 母) or _題內類(母) or 方式(A, B)
                return _回("答", _句("答", "屬於", 字(a), 字(b), "是", "方式", 式, "依據", "(題內)"), 1, 式)
    if a == b:
        return _回("答", _句("答", "屬於", 字(a), 字(b), "是", "方式", "類", "依據", "(同詞)"), 1, "類")
    m = re.fullmatch(r"(.+?) of (.+)", a)
    if m:                                               # X of Y：中心詞是 X
        x, y = m.group(1), m.group(2)
        if y == b or 同字頭(y, b) or 圈.是子集(y, b):
            v = _詞庫().get(x) or {}
            種 = "容器" if v.get("類") in _容器類 or x in _量詞 else "部分"
            return _回("答", _句("答", "屬於", 字(a), 字(b), "否", "依據", f"({種} {字(x)})"), 0, None)
        if x == b:
            return _回("答", _句("答", "屬於", 字(a), 字(b), "是", "方式", "類", "依據", f"(中心詞 {字(x)})"), 1, "類")
        r = 屬於(x, b, 世, 用候選, 問)
        if r["種"] == "答":
            r["句"] = r["句"].replace(f"(答 屬於 {字(x)} ", f"(答 屬於 {字(a)} ", 1)
        return r
    if 同字頭(b, a) or any(x == a for x, _ in 上位鏈(b)):  # 反向：white horse 屬於 horse，horse 不屬於 white horse
        return _回("答", _句("答", "屬於", 字(a), 字(b), "否", "依據", f"(反向 {字(b)} 屬於 {字(a)})"), 0, None)
    t = _屬於表(a, b)
    if t:
        return _回("答", _句("答", "屬於", 字(a), 字(b), "是", "方式", t[0], "依據", "(集合事實)"), 1, t[0])
    t = _上位類是(a, b)
    if t:
        return _回("答", _句("答", "屬於", 字(a), 字(b), "是", "方式", "類", "依據", f"(上位類 {字(t)})"), 1, "類")
    for 名, 單們 in 屬性單位.items():                   # 屬性帶數的部分：bicycle 輪數 2 → wheel 屬於 bicycle（部分）
        if a in 單們:
            r = 屬性(b, 名, 用候選=False)
            if r["種"] == "答" and r["值"]:
                return _回("答", _句("答", "屬於", 字(a), 字(b), "是", "方式", "部分", "依據", f"(屬性 {字(b)} {名} {_值字(r['值'])})"), 1, "部分")
    時 = 圈.時間鏈
    if a in 時 and b in 時:
        if 時.index(a) < 時.index(b):
            return _回("答", _句("答", "屬於", 字(a), 字(b), "是", "方式", "部分", "依據", "(時間鏈)"), 1, "部分")
        return _回("答", _句("答", "屬於", 字(a), 字(b), "否", "依據", "(時間鏈)"), 0, None)
    角 = _事實().get("角色", {}).get(b)
    if 角:                                               # 角色詞（pet、livestock）：不是生物分類，不走 圈（圈把 pet 當 動物 的別名）
        if a in 角["通常"] or any(x in 角["通常"] for x, _ in 上位鏈(a)[:3]):
            return _回("答", _句("答", "屬於", 字(a), 字(b), "是", "方式", "未定", "依據", f"(角色 {字(b)} 通常)"), 1, "未定")
        可 = 角.get("可能")
        if 可 and 圈.是子集(a, 可):
            return _回("疑", _句("疑", "屬於", 字(a), 字(b)), None, "未定")
        if 認得(a):
            return _回("答", _句("答", "屬於", 字(a), 字(b), "否", "依據", f"(角色 {字(b)} 限 {字(可 or '?')})"), 0, None)
        return _回("缺", _句("缺", "屬於", 字(a), 字(b)), None, "未定")
    why = 圈.是子集(a, b)
    if why and str(why).startswith("類別＝") and b not in _粗類根:
        # 12-01 A3 第十八任回報：圈 ④「快照類別＝泛稱的類別」把 flower 當成 植物 整類，fern／carrot／grass／leaf 都被算進 flower。
        # 那只說明 A、B 同在「植物」底下（兄弟類），不是 A 沿類鏈走到 B → 不收，往下交給上位鏈判 否／缺。
        why = None
    if why:
        v = _詞庫().get(a) or {}
        歧 = v.get("歧義") or []
        b類 = (_詞庫().get(b) or {}).get("類") or 圈.泛稱.get(b)
        if not str(why).startswith(_信得過) and len(歧) > 1 and b類 in 歧:
            return _回("疑", _句("疑", "類", 字(a), "候選", *歧), None, "類")
        return _回("答", _句("答", "屬於", 字(a), 字(b), "是", "方式", "類", "依據", _依圈(why)), 1, "類")
    p = _部分現查(a, b)
    if p:
        return _回("答", _句("答", "屬於", 字(a), 字(b), "是", "方式", p[0], "依據", f"(WordNet {字(p[1])})"), 1, p[0])
    if 用候選:
        r = _候選查("屬於", (a, b))
        if r:
            式 = r["值"]
            if 式 == "不屬於":
                return _回("答", _句("答", "屬於", 字(a), 字(b), "否", "依據", "(候選 模型)"), 0, None, 候選=True)
            return _回("答", _句("答", "屬於", 字(a), 字(b), "是", "方式", 式, "依據", "(候選 模型)"), 1, 式, 候選=True)
    整們 = [r["B"] for r in _事實().get("屬於", []) if r["A"] == a and r["方式"] == "部分"]
    if 整們 and b not in 整們 and (圈.類別們(b) or _詞庫().get(b)):
        # A 在常識裡是某個整體的「部分」（leaf 是 plant 的部分），B 是一個類（flower）→ A 不是 B 的一種，也不是它的部分 → 否
        return _回("答", _句("答", "屬於", 字(a), 字(b), "否", "依據", f"(部分 {字(a)} {字(整們[0])})"), 0, None)
    a鏈 = 上位鏈(a)
    b是類 = bool(圈.類別們(b) and b in {正(e) for k in 圈.類別們(b) for e in 圈._類()["類別"].get(k, {}).get("en", [])}) \
        or any(b in _事實()["屬性"][n] for n in _事實().get("屬性", {}))
    同域 = (_詞庫().get(a) or {}).get("類") and (_詞庫().get(a) or {}).get("類") == (_詞庫().get(b) or {}).get("類")
    if a鏈 and (b是類 or 同域):                          # 兩邊都是「類」的世界、往上找不到 → 不屬於
        return _回("答", _句("答", "屬於", 字(a), 字(b), "否", "依據", "(上位 " + " ".join(字(x) for x, _ in a鏈[:2]) + ")"), 0, None)
    缺 = _回("缺", _句("缺", "屬於", 字(a), 字(b)), None, "未定")
    if 問:
        return 問模型("屬於", (a, b), 缺)
    return 缺


def 方式(A, B, 世=None):
    """只要方式：類／部分／成員／未定（不屬於也回 未定）。"""
    return 屬於(A, B, 世).get("方式") or "未定"


_群字 = {"group", "social group", "organization", "collection", "unit"}


def 是群體(B):
    """B 是一群人／東西組成的群體（team、band、class）：成員屬於它，但不繼承它的屬性。"""
    b = 正(B)
    return any(r["B"] == b and r["方式"] == "成員" for r in _事實().get("屬於", [])) or any(x in _群字 for x, _ in 上位鏈(b))


def _個體方式(A, B):
    """A 是題目裡的專名（大寫開頭：Rex、Tom）→ 個體：屬於群體＝成員，屬於一類＝類。不是專名 → None（交給常識庫查）。"""
    s = str(A).strip()
    if not s[:1].isupper():
        return None
    return "成員" if 是群體(B) else "類"


def _題內類(B):
    """B 是題目自己定義的類（友善NPC、敵對NPC：詞庫完全不認得）→ 題目說「A 屬於 B」只可能是 類。詞庫認得的 B → None（交給常識庫查方式）。"""
    b = 正(B)
    return "類" if not 認得(b) and not any(r["B"] == b for r in _事實().get("屬於", [])) else None


def 有(B, A, 世=None):
    """反向問法：B 有 A 嗎（bicycle 有 wheel、town 有 block）。和 屬於(A, B) 查同一份資料，兩個方向一定對得上：
    方式＝部分／成員 → 是；方式＝類 → 否（dog 屬於 animal，但 animal 不「有」dog 這個部分）；不屬於 → 否；查不到 → 缺。"""
    r = 屬於(A, B, 世)
    a, b = 字(正(A)), 字(正(B))
    if r["種"] != "答":
        return _回(r["種"], r["句"].replace("(缺 屬於", "(缺 有", 1) if r["種"] == "缺" else r["句"], None, r.get("方式"))
    是 = r["值"] == 1 and r["方式"] in ("部分", "成員")
    依 = f"(反向 屬於 {a} {b} " + (f"方式 {r['方式']})" if r["值"] == 1 else "否)")
    return _回("答", _句("答", "有", b, a, "是" if 是 else "否", "依據", 依), 1 if 是 else 0, r.get("方式"))


def 歸類(物, 所在=None):
    """物在這個場合算哪一類（Codex 反例對照組）：樂團（群體）裡的 trombone 代稱吹它的人 → 人；庫房裡的 trombone → 樂器。
    依據 圈.連(物, people)：直接連到人（trombonist）→ 人；要經過「代稱」才連到人 → 只有在群體裡才算人，否則回它自己的類別。"""
    x = 正(物)
    線 = 圈.連(x, "people")
    自類 = (圈.類別們(x) or [None])[0] or (_詞庫().get(x) or {}).get("類") or (_名庫().get(x) or {}).get("類別")
    if 線 and not any(e == "代稱" for _, e, _ in 線):
        return _回("答", _句("答", "歸類", 字(x), "人", "依據", "(" + " ".join(["屬於"] + [字(線[0][0])] + [字(y) for _, _, y in 線]) + ")"), "人")
    if 線 and 所在 is not None and 是群體(所在):
        代 = next((s, y) for s, e, y in 線 if e == "代稱")
        return _回("答", _句("答", "歸類", 字(x), "人", "依據", f"(代稱 {字(代[0])} {字(代[1])})", f"(所在 {字(正(所在))} 群體)"), "人")
    if 自類:
        依 = f"(所在 {字(正(所在))} 不是群體)" if 所在 is not None else "(類別)"
        return _回("答", _句("答", "歸類", 字(x), 字(自類), "依據", 依), 自類)
    return _回("缺", _句("缺", "歸類", "物", 字(x)))


# ---------- 屬性（只沿「類」往下傳；例外優先） ----------
def _直接值(w, 名, 用候選):
    """w 自己這一層寫的值：集合事實（含例外）→ 換算.json → 常識工具._表 → 候選。回 (值, 來源) 或 ("不統一", 候選們) 或 None。"""
    e = _事實().get("屬性", {}).get(名, {}).get(w)
    if e and _關了(e):
        e = None
    if e:
        if e.get("值") is None:
            return "不統一", e.get("候選", [])
        return (F(e["值"]) if not isinstance(e["值"], str) else e["值"]), "集合事實"
    for r in _換算():
        if r.get("語境") == 名 and w in [正(x) for x in r.get("詞", [])] and "值" in r.get("換算", {}):
            return F(r["換算"]["值"]), f"換算#{r['id']}"
    for u in 屬性單位.get(名, ()):
        if (w, u) in _T._表:
            return F(_T._表[(w, u)]), "常識工具小表"
    if 用候選:
        r = _候選查("屬性", (w, 名))
        if r:
            return (F(r["值"]) if 名 not in 是否屬性 else r["值"]), "候選"
    return None


def 屬性(X, 名, 世=None, 用候選=True, 問=False):
    """X 的 名（腳數／輪數／腕數／邊數／面數／會飛）。回 {種, 句, 值}。"""
    # 12-01 F 線第十八任回報後重寫：沿「類」鏈一路往上（廣度優先、最近的先），每一層先看題內世界、再看資料庫；
    # 題內 屬於 與 資料庫上位鏈 都可以接著走（merchant →題內→ 友善NPC →題內→ NPC …；Rex →題內→ dog →資料庫→ canine …）。
    # 不經過「部分」「成員」；碰到「沒有統一值」的母類，那條資料庫鏈更上面的就不再看。
    from collections import deque
    名 = 屬性名(名); x = 正(X)
    專名 = str(X).strip()[:1].isupper()                  # 題目裡的專名：不拿詞庫裡同字的意思（Tom 不是 tom 火雞），只走題內的屬於
    q = deque([(x, [], None, 0)]); 見 = {x}; 擋 = {}; 疑方式 = None
    while q:
        節, 路, 源, 位 = q.popleft()
        if 源 is not None and 位 > 擋.get(源, 10 ** 9):
            continue
        依路 = "".join(f" (屬於 {字(c)} {字(p)} 方式 類)" for c, p in 路)
        if 世 is not None and (節, 名) in 世.設值:
            v = 世.設值[(節, 名)]
            return _回("答", _句("答", 名, 字(x), _值字(v), "依據", f"(題內 {字(節)})" + 依路), v)
        d = _直接值(節, 名, 用候選)
        if d is not None:
            if d[0] == "不統一":
                if 節 == x:
                    return _回("疑", _句("疑", "屬性", 名, "物", 字(x), "候選", *[str(c) for c in d[1]]))
                if 源 is not None:
                    擋[源] = min(擋.get(源, 10 ** 9), 位)  # 這條資料庫鏈從這裡往上都不看
                continue
            依 = f"(屬性 {字(節)})" + 依路 + (" (候選 模型)" if d[1] == "候選" else "")
            return _回("答", _句("答", 名, 字(x), _值字(d[0]), "依據", 依), d[0], 來源=d[1])
        if 世 is not None:                               # 題內的屬於（只走 方式＝類）
            for 母, 式 in 世.屬.get(節, []):
                if 式 == "未定":
                    式 = (_個體方式(X, 母) if 節 == x else None) or _題內類(母) or 方式(節, 母)
                if 式 == "未定":
                    疑方式 = 疑方式 or (節, 母)
                    continue
                if 式 != "類" or 母 in 見:
                    continue                             # 部分／成員不繼承
                見.add(母); q.append((母, 路 + [(節, 母)], None, 0))
        if not (節 == x and 專名):                       # 資料庫上位鏈（已經攤平、最近的先）
            for i, (祖, _) in enumerate(上位鏈(節)):
                if 祖 not in 見:
                    見.add(祖); q.append((祖, 路 + [(節, 祖)], 節, i))
    if 疑方式:
        return _回("疑", _句("疑", "方式", 字(疑方式[0]), 字(疑方式[1])))
    缺 = _回("缺", _句("缺", "屬性", 名, "物", 字(x)))
    if 問:
        return 問模型("屬性", (x, 名), 缺)
    return 缺


# ---------- 螺旋語查詢 ----------
def 查(句, 世=None, 問=False):
    """(屬於 A B)／(方式 A B)／(屬性 類 名) → 回話句（字串）。"""
    w = str(句).strip().strip("()").split()
    if len(w) == 3 and w[0] == "屬於":
        return 屬於(w[1], w[2], 世, 問=問)["句"]
    if len(w) == 3 and w[0] == "方式":
        return _句("答", "方式", w[1], w[2], 方式(w[1], w[2], 世))
    if len(w) == 3 and w[0] == "屬性":
        return 屬性(w[1], w[2], 世, 問=問)["句"]
    return _句("疑", "範圍", "集合", 字(句))


# ---------- 倉鼠 CALL_EXT 接口（F 線在 外呼.py 工具表 加這幾行就能用；確定性：不用候選、不問模型） ----------
宣告 = {
    "常識.屬於": "(工具 常識.屬於 吃 (甲 乙) 吐 (是否) 階 1 確定)",
    "常識.屬性": "(工具 常識.屬性 吃 (類 屬性名) 吐 (數) 階 1 確定)",
}


def 外呼_屬於(參, 入=()):
    r = 屬於(參[0], 參[1], 用候選=False)
    return {"值": F(r["值"])} if r["種"] == "答" else {"拒": r["句"]}


def 外呼_屬性(參, 入=()):
    r = 屬性(參[0], 參[1], 用候選=False)
    if r["種"] != "答":
        return {"拒": r["句"]}
    v = r["值"]
    return {"值": F(1 if v == "是" else 0) if isinstance(v, str) else F(v)}


# ---------- 查不到 → 問小模型（錄音、兩模型一致才入候選） ----------
def _複(w):
    w = str(w)
    return w if w.endswith("s") else (w[:-1] + "ies" if w.endswith("y") and w[-2:-1] not in "aeiou" else
                                       w + "es" if w.endswith(("ch", "sh", "x")) else w + "s")


def 問句(關係, 參, 法):
    """雙向問句（使用者 12-01 09:27「輪子屬於腳踏車，腳踏車有輪子」）：每個關係問正、反兩句，用來判方式、也驗模型自己前後一致。
    屬於：類＝「Is a wheel a kind of bicycle?」；有＝「Does a bicycle have wheels?」
    屬性（數）：數＝「How many legs does a spider have?」；有＝「Does a spider have legs?」
    屬性（是否）：正＝「Can a penguin fly?」；反＝「Is a penguin unable to fly?」"""
    if 關係 == "屬性":
        x, 名 = 參
        if 名 in 是否屬性:
            return {"正": f"Can a {x} fly? Answer yes or no.", "反": f"Is a {x} unable to fly? Answer yes or no."}[法]
        p = 屬性複數[名]
        return {"數": f"How many {p} does a {x} have? Answer with one number.", "有": f"Does a {x} have {p}? Answer yes or no."}[法]
    a, b = 參
    # 有：正反要問同一件事——「有」只問組成的部分或成員，不問「放在上面／裡面的東西」（Codex 反例：車上有一本書 ≠ 書是車的部分）
    return {"類": f"Is a {a} a kind of {b}? Answer yes or no.",
            "有": f"Does a {b} normally have {_複(a)} as its own parts or members (not things just placed in or on it)? Answer yes or no."}[法]


問法們 = {"屬於": ("類", "有"), "屬性數": ("數", "有"), "屬性是否": ("正", "反")}


def _解(法, 回):
    t = str(回 or "").strip().lower()
    if not t:
        return None
    if 法 != "數":
        m = re.match(r"\W*(yes|no)\b", t)
        return {"yes": "是", "no": "否"}[m.group(1)] if m else None
    m = re.match(r"\W*(-?\d+)\b", t)             # 只收開頭就是數字的回答（「Centipedes do not have a fixed number… e.g., 15」不算 15）
    if m:
        return m.group(1)
    n = {"zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "ten": "10"}
    m = re.match(r"\W*([a-z]+)", t)
    return n.get(m.group(1)) if m else None


def 判雙向(關係, 參, 正答, 反答):
    """一個模型的兩句答案 → (判, 值)。判：合理／矛盾。
    屬於：類是＋有否 → 類；類否＋有是 → 部分；兩句都否 → 不屬於（兩模型都這樣答才入候選）；兩句都是 → 矛盾（不可信）。
    屬性數：數>0 要配 有＝是；數＝0 要配 有＝否。屬性是否：正、反要相反。"""
    if 關係 == "屬於":
        if 正答 == "是" and 反答 == "是":
            return "矛盾", None
        if 正答 == "否" and 反答 == "否":
            return "合理", "不屬於"                     # 12-01 主 agent 更正：兩句都否＝不屬於（要兩模型一致才入候選，見 問模型）
        return "合理", ("類" if 正答 == "是" else "部分")
    if 參[1] in 是否屬性:
        return ("合理", 正答) if 正答 != 反答 else ("矛盾", None)
    try:
        n = int(正答)
    except (TypeError, ValueError):
        return "矛盾", None
    return ("合理", 正答) if (n > 0) == (反答 == "是") else ("矛盾", None)


def _錄音():
    d = {}
    if 錄音檔.exists():
        for l in 錄音檔.read_text(encoding="utf-8").splitlines():
            if l.strip():
                r = json.loads(l)
                d[r["鍵"]] = r
    return d


_或 = []


def _問一次(關係, 參, 法, 模型, 連網):
    """錄音有 → 重播；沒有且 連網 → 經 或呼叫.py 問一次、錄音；都沒有 → None。回錄音那一行。"""
    鍵 = json.dumps([關係, list(參), 法, 模型], ensure_ascii=False)
    音 = _錄音()
    if 鍵 in 音:                                       # 重播：錄的是原文「回」，值用現在的解析器重解（解析器修了，舊錄音也跟著對）
        r = dict(音[鍵]); r.pop("值", None); r.pop("拒", None)
        v = _解(法, r.get("回"))
        if v is not None:
            r["值"] = v
        else:
            r["拒"] = f"(疑 答型 {字(str(r.get('回'))[:30])})"
        return r
    if not 連網:
        return None
    if not _或:
        import importlib.util as u
        s = u.spec_from_file_location("或呼叫", str(或呼叫檔)); m = u.module_from_spec(s); s.loader.exec_module(m)
        _或.append(m)
    q = 問句(關係, 參, 法)
    try:
        回 = _或[0].問(模型, q, 上限=40)                # 或呼叫 內建隱私篩；擋掉回 None
    except Exception as e:
        回 = None; 錯 = type(e).__name__
    else:
        錯 = ""
    值 = _解(法, 回)
    r = {"工具": "常識.集合問", "鍵": 鍵, "模型": 模型, "問句": q, "回": 回, "時間": time.strftime("%Y-%m-%d %H:%M:%S")}
    if 值 is not None:
        r["值"] = 值
    else:
        r["拒"] = f"(缺 錄音 常識.集合問)" if 回 is None else f"(疑 答型 {字(str(回)[:30])})"
        if 錯:
            r["錯"] = 錯
    if 回 is None:
        return r                                         # 呼叫失敗不錄（下次可以重試）
    with 錄音檔.open("a", encoding="utf-8") as f:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return r


def _入候選(關係, 參, 值, 判們, 兩模型一致):
    """入 知識庫\\集合_候選.json。屬於（部分）同時寫反向「B 有 A」；查詢 屬於／有 都讀這一筆，兩個方向一定對得上。"""
    全 = {"_meta": {"說明": "集合.py 問模型得來的候選常識。入庫條件：至少一個模型雙向問句合理（類否＋有是＝部分、類是＋有否＝類；數>0 配 有＝是）；"
                           "兩模型一致是加分（欄 兩模型一致）。前後矛盾的模型不算。正式資料優先；用到時依據標 (候選 模型)。所有關係都是「通常」，題目原句優先。",
                   "建立": "Claude子代理-集合分類常識 2026-12-01"}, "候選": []}
    if 候選檔.exists():
        全 = json.loads(候選檔.read_text(encoding="utf-8"))
    if any(r["關係"] == 關係 and r["參"] == list(參) for r in 全["候選"]):
        return
    列 = {"關係": 關係, "參": list(參), "值": 值, "強度": "通常", "兩模型一致": 兩模型一致, "判": 判們,
         "時間": time.strftime("%Y-%m-%d %H:%M:%S"), "狀態": "候選"}
    if 關係 == "屬於" and 值 == "部分":
        列["反向"] = ["有", 參[1], 參[0]]
    全["候選"].append(列)
    候選檔.write_text(json.dumps(全, ensure_ascii=False, indent=1), encoding="utf-8")
    _快.pop("候選", None)


允許連網 = False          # 預設只重播錄音；實測腳本才打開（量_集合.py --問模型）


def 問模型(關係, 參, 缺=None, 連網=None):
    """查不到 → 每個模型問雙向兩句（錄音優先）→ 判雙向。
    入候選：至少一個模型「合理」；合理的模型之間答案不同 → (疑 …)；都矛盾 → 不入庫、回 (疑 …)；兩個都答兩否（屬於）→ (疑 屬於 A B)。
    沒錄音又不連網 → 原本的 缺。回 dict 多一欄 紀錄（每個模型的判）。"""
    連網 = 允許連網 if 連網 is None else 連網
    種 = "屬於" if 關係 == "屬於" else ("屬性是否" if 參[1] in 是否屬性 else "屬性數")
    正法, 反法 = 問法們[種]
    判們, 合理 = [], {}
    for m in 模型們:
        正 = _問一次(關係, 參, 正法, m, 連網); 反 = _問一次(關係, 參, 反法, m, 連網)
        if not (正 and 反 and "值" in 正 and "值" in 反):
            答型 = any(x and str(x.get("拒", "")).startswith("(疑 答型") for x in (正, 反))
            判們.append({"模型": m, "判": "答型" if 答型 else "沒答", "回": [x.get("回") for x in (正, 反) if x]})
            continue
        判, 值 = 判雙向(關係, 參, 正["值"], 反["值"])
        判們.append({"模型": m, 正法: 正["值"], 反法: 反["值"], "判": 判, "值": 值})
        if 判 == "合理":
            合理[m] = 值
    缺句 = (缺 or _回("缺", _句("缺", 關係, *[字(p) for p in 參])))
    if not 合理:
        if any(j["判"] == "兩否" for j in 判們):
            return _回("疑", _句("疑", "屬於", 字(參[0]), 字(參[1])), 紀錄=判們)
        if any(j["判"] == "矛盾" for j in 判們):
            return _回("疑", _句("疑", "矛盾", 關係, *[字(p) for p in 參]), 紀錄=判們)
        r = dict(缺句); r["紀錄"] = 判們
        return r
    if len(合理) < 2 and "不屬於" in 合理.values():     # 不屬於 要兩個模型都答兩否才收
        return _回("疑", _句("疑", "屬於", 字(參[0]), 字(參[1])), 紀錄=判們)
    if len(合理) < 2 and any(j["判"] in ("答型", "矛盾") for j in 判們):
        # 另一個模型沒給乾脆的答案（「蜈蚣腳數不固定…」）、答兩否或自相矛盾 → 不當成一致，回疑（12-01 實測 centipede）
        頭 = ("疑", "屬性", 參[1], "物", 字(參[0])) if 關係 == "屬性" else ("疑", "方式", 字(參[0]), 字(參[1]))
        return _回("疑", _句(*頭, "候選", *sorted(set(合理.values()))), 紀錄=判們)
    值們 = sorted(set(合理.values()))
    if len(值們) > 1:
        頭 = ("疑", "屬性", 參[1], "物", 字(參[0])) if 關係 == "屬性" else ("疑", "方式", 字(參[0]), 字(參[1]))
        return _回("疑", _句(*頭, "候選", *值們), 紀錄=判們)
    _入候選(關係, 參, 值們[0], 判們, len(合理) == 2)
    r = 屬性(參[0], 參[1]) if 關係 == "屬性" else 屬於(參[0], 參[1])
    r["紀錄"] = 判們
    return r


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "查":
        print(查(sys.argv[2]))
        sys.exit(0)
    例 = [("屬於", "white horse", "horse"), ("屬於", "horse", "white horse"), ("屬於", "box of donuts", "donut"),
         ("屬於", "box of donuts", "box"), ("屬於", "spider", "insect"), ("屬於", "ladybug", "insect"),
         ("屬於", "chicken", "animal"), ("屬於", "wheel", "bicycle"), ("屬於", "block", "town"), ("屬於", "player", "team"),
         ("屬於", "day", "week"), ("屬性", "dog", "腳數"), ("屬性", "beagle", "腳數"), ("屬性", "butterfly", "腳數"),
         ("屬性", "animal", "腳數"), ("屬性", "crab", "腳數"), ("屬性", "bird", "會飛"), ("屬性", "penguin", "會飛"),
         ("屬性", "wheel", "輪數"), ("屬性", "white horse", "leg")]
    for 關, a, b in 例:
        r = 屬於(a, b) if 關 == "屬於" else 屬性(a, b)
        print(f"{關}({a}, {b})  →  {r['句']}")
    w = 世界().設("Rex", "腳數", 3).屬於("Rex", "dog").屬於("Tom", "team")
    print("世界：Rex 屬於 dog、Rex 3 隻腳、Tom 屬於 team")
    for 關, a, b in [("屬性", "Rex", "腳數"), ("屬性", "dog", "腳數"), ("屬於", "Rex", "dog"), ("屬於", "Rex", "horse"), ("屬性", "Tom", "腳數")]:
        r = 屬於(a, b, w) if 關 == "屬於" else 屬性(a, b, w)
        print(f"{關}({a}, {b})  →  {r['句']}")
    print("雙向：", 有("bicycle", "wheel")["句"], "｜", 有("animal", "dog")["句"])
    print("題內優先（車拆掉了輪子）：", 屬於("wheel", "car", 世界().不屬於("wheel", "car"))["句"], "｜ 常識：", 屬於("wheel", "car")["句"])
    print("Codex 對照：", 歸類("trombonist", "band")["句"], "｜", 歸類("trombone", "band")["句"], "｜", 歸類("trombone", "storeroom")["句"])
