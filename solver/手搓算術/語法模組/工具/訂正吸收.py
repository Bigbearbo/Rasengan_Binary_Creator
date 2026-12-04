# -*- coding: utf-8 -*-
r"""訂正吸收器 v1（#385；使用者 12-04 10:01「做題目，給訂正資訊，然後反饋規則，程式稍微能說話可能就能練習吃訂正，這個方向如何?」）

v1 只做資料層（同義詞／說法）；結構規則（句層訂正）只記錄、轉交線長。

題目檔裡的訂正行（解題入口 題目.txt，跟題目寫在同一塊）：
  訂正: booked = occupied             詞層：左邊的說法＝系統已會的英文說法
  訂正: booked = 已用                 詞層：右邊也可以寫中文概念名（查 別名表／高層詞碼.json 的「名」）
  訂正: 第3句 = 48 個車位已用          句層：v1 只記錄（狀態 待線長）

吸收流程（全部自動、不呼叫模型）；使用者 10:07「不用對他這麼嚴，給個標籤，規則是程式自己加的，下次還可以再錯，然後再改，要看比較長期」：
  1. 訂正吃進來就生效：寫進 英文階梯\訂正候選.jsonl 一條「自學規則」，帶 標籤＝自學、來源題、日期、版本。
     同一個說法（左邊）再訂正 → 改同一條、版本 +1（舊版留在「歷史」），不另加一條。
  2. 三關照跑，只當紀錄（寫進規則的「成績」，不擋生效）：
     ① 這題訂正後答對（要有「答案:」行）
     ② 自動變形：換數字 2 題（標答用「答案＝題中數字的哪個算式」反推，算式不唯一就跳過）＋換人名／物品 1 題
     ③ 外池兩臂（外池＋開發半；驗收半只計數）只跑含左邊說法的題：拒→對／對→錯…
     沒過的寫成「質疑」回報給使用者看（提案 #17），不擋生效。
  3. 長期帳：每條規則累計 用到／對／錯（解題入口有答案的題即時記；`python -B -X utf8 工具\訂正吸收.py 帳` 用外池＋開發半重算池帳）。
     英文讀解 用到自學規則時，過程最後一行寫「（自學規則：booked→occupied #id v2）」，答錯可以追到是哪一條哪一版。
v2（使用者 10:17「讓訂正系統開始長大，這塊才是程式腦的核心」）：
  來源都走 學()，各標來源：使用者（題目.txt）／線長（`訂正吸收.py 吃 "X = Y" --來源 線長名 --例題 "…" --答 N`）／
    模型老師（`老師題 "<題>"`、`老師 [題目檔] [--公開區 N]`：免費模型 NIM→groq，先過隱私篩、train- 題先過 是保留；
    每小時上限＝團隊參數 訂正模型每小時上限；標籤 自學-模型）。
  句層訂正（第3句 = …）：用那一句的詞碼序列找卡片裡最像、只差一個說法的已知句 → 推出詞層規則（能放就放），放不進才待線長。
  衝突：不同來源對同一說法給不同答案 → 兩條都留、標衝突；平常用帳上 對−錯 高的那條；有答案的題各試一次記帳（判衝突）。
  報表：`訂正吸收.py 帳 --報表` → 英文階梯\自學帳報表.txt＋解題入口\紀錄\自學帳報表.txt（每天新增／上線／沒過、各來源命中率、錯最多 5 條）。
v4 自查（#390；使用者 12-05 03:14「程式已經有點會說話了，可以讓他用工具強化自己和訂正」）：
  `訂正吸收.py 自查 <題目檔｜題號清單檔｜拒答帳.jsonl> [--前 N] [--只拒]`，全程不呼叫模型。
  ① 找卡點：英文讀解過程的【丟失】第 N 句讀不出／【缺常識】動詞 X 不在得／失詞表；都沒有就看各句裡不認得的動詞。
  ② 語法類比：卡住句剖成依存結構（語法查詢庫.剖），挖掉不認得的說法，到語法查詢庫查「骨架相同、狀態＝對」的句子（語法查詢庫.類比查）
     → 只差這一個說法 → 候選「卡住的說法 = 已會的說法」（跟 v2 句層訂正同一想法，範圍從卡片擴到整個題庫）。
  ③ FrameNet 補詞：不認得的動詞查 FrameNet 1.7 框架；框架屬持有／得失／交易／增減，且框架裡我們已會的動詞方向一致 → 對到那個已會動詞
     （例 misplace → Losing → lose）。
  ④ 候選先在原題粗試（換字重解要答對）才送 學()，來源＝「自查」，依據＝類比句題號或 FrameNet 框架名。
  ⑤ 生效門檻比使用者來源嚴（判斷紀錄 12-05 03:1x）：小測試過了還要 換數字 1 組（挑能拆穿巧合的值）＋反例（同組數字只換所求，答案要變）
     ＋外池兩臂（外池＋開發半、只跑含該說法的題）0 錯才生效；沒過的狀態＝待驗，留在候選區。
  單關自查來源：環境變數 自查規則=0；自學規則=0 全關（自查指令也不跑）。
生效點：英文讀解.解 開頭呼叫 正規化(q)。
一鍵關：--不要讀解_訂正候選，或環境變數 自學規則=0（對照「有自學／沒自學」）；單條停用：把那條的 狀態 改成 停用。
"""
import hashlib, itertools, json, os, random, re, sys, time
from fractions import Fraction
from pathlib import Path

MOD = Path(__file__).resolve().parent.parent
CAND = MOD / "英文階梯" / "訂正候選.jsonl"
# 12-04 X 第十三任（主 agent 修理件「量測中途規則檔被改」：兩臂量測時 解題入口／模型老師 cron 改了 訂正候選.jsonl，兩臂讀到不同規則）：
#   環境變數 訂正候選檔=<快照路徑> → 讀寫都改用那份快照（外池.py 判、鎖版跑 開跑前自動拍）；正式檔不碰。
if os.environ.get("訂正候選檔"):
    CAND = Path(os.environ["訂正候選檔"])
詞碼檔 = MOD / "英文階梯" / "高層詞碼.json"

# 中文概念名 → 系統已會的英文代表說法（使用者寫中文時用；沒有就查 高層詞碼.json 的「名」）
別名 = {
    "已用": "occupied", "用掉": "used", "占用": "occupied", "佔用": "occupied",
    "剩下": "left", "剩": "left", "剩餘": "left", "空的": "empty", "還空著": "available",
    "總共": "in total", "合計": "in total", "全部": "in total",
    "平分": "divides them equally into", "均分": "divides them equally into",
    "給": "gives", "買": "buys", "賣": "sells", "吃": "eats", "做": "makes", "失去": "loses", "得到": "gets",
    "比較多": "more than", "比較少": "fewer than",
}

_快 = {"mtime": None, "列": []}


# ───────── 候選檔 ─────────
def 讀候選():
    try:
        m = CAND.stat().st_mtime
    except OSError:
        return []
    if _快["mtime"] != m:
        列 = []
        for l in open(CAND, encoding="utf-8"):
            l = l.strip()
            if l:
                try:
                    列.append(json.loads(l))
                except Exception:
                    pass
        _快.update(mtime=m, 列=列)
    return _快["列"]


def 寫候選(列):
    CAND.parent.mkdir(parents=True, exist_ok=True)
    with open(CAND, "w", encoding="utf-8") as f:
        for d in 列:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    _快["mtime"] = None


def 自學開():
    return os.environ.get("自學規則", "1") != "0" and "--不要讀解_訂正候選" not in sys.argv


def _生效():
    """生效的自學規則：狀態＝自學（停用的不算）。
    環境變數 訂正候選關=<id> 單獨關一條（兩臂對照用）；訂正候選試=<id> 小測試時讓候選（或那條的「候選版」）暫時生效。"""
    if not 自學開():
        return []
    關 = set(x for x in os.environ.get("訂正候選關", "").split(",") if x)
    試 = set(x for x in os.environ.get("訂正候選試", "").split(",") if x)
    out = []
    for d in 讀候選():
        if d.get("層") != "詞" or d.get("id") in 關:
            continue
        if d.get("id") in 試:
            out.append(dict(d, **d["候選版"]) if d.get("候選版") else d)
        elif d.get("狀態") == "自學":
            if os.environ.get("自查規則", "1") == "0" and _來源類(d.get("來源", "使用者")) == "自查":
                continue          # #390：只關自查來源（自學規則=0 則全關）
            out.append(d)
    return out


def _左式(左):
    return re.compile(r"(?<![\w'])" + r"\s+".join(re.escape(w) for w in 左.split()) + r"(?![\w'])", re.I)


# ───────── v3 適用範圍（使用者 11:08 蓋章；範圍取自章的第 2 欄，或訂正行尾巴「@容量題」）─────────
題型範圍 = {
    "容量題": ["seat", "space", "spot", "room", "chair", "bed", "table", "slot", "place", "parking", "lot", "garage", "theater",
             "theatre", "cinema", "bus", "train", "plane", "hotel", "stadium", "auditorium", "capacity", "ticket", "row", "level", "floor"],
    "金錢題": ["dollar", "cent", "price", "cost", "money", "pay", "paid", "spend", "spent", "earn", "sell", "sold", "buy", "bought", "$"],
    "時間題": ["hour", "minute", "second", "day", "week", "month", "year", "morning", "afternoon", "evening", "o'clock"],
    "距離題": ["mile", "kilometer", "km", "meter", "feet", "foot", "yard", "inch", "distance", "far"],
    "重量題": ["pound", "kilogram", "kg", "gram", "ounce", "ton", "weigh", "weight"],
    "容積題": ["liter", "gallon", "quart", "pint", "cup", "ml", "milliliter", "tank", "bottle", "jar"],
}


def 範圍詞們(範圍):
    """「容量題」→ 內建詞表；其他寫法（seats, spaces）→ 拆成詞。"""
    if not 範圍:
        return []
    out = []
    for p in re.split(r"[、,，/／\s]+", str(範圍).strip()):
        if not p:
            continue
        out += 題型範圍.get(p, [p.lower()] if re.fullmatch(r"[A-Za-z$'\-]+", p) else [])
    return sorted(set(out))


def 在範圍(d, q):
    """規則沒有範圍＝全域；有範圍詞＝題目裡要出現其中一個（單複數都算）才生效。"""
    ws = d.get("範圍詞") or []
    if not ws:
        return True
    return bool(re.search(r"(?<![\w'])(?:" + "|".join(re.escape(w) for w in ws) + r")(?:s|es)?(?![\w'])", q, re.I))


def 正規化(q):
    """→ (新題, [用到的訂正說明])。已驗收（或試驗中）的詞層訂正：左邊說法換成右邊英文說法。"""
    用 = []
    # v2 衝突：同一個說法有好幾條生效規則（不同來源給的答案不同）→ 試驗中的優先，否則挑帳上 對−錯 最高的（同分取最早的）
    試 = set(x for x in os.environ.get("訂正候選試", "").split(",") if x)
    組 = {}
    for d in _生效():
        if 在範圍(d, q):          # v3：帶範圍的規則只在範圍內生效
            組.setdefault(d["左"], []).append(d)
    選 = []
    for _左, ds in 組.items():
        t = [d for d in ds if d.get("id") in 試]
        選.append(t[0] if t else max(ds, key=lambda d: ((d.get("帳") or {}).get("對", 0) - (d.get("帳") or {}).get("錯", 0),
                                                        -ds.index(d))))
    # 12-04 電腦Codex 收據（dispatch-12065）修兩個設計問題：
    #   ① 範圍綁在被描述的名詞上：「Nora is available to count the 32 seats」available 描述 Nora（人）→ 不改；
    #      主詞是人（be 動詞後的形容詞／分詞、或修飾人）一律不改；帶範圍的規則要它描述的名詞是範圍詞才改
    #   ② 禁止連鎖：所有規則在「原句」上一次找位置，每個位置只套一條（長的先、前面的先），套過的字不再被別條改
    候 = []
    for d in 選:
        分詞 = 分詞規則(d)
        問 = 問句規則(d)
        for m in _左式(d["左"]).finditer(q):
            if 問 and _句尾(q, m.end()) != "?":    # 疑問詞規則只換問句
                continue
            關係, 對象, 是人 = 描述對象(q, m.start(), m.end())
            if 關係 in ("謂語", "定語") and 是人:
                continue
            if 分詞 and 人主動(q, m.start()):     # #385 動詞位置：狀態規則（N X are booked）不換人主動句（Carlos booked N）
                continue
            if 分詞 and 被動帶受詞(q, m.end()):   # 讀英文四二：狀態規則不換「被動＋受詞／去向」（was assigned 10 volunteers｜were assigned to the station）
                continue
            if d.get("範圍詞") and not (對象 and _是範圍詞(對象, d["範圍詞"])):
                continue
            候.append((m.start(), m.end(), d))
    候.sort(key=lambda x: (-(x[1] - x[0]), x[0]))
    取, 佔 = [], []
    for a, b, d in 候:
        if all(b <= x or a >= y for x, y in 佔):
            取.append((a, b, d))
            佔.append((a, b))
    for a, b, d in sorted(取, key=lambda x: -x[0]):
        s, 右 = q[a:b], d["右英"]
        q = q[:a] + (右[:1].upper() + 右[1:] if s[:1].isupper() else 右) + q[b:]
    for d in {id(d): d for _a, _b, d in 取}.values():
        用.append(f"{d['左']}→{d['右英']} #{d['id']} v{d.get('版本', 1)}")
    return q, 用


_be = {"is", "are", "was", "were", "be", "been", "being", "remain", "remains", "remained", "stay", "stays", "stayed", "seem", "seems", "get", "got"}
_副 = {"still", "now", "currently", "already", "not", "all", "also", "only", "just", "then", "left", "really", "fully"}
_功能 = {"a", "an", "the", "of", "to", "for", "on", "in", "at", "by", "with", "and", "or", "but", "this", "that", "these", "those",
       "there", "here", "how", "many", "much", "what", "which", "some", "any", "each", "every", "his", "her", "their", "its", "my",
       "our", "your", "if", "when", "after", "before", "than", "from", "into", "out", "up", "off", "more", "less", "so", "as"}
_代 = {"he", "she", "they", "i", "we", "you", "him", "her", "them", "us", "me", "everyone", "someone", "nobody", "anyone"}
_人名詞 = {"man", "woman", "men", "women", "boy", "girl", "boys", "girls", "kid", "kids", "child", "children", "teacher", "teachers",
        "student", "students", "friend", "friends", "mom", "dad", "mother", "father", "brother", "sister", "person", "people",
        "worker", "workers", "player", "players", "staff", "guest", "guests", "family", "baby", "doctor", "nurse", "coach"}


def _是範圍詞(w, 範圍詞):
    w = w.lower()
    return any(w in (x, x + "s", x + "es") or (w.endswith("ies") and x.endswith("y") and w[:-3] == x[:-1]) for x in 範圍詞)


def _是人(w, 句首):
    lw = w.lower()
    if lw in _代 or lw in _人名詞:
        return True
    return w[:1].isupper() and lw not in _功能 and not 句首 and lw not in _be     # 句中大寫＝人名（句首大寫另看）


def 描述對象(q, a, b):
    """左邊說法 q[a:b] 描述的是誰 → (關係, 對象詞, 是人)。關係：謂語（X is/are __）／定語（__ X）／後置（X __）／不明。只看同一句。"""
    頭 = max(q.rfind(".", 0, a), q.rfind("?", 0, a), q.rfind("!", 0, a)) + 1
    尾候 = [i for i in (q.find(".", b), q.find("?", b), q.find("!", b)) if i >= 0]
    前 = re.findall(r"[A-Za-z][A-Za-z'\-]*|\d[\d,.]*", q[頭:a])
    後 = re.findall(r"[A-Za-z][A-Za-z'\-]*|\d[\d,.]*", q[b:min(尾候) if 尾候 else len(q)])
    i = len(前) - 1
    while i >= 0 and 前[i].lower() in _副:
        i -= 1
    if i >= 0 and 前[i].lower() in _be:                     # X is/are (still) __
        j = i - 1
        while j >= 0 and (前[j].lower() in _副 or 前[j].lower() in ("not",)):
            j -= 1
        if j >= 0 and "--不要訂正位置收窄" not in sys.argv:   # X 十六（Codex 12140）：The driver of the bus is __ → 描述 driver 不是 bus；數量詞（most of the seats）照舊看 of 後面
            k = j - 1 if j >= 1 and 前[j - 1].lower() in _限定 else j
            if k >= 2 and 前[k - 1].lower() == "of" and 前[k - 2].lower() not in _量詞 and not 前[k - 2][:1].isdigit():
                j = k - 2
        if j >= 0:
            w = 前[j]
            return "謂語", w, _是人(w, 句首=(j == 0)) or (j == 0 and w[:1].isupper() and w.lower() not in _功能 and not w.lower().endswith("s"))
        return "不明", None, False
    if 後 and re.fullmatch(r"[a-z][a-z'\-]*", 後[0]) and 後[0] not in _功能 and 後[0] not in _be:   # __ seats（定語）
        return "定語", 後[0], 後[0].lower() in _人名詞
    if i >= 0 and re.fullmatch(r"[A-Za-z][a-z'\-]*", 前[i]) and 前[i].lower() not in _功能:          # 32 seats __（後置；也可能是動詞的主詞）
        return "後置", 前[i], False
    return "不明", None, False


_限定 = {"the", "a", "an", "his", "her", "their", "its", "my", "our", "your", "this", "that", "these", "those"}
_量詞 = {"most", "some", "all", "none", "half", "many", "few", "rest", "each", "any", "both", "majority", "number", "percent", "part",
       "lots", "quarter", "third", "fifth", "several", "remainder", "one", "two", "three", "four", "five", "ten", "dozen", "dozens",
       "hundreds", "thousands", "much", "more", "less", "fraction", "total", "set", "group", "row", "rows", "block", "batch"}


def 問句規則(d):
    """X 十六（Codex 12140 how any）：左邊以疑問詞開頭、來源題裡它在問句（以 ? 收尾）→ 只換問句裡的；
    Explain how any two bags…／Mia showed how any 3 teams…（陳述句）不換。"""
    if "--不要訂正位置收窄" in sys.argv:
        return False
    左 = d.get("左", "")
    if not re.match(r"(?i)(how|what|which|who|when|where|why)\b", 左):
        return False
    src = d.get("來源題") or ""
    m = _左式(左).search(src)
    return bool(m) and _句尾(src, m.end()) == "?"


def _句尾(q, b):
    尾候 = [i for i in (q.find(".", b), q.find("?", b), q.find("!", b)) if i >= 0]
    return q[min(尾候)] if 尾候 else ""


_助 = {"has", "have", "had", "will", "would", "did", "does", "do", "can", "could", "should", "must", "may", "might", "just"}


def 人主動(q, a):
    """12-04 X 第十六任（#385 動詞位置）：q[a:] 這個詞前面緊接的是「人」主詞、中間沒有 be 動詞 → 主動語態（Carlos booked 60 places）。
    句首大寫詞（Carlos、Tom）也算人；有 be（are/were booked）就不是。"""
    頭 = max(q.rfind(".", 0, a), q.rfind("?", 0, a), q.rfind("!", 0, a)) + 1
    前 = re.findall(r"[A-Za-z][A-Za-z'\-]*|\d[\d,.]*", q[頭:a])
    i = len(前) - 1
    while i >= 0 and (前[i].lower() in _副 or 前[i].lower() in _助):
        i -= 1
    if i < 0 or 前[i].lower() in _be:
        return False
    w = 前[i]
    return _是人(w, 句首=(i == 0)) or (i == 0 and w[:1].isupper() and w.lower() not in _功能 and w.lower() not in _be)


def 被動帶受詞(q, b):
    """讀英文四二（自學檢 12-05 02:40 NIM 卡 變形-讀英文三一-分組補-1#2 對→拒，元凶 #5d98fe9a52 assigned→occupied）：
    狀態規則學自「42 desks are assigned.」（分詞收句、沒有受詞）；同一個分詞後面緊接數量（The first station was assigned 10 volunteers）
    或 to＋去向（were assigned to the last station）＝被動的「分派」事件，不是「被占用」狀態 → 不換。--不要訂正被動受詞 關。"""
    if "--不要訂正被動受詞" in sys.argv:
        return False
    return bool(re.match(r"\s+(?:\d|to\b)", q[b:]))


_分詞快取 = {}


def 分詞規則(d):
    """規則的左邊在它的來源題裡是 be 後的形容詞／分詞（28 rooms are booked）→ 這條是「狀態」規則；
    同一個字當主動動詞用（P booked N）就不是它要換的意思。來源題找不到左邊 → 不算。"""
    if "--不要訂正動詞位置" in sys.argv:      # 兩臂量測的關法（臂1＝舊行為）
        return False
    鍵 = (d.get("id"), d.get("版本"), d.get("左"))
    if 鍵 not in _分詞快取:
        src = d.get("來源題") or ""
        m = _左式(d.get("左", "")).search(src) if d.get("左") else None
        _分詞快取[鍵] = bool(m) and 描述對象(src, m.start(), m.end())[0] == "謂語"
    return _分詞快取[鍵]


def 記帳(用, 判):
    """用＝正規化回的說明列（含 #id）；判＝對／錯／拒。累計到各規則的「帳」（解題入口有答案的題即時記）。"""
    ids = {m.group(1): int(m.group(2)) for s in 用 for m in [re.search(r"#(\w+) v(\d+)", s)] if m}
    if not ids:
        return
    列 = 讀候選()
    for d in 列:
        if d.get("id") in ids and ids[d["id"]] == d.get("版本", 1):     # 只記到當時用的那一版
            帳 = d.setdefault("帳", {"用到": 0, "對": 0, "錯": 0, "拒": 0})
            帳["用到"] += 1
            帳[判] = 帳.get(判, 0) + 1
            if 判 == "錯":
                d.setdefault("錯例", []).append(f"{time.strftime('%m-%d %H:%M')} v{d.get('版本', 1)}")
                d["錯例"] = d["錯例"][-10:]
            # v3 自動降級：錯次 ≥ 訂正降級錯次 且 錯多於對 → 退回候選、版本 +1、事件流記原因
            if d.get("狀態") == "自學" and 帳.get("錯", 0) >= _參數("訂正降級錯次", 3) and 帳.get("錯", 0) > 帳.get("對", 0):
                因 = f"錯 {帳['錯']} 次 ≥ 訂正降級錯次 {_參數('訂正降級錯次', 3)}，且錯多於對（對 {帳.get('對', 0)}）"
                d.setdefault("歷史", []).append({k: d.get(k) for k in ("版本", "右", "右英", "範圍詞", "日期", "來源", "帳", "章")})
                d.update(狀態="候選", 版本=d.get("版本", 1) + 1, 降級因=因, 帳={"用到": 0, "對": 0, "錯": 0, "拒": 0})
                _記事件(來源="降級", 來源類=_來源類(d.get("來源", "使用者")), 層="詞", 左=d["左"], 右=d.get("右"), 結果="降級", 題="", 因=因,
                      id=d["id"])
    寫候選(列)


def _參數(名, 預):
    try:
        sys.path.insert(0, r"H:\Agent共用\專案\團隊系統")
        import 團隊參數
        v = 團隊參數.get(名, 預)
        return 預 if v is None else v
    except Exception:
        return 預


# ───────── 解析訂正行 ─────────
def 解析(行):
    """「訂正: 左 = 右」→ dict；不是訂正行回 None。"""
    m = re.match(r"^\s*訂正\s*[:：]\s*(.+?)\s*[=＝]\s*(.+?)\s*$", 行)
    if not m:
        return None
    左, 右 = m.group(1), m.group(2)
    範 = None
    m3 = re.match(r"^(.*?)\s*[@＠]\s*(.+)$", 右)        # v3：「訂正: available = 剩下 @容量題」＝帶適用範圍
    if m3:
        右, 範 = m3.group(1), m3.group(2)
    m2 = re.match(r"^第\s*(\d+)\s*句$", 左)
    if m2:
        return {"層": "句", "句號": int(m2.group(1)), "左": 左, "右": 右, "範圍": 範}
    return {"層": "詞", "左": 左.lower(), "右": 右, "範圍": 範}


def _碼表項():
    try:
        d = json.load(open(詞碼檔, encoding="utf-8"))
    except Exception:
        return []
    out = []
    for 區, v in d.items():
        if 區.startswith("_") or not isinstance(v, dict):
            continue
        for k, 項 in v.items():
            if isinstance(項, dict) and not k.startswith("_"):
                out.append((區, k, 項))
    return out


def 找右英(右):
    """右邊 → (英文代表說法, 碼說明, 問題)。右邊是英文就直接用；中文查 別名、再查 高層詞碼.json「名」。"""
    if re.fullmatch(r"[A-Za-z][A-Za-z' \-]*", 右):
        return 右.lower(), "", None
    if 右 in 別名:
        碼 = [f"{k}{項.get('名')}" for 區, k, 項 in _碼表項() if 項.get("名") == 右]
        return 別名[右], ("（碼 " + "／".join(碼) + "）") if 碼 else "", None
    候 = []
    for 區, k, 項 in _碼表項():
        名 = str(項.get("名", ""))
        if 名 == 右 or 名.split("·")[-1] == 右:
            代 = next((w for w in list(項.get("詞", [])) + list(項.get("說法", [])) if re.fullmatch(r"[a-z' ]+", w)), None)
            if 代:
                候.append((代, f"{k}{名}"))
    if len({c[0] for c in 候}) == 1:
        return 候[0][0], f"（碼 {候[0][1]}）", None
    if 候:
        return None, "", f"「{右}」對到好幾個詞碼（{'、'.join(c[1] for c in 候)}），請改寫成英文說法，例：訂正: X = {候[0][0]}"
    return None, "", f"「{右}」我查不到對應的概念，請改寫成我已經會的英文說法（例：訂正: booked = occupied）"


# ───────── 換數字：用「答案＝題中數字的哪個算式」反推標答 ─────────
_數式 = re.compile(r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?(?![\w.])")


def _數們(q):
    return [(m.start(), m.end(), Fraction(m.group(0).replace(",", ""))) for m in _數式.finditer(q)]


def _算式們(值們, 目標, 上限=4):
    """題中數字（各用至多一次）＋ − × ÷ 組出 目標 的所有算式（以函式回傳，給新數字用）。"""
    n = len(值們)
    found = []
    def 組(idx):
        if len(idx) == 1:
            i = idx[0]
            yield (lambda v, i=i: v[i]), f"n{i}"
            return
        for k in range(1, len(idx)):
            for 左 in itertools.combinations(idx, k):
                右 = tuple(x for x in idx if x not in 左)
                for fl, sl in 組(左):
                    for fr, sr in 組(右):
                        yield (lambda v, a=fl, b=fr: a(v) + b(v)), f"({sl}+{sr})"
                        yield (lambda v, a=fl, b=fr: a(v) - b(v)), f"({sl}-{sr})"
                        yield (lambda v, a=fl, b=fr: a(v) * b(v)), f"({sl}*{sr})"
                        yield (lambda v, a=fl, b=fr: a(v) / b(v) if b(v) != 0 else None), f"({sl}/{sr})"
    for r in range(1, min(n, 上限) + 1):
        for idx in itertools.combinations(range(n), r):
            if len(found) > 200:
                return found
            for f, s in 組(idx):
                try:
                    if f(值們) == 目標:
                        found.append((f, s))
                except (TypeError, ZeroDivisionError):
                    pass
    return found


def 換數字(q, 答, 次=2, 種=0):
    """→ [(新題, 新標答)]；算式不唯一（新數字下各算式答案不同）就換一組數字再試，試不出來回空。"""
    try:
        目標 = Fraction(str(答).replace(",", ""))
    except Exception:
        return [], "沒有可用的答案"
    數 = _數們(q)
    if not 數 or len(數) > 6:
        return [], "題中數字太多或沒有數字"
    值 = [x[2] for x in 數]
    式 = _算式們(值, 目標)
    if not 式:
        return [], "反推不出算式（可能用到 half／twice 這類文字數）"
    rnd = random.Random(種 or int(hashlib.md5(q.encode()).hexdigest()[:8], 16))
    out = []
    for _ in range(60):
        新 = []
        for v in 值:
            if v.denominator != 1:
                新.append(v); continue
            iv = int(v)
            if iv <= 2:
                新.append(v); continue          # 1、2 多半是結構數（兩人、一半），不換
            lo, hi = max(2, int(iv * 0.6)), max(3, int(iv * 1.4))
            新.append(Fraction(rnd.randint(lo, hi)))
        if 新 == 值:
            continue
        答們 = set()
        for f, _s in 式:
            try:
                a = f(新)
            except (TypeError, ZeroDivisionError):
                a = None
            答們.add(a)
        if len(答們) != 1:
            continue
        a = 答們.pop()
        if a is None or a <= 0 or a.denominator != 1:
            continue
        t = q
        for (s, e, _), v in sorted(zip(數, 新), key=lambda x: -x[0][0]):
            t = t[:s] + str(v) + t[e:]
        if all(t != o[0] for o in out):
            out.append((t, str(a)))
        if len(out) >= 次:
            break
    return out, ("" if len(out) >= 次 else f"只做出 {len(out)} 題（算式 {len(式)} 種，數字換了答案就分歧）")


_人名 = ["Mia", "Leo", "Nora", "Omar", "Ivy", "Ravi", "Zoe", "Hugo"]
_物換 = {"spaces": "spots", "markers": "crayons", "pies": "tarts", "cookies": "candies", "apples": "pears", "cards": "stickers",
       "books": "magazines", "toys": "puzzles", "pencils": "pens", "seats": "chairs", "cupcakes": "muffins", "stamps": "coins",
       "marbles": "beads", "oranges": "lemons", "eggs": "rolls", "shells": "stones", "seashells": "pebbles", "balloons": "kites"}


def 換人物(q):
    """→ (新題, 說明) 或 (None, 原因)：換人名（題中大寫開頭非句首的名字）或換物品名詞，答案不變。"""
    名們 = [m.group(0) for m in re.finditer(r"(?<=[a-z,] )[A-Z][a-z]+", q)]
    名們 = [n for n in dict.fromkeys(名們) if n not in ("I",)]
    if 名們:
        舊 = 名們[0]
        新 = next(n for n in _人名 if n not in q)
        return re.sub(rf"\b{舊}\b", 新, q), f"人名 {舊}→{新}"
    for 舊, 新 in _物換.items():
        if re.search(rf"\b{舊}\b", q):
            單舊, 單新 = 舊[:-1], 新[:-1]
            t = re.sub(rf"\b{舊}\b", 新, q)
            t = re.sub(rf"\b{單舊}\b", 單新, t)
            return t, f"物品 {舊}→{新}"
    return None, "題中找不到可換的人名或物品"


# ───────── 驗收 ─────────
def _答對(r, 答):
    try:
        return r.get("欄") == "主" and r.get("答") is not None and Fraction(str(r["答"])) == Fraction(str(答).replace(",", ""))
    except Exception:
        return False


def _試解(q, cid=None):
    """cid 有給＝小測試：讓這條候選（或候選版）暫時生效。"""
    import 引擎
    舊 = os.environ.get("訂正候選試")
    if cid:
        os.environ["訂正候選試"] = cid
    try:
        return 引擎.解(q)
    except Exception as e:
        return {"答": None, "欄": "拒", "拒因": f"例外 {type(e).__name__}"}
    finally:
        if cid:
            if 舊 is None:
                os.environ.pop("訂正候選試", None)
            else:
                os.environ["訂正候選試"] = 舊


# ───────── 放到對的位置（使用者 10:09「程式吃了訂正之後嘗試把規則放到對的位置」）─────────
_單位詞 = re.compile(r"\b(?:dozens?|pairs?|score|fortnights?|decades?|centur(?:y|ies)|hours?|minutes?|seconds?|days?|weeks?|months?|years?|"
                  r"feet|foot|inch(?:es)?|yards?|miles?|meters?|cm|km|kg|grams?|pounds?|ounces?|liters?|gallons?|quarts?|pints?|cups?|cents?|dollars?)\b")
_族檔 = None


def 找位置(左, 右英, 題文):
    """→ (位置, 理由)。依據：右邊說法在系統哪一層登記過＋左邊在原句的角色。
    數量／單位 → 換算表；右邊是某個詞碼的說法 → 那個詞碼；右邊只在某族的說法清單裡 → 那一族；都沒有 → 自學區。"""
    global _族檔
    句 = next((s for s in re.split(r"(?<=[.?!])\s+", 題文) if _左式(左).search(s)), 題文)
    m = re.search(r"(\d[\d,.]*)\s+" + re.escape(左.split()[0]), 句, re.I)
    角 = "數字後面的名詞" if m else ("be 動詞後的形容詞／分詞" if re.search(r"\b(?:is|are|was|were|be|been)\s+" + re.escape(左.split()[0]), 句, re.I)
                                 else ("片語" if " " in 左 else "單字"))
    if re.search(r"\d", 右英) or _單位詞.search(右英):
        return "換算表（數量／單位）", f"右邊「{右英}」是數量或單位；左邊在原句是{角}"
    for 區, k, 項 in _碼表項():
        for w in list(項.get("詞", [])) + list(項.get("說法", [])):
            try:
                if w == 右英 or re.fullmatch(w, 右英):
                    return f"詞碼 {k}{項.get('名')}（{區}區）的說法", f"右邊「{右英}」是詞碼 {k}{項.get('名')} 登記的說法；左邊在原句是{角} → 同義詞"
            except re.error:
                continue
    if _族檔 is None:
        _族檔 = {}
        for p in MOD.glob("英文樣板_*.py"):
            try:
                _族檔[p.stem] = p.read_text(encoding="utf-8")
            except Exception:
                pass
    for 名, 文 in _族檔.items():
        for mm in re.finditer(r"^(\w+)\s*=\s*r[\"'](.*" + r"\b" + re.escape(右英) + r"\b.*)[\"']", 文, re.M):
            return f"族 {名} 的說法清單 {mm.group(1)}", f"右邊「{右英}」在 {名}.{mm.group(1)} 這組說法裡；左邊在原句是{角} → 句型族的同義說法"
    return "自學區（還沒有對應的詞碼或族）", f"右邊「{右英}」在詞碼表和族說法裡都查不到；左邊在原句是{角}"


# ───────── 模型提案預濾（主 agent 12-04：第二輪 36 條只上線 2 條、上限被低品質提案吃光 → 送小測試前先擋，不算上限）─────────
_冠詞 = re.compile(r"\b(?:a|an|the)\b\s*", re.I)


def _表面(s):
    s = _冠詞.sub("", s.lower()).strip()
    return " ".join(re.sub(r"(?:es|s)$", "", w) for w in s.split())


def 預濾(左, 右英, 題文):
    """→ 擋下的原因（字串）或 None。不呼叫小測試、不算每小時上限。"""
    n = len(左.split())
    if n < 1 or n > 5:
        return f"左邊 {n} 個詞（限 1～5 個詞，不能是整句）"
    if _表面(左) == _表面(右英):
        return "左右只差冠詞／單複數／大小寫"
    if re.search(r"\d", 右英) and not re.search(r"\d", 左):
        return None if re.fullmatch(r"(?:a |one )?(?:dozen|pair|score|couple)s?|half|twice|double|triple", 左) else "右邊是數字、左邊不是數量詞"
    位置, _因 = 找位置(左, 右英, 題文)
    if 位置.startswith("自學區"):
        return f"右邊「{右英}」不在詞碼表或族說法裡（只收系統已經會的說法）"
    if not 找位置(左, 左, 題文)[0].startswith("自學區"):
        return f"左邊「{左}」本來就是已知說法（卡住不是因為這個詞）"
    return None


_常用碼 = ("101", "121", "112", "113", "156", "201", "202", "203", "204", "205", "206", "207", "208", "163", "165", "431", "404")


def _已知清單(上限=40):
    """最常用的已知說法，按詞碼分組（給模型老師挑）。"""
    行, 數 = [], 0
    for _區, k, 項 in _碼表項():
        if k not in _常用碼:
            continue
        ws = [w for w in list(項.get("詞", [])) + list(項.get("說法", [])) if re.fullmatch(r"[a-z' ]+", w)][:4]
        if ws and 數 < 上限:
            行.append(f"[{項.get('名')}] " + ", ".join(ws))
            數 += len(ws)
    try:
        文 = (MOD / "英文樣板_使用者規則一.py").read_text(encoding="utf-8")
        for 名, 標 in (("_用詞", "已用"), ("_空詞", "剩下（空位）")):
            m = re.search(rf"^{名}\s*=\s*r\"\(\?:(.*?)\)\"", 文, re.M)
            if m:
                行.append(f"[{標}] " + ", ".join(m.group(1).split("|")[:6]))
    except OSError:
        pass
    return "\n".join(行)


# ───────── 小測試（使用者 10:09「程式也可以給他個功能，自己跑一下小測試，通過再上線他的規則」）─────────
def _卡們():
    out = []
    for p in (MOD / "分層" / "變形卡").glob("*.jsonl"):
        for l in open(p, encoding="utf-8"):
            try:
                d = json.loads(l)
            except Exception:
                continue
            if d.get("題") and d.get("期望") not in (None, ""):
                out.append((p.stem, d.get("題號", ""), d["題"], str(d["期望"])))
    return out


def 小測(cid, 題文, 答, 左, 右英, 秒上限=55, 容錯=0, 範圍詞=None):
    """原題＋換數字 2＋換人物 1＋卡片（含右邊說法的卡改成左邊說法 ≤15 張、本來就含左邊說法的卡 ≤5 張），一分鐘內。
    v3：容錯＝最多容許幾張卡片／變形沒過（原題沒過一律不過）；範圍詞＝規則只在範圍內生效，「右→左」換字卡只挑範圍內的。
    → (過?, 明細行, 沒過列)"""
    t0 = time.time()
    項 = []
    if 答 is not None:
        項.append(("原題", 題文, str(答)))
        變, _因 = 換數字(題文, 答)
        項 += [("換數字", t, a) for t, a in 變]
        人, 人因 = 換人物(題文)
        if 人:
            項.append((人因, 人, str(答)))
    右式, 左式 = _左式(右英), _左式(左)
    卡 = _卡們()
    分詞 = 分詞規則({"id": cid, "左": 左, "來源題": 題文})
    問 = 問句規則({"左": 左, "來源題": 題文})
    def _換位(q):
        """卡片裡的右邊說法換成左邊：只換「規則會生效」的位置（帶範圍＝描述範圍名詞；不描述人），否則換了也不會改回來、白白算錯。"""
        位 = []
        for m in 右式.finditer(q):
            if 問 and _句尾(q, m.end()) != "?":
                continue
            關係, 對象, 是人 = 描述對象(q, m.start(), m.end())
            if 關係 in ("謂語", "定語") and 是人:
                continue
            if 分詞 and 人主動(q, m.start()):
                continue
            if 範圍詞 and not (對象 and _是範圍詞(對象, 範圍詞)):
                continue
            位.append((m.start(), m.end()))
        for a, b in reversed(位):
            q = q[:a] + 左 + q[b:]
        return q if 位 else None
    # 12-04 主 agent（A1 五十一：吃 8 條只上 1 條，小測抽到基線本來就錯的卡）→ 卡片改「跟基線比」：
    #   同一張卡跑兩次（基線＝原卡、不加這條；試＝換字後、加這條），只有 原本對→變錯／原本有答→新拒／原本拒→新錯 算這條的錯
    換 = [(f"卡 {s}:{i}（{右英}→{左}）", t, g, q) for s, i, q, g in 卡
         if 右式.search(q) and not 左式.search(q) and (t := _換位(q))]
    原 = [(f"卡 {s}:{i}（本來就含 {左}）", q, g, q) for s, i, q, g in 卡 if 左式.search(q)]
    random.Random(cid).shuffle(換)
    項 = [(n, q, g, None) for n, q, g in 項] + 換[:15] + 原[:5]
    過, 沒, 跑, 基錯 = 0, [], 0, 0

    def _判(r, g):
        有答 = r.get("欄") == "主" and r.get("答") is not None
        if g in ("拒", "拒答", "refuse"):
            return "對" if not 有答 else "錯"
        return "拒" if not 有答 else ("對" if _答對(r, g) else "錯")
    for 名, q, g, 基q in 項:
        if time.time() - t0 > 秒上限:
            break
        j1 = _判(_試解(q, cid), g)
        跑 += 1
        if 基q is None:                      # 原題／變形：照舊要答對
            ok = j1 == "對"
        else:
            if 基q not in _基線快:
                _基線快[基q] = _判(_試解(基q), g)
            j0 = _基線快[基q]
            ok = not ((j0 == "對" and j1 != "對") or (j0 == "錯" and j1 == "拒") or (j0 == "拒" and j1 == "錯"))
            if ok and j0 != "對":
                基錯 += 1                      # 基線本來就錯／拒、加了也沒變壞：不算這條的錯
        if ok:
            過 += 1
        else:
            沒.append(f"{名}：應 {g}，基線 {_基線快.get(基q, '—') if 基q else '—'}→加規則 {j1}｜{q[:100]}")
    卡數 = sum(1 for n, *_ in 項[:跑] if n.startswith("卡"))
    # 12-04 主 agent：每條詞層規則上線前固定擋一次「主詞是人」反例＋#385 回歸卡（改寫層檢查，不跑引擎；沒過一律不上線）
    硬 = []
    for 反 in (f"Nora is {左} to help with the 30 seats on the bus.", f"They are {左} after school, and the gym has 40 chairs.",
              f"The {左} girl has 12 cards."):
        舊試 = os.environ.get("訂正候選試")
        os.environ["訂正候選試"] = cid
        try:
            _q2, 用 = 正規化(反)
        finally:
            if 舊試 is None:
                os.environ.pop("訂正候選試", None)
            else:
                os.environ["訂正候選試"] = 舊試
        if any(f"#{cid} " in u for u in 用):
            硬.append(f"主詞是人反例被改了：{反} → {_q2}")
    硬 += 回歸(cid)
    沒 = 硬 + 沒
    原題沒過 = any(x.startswith("原題") for x in 沒) or bool(硬)
    行 = (f"小測試 {過}/{跑} 過（原題＋變形 {跑 - 卡數}、卡片 {卡數}，跟基線比；基線本來就錯沒算 {基錯} 張；容錯 {容錯}" + (f"；範圍 {'、'.join(範圍詞[:6])}{'…' if len(範圍詞) > 6 else ''}" if 範圍詞 else "")
         + f"；{time.time() - t0:.0f} 秒" + ("，超過一分鐘沒跑完的略過" if 跑 < len(項) else "") + "）")
    return (跑 > 0 and not 原題沒過 and len(沒) <= 容錯), 行, 沒


_基線快 = {}      # 原卡（不加新規則）的判定，同一程序內共用（批次重測省一半）

回歸卡檔 = MOD / "英文階梯" / "訂正回歸卡.jsonl"


def 回歸(試id=None):
    """#385 回歸卡（改寫層）：原句經 正規化 要等於 期望；要用的規則要用到、不准用的不能用到。
    卡上提到的規則都要是生效中（自學，或正在試的 試id）才檢查，停用的跳過。→ 沒過的說明列。"""
    try:
        卡 = [json.loads(l) for l in open(回歸卡檔, encoding="utf-8") if l.strip()]
    except OSError:
        return []
    活 = {d["id"] for d in 讀候選() if d.get("狀態") == "自學"} | ({試id} if 試id else set())
    舊試 = os.environ.get("訂正候選試")
    if 試id:
        os.environ["訂正候選試"] = 試id
    out = []
    try:
        for c in 卡:
            提 = set(c.get("要用", [])) | set(c.get("不准用", []))
            if not 提 <= 活:
                continue
            q2, 用 = 正規化(c["原句"])
            ids = {m.group(1) for u in 用 for m in [re.search(r"#(\w+) v", u)] if m}
            if q2 != c["期望"] or not set(c.get("要用", [])) <= ids or ids & set(c.get("不准用", [])):
                out.append(f"回歸卡「{c['名']}」：{c['原句']} → {q2}（期望 {c['期望']}；用到 {sorted(ids)}）")
    finally:
        if 試id:
            if 舊試 is None:
                os.environ.pop("訂正候選試", None)
            else:
                os.environ["訂正候選試"] = 舊試
    return out


def 池兩臂(cid, 左, 排程=True):
    """外池＋開發半（逐題）＋驗收半（只計數），只跑含左邊說法的題。臂0＝關掉這一條（訂正候選關=id）、臂1＝現況。"""
    sys.path.insert(0, str(MOD / "英文階梯"))
    import 外池
    p = _左式(左)
    題 = [("外池", pid, q, g) for _s, pid, q, g in 外池.外池題() if p.search(q)]
    題 += [(h + "半", 號, q, g) for h, _名, 號, q, g in 外池.切半題() if p.search(q)]
    if not 題:
        return {"題數": 0}, []
    if 排程:
        try:
            sys.path.insert(0, r"H:\Agent共用\專案\團隊系統")
            from 排程守門 import 守門
            守門("訂正吸收器", f"自學規則 {cid}（{左}）外池兩臂 {len(題)} 題", mb=700, 分=max(2, len(題) // 40), 優先="中", 最多等分=20, argv=[])
        except SystemExit:
            return {"題數": len(題), "排程": "排不到"}, []
        except Exception:
            pass
    a0 = 外池._跑([(q, g) for _, _, q, g in 題], (f"訂正候選關={cid}",))
    a1 = 外池._跑([(q, g) for _, _, q, g in 題], ())
    移, 例, 計 = {}, [], {"對": 0, "錯": 0, "拒": 0}
    for (尺, pid, q, g), (j0, r0), (j1, r1) in zip(題, a0, a1):
        k1 = j1 if j1 in ("對", "拒") else "錯"
        計[k1] += 1
        if j0 != j1:
            k = f"{j0}→{j1}"
            移[k] = 移.get(k, 0) + 1
            if 尺 != "驗收半" and len(例) < 3 and j1 in ("錯", "拒") and j0 in ("對", "拒"):
                例.append(f"[{k}] {pid}：{q[:140]}（標 {g}，自學後 {r1.get('value')}）")
    return {"題數": len(題), "移": 移, "計": 計}, 例


事件檔 = MOD / "英文階梯" / "訂正事件.jsonl"
if os.environ.get("訂正候選檔"):   # 量測快照模式（X 第十三任）：事件也寫快照旁邊的暫存檔，不碰正式事件流
    事件檔 = Path(os.environ.get("訂正事件檔") or (str(CAND) + ".事件.jsonl"))


def _記事件(**k):
    """長期帳的事件流（報表用）：每次提出的結果（上線／改版／衝突上線／沒過／已會／待線長…）一行。"""
    try:
        with open(事件檔, "a", encoding="utf-8") as f:
            f.write(json.dumps(dict(時間=time.strftime("%Y-%m-%d %H:%M:%S"), **k), ensure_ascii=False) + "\n")
    except OSError:
        pass


def _來源類(來源):
    return "模型" if str(來源).startswith("模型") else ("線長" if str(來源).startswith("線長") else str(來源))


_結果頭 = (("📘", "上線"), ("🔁", "改版"), ("⚔", "衝突上線"), ("🧪", "沒過"), ("✅", "已會"), ("❓", "問"), ("📝", "待線長"),
         ("↩", "章退回"), ("🔖", "已蓋章待測"), ("⏳", "待驗"))


def 學(題文, 答, 訂正, 排程=True, 來源="使用者", 依據=None):
    """一條訂正 → 先小測試，過了才上線（標籤 自學／自學-模型，帶來源）。所有來源（使用者／線長／模型老師／句層推）都走這裡。
    同一來源再訂正同一說法＝改那一條、版本 +1；不同來源給不同答案＝兩條都留、標「衝突」，之後看帳（對−錯）決定用哪條。"""
    if 訂正.get("層") == "句":
        行 = _句層(題文, 答, 訂正, 排程, 來源)
    else:
        行 = _學(題文, 答, 訂正, 排程, 來源, 依據)
    結 = next((k for 頭, k in _結果頭 if 行 and 行[0].startswith(頭)), "其他")
    _記事件(來源=來源, 來源類=_來源類(來源), 層=訂正.get("層"), 左=訂正.get("左"), 右=訂正.get("右"), 結果=結, 題=題文[:200])
    return 行


def _學(題文, 答, 訂正, 排程=True, 來源="使用者", 依據=None):
    列 = 讀候選()
    日 = time.strftime("%Y-%m-%d %H:%M")
    左 = 訂正["左"]
    右英, 碼說, 問 = 找右英(訂正["右"])
    if 問:
        return [f"❓ {問}"]
    if 左 == 右英:
        return [f"✅「{左}」我本來就會（＝{訂正['右']}），不用學"]
    類 = _來源類(來源)
    同左 = [x for x in 列 if x.get("層") == "詞" and x.get("左") == 左]
    if any(x.get("右英") == 右英 and x.get("狀態") == "自學" for x in 同左):
        x = next(x for x in 同左 if x.get("右英") == 右英 and x.get("狀態") == "自學")
        return [f"✅ 自學規則「{左} → {右英}」（#{x['id']} v{x.get('版本', 1)}，來源 {x.get('來源', '使用者')}）之前已經學過，這次直接用"]
    舊 = next((x for x in 同左 if _來源類(x.get("來源", "使用者")) == 類), None)       # 同一來源：改版
    對手 = [x for x in 同左 if x is not 舊 and x.get("狀態") == "自學" and x.get("右英") != 右英]   # 別的來源、答案不同：衝突
    if 舊:
        cid = 舊["id"]
    elif 同左:
        cid = hashlib.md5(f"{左}|{類}".encode()).hexdigest()[:10]
    else:
        cid = hashlib.md5(左.encode()).hexdigest()[:10]          # 第一條：規則鍵＝左邊說法（v1 相容）
    標籤 = "自學-模型" if 類 == "模型" else "自學"
    位置, 理由 = 找位置(左, 右英, 題文)
    版 = (舊.get("版本", 1) + 1) if 舊 else 1
    提 = {"右": 訂正["右"], "右英": 右英, "碼": 碼說, "位置": 位置, "理由": 理由, "版本": 版, "來源題": 題文, "答": 答, "日期": 日,
         "來源": 來源, "標籤": 標籤}
    if 依據:
        提["依據"] = 依據          # v4 自查：類比句題號／FrameNet 框架名
    # v3 蓋章：候選 → 蓋章 → 小測試 → 自學。必蓋章來源（團隊參數 訂正必蓋章來源）章不夠就退回；其他來源章只當參考
    # 使用者 11:13 更正：蓋章＝團隊成員看過留的記號（審／蓋），不是關卡；模型自動蓋章先不開（--模型蓋章 才開，休眠功能）
    必蓋 = (not _旗["不蓋章"]) and 類 in [x.strip() for x in str(_參數("訂正必蓋章來源", "模型")).split(",")]
    章, 章因 = (None, "模型自動蓋章沒開") if _旗["不蓋章"] else 蓋章(左, 右英, 題文, 來源)
    使用者範 = 範圍詞們(訂正.get("範圍"))
    範圍詞 = 使用者範 or ((章 or {}).get("範圍詞") if 章 and 章.get("語意") != "錯" else []) or []
    提.update(模型章=章, 範圍=訂正.get("範圍") or ((章 or {}).get("題型") if 範圍詞 else None), 範圍詞=範圍詞)
    if 舊:
        d = dict(舊, 候選版=提)
    else:
        d = dict({"id": cid, "層": "詞", "左": 左, "狀態": "候選", "帳": {"用到": 0, "對": 0, "錯": 0, "拒": 0}}, **提)
    章行 = f"   🔖 {_章說(章)}" if 章 else ""
    退因 = None
    if 必蓋 and not 章:
        退因 = f"{類} 來源一定要蓋章，這次沒蓋到（{章因}）"
    elif 必蓋 and (章["語意"] == "錯" or 章["信心"] < _參數("訂正蓋章退回門檻", 0.3)):
        退因 = f"章判「{章['語意']}」、信心 {章['信心']}（退回門檻 {_參數('訂正蓋章退回門檻', 0.3)}）"
    if 退因:
        if 舊 and 舊.get("狀態") == "自學":
            d["候選版"] = dict(提, 退回因=退因)
        else:
            d.update(狀態="候選", 退回因=退因)
        寫候選([x for x in 列 if x.get("id") != cid] + [d])
        return [f"↩ 章沒過，「{左}」當 {右英} 退回候選（#{cid}）：{退因}", 章行]
    if 章 and not (舊 and 舊.get("狀態") == "自學"):
        d["狀態"] = "蓋章"          # （休眠功能）模型章蓋了、還沒測
    寫候選([x for x in 列 if x.get("id") != cid] + [d])
    if _旗["只蓋章"]:
        return [f"🔖 已蓋章、還沒測：「{左}」當 {右英}（#{cid}；之後跑 訂正吸收.py 測 {cid}）", 章行]
    return _測(cid, 舊, 對手, 提, 章, 章行)


_旗 = {"只蓋章": False, "不蓋章": True}      # 不蓋章＝模型自動蓋章關（預設；--模型蓋章 才開）


def 測(cid):
    """已蓋章（或候選）的規則跑小測試；調完參數可以重測。"""
    d = next((x for x in 讀候選() if x.get("id") == cid), None)
    if not d:
        return [f"找不到 #{cid}"]
    提 = d.get("候選版") or {k: d.get(k) for k in ("右", "右英", "碼", "位置", "理由", "版本", "來源題", "答", "日期", "來源", "標籤", "模型章", "範圍", "範圍詞")}
    舊 = d if (d.get("狀態") == "自學" and d.get("候選版")) else None
    對手 = [x for x in 讀候選() if x.get("層") == "詞" and x.get("左") == d["左"] and x.get("id") != cid
          and x.get("狀態") == "自學" and x.get("右英") != 提.get("右英")]
    章 = 提.get("模型章") or (提.get("章") if isinstance(提.get("章"), dict) else None)
    return _測(cid, 舊, 對手, 提, 章, f"   🔖 {_章說(章)}" if 章 else "")


def _測(cid, 舊, 對手, 提, 章, 章行):
    d = next(x for x in 讀候選() if x.get("id") == cid)
    左, 右英, 版, 題文, 答 = d["左"], 提["右英"], 提["版本"], 提["來源題"], 提.get("答")
    位置, 理由, 來源, 標籤 = 提.get("位置"), 提.get("理由"), 提.get("來源"), 提.get("標籤", "自學")
    高 = bool(章) and 章.get("信心", 0) >= _參數("訂正高信心門檻", 0.8) and 章.get("語意") != "錯"
    容錯 = int(_參數("訂正小測試容錯_高信心", 1) if 高 else _參數("訂正小測試容錯_低信心", 0))
    # 小測試：候選暫時生效（訂正候選試=cid）跑原題＋變形＋卡片
    過, 測行, 沒 = 小測(cid, 題文, 答, 左, 右英, 容錯=容錯, 範圍詞=提.get("範圍詞"))
    d = next(x for x in 讀候選() if x.get("id") == cid)
    # 12-04 主 agent 裁定（discarded→occupied 只跑 5 題就上線、語意錯）：模型提的規則，小測實跑題數 < 訂正模型小測最少題 → 不自動上線，等人蓋「好」章
    m = re.search(r"小測試 \d+/(\d+) 過", 測行)
    題數 = int(m.group(1)) if m else 0
    最少 = int(_參數("訂正模型小測最少題", 8))
    if 過 and _來源類(來源) == "模型" and 題數 < 最少 and not any(c.get("判定") == "好" for c in d.get("章們") or []):
        if 舊 and 舊.get("狀態") == "自學":
            d["候選版"] = dict(提, 小測=測行, 待好章=True)
        else:
            d.update(提)
            d.update(狀態="候選", 小測=測行, 待好章=True)
        寫候選([x for x in 讀候選() if x.get("id") != cid] + [d])
        return [f"🧪 我試了「{左}」當 {右英}，小測試過了但只跑 {題數} 題（模型來源要 ≥ {最少} 題），先停在候選、等人蓋「好」章才上線（#{cid}）",
                f"   {測行}"]
    if _來源類(來源) == "自查":
        # v4 #390：自查無人把關 → 小測試過了還要 拆巧合換數字＋反例＋外池兩臂 0 錯才生效；沒過＝待驗（判斷紀錄 12-05 03:1x）
        驗過, 驗行 = (自查門檻(cid, 題文, 答, 左, 右英) if 過 else (False, ["小測試沒過，沒跑自查門檻"]))
        if not 驗過:
            if 舊 and 舊.get("狀態") == "自學":
                d["候選版"] = dict(提, 小測=測行, 小測沒過=沒[:5], 自查驗=驗行)
            else:
                d.update(提)
                d.update(狀態="待驗", 小測=測行, 小測沒過=沒[:5], 自查驗=驗行)
            寫候選([x for x in 讀候選() if x.get("id") != cid] + [d])
            return [f"⏳ 自查候選「{左}」當 {右英} 還沒過門檻，狀態＝待驗（#{cid}；依據 {提.get('依據', '—')}）", f"   {測行}"] + \
                   [f"   {x}" for x in 驗行] + ([f"   沒過的：{'；'.join(沒[:2])}"] if 沒 else [])
        d["自查驗"] = 驗行
    if 過:
        if 舊 and 舊.get("狀態") == "自學":
            歷 = d.get("歷史", []) + [{k: 舊.get(k) for k in ("版本", "右", "右英", "位置", "日期", "來源題", "小測", "帳", "成績")}]
            d = dict(d, **提)
            d.update(歷史=歷, 帳={"用到": 0, "對": 0, "錯": 0, "拒": 0})
            d.pop("成績", None)
            頭 = f"🔁 改規則：「{左}」原本當 {舊.get('右英')}（v{舊.get('版本', 1)}），改成當 {右英} → #{cid} v{版}（自學，已上線）"
        elif 對手:
            d.update(提)
            頭 = (f"⚔ 衝突：「{左}」{來源} 說當 {右英}，但 {'、'.join(x.get('來源', '使用者') + ' 說當 ' + x.get('右英', '') for x in 對手)}"
                 f" → 兩條都留（#{cid} v{版} 上線、標衝突），之後看哪條在別題答對得多就用哪條")
        else:
            d.update(提)
            頭 = f"📘 新規則：「{左}」當 {右英} 來讀 → #{cid} v{版}（{標籤}，來源 {來源}，已上線）"
        d.pop("候選版", None)
        d["狀態"] = "自學"
        d["小測"] = 測行
        d.pop("小測沒過", None)
        if 對手:
            d["衝突"] = sorted(set(d.get("衝突", [])) | {x["id"] for x in 對手})
    else:
        if 舊 and 舊.get("狀態") == "自學":
            d["候選版"] = dict(提, 小測=測行, 小測沒過=沒[:5])
            頭 = f"🧪 我試了「{左}」改當 {右英}（v{版}），小測試沒過，先不上線；舊的 v{舊.get('版本', 1)}（當 {舊.get('右英')}）照用"
        else:
            d.update(狀態="候選", 小測=測行, 小測沒過=沒[:5])
            頭 = f"🧪 我試了「{左}」當 {右英}，小測試沒過，先不上線（留在候選區 #{cid}）"
    新列 = [x for x in 讀候選() if x.get("id") != cid] + [d]
    if 過 and 對手:          # 對手那幾條也標上衝突
        for x in 新列:
            if x.get("id") in {y["id"] for y in 對手}:
                x["衝突"] = sorted(set(x.get("衝突", [])) | {cid})
    寫候選(新列)
    範說 = (f"   📍 適用範圍：{提.get('範圍') or ''}（題目裡要有 {'、'.join((提.get('範圍詞') or [])[:8])}{'…' if len(提.get('範圍詞') or []) > 8 else ''} 才生效）"
          if 提.get("範圍詞") else "   📍 適用範圍：全域")
    行 = [x for x in (頭, 章行, 範說, f"   我把它放在：{位置}（理由：{理由}）", f"   {測行}") if x]
    if 沒:
        行.append("   沒過的：" + "；".join(沒[:3]))
    if 過:
        行.append("   外池全量兩臂改到背景定期跑（訂正吸收.py 帳），只記成績、不擋上線")
    return 行


# ───────── v2 句層訂正：用這一句的詞碼序列找最像的已知句，推出「說法 → 已知說法」 ─────────
_詞式 = re.compile(r"\d[\d,.]*|[A-Za-z][A-Za-z'\-]*")


def _詞們(句):
    out = []
    for i, m in enumerate(_詞式.finditer(句)):
        w = m.group(0)
        if w[0].isdigit():
            n = "<N>"
        elif w[0].isupper() and i > 0:
            n = "<P>"
        else:
            n = w.lower()
        out.append((w, n))
    return out


_已知句 = None


def _已知句們():
    """卡片裡（期望不是拒答）的句子 → [(原詞列, 正規詞列)]；卡片是系統已經讀得懂的說法。"""
    global _已知句
    if _已知句 is None:
        見, out = set(), []
        for _s, _i, q, g in _卡們():
            if g in ("拒", "拒答", "refuse"):
                continue
            for s in re.split(r"(?<=[.?!])\s+", q):
                ws = _詞們(s)
                k = tuple(n for _, n in ws)
                if 3 <= len(k) <= 30 and k not in 見:
                    見.add(k)
                    out.append(ws)
        _已知句 = out
    return _已知句


def _碼序(ws):
    try:
        import 英文讀解 as ER
        詞 = ER._碼表()[0]
    except Exception:
        詞 = {}
    return [f"#{詞[n]}" if n in 詞 else n for _, n in ws]


def _句層(題文, 答, 訂正, 排程, 來源):
    import difflib
    句們 = [s for s in re.split(r"(?<=[.?!])\s+", 題文) if s.strip()]
    k = 訂正.get("句號", 0)
    if not (0 < k <= len(句們)):
        return [f"❓ 題目只有 {len(句們)} 句，找不到第 {k} 句"]
    S = _詞們(句們[k - 1])
    提示 = [v for kk, v in 別名.items() if kk in 訂正["右"]]
    碼S = _碼序(S)
    評 = []
    for C in _已知句們():
        sm = difflib.SequenceMatcher(None, 碼S, _碼序(C), autojunk=False)
        if sm.real_quick_ratio() < 0.6 or sm.quick_ratio() < 0.6:
            continue
        r = sm.ratio()
        if r >= 0.6:
            評.append((r, C))
    評.sort(key=lambda x: -x[0])
    候 = []
    for r, C in 評[:60]:
        ops = [o for o in difflib.SequenceMatcher(None, [n for _, n in S], [n for _, n in C], autojunk=False).get_opcodes() if o[0] != "equal"]
        if len(ops) != 1 or ops[0][0] != "replace":
            continue
        _t, i1, i2, j1, j2 = ops[0]
        左s, 右s = S[i1:i2], C[j1:j2]
        if any(n in ("<N>", "<P>") for _, n in 左s + 右s) or len(左s) > 4 or len(右s) > 4:
            continue
        左, 右 = " ".join(n for _, n in 左s), " ".join(n for _, n in 右s)
        候.append((any(p in 右 for p in 提示), r, 左, 右, " ".join(w for w, _ in C)))
    if not 候:
        列 = 讀候選()
        d = {"id": hashlib.md5((題文 + 訂正["左"] + 訂正["右"]).encode()).hexdigest()[:10], "層": "句", "標籤": "自學",
             "左": 訂正["左"], "右": 訂正["右"], "來源": 來源, "來源題": 題文, "答": 答, "狀態": "待線長",
             "日期": time.strftime("%Y-%m-%d %H:%M")}
        if all(x.get("id") != d["id"] for x in 列):
            寫候選(列 + [d])
        return [f"📝 句層訂正「第{k}句 = {訂正['右']}」：卡片裡找不到只差一個說法的已知句，放不進去，轉交線長（狀態 待線長）"]
    候.sort(key=lambda x: (-x[0], -x[1]))
    _h, r, 左, 右, 例句 = 候[0]
    行 = _學(題文, 答, {"層": "詞", "左": 左, "右": 右, "範圍": 訂正.get("範圍")}, 排程, f"{來源}（句層推）")
    行.insert(1, f"   🧩 句層「第{k}句 = {訂正['右']}」→ 最像的已知句「{例句}」（相似 {r:.2f}），只差一個說法 → 推出「{左} = {右}」")
    return 行


# ───────── v2 衝突判定：有答案的題，把衝突的幾條各試一次記帳 ─────────
def 判衝突(題文, 答):
    if 答 is None:
        return []
    列 = 讀候選()
    組 = {}
    for d in 列:
        if d.get("層") == "詞" and d.get("狀態") == "自學" and d.get("衝突") and _左式(d["左"]).search(題文):
            組.setdefault(d["左"], []).append(d)
    行 = []
    for 左, ds in 組.items():
        結 = []
        for d in ds:
            r = _試解(題文, d["id"])
            判 = ("對" if _答對(r, 答) else "錯") if (r.get("欄") == "主" and r.get("答") is not None) else "拒"
            記帳([f"#{d['id']} v{d.get('版本', 1)}"], 判)
            結.append(f"{d.get('來源', '使用者')} 的「{左}→{d.get('右英')}」{判}")
        行.append(f"⚔ 衝突帳（{左}）：" + "、".join(結))
    return 行


# ───────── v2 模型老師（免費模型提候選；小測試過了才上線，標 自學-模型）─────────
def _每小時上限():
    try:
        sys.path.insert(0, r"H:\Agent共用\專案\團隊系統")
        import 團隊參數
        return int(團隊參數.get("訂正模型每小時上限", 20))
    except Exception:
        return 20


def _本小時模型條數():
    n, 界 = 0, time.time() - 3600
    try:
        for l in open(事件檔, encoding="utf-8"):
            try:
                d = json.loads(l)
            except Exception:
                continue
            if d.get("來源類") == "模型" and time.mktime(time.strptime(d["時間"], "%Y-%m-%d %H:%M:%S")) >= 界:
                n += 1
    except OSError:
        pass
    return n


_老師題2 = ("A rule-based reader of math word problems got stuck on this sentence:\n\"{s}\"\n"
          "What it could read from that sentence: {可讀}\n"
          "Full problem: \"{q}\"\n\n"
          "The reader ONLY knows these phrases (grouped by meaning):\n{已知}\n\n"
          "If ONE word or short phrase (1-5 words) in the stuck sentence means exactly the same as one of the known phrases above, "
          "answer with that mapping. Pick the right side ONLY from the known phrases list. If the problem is not an unknown "
          "synonym (e.g. the sentence structure is unusual, or a needed fact is missing), answer exactly: 不是同義詞問題\n\n"
          "Good examples:\n訂正: booked up = occupied\n訂正: came across = found\n訂正: shares equally among = puts equally into\n"
          "Bad examples (never do this):\n訂正: each = together   (opposite meaning: each = per person, together = combined)\n"
          "訂正: a candle = candle   (only drops an article, useless)\n\n"
          "Reply with at most 2 lines in exactly this format, nothing else:\n訂正: <phrase copied from the sentence> = <known phrase>")

_老師題 = ("A simple rule-based reader of math word problems could not understand this sentence:\n\"{s}\"\n\n"
         "Full problem: \"{q}\"\n\n"
         "Suggest at most 2 rewrites of ONE word or short phrase from that sentence into a simpler, very common English word or "
         "phrase with exactly the same meaning in this context (examples: claimed -> occupied; shares equally among -> divides "
         "equally into; a dozen -> 12). Do not change numbers or names. Reply ONLY with lines in this exact format:\n"
         "訂正: <phrase copied from the sentence> = <simpler phrase>")


def _叫模型(prompt, 家們=("nvidia", "groq")):
    sys.path.insert(0, r"H:\Agent共用\ai-call")
    sys.path.insert(0, r"H:\Claude用\三方討論")
    import importlib
    pool = importlib.import_module("免費AI池")
    錯 = None
    for 家 in 家們:
        for k in range(2):
            try:
                # 12-04：輪流的模型有的會先想再答，300 token 想完就沒內容（回 None，60 題有 49 題空白）→ 給 1200，空白當失敗換下一次／下一家
                if 家 == "nvidia":
                    回 = pool.ask("nvidia", prompt, model="輪流", max_tokens=1200, timeout=120, no_think=True)
                else:
                    回 = pool.ask(家, prompt, max_tokens=1200, timeout=120)
                if not (回 or "").strip():
                    raise RuntimeError("模型回空白")
                return 家, re.sub(r"<think>.*?</think>", "", 回, flags=re.S)
            except Exception as e:      # 429／逾時／空白 → 等一下再試，再不行換下一家
                錯 = e
                time.sleep(10 * (k + 1) + random.uniform(0, 5))
    raise RuntimeError(f"免費模型都叫不到：{type(錯).__name__}")


# ───────── v3 蓋章（使用者 11:08「訂正有AI幫他初步檢測蓋章，但還不是加上去測試過，等於介於中間，方便調整規則參數」）─────────
_蓋章題 = ("A rule-based math word problem reader wants to learn this rewrite rule: replace \"{左}\" with \"{右}\".\n"
         "It came from this problem: \"{q}\"\n\n"
         "Judge the rule. Reply with ONE JSON object only, no other text:\n"
         "{{\"語意\": \"同義\" | \"近義\" | \"錯\",   (同義=same meaning here; 近義=close but not always; 錯=wrong)\n"
         " \"題型\": one of 容量題/金錢題/時間題/距離題/重量題/容積題/一般 (the problem type where the rule is safe),\n"
         " \"範圍詞\": [up to 8 English nouns that must appear in a problem for the rule to be safe, e.g. \"seats\", \"spaces\"; [] if safe everywhere],\n"
         " \"建議層\": \"詞碼\" | \"族說法\" | \"換算表\",\n"
         " \"信心\": number 0..1,\n"
         " \"理由\": one short sentence in Traditional Chinese}}")
_類別快 = None


def _知識庫類別(詞們):
    """範圍詞 → 知識庫\\名詞類別_WordNet.json 的類別（對不到就略過）。"""
    global _類別快
    if _類別快 is None:
        try:
            _類別快 = json.load(open(MOD / "知識庫" / "名詞類別_WordNet.json", encoding="utf-8"))
        except Exception:
            _類別快 = {}
    out = []
    for w in 詞們:
        for k in (w, w.rstrip("s"), w + "s"):
            c = (_類別快.get(k) or {}).get("類別")
            if c and c != "未知":
                out.append(c)
                break
    return sorted(set(out))


def 蓋章(左, 右英, 題文, 來源):
    """另一家模型蓋章（nvidia 提的給 groq 蓋，反之；使用者／線長的先給 nvidia）。→ 章 dict 或 None（附原因）。"""
    if _本小時模型條數() >= _每小時上限():
        return None, f"本小時模型用量已到上限（{_每小時上限()} 條，蓋章與模型老師共用）"
    家們 = ("groq", "nvidia") if "nvidia" in str(來源) else ("nvidia", "groq")
    sys.path.insert(0, r"H:\Claude用\三方討論")
    import 隱私篩
    ok, 送, 因 = 隱私篩.check(題文)
    if not ok:
        return None, f"隱私篩擋下：{因}"
    try:
        家, 回 = _叫模型(_蓋章題.format(左=左, 右=右英, q=送), 家們)
    except Exception as ex:
        return None, str(ex)
    _記事件(來源=f"蓋章:{家}", 來源類="模型", 層="章", 左=左, 右=右英, 結果="蓋章", 題=題文[:200])
    m = re.search(r"\{.*\}", 回 or "", re.S)
    try:
        j = json.loads(m.group(0)) if m else {}
    except Exception:
        j = {}
    if not j:
        return None, f"{家} 回的章看不懂：{(回 or '')[:80]}"
    try:
        信 = max(0.0, min(1.0, float(j.get("信心", 0))))
    except Exception:
        信 = 0.0
    詞 = [str(w).lower() for w in (j.get("範圍詞") or []) if re.fullmatch(r"[A-Za-z$'\-]+", str(w))][:8]
    題型 = str(j.get("題型") or "一般")
    範 = sorted(set(詞 + (題型範圍.get(題型, []) if 題型 in 題型範圍 else [])))
    章 = {"蓋章者": 家, "語意": str(j.get("語意") or "?"), "題型": 題型, "範圍詞": 範, "知識庫類別": _知識庫類別(詞),
         "建議層": str(j.get("建議層") or "?"), "信心": round(信, 2), "理由": str(j.get("理由") or "")[:80],
         "時間": time.strftime("%Y-%m-%d %H:%M")}
    return 章, ""


def _章說(章):
    if not 章:
        return "（沒有章）"
    範 = 章.get("題型") if 章.get("題型") and 章.get("題型") != "一般" else ("、".join(章.get("範圍詞", [])[:5]) or "全域")
    return (f"章（{章['蓋章者']}）：{章['語意']}｜範圍 {範}" + (f"（知識庫類別 {'、'.join(章['知識庫類別'])}）" if 章.get("知識庫類別") else "")
            + f"｜建議層 {章['建議層']}｜信心 {章['信心']}｜{章['理由']}")


def 模型老師(題文, 答=None, 排程=True):
    """拒答題卡在某句 → 免費模型提「訂正: X = Y」候選 → 走 學()（小測試過了才上線，標 自學-模型）。"""
    import 英文讀解 as ER
    上 = _每小時上限()
    if 上 <= 0:
        return ["（模型老師關閉中：團隊參數 訂正模型每小時上限＝0）"]
    if _本小時模型條數() >= 上:
        return [f"（模型老師本小時已提 {上} 條，到上限，下一小時再來）"]
    e = ER.解(題文)
    if e.get("status") == "ok":
        return []
    句們 = [s for s in re.split(r"(?<=[.?!])\s+", 題文) if s.strip()]
    卡句 = None
    for s in e.get("過程") or []:
        m = re.search(r"【丟失】第 (\d+) 句讀不出", str(s))
        if m and 0 < int(m.group(1)) <= len(句們):
            卡句 = 句們[int(m.group(1)) - 1]
            break
    if not 卡句 and 句們:
        卡句 = 句們[-1] if "問句" in str(e.get("拒因") or "") else " ".join(句們)    # 拒因指問句就問問句，否則整題給它挑生字
    sys.path.insert(0, r"H:\Claude用\三方討論")
    import 隱私篩
    ok, 送, 因 = 隱私篩.check(題文)
    if not ok:
        return [f"（模型老師：隱私篩擋下，{因}）"]
    可讀 = "；".join(str(s)[4:] for s in (e.get("通報") or []) if str(s).startswith("【可讀】")) or "（沒有）"
    try:
        家, 回 = _叫模型(_老師題2.format(s=卡句, 可讀=可讀, q=送, 已知=_已知清單()))
    except Exception as ex:
        return [f"（模型老師：{ex}）"]
    行 = []
    if "不是同義詞問題" in (回 or "") and not re.search(r"訂正\s*[:：]", 回 or ""):
        _記事件(來源=f"模型:{家}", 來源類="模型過濾", 層="詞", 左="", 右="", 結果="不是同義詞", 題=題文[:200])
        return [f"（模型老師（{家}）：卡住的「{卡句[:60]}」不是同義詞問題）"]
    for m in re.finditer(r"訂正\s*[:：]\s*(.+?)\s*[=＝]\s*(.+)", 回 or ""):
        X, Y = m.group(1).strip().strip("\"'<>").lower(), m.group(2).strip().strip("\"'<>.").split("   ")[0].strip()
        if Y and not re.fullmatch(r"[A-Za-z][A-Za-z0-9' \-]*", Y):      # 模型回分組名（剩／已用…）→ 換成那組的英文代表說法
            Y = 找右英(Y)[0] or Y
        if not X or not re.fullmatch(r"[A-Za-z][A-Za-z0-9' \-]*", Y) or not _左式(X).search(題文) or re.search(r"\d", X):
            continue
        擋 = 預濾(X, Y.lower(), 題文)
        if 擋:        # 送小測試前先擋：不算上限，只記事件流（結果＝過濾）
            _記事件(來源=f"模型:{家}", 來源類="模型過濾", 層="詞", 左=X, 右=Y, 結果="過濾", 題=題文[:200], 因=擋)
            行 += [f"🚫 模型老師（{家}）提「{X} = {Y}」，預濾擋下：{擋}"]
            continue
        行 += [f"🤖 模型老師（{家}）看卡住的句子「{卡句}」，提出：訂正: {X} = {Y}"]
        行 += ["   " + x for x in 學(題文, 答, {"層": "詞", "左": X, "右": Y}, 排程, 來源=f"模型:{家}")]
        if len(行) > 40:
            break
    return 行 or [f"（模型老師（{家}）沒給出可用的訂正）"]


def 老師批次(題目檔=None, 公開區=0, 排程=True):
    """d：錯題公開區／出題工廠（解題入口格式的題目檔）的拒答題 → 自動送模型老師。"""
    題們 = []
    if 題目檔:
        import 題目入口
        題們 += [(x["題"], x["答"]) for x in 題目入口.切題(Path(題目檔).read_text(encoding="utf-8-sig"))]
    if 公開區:
        sys.path.insert(0, str(MOD))
        import 取題
        板 = Path(r"H:\Agent共用\白板\錯題公開區\錯題.md").read_text(encoding="utf-8")
        for 號 in re.findall(r"^## (train-\d+)｜標答 [^｜]+｜拒答", 板, re.M)[:公開區]:
            try:
                if 取題.是保留(號):          # train- 題送出去前一定要過 是保留
                    continue
                x = 取題.取(號, 標答=True)
                題們.append((x["題目"], x.get("標答")))
            except Exception:
                continue
    for q, a in 題們:
        if _本小時模型條數() >= _每小時上限():
            print(f"本小時模型老師已到上限（{_每小時上限()} 條），停")
            break
        for l in 模型老師(q, a, 排程):
            print(l)


# ───────── v3 蓋章＝團隊成員快速看一遍留的記號（使用者 11:13「給你們看，掃增加的規則列表和簡單範例，大家都能蓋章，
#          就只是個小儲存參數，不一定要看程式自己試過了多少東西，快速幫他檢查一遍」）。章只是記錄，不改狀態、不擋上線 ─────────
_判號 = {"好": "✓", "疑": "?", "錯": "✗"}


def 章摘要(d):
    """「章：Claude✓ Codex?（舊版：Gemini✗）」：每人取最新一個章；章的版本≠規則現在版本＝舊版。"""
    最新 = {}
    for c in d.get("章們") or []:
        最新[c["誰"]] = c
    if not 最新:
        return "章：（還沒人蓋）"
    今 = [f"{w}{_判號.get(c['判定'], c['判定'])}" for w, c in 最新.items() if c.get("規則版本") == d.get("版本", 1)]
    舊 = [f"{w}{_判號.get(c['判定'], c['判定'])}" for w, c in 最新.items() if c.get("規則版本") != d.get("版本", 1)]
    return "章：" + (" ".join(今) or "（這版還沒人蓋）") + (f"（舊版：{' '.join(舊)}）" if 舊 else "")


def _例句(d):
    q = d.get("來源題") or ""
    句 = next((s for s in re.split(r"(?<=[.?!])\s+", q) if d.get("層") == "詞" and _左式(d["左"]).search(s)), q)
    句 = 句 if len(句) <= 40 else 句[:40] + "…"
    return f"例：{句}" + (f"→答 {d['答']}" if d.get("答") not in (None, "") else "")


def 審(by=None, 自=None, 狀態="全部", 全列=False):
    """列出新增／改版的規則，一條一行；預設只列 by 還沒對「現在這版」蓋過的。"""
    out = []
    for d in sorted(讀候選(), key=lambda d: d.get("日期", "")):
        if 狀態 != "全部" and d.get("狀態") != 狀態:
            continue
        if 自 and d.get("日期", "") < 自:
            continue
        if by and not 全列 and any(c["誰"] == by and c.get("規則版本") == d.get("版本", 1) for c in d.get("章們") or []):
            continue
        右 = d.get("右英") or d.get("右")
        out.append(f"#{d['id']} v{d.get('版本', 1)} [{d.get('狀態')}] {d['左']} → {右}｜{d.get('位置', '—')}"
                   + (f"｜範圍 {d.get('範圍')}" if d.get("範圍詞") else "")
                   + f"｜{d.get('來源', '使用者')}｜{_例句(d)}｜{章摘要(d)}")
    return out


def 蓋(cid, 判定, 備註="", by="?"):
    if 判定 not in _判號:
        return f"判定只收 好／疑／錯：{判定}"
    列 = 讀候選()
    d = next((x for x in 列 if x.get("id") == cid.lstrip("#")), None)
    if not d:
        return f"找不到 #{cid}"
    d.setdefault("章們", []).append({"誰": by, "判定": 判定, "備註": 備註, "時間": time.strftime("%Y-%m-%d %H:%M"), "規則版本": d.get("版本", 1)})
    放行 = ""
    if 判定 == "好" and d.get("狀態") == "候選" and d.get("待好章"):        # 模型規則小測題數不足 → 有人蓋好章才上線
        d.update(狀態="自學")
        d.pop("待好章", None)
        放行 = "｜小測題數不足的模型規則，蓋了好章 → 已上線"
        _記事件(來源=d.get("來源", "模型"), 來源類=_來源類(d.get("來源", "模型")), 層="詞", 左=d["左"], 右=d.get("右英"), 結果="上線", 題="",
              因=f"{by} 蓋好章放行", id=d["id"])
    elif 判定 == "好" and d.get("狀態") == "自學" and (d.get("候選版") or {}).get("待好章"):
        舊版 = {k: d.get(k) for k in ("版本", "右", "右英", "位置", "日期", "來源題", "小測", "帳")}
        新 = dict(d["候選版"])
        新.pop("待好章", None)
        d.update(新)
        d["歷史"] = d.get("歷史", []) + [舊版]
        d.pop("候選版", None)
        放行 = "｜候選版（小測題數不足）蓋了好章 → 改版上線"
    寫候選(列)
    if 放行:
        return f"已蓋：#{d['id']} v{d.get('版本', 1)} {d['左']} → {d.get('右英')}｜{by}「好」{('：' + 備註) if 備註 else ''}{放行}｜{章摘要(d)}"
    _記事件(來源=f"蓋章:{by}", 來源類="蓋章", 層=d.get("層"), 左=d["左"], 右=d.get("右英") or d.get("右"), 結果=f"蓋{判定}", 題="", id=d["id"])
    return f"已蓋：#{d['id']} v{d.get('版本', 1)} {d['左']} → {d.get('右英') or d.get('右')}｜{by}「{判定}」{('：' + 備註) if 備註 else ''}｜{章摘要(d)}"


# ───────── v2 長期帳報表 ─────────
def 報表():
    事 = []
    try:
        for l in open(事件檔, encoding="utf-8"):
            try:
                事.append(json.loads(l))
            except Exception:
                pass
    except OSError:
        pass
    蓋事 = [e for e in 事 if e.get("來源類") == "蓋章"]
    事 = [e for e in 事 if e.get("來源類") != "蓋章" and e.get("層") != "章" and e.get("結果") != "降級"]    # 提出類事件
    列 = [d for d in 讀候選() if d.get("層") == "詞"]
    行 = [f"自學帳報表（{time.strftime('%Y-%m-%d %H:%M')}；訂正吸收器）", "",
          f"現在：生效 {sum(1 for d in 列 if d.get('狀態') == '自學')} 條、候選（小測試沒過／降級）{sum(1 for d in 列 if d.get('狀態') == '候選')} 條、"
          f"團隊章 {len(蓋事)} 個（有人蓋錯／疑 {sum(1 for d in 讀候選() if any(c.get('判定') in ('錯', '疑') for c in d.get('章們') or []))} 條）、"
          f"自查待驗 {sum(1 for d in 列 if d.get('狀態') == '待驗')} 條、"
          f"衝突 {sum(1 for d in 列 if d.get('衝突') and d.get('狀態') == '自學')} 條、停用 {sum(1 for d in 列 if d.get('狀態') == '停用')} 條、句層待線長 {sum(1 for d in 讀候選() if d.get('層') == '句' and d.get('狀態') == '待線長')} 條", ""]
    行 += ["── 每天 ──", "日期        提出  上線  改版  衝突  沒過  待線長"]
    天 = {}
    for e in 事:
        t = 天.setdefault(e["時間"][:10], {})
        t["提出"] = t.get("提出", 0) + 1
        t[e.get("結果")] = t.get(e.get("結果"), 0) + 1
    for k in sorted(天):
        t = 天[k]
        行.append(f"{k}  {t['提出']:>4}  {t.get('上線', 0):>4}  {t.get('改版', 0):>4}  {t.get('衝突上線', 0):>4}  {t.get('沒過', 0):>4}  {t.get('待線長', 0):>6}")
    行 += ["", "── 各來源 ──", "來源      提出  上線率  規則用到  對  錯  命中率（對÷(對+錯)）"]
    源 = {}
    for e in 事:
        s = 源.setdefault(e.get("來源類", "使用者"), {"提出": 0, "上": 0})
        s["提出"] += 1
        s["上"] += e.get("結果") in ("上線", "改版", "衝突上線")
    for d in 列:
        s = 源.setdefault(_來源類(d.get("來源", "使用者")), {"提出": 0, "上": 0})
        帳_ = d.get("帳") or {}
        for k in ("用到", "對", "錯"):
            s[k] = s.get(k, 0) + 帳_.get(k, 0)
    for k, s in sorted(源.items()):
        命 = f"{s.get('對', 0) / (s.get('對', 0) + s.get('錯', 0)):.0%}" if s.get("對", 0) + s.get("錯", 0) else "—"
        率 = f"{s['上'] / s['提出']:.0%}" if s["提出"] else "—"
        行.append(f"{k:<8}  {s['提出']:>4}  {率:>6}  {s.get('用到', 0):>8}  {s.get('對', 0):>2}  {s.get('錯', 0):>2}  {命}")
    行 += ["", "── 有人蓋「錯」或「疑」的（給使用者和線長看；章只是記號，不改狀態）──"]
    疑 = [(d, c) for d in 讀候選() for c in (d.get("章們") or []) if c.get("判定") in ("錯", "疑")]
    行 += [f"#{d['id']} v{d.get('版本', 1)} [{d.get('狀態')}] {d['左']} → {d.get('右英') or d.get('右')}｜{c['誰']} 蓋「{c['判定']}」"
           f"{'（舊版 v' + str(c.get('規則版本')) + '）' if c.get('規則版本') != d.get('版本', 1) else ''}：{c.get('備註', '')}（{c.get('時間', '')}）"
           for d, c in 疑] or ["（沒有）"]
    行 += ["", "── 候選區（小測試沒過／降級）──"]
    退 = [d for d in 列 if d.get("狀態") in ("候選", "待驗")]
    行 += [f"#{d['id']} {d['左']} → {d.get('右英')}（{d.get('來源', '使用者')}{'・待驗' if d.get('狀態') == '待驗' else ''}）｜"
           + (f"依據 {d['依據']}｜" if d.get("依據") else "")
           + (f"降級：{d['降級因']}｜" if d.get("降級因") else "") + (d.get("小測", "") or "") for d in 退] or ["（沒有）"]
    行 += ["", "── 錯最多的 5 條 ──"]
    def _錯(d):
        帳_ = d.get("帳") or {}
        return 帳_.get("錯", 0) + (帳_.get("池錯", 0) if isinstance(帳_.get("池錯"), int) else 0)
    錯排 = sorted([d for d in 列 if _錯(d) > 0], key=lambda d: -_錯(d))[:5]
    if not 錯排:
        行.append("（目前沒有答錯過的自學規則）")
    for d in 錯排:
        帳_ = d.get("帳") or {}
        行.append(f"#{d['id']} v{d.get('版本', 1)} [{d.get('狀態')}{'・衝突' if d.get('衝突') else ''}] {d['左']} → {d.get('右英')}（{d.get('來源', '使用者')}）"
                  f"｜用到 {帳_.get('用到', 0)} 對 {帳_.get('對', 0)} 錯 {帳_.get('錯', 0)}｜池 {帳_.get('池用到', '—')} 題 錯 {帳_.get('池錯', '—')}")
    行 += ["", "── 全部規則 ──"]
    for d in 列:
        帳_ = d.get("帳") or {}
        行.append(f"#{d['id']} v{d.get('版本', 1)} [{d.get('狀態')}] {d['左']} → {d.get('右英')}｜{d.get('標籤', '自學')}｜來源 {d.get('來源', '使用者')}｜{d.get('日期', '')}"
                  f"｜位置 {d.get('位置', '—')}" + (f"｜範圍 {d.get('範圍')}" if d.get("範圍詞") else "")
                  + f"｜用到 {帳_.get('用到', 0)} 對 {帳_.get('對', 0)} 錯 {帳_.get('錯', 0)}｜{章摘要(d)}")
    文 = "\r\n".join(行) + "\r\n"
    for p in (MOD / "英文階梯" / "自學帳報表.txt", Path(r"H:\Agent共用\解題入口\紀錄\自學帳報表.txt")):
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(文, encoding="utf-8-sig")
        except OSError:
            pass
    print("\n".join(行))


def 帳():
    """長期帳：每條自學規則 用到／對／錯（即時帳）＋重算池帳（外池＋開發半，有這條 vs 沒這條）。"""
    列 = [d for d in 讀候選() if d.get("層") == "詞"]
    if not 列:
        print("還沒有自學規則")
        return
    for d in 列:
        結, _例 = 池兩臂(d["id"], d["左"], 排程=True) if d.get("狀態") == "自學" else ({"題數": 0}, [])
        if 結.get("移") is not None:
            d.setdefault("帳", {}).update(池用到=結["題數"], 池對=結["計"]["對"], 池錯=結["計"]["錯"], 池移=結["移"],
                                          池日期=time.strftime("%m-%d %H:%M"))
        elif d.get("狀態") == "自學" and 結.get("題數") == 0:
            d.setdefault("帳", {}).update(池用到=0, 池日期=time.strftime("%m-%d %H:%M"))
        帳_ = d.get("帳", {})
        print(f"#{d['id']} v{d.get('版本', 1)} [{d.get('狀態')}] {d['左']} → {d.get('右英')}｜即時 用到 {帳_.get('用到', 0)} "
              f"對 {帳_.get('對', 0)} 錯 {帳_.get('錯', 0)}｜池 {帳_.get('池用到', '—')} 題 對 {帳_.get('池對', '—')} "
              f"錯 {帳_.get('池錯', '—')} 轉移 {帳_.get('池移', {})}")
    寫候選(列 + [x for x in 讀候選() if x.get("層") != "詞"])


# ───────── v4 自查（#390；使用者 12-05 03:14「程式已經有點會說話了，可以讓他用工具強化自己和訂正」）─────────
# 全程不呼叫模型：卡點 → 語法類比（語法查詢庫）／FrameNet 補詞 → 原題粗試 → 學(來源＝自查) → 自查門檻（比使用者來源嚴）。
_自查框架 = ("Losing", "Giving", "Getting", "Receiving", "Commerce_buy", "Commerce_sell", "Commerce_pay", "Commerce_collect", "Ingestion",
          "Expend_resource", "Amassing", "Removing", "Destroying", "Theft", "Abandonment", "Gathering_up", "Possession",
          "Supply", "Sending", "Transfer", "Borrowing", "Lending", "Arriving", "Departing")
# 增減類框架（Cause_change_of_position_on_a_scale／Change_position_on_a_scale／Change_of_quantity_of_possession／Earnings_and_losses）
# 同一個框架裡增和減都有（increase／decrease、gain／lose），框架本身不給方向 → 不收。12-05 試跑：decreased 被對到 added（框架裡只有 add 是已會）。
_不規則 = {"lose": ("lost", "lost"), "give": ("gave", "given"), "get": ("got", "gotten"), "buy": ("bought", "bought"), "sell": ("sold", "sold"),
         "eat": ("ate", "eaten"), "spend": ("spent", "spent"), "find": ("found", "found"), "take": ("took", "taken"),
         "bring": ("brought", "brought"), "catch": ("caught", "caught"), "win": ("won", "won"), "make": ("made", "made"),
         "grow": ("grew", "grown"), "break": ("broke", "broken"), "pay": ("paid", "paid"), "throw": ("threw", "thrown"),
         "drink": ("drank", "drunk"), "send": ("sent", "sent"), "lend": ("lent", "lent"), "put": ("put", "put"), "leave": ("left", "left"),
         "come": ("came", "come"), "go": ("went", "gone"), "fly": ("flew", "flown"), "swim": ("swam", "swum"), "steal": ("stole", "stolen"),
         "have": ("had", "had"), "hold": ("held", "held")}
_雙寫 = {"pop", "shred", "drop", "stop", "grab", "swap", "plan", "ship", "chop"}
_結構動 = {"be", "have", "do", "need", "want", "cost", "weigh", "measure", "contain", "include", "say", "ask", "think", "know", "like",
         "want", "plan", "decide", "try", "begin", "start", "let", "help", "can", "will"}


def _變形(lem, tag):
    """已會動詞原形 → 跟卡住詞同一個細詞性（VBD／VBN／VBZ／VBG／原形）的字形。"""
    雙 = lem in _雙寫
    if tag in ("VBD", "VBN"):
        if lem in _不規則:
            return _不規則[lem][0 if tag == "VBD" else 1]
        return lem + "d" if lem.endswith("e") else (lem[:-1] + "ied" if re.search(r"[^aeiou]y$", lem) else lem + (lem[-1] if 雙 else "") + "ed")
    if tag == "VBZ":
        if lem == "have":
            return "has"
        return lem[:-1] + "ies" if re.search(r"[^aeiou]y$", lem) else lem + ("es" if re.search(r"(?:s|sh|ch|x|o)$", lem) else "s")
    if tag == "VBG":
        return (lem[:-1] if lem.endswith("e") and not lem.endswith("ee") else lem + (lem[-1] if 雙 else "")) + "ing"
    return lem


def _ER():
    import 英文讀解 as ER
    return ER


def _已會動詞():
    """手寫得／失／到場／離場詞表裡的單字動詞（FrameNet 對到的目標只挑這些）。"""
    ER = _ER()
    out = []
    for k in ("失動詞", "得動詞", "到場動詞", "離場動詞"):
        out += [w for w in ER._詞們(k) if " " not in w and w not in out]
    return out


def _碼知(w):
    try:
        return w.lower() in _ER()._碼表()[0]
    except Exception:
        return False


def _動向(lem, prt=""):
    try:
        return _ER()._動類(lem, prt)
    except Exception:
        return None


def _不認得(tok, i, j):
    """tok[i:j] 這個說法系統不認得？動詞：得／失／到場／離場詞表（含 FrameNet 上線表）和詞碼表都查不到；形容詞：詞碼表查不到。"""
    t = tok[i]
    prt = tok[j - 1][0].lower() if j > i + 1 else ""
    if t[2] == "VERB":
        if t[1] in _結構動:
            return False
        return _動向(t[0].lower(), prt) is None and _動向(t[1], prt) is None and not _碼知(t[0]) and not _碼知(t[1])
    return not _碼知(t[0])


def _會(說, 原):
    """類比句裡的那個說法系統會？（右邊只收系統已會的說法）"""
    ws = 原.split()
    return bool(_動向(ws[0], ws[1] if len(ws) > 1 else "")) or _碼知(說) or _碼知(ws[0])


_fn快 = {}


def 框架補詞(lem, tag):
    """不認得的動詞 → [(右邊字形, 依據)]。FrameNet 框架在白名單（持有／得失／交易／增減）、框架裡已會動詞的方向一致才給。"""
    if "fn" not in _fn快:
        try:
            from nltk.corpus import framenet as fn
            fn.frames_by_lemma(r"^lose\.v$")
            _fn快["fn"] = fn
        except Exception:
            _fn快["fn"] = None
    fn = _fn快["fn"]
    if fn is None:
        return []
    已會 = _已會動詞()
    out = []
    try:
        frames = fn.frames_by_lemma(r"(?i)^" + re.escape(lem) + r"\.v$")
    except Exception:
        return []
    for f in frames:
        if f.name not in _自查框架:
            continue
        會 = [(l, _動向(l)) for l in (lu[:-2] for lu in f.lexUnit if lu.endswith(".v")) if l in 已會 and l != lem]
        向 = {c for _l, c in 會 if c}
        if len(向) != 1 or not 會:
            continue
        目 = sorted((l for l, _c in 會), key=已會.index)[0]
        形 = _變形(目, tag)
        if all(形 != x[0] for x in out):
            out.append((形, f"FrameNet {f.name}（{lem} → {目}）"))
    return out


def 找卡點(題文, e):
    """英文讀解過程 → [(句號, 句, 格, 動詞或 None)]。格：句讀不出（【丟失】）／動詞不認得（【缺常識】）／拒因。"""
    句們 = [s for s in re.split(r"(?<=[.?!])\s+", 題文.strip()) if s.strip()]
    out = []
    for s in e.get("過程") or []:
        s = str(s)
        m = re.search(r"【丟失】第 (\d+) 句讀不出", s)
        if m and 0 < int(m.group(1)) <= len(句們):
            k = int(m.group(1))
            out.append((k, 句們[k - 1], "句讀不出", None))
        m = re.search(r"【缺常識】動詞 (\S+) 不在得／失詞表", s)
        if m:
            v = m.group(1)
            k = next((i for i, x in enumerate(句們, 1) if re.search(rf"(?i)\b{re.escape(v)}\b", x)), 0)
            if k:
                out.append((k, 句們[k - 1], "動詞不認得", v.lower()))
    if not out:        # 過程沒標卡在哪 → 每一句都看（裡面有不認得的說法才算卡點）
        out = [(k, s, "拒因：" + str(e.get("拒因") or "")[:40], None) for k, s in enumerate(句們, 1)]
    見, uniq = set(), []
    for x in out:
        if (x[0], x[3]) not in 見:
            見.add((x[0], x[3]))
            uniq.append(x)
    return uniq


def _換字(q, 左, 右):
    return _左式(左).sub(lambda m: 右[:1].upper() + 右[1:] if m.group(0)[:1].isupper() else 右, q)


def 自查一題(題號, 題文, 答, 每題試=8, 排程=False):
    """一題自查 → (卡點說明列, 送學結果列, 產出的規則 id 列, 自查前判定 對／錯／拒)。"""
    import 語法查詢庫 as G
    ER = _ER()
    說明, 學行, ids = [], [], []
    r0 = _試解(題文)
    初 = "對" if _答對(r0, 答) else ("錯" if r0.get("欄") == "主" and r0.get("答") is not None else "拒")
    if 初 == "對":
        return [f"{題號}：現在已經答對，不用自查"], [], [], 初
    e = ER.解(題文)
    卡們 = 找卡點(題文, e)
    toks = G.剖([s for _k, s, _g, _v in 卡們])
    試數, 看過 = 0, set()
    for (k, 句, 格, 動), tok in zip(卡們, toks):
        for i, j in G.說法跨(tok):
            if 動 and tok[i][0].lower() != 動:
                continue
            if not _不認得(tok, i, j):
                continue
            左 = G._說(tok, i, j)
            if not re.fullmatch(r"[a-z][a-z' \-]*", 左) or 左 in 看過:     # 同一題同一個說法只試一次（換字是全題換）
                continue
            看過.add(左)
            候 = []
            if tok[i][2] == "VERB" and j == i + 1:
                候 += [(右, 據) for 右, 據 in 框架補詞(tok[i][1], tok[i][3])]
            類 = {}
            for pid, 原句, 說, 原 in G.類比查(tok, i, j, 排除題=題號):
                if _會(說, 原) and re.fullmatch(r"[a-z][a-z' \-]*", 說):
                    類.setdefault(說, []).append((pid, 原句))
            for 說, 例 in sorted(類.items(), key=lambda x: -len(x[1]))[:4]:
                候.append((說, f"類比 {例[0][0]}「{例[0][1][:80]}」（同骨架已會句 {len(例)} 句）"))
            說明.append(f"{題號} 第{k}句〔{格}〕卡在「{左}」：候選 {len(候)} 個（FrameNet {sum(1 for _r, d in 候 if d.startswith('FrameNet'))}、"
                      f"類比 {sum(1 for _r, d in 候 if d.startswith('類比'))}）")
            for 右, 據 in 候:
                if 試數 >= 每題試:
                    break
                if 右 == 左:
                    continue
                試數 += 1
                r = _試解(_換字(題文, 左, 右))
                if not _答對(r, 答):
                    說明.append(f"   粗試「{左} = {右}」原題沒答對（答 {r.get('答')}，標 {答}）｜{據}")
                    continue
                說明.append(f"   粗試「{左} = {右}」原題答對 → 送 學()｜{據}")
                行 = 學(題文, 答, {"層": "詞", "左": 左, "右": 右}, 排程, 來源="自查", 依據=據)
                學行 += [f"{題號}｜{x}" for x in 行]
                d = next((x for x in 讀候選() if x.get("層") == "詞" and x.get("左") == 左 and x.get("來源") == "自查"), None)
                if d:
                    ids.append(d["id"])
                break
    if not 說明:
        說明.append(f"{題號}：卡點句裡沒有不認得的說法（卡住不是生字問題）")
    return 說明, 學行, ids, 初


# ── 自查門檻 ──
def 拆巧合換數字(q, 答):
    """換數字 1 組，挑能拆穿巧合的值：新數字兩兩不同、不跟原數字相同、兩兩 ＋−×÷ 的結果互不相撞也不撞題中數字，
    且反推出的所有算式在新數字下答案一致（標答唯一）。→ ((新題, 新標答), "") 或 (None, 原因)"""
    try:
        目標 = Fraction(str(答).replace(",", ""))
    except Exception:
        return None, "沒有可用的答案"
    數 = _數們(q)
    if not 數 or len(數) > 6:
        return None, "題中數字太多或沒有數字"
    值 = [x[2] for x in 數]
    式 = _算式們(值, 目標)
    if not 式:
        return None, "反推不出算式（可能用到 half／twice 這類文字數）"
    rnd = random.Random(int(hashlib.md5(("拆巧合" + q).encode()).hexdigest()[:8], 16))
    for _ in range(600):
        新 = []
        for v in 值:
            if v.denominator != 1 or int(v) <= 2:
                新.append(v)
                continue
            iv = int(v)
            新.append(Fraction(rnd.randint(max(3, iv // 2), iv * 2 + 7)))
        換 = [n for n, v in zip(新, 值) if n != v]
        if not 換 or len(set(新)) != len(新) or any(n in 值 for n in 換):
            continue
        結 = []
        for a, b in itertools.combinations(新, 2):
            結 += [a + b, a * b, abs(a - b)] + [x / y for x, y in ((a, b), (b, a)) if y]
        if len(set(結)) != len(結) or any(x in 新 for x in 結):
            continue
        答們 = set()
        for f, _s in 式:
            try:
                答們.add(f(新))
            except (TypeError, ZeroDivisionError):
                答們.add(None)
        if len(答們) != 1:
            continue
        a = 答們.pop()
        if a is None or a <= 0 or a.denominator != 1:
            continue
        t = q
        for (s, e, _), v in sorted(zip(數, 新), key=lambda x: -x[0][0]):
            t = t[:s] + str(v) + t[e:]
        return (t, str(a)), ""
    return None, f"挑不到拆巧合的數字（算式 {len(式)} 種）"


_時點 = re.compile(r"\b(left|now|remaining|in all|altogether|in total|total)\b", re.I)


def 換所求(q):
    """反例：同一組數字只換所求（換問句裡的人 → 換問的東西 → 換時點）。→ (新題, 說明) 或 (None, 原因)"""
    句們 = re.split(r"(?<=[.?!])\s+", q.strip())
    k = max((i for i, s in enumerate(句們) if s.rstrip().endswith("?")), default=None)
    if k is None:
        return None, "沒有問句"
    問, 前 = 句們[k], " ".join(句們[:k] + 句們[k + 1:])
    名們 = [n for n in dict.fromkeys(re.findall(r"\b[A-Z][a-z]+\b", 前))
          if n.lower() not in _功能 | _be | _代 | {"how", "if", "then", "after", "each", "every"} and n != "I"]
    for n in 名們:
        if re.search(rf"\b{n}\b", 問):
            別 = [x for x in 名們 if x != n and not re.search(rf"\b{x}\b", 問)]
            if 別:
                return " ".join(句們[:k] + [re.sub(rf"\b{n}\b", 別[0], 問)] + 句們[k + 1:]), f"換人 {n}→{別[0]}"
    m = re.search(r"(?i)\bhow (?:many|much) (?:more |fewer |less )?([a-z]+)", 問)
    if m:
        w = m.group(1).lower()
        物們 = [x for x in dict.fromkeys(re.findall(r"\b\d[\d,]*\s+(?:[a-z]+\s+)?([a-z]+s)\b", 前.lower()))
              if x.rstrip("s") != w.rstrip("s")]
        if 物們:
            return " ".join(句們[:k] + [問[:m.start(1)] + 物們[0] + 問[m.end(1):]] + 句們[k + 1:]), f"換所求物 {w}→{物們[0]}"
    if _時點.search(問):
        新問 = _時點.sub("at first", 問, count=1)
        return " ".join(句們[:k] + [新問] + 句們[k + 1:]), "換時點 → at first"
    return None, "問句裡沒有可換的人／物／時點"


def _自查池(cid, 左):
    """外池＋開發半（逐題判）＋驗收半（只計數），只跑含左邊說法的題。臂0＝不加這條、臂1＝加這條（訂正候選試=cid）。
    壞＝對→錯／對→拒／拒→錯（驗收半不算進門檻，只報總數）。"""
    sys.path.insert(0, str(MOD / "英文階梯"))
    import 外池
    p = _左式(左)
    題 = [("外池", pid, q, g) for _s, pid, q, g in 外池.外池題() if p.search(q)]
    題 += [(h + "半", 號, q, g) for h, _名, 號, q, g in 外池.切半題() if p.search(q)]
    if not 題:
        return {"題數": 0, "壞": 0, "救": 0, "驗收半": {}}, []
    a0 = 外池._跑([(q, g) for _, _, q, g in 題], ())
    a1 = 外池._跑([(q, g) for _, _, q, g in 題], (f"訂正候選試={cid}",))
    結 = {"題數": 0, "壞": 0, "救": 0, "驗收半": {}}
    例 = []
    for (尺, pid, q, g), (j0, _r0), (j1, r1) in zip(題, a0, a1):
        k0 = j0 if j0 in ("對", "拒") else "錯"
        k1 = j1 if j1 in ("對", "拒") else "錯"
        if 尺 == "驗收半":           # 驗收半只報總數
            if k0 != k1:
                結["驗收半"][f"{k0}→{k1}"] = 結["驗收半"].get(f"{k0}→{k1}", 0) + 1
            continue
        結["題數"] += 1
        if k0 != k1 and (k1 == "錯" or k0 == "對"):
            結["壞"] += 1
            if len(例) < 3:
                例.append(f"[{k0}→{k1}] {pid}：{q[:120]}（標 {g}，加規則後 {r1.get('value')}）")
        elif k0 == "拒" and k1 == "對":
            結["救"] += 1
    return 結, 例


def 自查門檻(cid, 題文, 答, 左, 右英):
    """→ (過?, 說明列)。② 拆巧合換數字 1 組要答對＋反例（只換所求）答案要變；③ 外池兩臂（含該說法）0 壞。"""
    行 = []
    變, 因 = 拆巧合換數字(題文, 答)
    if not 變:
        return False, [f"② 換數字：造不出（{因}），不能驗 → 待驗"]
    t, g = 變
    r = _試解(t, cid)
    if not _答對(r, g):
        return False, [f"② 換數字 ✗：{t[:140]} → 答 {r.get('答')}（應 {g}）"]
    行.append(f"② 換數字 ✓：{t[:140]} → 答 {r.get('答')}（應 {g}）")
    反, 反說 = 換所求(t)
    if 反:
        r2 = _試解(反, cid)
        同 = r2.get("欄") == "主" and r2.get("答") is not None and Fraction(str(r2["答"])) == Fraction(str(r["答"]))
        if 同:
            return False, 行 + [f"② 反例 ✗（{反說}）：{反[-90:]} 答案沒變（{r2.get('答')}），可能是巧合讀法"]
        行.append(f"② 反例 ✓（{反說}）：答 {r2.get('答') if r2.get('欄') == '主' else '拒'}（原 {r.get('答')}，有跟著變）")
    else:
        行.append(f"② 反例：造不出（{反說}），不擋")
    結, 例 = _自查池(cid, 左)
    驗 = "、".join(f"{k} {v}" for k, v in 結["驗收半"].items()) or "無變動"
    if 結["壞"]:
        return False, 行 + [f"③ 外池兩臂 ✗：含「{左}」{結['題數']} 題，壞 {結['壞']}、救 {結['救']}｜驗收半 {驗}"] + [f"   {x}" for x in 例]
    行.append(f"③ 外池兩臂 ✓：含「{左}」{結['題數']} 題，壞 0、救 {結['救']}｜驗收半 {驗}")
    return True, 行


def _自查題們(src, 前=None, 只拒=False):
    """題目檔（題目入口格式，有 答:）／題號清單（.txt 一行一個）／拒答帳 .jsonl（有 題號）→ [(題號, 題, 答)]。
    標答查 外池＋開發半（驗收半整題不收）；train- 先過 取題.是保留。"""
    sys.path.insert(0, str(MOD / "英文階梯"))
    p = Path(src)
    文 = p.read_text(encoding="utf-8-sig")
    if p.suffix != ".jsonl" and re.search(r"(?mi)^\s*(?:答案|標答|answer)\s*[:：]", 文):
        import 題目入口
        out = [(f"題目檔{i}", x["題"], x["答"]) for i, x in enumerate(題目入口.切題(文), 1) if x.get("答") is not None]
        return out[:前] if 前 else out
    if p.suffix == ".jsonl":
        號們 = [json.loads(l).get("題號") for l in 文.splitlines() if l.strip()]
    else:
        號們 = [l.strip() for l in 文.splitlines() if l.strip() and not l.startswith("#")]
    import 外池
    金 = {pid: (q, str(g)) for _s, pid, q, g in 外池.外池題()}          # 標答可能是 Fraction → 字串（候選檔要能寫 JSON）
    金.update({號: (q, str(g)) for h, _名, 號, q, g in 外池.切半題() if h == "開發"})
    驗收 = {號 for h, _名, 號, _q, _g in 外池.切半題() if h != "開發"}
    st = {}
    if 只拒:
        import 語法查詢庫 as G
        st = G.讀狀態()
    out = []
    for 號 in 號們:
        if not 號 or 號 in 驗收:
            continue
        if 只拒 and st.get(號) != "拒":
            continue
        if 號 in 金:
            out.append((號, *金[號]))
        elif 號.startswith("train-"):
            sys.path.insert(0, str(MOD))
            import 取題
            if 取題.是保留(號):
                continue
            try:
                x = 取題.取(號, 標答=True)
                out.append((號, x["題目"], x.get("標答")))
            except Exception:
                continue
        if 前 and len(out) >= 前:
            break
    return out


def 自查(src, 前=None, 只拒=False):
    題們 = _自查題們(src, 前, 只拒)
    print(f"自查 {len(題們)} 題（不呼叫模型）", flush=True)
    總 = {"題": len(題們), "已對": 0, "卡點": 0, "粗試": 0, "候選": 0}
    全ids, 初們 = [], {}
    for 號, q, a in 題們:
        說, 學行, ids, 初們[號] = 自查一題(號, q, a)
        總["已對"] += any("現在已經答對" in x for x in 說)
        總["卡點"] += sum(1 for x in 說 if "卡在「" in x)
        總["粗試"] += sum(1 for x in 說 if "粗試「" in x)
        總["候選"] += len(ids)
        全ids += ids
        for x in 說 + 學行:
            print(x, flush=True)
    ids = list(dict.fromkeys(全ids))
    列 = {d["id"]: d for d in 讀候選()}
    生效 = [i for i in ids if 列.get(i, {}).get("狀態") == "自學"]
    救, 錯 = 0, 0
    if 生效:
        for 號, q, a in 題們:
            r = _試解(q)
            if 初們.get(號) != "對" and _答對(r, a):
                救 += 1
            elif 初們.get(號) != "錯" and r.get("欄") == "主" and r.get("答") is not None and not _答對(r, a):
                錯 += 1
    池救 = sum(int(m.group(1)) for i in 生效 for x in 列[i].get("自查驗", []) for m in [re.search(r"③ 外池兩臂 ✓：.*救 (\d+)", x)] if m)
    print("")
    print(f"── 自查小結 ──\n{總['題']} 題｜開跑前已答對 {總['已對']}｜卡點（不認得的說法）{總['卡點']} 個｜原題粗試 {總['粗試']} 次｜"
          f"送學候選 {len(ids)} 條｜過門檻生效 {len(生效)} 條、待驗 {sum(1 for i in ids if 列.get(i, {}).get('狀態') == '待驗')} 條")
    print(f"這批題：救回 {救} 題、新錯 {錯} 題（自查前拒／錯 → 現在對；只在有規則生效時重算）｜生效規則外池兩臂救 {池救} 題（含本題）")
    for i in ids:
        d = 列.get(i, {})
        print(f"  #{i} [{d.get('狀態')}] {d.get('左')} → {d.get('右英')}｜{d.get('依據', '')}")


def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預


if __name__ == "__main__":
    sys.path.insert(0, str(MOD))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.stdout.reconfigure(encoding="utf-8")
    排 = "--不排程" not in sys.argv
    _旗["只蓋章"] = "--只蓋章" in sys.argv
    _旗["不蓋章"] = "--模型蓋章" not in sys.argv          # 模型自動蓋章（休眠功能）預設關
    sys.argv = [x for x in sys.argv if x not in ("--只蓋章", "--不蓋章", "--模型蓋章")]
    cmd = sys.argv[1:2]
    if cmd == ["審"]:
        # 訂正吸收.py 審 [--自 2026-12-04 10:00] [--狀態 自學|候選|全部] --by 名字 [--全列]
        ls = 審(_參("--by"), _參("--自"), _參("--狀態", "全部"), "--全列" in sys.argv)
        print("\n".join(ls) if ls else f"（{_參('--by') or '你'} 沒有要看的新規則）")
        print(f"\n共 {len(ls)} 條；蓋章：訂正吸收.py 蓋 <id> 好|疑|錯 \"一句備註\" --by 名字")
        sys.exit(0)
    if cmd == ["蓋"] and len(sys.argv) >= 4:
        # 訂正吸收.py 蓋 <id> 好|疑|錯 ["一句備註"] --by 名字
        備 = sys.argv[4] if len(sys.argv) > 4 and not sys.argv[4].startswith("--") else ""
        print(蓋(sys.argv[2], sys.argv[3], 備, _參("--by", "?")))
        sys.exit(0)
    if cmd == ["測"]:
        # v3：已蓋章的規則跑小測試（調完參數重測）：訂正吸收.py 測 <id> ｜ 測 --全部蓋章
        ids = [d["id"] for d in 讀候選() if d.get("狀態") == "蓋章"] if "--全部蓋章" in sys.argv else sys.argv[2:3]
        for i in ids:
            for l in 測(i):
                print(l)
        sys.exit(0)
    if cmd == ["帳"]:
        if "--報表" in sys.argv:
            報表()
        else:
            帳()
    elif cmd == ["吃"] and len(sys.argv) >= 3:
        # 線長補同義詞／說法改走這裡（進長期帳）：訂正吸收.py 吃 "<說法> = <已會說法>" --來源 線長名 --例題 "<題>" --答 N
        t = 解析("訂正: " + sys.argv[2])
        例 = _參("--例題")
        if not t or not 例:
            sys.exit('用法：訂正吸收.py 吃 "<說法> = <已會說法>" --來源 線長名 --例題 "<題>" [--答 N]')
        if t["層"] == "句":
            t["句號"] = int(re.search(r"\d+", t["左"]).group(0))
        src = _參("--來源", "線長")
        for l in 學(例, _參("--答"), t, 排, 來源=src if src.startswith(("線長", "使用者")) else f"線長:{src}"):
            print(l)
    elif cmd == ["老師"]:
        # 模型老師批次：訂正吸收.py 老師 [題目檔] [--公開區 N]（錯題公開區前 N 題拒答；出題工廠請輸出成解題入口題目檔格式）
        檔 = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else None
        老師批次(檔, int(_參("--公開區", 0)), 排)
    elif cmd == ["自查"] and len(sys.argv) >= 3:
        # v4 #390：訂正吸收.py 自查 <題目檔｜題號清單｜拒答帳.jsonl> [--前 N] [--只拒] [--不排程]
        if not 自學開():
            sys.exit("自學規則=0（或 --不要讀解_訂正候選）：自查來源關閉中，沒跑")
        try:
            sys.path.insert(0, r"H:\Agent共用\專案\團隊系統")
            from 排程守門 import 守門
            守門("訂正吸收器", f"自查 {Path(sys.argv[2]).name}（類比＋FrameNet＋外池兩臂，含該說法的題）", 分=15, 優先="中")
        except SystemExit:
            raise
        except Exception as ex:
            print(f"（排程守門 沒接上：{type(ex).__name__}）")
        前 = _參("--前")
        自查(sys.argv[2], int(前) if 前 else None, "--只拒" in sys.argv)
    elif cmd == ["老師題"] and len(sys.argv) >= 3:
        for l in 模型老師(sys.argv[2], _參("--答"), 排):
            print(l)
    else:
        print(__doc__)
