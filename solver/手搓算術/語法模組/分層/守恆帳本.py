# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 分層 import 正版卡翻譯 as T
from 分層 import 兩層組式 as Z
from 分層 import 帳本反解 as B
from 分層 import 帳 as 帳體
呼, _印 = (T.呼, T._印)
拒 = Z.拒
單數, 是數, 數值 = (Z.單數, Z.是數, Z.數值)
_問 = 帳體.問號
開始字, 結束字 = (B.開始字, B.結束字)
移轉字 = {'give', 'transfer', 'lend', 'pass', 'hand', 'send'}
餘額字 = {'remaining', 'rest', 'the rest', 'remainder', 'all', 'everything', 'left', 'what was left', 'what is left'}
此刻字 = {'remaining', 'remain', 'left', 'left over', 'leftover', 'rest', 'the rest', 'remainder'}
單位前綴 = {'meter', 'kilogram', 'kg', 'gram', 'pound', 'liter', 'foot', 'feet', 'inch', 'yard', 'mile', 'ounce', 'gallon', 'cup', 'centimeter', 'cm', 'km', 'kilometer', 'milliliter', 'ml', 'quart', 'pint', 'ton', 'kilo'}
容器字 = {'bag', 'box', 'pack', 'packet', 'carton', 'case', 'crate', 'jar', 'bottle', 'can', 'bundle', 'roll', 'set', 'dozen'}
負餘額守門 = True
製作守門 = True
時點正規化 = True
import sys as _sys
if '--不要R6C製作' in _sys.argv:
    製作守門 = False
if '--不要R6C時點' in _sys.argv:
    時點正規化 = False
分數帳 = '--不要補洞3分數帳' not in _sys.argv
_錢帳字 = {'dollar', 'usd', '$', 'money', 'buck', 'cash'}
_分數指起 = re.compile('\\b\\d+\\s*/\\s*\\d+\\s+of\\s+(it|her|his|their|its|them|the\\s+(money|sum|amount|total|savings|salary|paycheck|allowance|budget))\\b', re.I)
_分數指餘 = re.compile('\\b\\d+\\s*/\\s*\\d+\\s+of\\s+(the\\s+)?(rest|remaining|remainder|what\\s+(was|is)\\s+left|the\\s+remaining\\s+\\w+)\\b', re.I)
製作字 = {'make', 'bake', 'build', 'craft', 'brew', 'cook', 'produce', 'open', 'assemble', 'forge'}
_需字 = {'use', 'need', 'tool'}
_末別名 = {'現在', '末', 'now', 'in the end', 'at the end', 'end of story'}

def _式(c=F(0), **v):
    return 帳體.一次式(c, v)
_加, _倍, _常 = (帳體.加, 帳體.倍, 帳體.是常數)
事件未知量 = '--C事件未知量' in _sys.argv

def _格名(k):
    s = str(k)
    if s.startswith(('起:', '末:')):
        主, _, 物 = s[2:].partition('|')
        return f'{主}.{物}@{s[0]}'
    return s[2:] if s.startswith('事:') else s

def _缺格(方程, 目標):

    def 序(k):
        名 = str(k)
        return ({'末:': 0, '起:': 1}.get(名[:2], 2), 名)
    r = 帳體.化簡所求(方程, 目標, 鍵序=序)
    if r['狀態'] != '未定':
        return ''
    格 = sorted((_格名(k) for k in r['式'] if k is not None))
    return f"(缺 格 {'、'.join(格)})"

def _解(方程, 目標):
    變 = sorted({k for e in 方程 for k in e if k is not None} | {k for k in 目標 if k is not None}, key=str)
    列 = [[e.get(k, F(0)) for k in 變] + [-e.get(None, F(0))] for e in 方程]
    主元 = 帳體.消去(列, len(變))
    for row in 列:
        if all((x == 0 for x in row[:-1])) and row[-1] != 0:
            raise 拒('條件矛盾')
    t = [目標.get(k, F(0)) for k in 變]
    val = 目標.get(None, F(0))
    for c, x in enumerate(t):
        if x == 0:
            continue
        if c not in 主元:
            raise 拒('所求沒被決定（還有自由變數）' + _缺格(方程, 目標))
        row = 列[主元[c]]
        val += x * row[-1]
        for c2 in range(len(變)):
            if c2 != c and row[c2] != 0:
                t[c2] -= x * row[c2]
    if any((t[c] != 0 for c in range(len(變)) if c not in 主元)):
        raise 拒('所求沒被決定（還有自由變數）' + _缺格(方程, 目標))
    return val

class 帳簿:

    def __init__(self):
        self.名 = {}
        self.事件數 = {}
        self.目前 = {}
        self.方程 = []
        self.事件值 = {}
        self.需 = []

    def 鍵(self, 主, 物):
        主, 物 = (單數(主), 單數(物))
        m = self.名.setdefault(主, {})
        if 物 in m:
            return (主, m[物])
        if 分數帳 and 物 in _錢帳字:
            for c in list(m):
                if c in _錢帳字:
                    m[物] = m[c]
                    return (主, m[c])
        for c in list(m):
            x, y = (物.split(), c.split())
            長, 短 = (x, y) if len(x) > len(y) else (y, x)
            if len(長) > len(短) and 長[-len(短):] == 短 and (set(長[:-len(短)]) <= 單位前綴):
                m[物] = m[c]
                return (主, m[c])
        m[物] = 物
        return (主, 物)

    def 起(self, k):
        return _式(**{f'起:{k[0]}|{k[1]}': 1})

    def 末(self, k):
        return _式(**{f'末:{k[0]}|{k[1]}': 1})

    def 現(self, k):
        if k not in self.目前:
            self.目前[k] = self.起(k)
        return self.目前[k]

    def 動(self, k, 量):
        if k not in self.目前 and k not in self.事件數:
            self.第一筆 = getattr(self, '第一筆', {})
            self.第一筆[k] = 量
        self.序 = getattr(self, '序', {})
        self.序.setdefault(k, []).append(量)
        self.目前[k] = _加(self.現(k), 量)
        self.事件數[k] = self.事件數.get(k, 0) + 1

    def 沒說就是零(self, 有狀態):
        補 = []
        for k, q in getattr(self, '第一筆', {}).items():
            if k in 有狀態:
                continue
            try:
                正 = _常(q) and q[None] > 0
            except Exception:
                正 = False
            if 正:
                self.方程.append(self.起(k))
                補.append(k)
        return 補

    def 結帳(self, 另=()):
        for k in set(self.目前) | set(self.事件數) | set(另):
            self.方程.append(_加(self.末(k), self.現(k), -1))
期數換算 = '--不要A2期數換算' not in _sys.argv
時點主詞 = '--不要C二十時點主詞' not in _sys.argv
單價每份 = '--不要C二十單價每份' not in _sys.argv
每字_價 = {'each', 'per', 'a', 'an', 'one', 'apiece', 'piece', 'item', 'unit'}
引用事實值 = '--不要A3引用事實值' not in _sys.argv
所求唯一主人 = '--不要A3所求唯一主人' not in _sys.argv
同帳多起 = '--不要A3同帳多起' not in _sys.argv
上位類合計 = '--不要A3上位類合計' not in _sys.argv
_狀態問 = re.compile('\\b(left|remain\\w*|now|currently|still|have|has|had|in total|altogether|at the end|after)\\b', re.I)
_非狀態問 = re.compile('\\b(sell|sells|sold|spend|spends|spent|lose|loses|lost|give|gives|gave|given|use|uses|used|eat|eats|ate|pay|pays|paid|cost|costs|need|needs|more|fewer|less|than|difference|each|per|average)\\b', re.I)
螺旋宣告 = [{'名': '守恆帳本·引用事實值', '檔': '分層\\守恆帳本.py', '階': 4, '吃': ['增加', '減少', '速率', '擁有', '式乘'], '禁': [], '寫': ['交卷'], '來源洞': ['train-2113'], '前綴': '帳·記帳·守恆帳本·引用事實值', '開關': '--不要A3引用事實值', '算': ['帳.一次式＋消去', {'式': '事件量的式子引用 P(…, ?, …)（P 不是事件、不是 have）→ 卡上剛好一行同 P、其餘格相同、那格是數 → 用那個數；那一行算用掉'}], '守': ['對到剛好一行', '那格是數', '式子只有一個 ?'], '入口': '守恆帳本.答 → 值()', '註': 'A3 第二十七任；缺連結（被式子用掉的行不算沒用到）'}, {'名': '守恆帳本·所求唯一主人', '檔': '分層\\守恆帳本.py', '階': 4, '吃': ['增加', '減少', '擁有'], '禁': [], '寫': ['交卷'], '來源洞': ['train-2113', 'train-2138', 'train-2151'], '前綴': '帳·記帳·守恆帳本·所求唯一主人', '開關': '--不要A3所求唯一主人', '算': ['帳.一次式＋消去', {'式': '所求 have(-／所求, U, ?, 時)：卡上有事件的 U 帳剛好一個主人 → 所求主人＝他'}], '守': ['問句是狀態說法（left／now／have／in total）', '問句沒有流出／比較說法（sell、spent、more than、each）', 'U 帳的主人剛好一個'], '入口': '守恆帳本.答 → 所求', '註': 'A3 第二十七任；缺連結（拆所求塌掉的主人補回）'}, {'名': '守恆帳本·同帳多起', '檔': '分層\\守恆帳本.py', '階': 4, '吃': ['擁有', '增加', '減少', '購買'], '禁': [], '寫': ['交卷'], '來源洞': ['train-1847'], '前綴': '帳·記帳·守恆帳本·同帳多起', '開關': '--不要A3同帳多起', '算': ['帳.一次式＋消去', {'式': '同帳 ≥2 行 have(主, 物, n_i, start)：原句數得到每個 n_i 各自一次 → 起＝Σn_i；不夠分 → 拒'}], '守': ['值都是字面數', '原句（去重）裡每個數出現次數 ≥ 行數'], '入口': '守恆帳本.答 → 狀態', '註': 'A3 第二十七任；轉 C 第二十二任發現的潛在錯答（4＋4 只算一次答 6）'}, {'名': '守恆帳本·上位類合計', '檔': '分層\\守恆帳本.py', '階': 4, '吃': ['擁有', '減少', '增加', '子集'], '禁': [], '寫': ['交卷'], '來源洞': ['train-1994'], '前綴': '帳·記帳·守恆帳本·上位類合計', '開關': '--不要A3上位類合計', '算': ['帳.一次式＋消去', {'式': '所求 have(主, U, ?) 卡上沒有 U 帳：同主人的帳 X 換不成 U，但 常識.集合.屬於(X, U) 是＋方式＝類 → ×1 相加'}], '守': ['屬於 回 是', '方式＝類（成員／部分不收）', '其他換不了的帳照舊拒'], '入口': '守恆帳本.答 → 所求外殼', '註': 'A3 第二十八任；缺連結（外殼換算接常識集合）'}, {'名': '拆所求·帳末混', '檔': '分層\\拆所求.py', '階': 4, '吃': ['擁有', '減少', '增加', '移轉'], '禁': [], '寫': ['所求'], '來源洞': ['train-1994'], '前綴': '帳·記帳·拆所求·帳末混', '開關': '--不要A3帳末混', '算': ['拆所求', {'式': 'ask 是 add／sub 攤平：期初 have(主, X, ?, start)＋主 的事件（change／流向±1／移轉）→ have(主, 物, ?, end)（原本照最外 have 寫 起）'}], '守': ['每項沒巢狀', '≥1 期初 ≥1 事件', '主人唯一、事件都有主', '每項的物＝物 或 屬於 物（類）'], '入口': '拆所求.拆卡 → 求什麼 後', '註': 'A3 第二十八任；缺連結（「所求的時點看不懂：起」群）'}]

def _率換期數(行, U, 事實):
    for i, t in 事實:
        if i in 行 and t.名 == 'rate' and (len(t) == 4) and (not isinstance(t[3], 呼)) and (單數(t[3]) == 單數(U)):
            return True
    return False
容器歸屬 = '--不要A2容器歸屬' not in _sys.argv

def _容器歸屬改寫(lines):
    if not 容器歸屬:
        return lines
    try:
        行們 = Z.讀行(lines)
    except Exception:
        return lines
    asks = [t for _, t, _ in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], 呼)):
        return lines
    Q = asks[0][0]
    if Q.名 != 'have' or len(Q) < 4 or isinstance(Q[0], 呼):
        return lines
    主, 物 = (str(Q[0]).strip().lower(), str(Q[1]).strip().lower())
    狀態 = [(i, t, raw) for i, t, raw in 行們 if t.名 == 'have' and len(t) >= 4 and (not any((isinstance(z, 呼) for z in list(t)[:2])))]
    if len(狀態) != 1:
        return lines
    si, st, sraw = 狀態[0]
    時 = str(st[3]).strip().lower()
    if str(st[0]).strip().lower() != 主 or str(st[1]).strip().lower() != 物 or 時 in 開始字 or (時 in 結束字) or (時 in ('-', '')) or (時 in _末別名):
        return lines
    事件 = [(i, t, raw) for i, t, raw in 行們 if t.名 == 'change' and len(t) >= 3 and (not isinstance(t[0], 呼))]
    if not 事件 or len(事件) != sum((1 for _, t, _ in 行們 if t.名 not in ('have', 'ask'))):
        return lines
    容器 = {str(t[0]).strip().lower() for _, t, _ in 事件}
    if len(容器) != 1 or any((str(t[1]).strip().lower() != 物 for _, t, _ in 事件)):
        return lines
    器 = next(iter(容器))
    if 器 != 主:
        原句 = (sraw or '').lower()
        if not re.search('\\b' + re.escape(器) + 's?\\b', 原句.split('"')[1] if '"' in 原句 else 原句):
            return lines
    句號 = lambda raw: int(m.group(1)) if (m := re.search('#(\\d+)\\s*$', raw or '')) else None
    s號, e號 = (句號(sraw), [句號(raw) for _, _, raw in 事件])
    if s號 is None or None in e號 or s號 >= min(e號):
        return lines
    行號 = {i: k for k, (i, _, _) in enumerate(行們)}
    事件號 = {i for i, _, _ in 事件}
    out = list(lines)

    def _換參數(ln, 舊, 新, 最後=False):
        q = min([p for p in (ln.find('"'), ln.find('「')) if p >= 0] or [len(ln)])
        頭, 尾 = (ln[:q], ln[q:])
        ms = list(re.finditer('(?<![\\w\\-])' + re.escape(舊) + '(?![\\w\\-])', 頭, re.I))
        if not ms:
            return None
        m = ms[-1] if 最後 else ms[0]
        return 頭[:m.start()] + 新 + 頭[m.end():] + 尾
    if len(out) != len(行們):
        return lines
    x = _換參數(out[行號[si]], str(st[3]).strip(), 'start', 最後=True)
    if x is None:
        return lines
    out[行號[si]] = x
    for i in 事件號 if 器 != 主 else ():
        y = _換參數(out[行號[i]], 器, 主)
        if y is None:
            return lines
        out[行號[i]] = y
    return out
率個數成帳 = '--不要A2率個數成帳' not in _sys.argv
_每格字 = {'each', 'per', 'apiece', 'every', 'a', 'an', 'one'}

def _率個數改寫(lines):
    if not 率個數成帳:
        return lines
    try:
        行們 = Z.讀行(lines)
    except Exception:
        return lines
    if len(lines) != len(行們):
        return lines
    簡 = lambda z: str(z).strip().lower()
    平 = lambda t: not any((isinstance(z, 呼) for z in t))
    事件主 = set()
    for _, t, _ in 行們:
        if not 平(t):
            continue
        if t.名 in 移轉字 and len(t) >= 4:
            事件主 |= {(單數(t[0]), 單數(t[2])), (單數(t[1]), 單數(t[2]))}
        elif (t.名 in B.流向 or t.名 == 'change') and len(t) >= 3:
            事件主.add((單數(t[0]), 單數(t[1])))
    率們 = [(k, t) for k, (_, t, _) in enumerate(行們) if t.名 == 'rate' and len(t) >= 4 and 平(t) and 是數(t[2]) and (簡(t[3]) in _每格字 or 單數(t[3]) == 單數(t[0]))]
    out = list(lines)
    for k, t in 率們:
        X, U = (單數(t[0]), 單數(t[1]))
        if sum((1 for _, s in 率們 if 單數(s[0]) == X and 單數(s[1]) == U)) != 1:
            continue
        個 = [s for _, s, _ in 行們 if s.名 == 'have' and len(s) >= 4 and 平(s) and (單數(s[1]) == X) and 是數(s[2]) and (簡(s[0]) not in ('-', '', '名值')) and (單數(s[0]) != X)]
        if len(個) != 1:
            continue
        C, n, 時 = (str(個[0][0]).strip(), str(個[0][2]).strip(), str(個[0][3]).strip())
        if (單數(C), U) not in 事件主:
            continue
        if any((s.名 == 'have' and len(s) >= 3 and 平(s) and (單數(s[0]) == 單數(C)) and (單數(s[1]) == U) for _, s, _ in 行們)):
            continue
        ln = out[k]
        q = min([p for p in (ln.find('"'), ln.find('「')) if p >= 0] or [len(ln)])
        if not re.match('\\s*rate\\(.*\\)\\s*\\.?\\s*$', ln[:q]):
            continue
        out[k] = f'have({C}, {t[1]}, mul({n}, {str(t[2]).strip()}), {時}). ' + ln[q:]
    return out
率買成帳 = '--不要A2率買成帳' not in _sys.argv
百分比移出 = '--不要A2百分比移出' not in _sys.argv
_百分字 = {'percent', '%', 'percentage'}

def _有百分(a, 起):
    return any((not isinstance(z, 呼) and str(z).strip().lower() in _百分字 for z in list(a)[起:]))
_買字 = re.compile('\\b(buy|buys|bought|purchase|purchased|purchases)\\b', re.I)
_錢字 = {'usd', 'dollar', 'dollars', 'money', '$'}

def _率買改寫(lines):
    if not 率買成帳:
        return lines
    try:
        行們 = Z.讀行(lines)
    except Exception:
        return lines
    if len(lines) != len(行們):
        return lines
    簡 = lambda z: str(z).strip().lower()
    平 = lambda t: not any((isinstance(z, 呼) for z in t))
    句 = lambda raw: (raw or '').split('"')[1] if (raw or '').count('"') >= 2 else raw or ''
    out = list(lines)

    def 頭尾(ln):
        q = min([p for p in (ln.find('"'), ln.find('「')) if p >= 0] or [len(ln)])
        return (ln[:q], ln[q:])
    for k, (_, t, raw) in enumerate(行們):
        if not (t.名 == 'rate' and len(t) == 4 and 平(t) and 是數(t[2])):
            continue
        主, U, 每 = (單數(t[0]), 單數(t[1]), 單數(t[3]))
        if 簡(t[3]) in _每格字 or 每 == 主 or (not _買字.search(句(raw))):
            continue
        if any((s.名 == 'buy' and len(s) >= 2 and 平(s) and (單數(s[0]) == 主) and (單數(s[1]) == U) for _, s, _ in 行們)):
            continue
        個 = [s for _, s, _ in 行們 if s.名 == 'have' and len(s) >= 3 and 平(s) and (單數(s[0]) == 主) and (單數(s[1]) == 每) and 是數(s[2])]
        if len(個) != 1:
            continue
        時 = str(個[0][3]).strip() if len(個[0]) >= 4 else '-'
        頭, 尾 = 頭尾(out[k])
        if not re.match('\\s*rate\\(.*\\)\\s*\\.?\\s*$', 頭):
            continue
        out[k] = f'buy({str(t[0]).strip()}, {str(t[1]).strip()}, mul(have({str(個[0][0]).strip()}, {str(個[0][1]).strip()}, ?, {時}), {str(t[2]).strip()})). ' + 尾
    錢們 = set()
    for _, t, _ in 行們:
        if t.名 == 'ask' and len(t) == 1 and isinstance(t[0], 呼) and (t[0].名 == 'have') and (len(t[0]) >= 2):
            t = t[0]
        if t.名 == 'have' and len(t) >= 2 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)) and (簡(t[1]) in _錢字):
            錢們.add((單數(t[0]), str(t[1]).strip()))
    for k, (_, t, raw) in enumerate(行們):
        是付 = t.名 == 'pay' and len(t) == 3 and 平(t) and 是數(t[2])
        是扣 = t.名 == 'change' and len(t) == 3 and 平(t[:2]) and isinstance(t[2], 呼) and (t[2].名 == 'neg') and (len(t[2]) == 1) and 是數(t[2][0])
        if not ((是付 or 是扣) and '$' in 句(raw)):
            continue
        單 = {u for 主, u in 錢們 if 主 == 單數(t[0])}
        if len(單) != 1 or 簡(t[1]) in _錢字:
            continue
        if 是扣 and any((j != k and s.名 not in ('ask',) and any((not isinstance(z, 呼) and 單數(z) == 單數(t[1]) for z in s)) for j, (_, s, _) in enumerate(行們))):
            continue
        頭, 尾 = 頭尾(out[k])
        if not re.match('\\s*(pay|change)\\(.*\\)\\s*\\.?\\s*$', 頭):
            continue
        if 是付:
            out[k] = f'pay({str(t[0]).strip()}, {str(t[1]).strip()}, {str(t[2]).strip()}, {單.pop()}). ' + 尾
        else:
            out[k] = f'change({str(t[0]).strip()}, {單.pop()}, neg({str(t[2][0]).strip()})). ' + 尾
    return out
剩買開 = '--不要A1十八剩買' not in _sys.argv

def _剩買物(X, 句們):
    from 分層.預算帳 import 剩買句
    return 剩買句(X, 句們)

def 答(lines):
    from 說式 import 數 as _說
    原卡 = list(lines)
    _本題報告 = []
    lines = _容器歸屬改寫(list(lines))
    lines = _率個數改寫(lines)
    lines = _率買改寫(lines)
    原卡 = 原卡 + [l for l in lines if l not in 原卡]
    行們 = Z.讀行(lines)
    asks = [t for _, t, _ in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], 呼)):
        return {'status': '拒', 'reason': '守恆帳本：問題不是剛好一個量'}
    Q = asks[0][0]
    if Q.名 != 'have' or len(Q) < 3 or isinstance(Q[0], 呼) or isinstance(Q[1], 呼) or (str(Q[2]).strip() not in _問):
        return {'status': '拒', 'reason': '守恆帳本：所求不是 have(主, 物, ?, 時點)'}
    事實 = [(i, t) for i, t, _ in 行們 if t.名 != 'ask']
    原行 = {i: raw for i, _, raw in 行們}
    流 = B.流向
    事件名 = 移轉字 | {'buy', 'sell', 'change'} | set(流)

    def 是製作(t):
        return 製作守門 and t.名 in 製作字 and (len(t) >= 4) and (not any((isinstance(z, 呼) for z in list(t)[:2]))) and any((isinstance(z, 呼) and z.名 in _需字 for z in list(t)[3:]))
    事件名 = 事件名 | {t.名 for _, t in 事實 if 是製作(t)}
    if not any((t.名 in 事件名 for _, t in 事實)):
        return {'status': '拒', 'reason': '守恆帳本：沒有事件'}
    帳 = 帳簿()
    邊 = Z.換算邊((事實_三 := [(i, t, '') for i, t in 事實]))
    _事 = dict(事實)
    邊 = [(A, Bw, _說.句數(_說.句字(str(_事[i][2]).strip(), 原行.get(i, '')), k), i) for A, Bw, k, i in 邊]
    東西 = set()
    for _, t in 事實:
        if t.名 in 事件名 | {'have'} and len(t) >= 3 and (not isinstance(t[1], 呼)):
            w = 單數(t[2] if t.名 in 移轉字 and len(t) >= 4 else t[1])
            東西.add(w)
            if ' of ' in w:
                東西.add(w.split(' of ')[0].strip())
    單價 = {}
    for i, t in 事實:
        if t.名 == 'price' and len(t) >= 2 and (not isinstance(t[0], 呼)):
            數 = [a for a in t[1:] if 是數(a)]
            位 = [a for a in t[1:] if not 是數(a) and (not isinstance(a, 呼))]
            if len(數) == 1:
                位w = 單數(位[0]) if 位 else 'dollar'
                if 單價每份 and (位w in 每字_價 or 位w == 單數(t[0]).split()[0] or 位w == 單數(t[0])):
                    位w = 'dollar'
                單價[單數(t[0])] = (_說.句數(_說.句字(str(數[0]).strip(), 原行.get(i, '')), 數值(數[0])), 位w, i)
    用 = set()
    買來的 = set()
    引用 = []
    連 = []
    事件中 = [False]
    當前原 = ['']
    有狀態帳 = set()
    用的物 = {}
    for _, t in 事實:
        if len(t) >= 2 and (not any((isinstance(z, 呼) for z in t[:2]))):
            w = t[2] if t.名 in 移轉字 and len(t) >= 4 and (not isinstance(t[2], 呼)) else t[1]
            for 主_ in [t[0], t[1]] if t.名 in 移轉字 and len(t) >= 4 else [t[0]]:
                用的物.setdefault(單數(主_), set()).add(單數(w))
    for 主_, 物們 in 用的物.items():
        for w in 物們:
            大 = [c for c in 物們 if Z._字頭子類(w, c) and (not set(w.split()[:-len(c.split())]) <= 單位前綴)]
            if len(大) == 1:
                帳.名.setdefault(主_, {})[w] = 大[0]
    if 單數(Q[1]) in 帳.名.get(單數(Q[0]), {}):
        return {'status': '拒', 'reason': '守恆帳本：問的是子類，但卡上有大類的帳，分不清'}
    try:

        def 值(x, 帳鍵=None, 深=0):
            if 深 > 20:
                raise 拒('引用太深')
            if not isinstance(x, 呼):
                s = str(x).strip().lower()
                if s in _問:
                    raise 拒('式子裡有空的未知')
                if s in 餘額字:
                    if 帳鍵 is None:
                        raise 拒(f'{s} 不知道是誰的餘額')
                    return 帳.現(帳鍵)
                try:
                    return _式(_說.句數(_說.句字(str(x).strip(), 當前原[0]), 數值(s)))
                except (ValueError, ZeroDivisionError):
                    raise 拒(f'不是數：{s}')
            n = x.名
            if n in ('add', 'sub', 'mul', 'div', 'neg'):
                v = [值(a, 帳鍵, 深 + 1) for a in x]
                if n == 'neg':
                    return _倍(v[0], -1)
                if n == 'add':
                    out = _式()
                    for a in v:
                        out = _加(out, a)
                    return out
                if n == 'sub':
                    out = v[0]
                    for a in v[1:]:
                        out = _加(out, a, -1)
                    return out
                if n == 'mul':
                    out = v[0]
                    for a in v[1:]:
                        if _常(out):
                            out = _倍(a, out[None])
                        elif _常(a):
                            out = _倍(out, a[None])
                        else:
                            raise 拒('未知乘未知')
                    return out
                if n == 'div':
                    out = v[0]
                    for a in v[1:]:
                        if not _常(a) or a[None] == 0:
                            raise 拒('除以未知或 0')
                        out = _倍(out, 1 / a[None])
                    return out
            if n == 'have' and len(x) >= 3 and (str(x[2]).strip() in _問) and (not isinstance(x[0], 呼)):
                k = 帳.鍵(x[0], x[1])
                引用.append((k, k[1]))
                時 = str(x[3]).strip().lower() if len(x) > 3 else '-'
                if 時 in 開始字:
                    return 帳.起(k)
                if 時 in 結束字:
                    return 帳.現(k) if 事件中[0] and 時 in 此刻字 else 帳.末(k)
                if 時點正規化:
                    if 時 in ('-', '') and 事件中[0] and (not 帳.事件數.get(k)):
                        return 帳.現(k)
                    e = 時點值(k, 時)
                    if e is not None:
                        return e
                raise 拒(f'引用的時點看不懂：{時}')
            ek = _印(呼(x.名, [a for a in x if str(a).strip() not in _問]))
            if ek in 帳.事件值:
                引用.append(帳.事件物[ek])
                return 帳.事件值[ek]
            if 引用事實值 and 事件中[0] and (n not in 事件名) and (n not in ('have', 'ask', 'equation')):
                v_ = _查事實值(x)
                if v_ is not None:
                    return v_
            raise 拒(f'引用看不懂：{_印(x)}')

        def _查事實值(x):
            位們 = [j for j, a in enumerate(x) if not isinstance(a, 呼) and str(a).strip() in _問]
            if len(位們) != 1 or any((isinstance(a, 呼) for a in x)):
                return None
            p = 位們[0]
            候 = [(i, t) for i, t in 事實 if t.名 == x.名 and len(t) == len(x) and 是數(t[p]) and all((j == p or (not isinstance(t[j], 呼) and 單數(t[j]) == 單數(x[j])) for j in range(len(x))))]
            if len(候) != 1:
                return None
            i, t = 候[0]
            用.add(i)
            return _式(_說.句數(_說.句字(str(t[p]).strip(), 原行.get(i, '')), 數值(str(t[p]).strip())))

        def 量(t, 位, 帳鍵=None):
            if 事件未知量 and (not isinstance(t[位], 呼)) and (str(t[位]).strip() in _問):
                return _式(**{f'事:{_印(t)}': 1})
            v = 值(t[位], 帳鍵)
            if _常(v) and 0 < v[None] < 1 and (not isinstance(t[位], 呼)):
                原 = 當前原[0]
                if 分數帳 and 帳鍵 is not None and _分數指餘.search(原):
                    return _倍(帳.現(帳鍵), v[None])
                if 分數帳 and 帳鍵 is not None and _分數指起.search(原):
                    return _倍(帳.起(帳鍵), v[None])
                raise 拒(f'{t.名} 的量是裸分數 {_印(t[位])}，不知道是幾分之幾還是幾個')
            return v

        def 記事件(t, v, k):
            ek = _印(呼(t.名, [a for j, a in enumerate(t) if not 是數(a) and (not isinstance(a, 呼)) and (not (事件未知量 and str(a).strip() in _問))]))
            帳.事件值[ek] = v
            帳.事件物 = getattr(帳, '事件物', {})
            帳.事件物[ek] = (k, k[1])

        def 收引用(k):
            for r, _ in 引用:
                if r is not None and r != k:
                    連.append((k, r))
            引用.clear()

        def 展開(主, 物):
            w = 單數(物)
            if ' of ' in w:
                頭, 尾 = [s.strip() for s in w.split(' of ', 1)]
                if 頭 in 容器字:
                    for A, Bw, k, i in 邊:
                        if A == 頭 and (Bw == 尾 or Z._字頭子類(尾, Bw)):
                            return (尾, k, i)
                    if 頭 == 'dozen':
                        return (尾, _說.換算常數('dozen', None, 12), None)
            return (w, F(1), None)
        步 = []
        步主 = []
        當前標籤 = [set()]
        標流入 = []

        def _標(s):
            s = str(s).strip().lower()
            return s[4:] if s.startswith('the ') else s

        def 事件標籤(n, a):
            起位 = 4 if n in 移轉字 else 3
            return {_標(z) for z in a[起位:] if not isinstance(z, 呼) and (not 是數(z)) and (str(z).strip() not in _問)} - {'-', ''}

        def 帳在(k, j):
            for s in range(j, -1, -1):
                if k in 步[s][1]:
                    return 步[s][1][k][1]
            return 帳.起(k)

        def 時點值(k, 時):
            m = re.fullmatch('(right before|right after|before|after|just after|just before)\\s+(.+)', 時)
            前 = bool(m) and 'before' in m.group(1)
            X = _標(m.group(2)) if m else _標(時)
            中 = [j for j, (標, _, _) in enumerate(步) if X in 標]
            if not 中 and 時點主詞 and m:
                主中 = [j for j, s in enumerate(步主) if s == X]
                中 = 主中 if len(主中) == 1 else []
            if not 中:
                if 前 and 事件中[0] and (X in 當前標籤[0]):
                    return 帳.現(k)
                return None
            if 中 != list(range(中[0], 中[-1] + 1)):
                raise 拒(f'時點 {時} 對到不連續的幾筆事件，分不清是哪一步')
            return 帳在(k, 中[0] - 1) if 前 else 帳在(k, 中[-1])

        def 句號(i):
            m = re.search('#(\\d+)\\s*$', 原行.get(i, ''))
            return int(m.group(1)) if m else None
        狀態 = []
        宣告未知 = set()
        每字 = {'each', 'per', 'apiece', 'every', 'per person', 'each one'}
        _見過 = set()
        for _i, _t in 事實:
            if _t.名 in 事件名:
                _k = (_t.名, tuple((str(z).strip().lower() for z in _t)))
                if _k in _見過:
                    raise 拒(f'{_t.名} 同一筆事件出現兩次（可能是重述），要時點標籤分開才算兩次')
                _見過.add(_k)
        方程行 = []
        for i, t in 事實:
            當前原[0] = 原行.get(i, '')
            n = t.名
            a = list(t)
            if 事件未知量 and n == 'equation' and (len(a) == 2):
                方程行.append((i, t))
                continue
            if n in 事件名 and any((str(z).strip().lower() in 每字 for z in a if not isinstance(z, 呼))):
                raise 拒(f'{n} 帶 each／per（每人各幾個），要乘人數，這輪不猜')
            事件中[0] = True
            前快 = dict(帳.目前)
            前數 = dict(帳.事件數)
            當前標籤[0] = 事件標籤(n, a) if n in 事件名 else set()
            if 百分比移出 and n in 事件名 and (not (n in 流 and 流[n] < 0)) and _有百分(a, 3 if n in 移轉字 else 2):
                raise 拒(f'{n} 的量寫 percent，不知道是誰的百分之幾')
            if 百分比移出 and n in 流 and (流[n] < 0) and (len(a) >= 4) and (not any((isinstance(z, 呼) for z in a[:2]))) and _有百分(a, 3):
                p = 值(a[2])
                if not _常(p):
                    raise 拒(f'{n} 的百分比不是常數')
                標 = 事件標籤(n, a) - _百分字
                候 = [(k_, v_) for 主_, 標_, k_, v_ in 標流入 if 主_ == 單數(a[0]) and 標 and 標_ & 標]
                if len(候) != 1:
                    raise 拒(f'{n} 的 {Z._分(p[None])} percent 對不到剛好一筆同主人、同時點標籤的流入（{len(候)} 筆）')
                k, 底 = 候[0]
                v = _倍(底, p[None] / 100)
                帳.動(k, _倍(v, 流[n]))
                記事件(t, v, k)
                用.add(i)
                收引用(k)
            elif 是製作(t):
                k成 = 帳.鍵(a[0], a[1])
                v = 量(t, 2, k成)
                for z in a[3:]:
                    if not (isinstance(z, 呼) and z.名 in _需字):
                        continue
                    zz = list(z)
                    if len(zz) == 2 and (not isinstance(zz[0], 呼)):
                        kz = 帳.鍵(a[0], zz[0])
                        qv = 值(zz[1], kz)
                    elif len(zz) == 3 and (not any((isinstance(y, 呼) for y in zz[:2]))):
                        kz = 帳.鍵(zz[0], zz[1])
                        qv = 值(zz[2], kz)
                    else:
                        raise 拒(f'製作的原料寫法看不懂：{_印(z)}')
                    帳.需.append((kz, qv, 帳.現(kz), 單數(a[1])))
                    if z.名 != 'tool':
                        帳.動(kz, _倍(qv, -1))
                    連.append((k成, kz))
                帳.動(k成, v)
                記事件(t, v, k成)
                用.add(i)
                收引用(k成)
            elif n in 移轉字 and len(a) >= 4 and (not any((isinstance(z, 呼) for z in a[:3]))):
                甲 = 帳.鍵(a[0], a[2])
                乙 = 帳.鍵(a[1], a[2])
                v = 量(t, 3, 甲)
                帳.動(甲, _倍(v, -1))
                帳.動(乙, v)
                記事件(t, v, 甲)
                用.add(i)
                連.append((甲, 乙))
                收引用(甲)
            elif n in ('buy', 'sell') and len(a) >= 3 and (not any((isinstance(z, 呼) for z in a[:2]))) and (是數(a[2]) or isinstance(a[2], 呼)):
                物, 每, 行 = 展開(a[0], a[1])
                k = 帳.鍵(a[0], 物)
                v = 量(t, 2, k)
                號 = 1 if n == 'buy' else -1
                帳.動(k, _倍(v, 號 * 每))
                記事件(t, v, k)
                用.add(i)
                if 行 is not None:
                    用.add(行)
                p = 單價.get(單數(a[1])) or 單價.get(物)
                if p:
                    錢 = 帳.鍵(a[0], p[1])
                    帳.動(錢, _倍(v, -號 * p[0]))
                    用.add(p[2])
                    買來的.add(k)
                    連.append((k, 錢))
                收引用(k)
            elif n == 'change' and len(a) >= 3 and (not any((isinstance(z, 呼) for z in a[:2]))):
                k = 帳.鍵(a[0], a[1])
                v = 值(a[2], k)
                帳.動(k, v)
                記事件(t, v, k)
                用.add(i)
                收引用(k)
            elif n in 流 and len(a) >= 3 and (not any((isinstance(z, 呼) for z in a[:2]))) and (是數(a[2]) or isinstance(a[2], 呼)):
                物 = a[1]
                if len(a) >= 4 and (not isinstance(a[3], 呼)) and set(單數(a[3]).split()) & Z.可分單位 and (not set(單數(a[1]).split()) & Z.可分單位):
                    物 = a[3]
                k = 帳.鍵(a[0], 物)
                v = 量(t, 2, k)
                帳.動(k, _倍(v, 流[n]))
                記事件(t, v, k)
                用.add(i)
                收引用(k)
                if 流[n] > 0:
                    標流入.append((單數(a[0]), 當前標籤[0], k, v))
            if n in 事件名:
                步.append((當前標籤[0], {k: (前快.get(k, 帳.起(k)), q) for k, q in 帳.目前.items() if 帳.事件數.get(k, 0) != 前數.get(k, 0)}, i))
                步主.append(_標(單數(a[0])) if a and (not isinstance(a[0], 呼)) else '')
            if n == 'have' and len(a) >= 3 and (not any((isinstance(z, 呼) for z in a[:2]))):
                事件中[0] = False
                if str(a[2]).strip() in _問:
                    宣告未知.add(帳.鍵(a[0], a[1]))
                    用.add(i)
                    continue
                時 = str(a[3]).strip().lower() if len(a) > 3 else '-'
                if 時 in ('-', 'each', '') and 單數(a[0]) in 東西 and 是數(a[2]):
                    continue
                狀態.append((i, t, 時))
        事件中[0] = False
        for i, t in 方程行:
            當前原[0] = 原行.get(i, '')
            帳.方程.append(_加(值(t[0]), 值(t[1]), -1))
            參 = [r for r, _ in 引用 if r is not None]
            連.extend(((參[0], r) for r in 參[1:]))
            引用.clear()
            用.add(i)
        多起 = {}
        if 同帳多起:
            for i, t, 時 in 狀態:
                if 時 in 開始字:
                    多起.setdefault(帳.鍵(t[0], t[1]), []).append(i)
            多起 = {k: v for k, v in 多起.items() if len(v) > 1}
            for k, 行號 in 多起.items():
                句們 = ' '.join({s for j in 行號 for s in re.findall('"([^"]*)"', 原行.get(j, ''))})
                數們 = [str(_事[j][2]).strip() for j in 行號]
                if not all((是數(x) for x in 數們)):
                    raise 拒(f'{k[0]} 的 {k[1]} 有 {len(行號)} 行期初，值不是字面數，分不出是加總還是重述')
                for x in set(數們):
                    if len(re.findall(f'(?<![\\d.]){re.escape(x)}(?![\\d.]|/\\d)', 句們)) < 數們.count(x):
                        raise 拒(f'{k[0]} 的 {k[1]} 有 {len(行號)} 行期初，原句的 {x} 不夠分（可能是同一件事重寫）')
        起和 = {}
        for i, t, 時 in 狀態:
            k = 帳.鍵(t[0], t[1])
            當前原[0] = 原行.get(i, '')
            v = 值(t[2], k)
            for r, 物 in 引用:
                if 物 != k[1] and (not Z._字頭子類(物, k[1])) and (not Z._字頭子類(k[1], 物)):
                    raise 拒(f'{k[0]} 的 {k[1]} 引用了 {物}，單位對不上')
            收引用(k)
            有狀態帳.add(k)
            if 時 in 開始字 and k in 多起:
                起和[k] = _加(起和[k], v) if k in 起和 else v
            elif 時 in 開始字:
                帳.方程.append(_加(帳.起(k), v, -1))
            elif 時 in 結束字:
                帳.方程.append(_加(帳.末(k), v, -1))
            elif 時 in ('-', ''):
                if 帳.事件數.get(k):
                    事件句 = [句號(j) for _, 變, j in 步 if k in 變]
                    我句 = 句號(i)
                    原 = 原行.get(i, '').lower()
                    if not (時點正規化 and 我句 is not None and 事件句 and (None not in 事件句) and (我句 < min(事件句)) and (not re.search('\\b(now|left|remain\\w*|still|after|currently)\\b', 原))):
                        raise 拒(f'{k[0]} 的 {k[1]} 有事件，但狀態沒寫是起還是末')
                帳.方程.append(_加(帳.起(k), v, -1))
            else:
                e = 時點值(k, 時) if 時點正規化 else None
                if e is None and 時點正規化 and (時 in _末別名):
                    e = 帳.末(k)
                if e is None:
                    raise 拒(f'狀態的時點看不懂：{時}')
                帳.方程.append(_加(e, v, -1))
            用.add(i)
        for k, v in 起和.items():
            帳.方程.append(_加(帳.起(k), v, -1))
        零帳 = 帳.沒說就是零({帳.鍵(t[0], t[1]) for _, t, _ in 狀態} | 宣告未知)
        有事件帳 = set(帳.目前)
        帳.結帳(有狀態帳)
        if 負餘額守門:
            起知 = {帳.鍵(t[0], t[1]) for _, t, 時_ in 狀態 if 時_ in 開始字} | set(零帳)
            for k, 量們 in getattr(帳, '序', {}).items():
                if k not in 起知 or len(量們) < (1 if 製作守門 else 2) or (not all((_常(q) for q in 量們))):
                    continue
                try:
                    s = _解(帳.方程, 帳.起(k))
                except 拒:
                    continue
                for q in 量們:
                    s += q[None]
                    if s < 0:
                        _因 = f'{k[0]} 的 {k[1]} 照卡上順序中途變成負的（{Z._分(s)}），順序或數量有問題'
                        from 分層 import 守門只報告 as _只報
                        if _只報.放('帳本負餘額', Z._分(s), _因, 積木='守恆帳本'):
                            _本題報告.append(_只報.一筆('帳本負餘額', Z._分(s), _因))
                            break
                        raise 拒(_因)
        for kz, qv, 前, 成 in 帳.需:
            try:
                有 = _解(帳.方程, 前)
                要 = _解(帳.方程, qv)
            except 拒:
                raise 拒(f'做 {成} 要的 {kz[0]} 的 {kz[1]} 當時有多少不知道，分不出做不做得成')
            if 有 < 要:
                raise 拒(f'做 {成} 要 {kz[0]} 的 {kz[1]} {Z._分(要)}，當時只有 {Z._分(有)}，原料沒到齊，整筆不成立')
        主 = 單數(Q[0])
        時 = str(Q[3]).strip().lower() if len(Q) > 3 else '-'
        起問 = 時 in 開始字
        if 所求唯一主人 and 主 in ('-', '所求') and (時 in ('-', '') or 時 in 結束字):
            問句 = ' '.join(re.findall('"([^"]*)"', next((raw for _, t, raw in 行們 if t.名 == 'ask'), '')))
            U_ = 單數(Q[1])
            主們 = {k[0] for k in 帳.事件數 if k[0] not in ('-', '所求') and (k[1] == U_ or Z._字頭子類(k[1], U_) or Z._字頭子類(U_, k[1]))}
            if len(主們) == 1 and _狀態問.search(問句) and (not _非狀態問.search(問句)):
                候主 = 主們.pop()
                動作問 = re.search('\\b(did|does|do)\\b', 問句) and (not re.search('\\b(have|has|had|left|remain\\w*)\\b', 問句, re.I))
                k_ = 帳.鍵(候主, Q[1])
                流們 = getattr(帳, '序', {}).get(k_, [])
                全帳 = {k for k in set(帳.目前) | set(有狀態帳) | set(帳.事件數) if k[0] not in ('-', '所求')}
                鄰_ = {}
                for a_, b_ in 連:
                    鄰_.setdefault(a_, set()).add(b_)
                    鄰_.setdefault(b_, set()).add(a_)
                看_ = {k for k in 全帳 if k[0] == 候主}
                堆_ = list(看_)
                while 堆_:
                    for y in 鄰_.get(堆_.pop(), ()):
                        if y not in 看_:
                            看_.add(y)
                            堆_.append(y)
                同族 = [k for k in 全帳 if k[0] != 候主 and k[1].split()[-1:] == U_.split()[-1:]]
                if 全帳 - 看_ or 同族:
                    流們, 動作問 = ([], True)

                def _正(q):
                    try:
                        return _解(帳.方程, q) > 0
                    except 拒:
                        return False
                if not 動作問 or (k_ not in 有狀態帳 and 流們 and all((_正(q) for q in 流們))):
                    主 = 候主
                    Q = 呼(Q.名, [主] + list(Q)[1:])
        目鍵 = 帳.鍵(Q[0], Q[1])
        指定 = None
        if not 起問 and 時 not in 結束字 and (時 not in ('-', '')):
            if 時點正規化 and 時 in _末別名:
                時 = 'end'
            elif 時點正規化 and re.match('still\\b', 時):
                時 = 'end'
            elif 時點正規化 and (指定 := 時點值(目鍵, 時)) is not None:
                pass
            else:
                raise 拒(f'所求的時點看不懂：{時}')
        鄰 = {}
        for a_, b_ in 連:
            鄰.setdefault(a_, set()).add(b_)
            鄰.setdefault(b_, set()).add(a_)
        種 = {k for k in set(帳.目前) | {目鍵} if k[0] == 主}
        看, 堆 = (set(種), list(種))
        while 堆:
            for y in 鄰.get(堆.pop(), ()):
                if y not in 看:
                    看.add(y)
                    堆.append(y)
        U0 = 目鍵[1]
        for k in sorted(set(帳.目前), key=str):
            if k in 看 or k in 有狀態帳:
                continue
            if k[1] == U0 or Z._字頭子類(k[1], U0) or Z._字頭子類(U0, k[1]):
                raise 拒(f'{k[0]} 的 {k[1]} 只有流量、跟所求沒連線，可能流到所求那邊，證明不了無關')
        樹 = []
        if 目鍵 in 帳.目前 or 目鍵 in 帳.事件數 or any((帳.鍵(t[0], t[1]) == 目鍵 for _, t, _ in 狀態)):
            目標 = 指定 if 指定 is not None else 帳.起(目鍵) if 起問 else 帳.末(目鍵)
            x = _解(帳.方程, 目標)
            樹 = [f"{主}.{目鍵[1]}@{(時 if 指定 is not None else '起' if 起問 else '末')} ＝ {Z._分(x)}（帳本聯立）"]
        elif 指定 is not None:
            raise 拒(f'所求問 {時} 的餘額，但 {主} 的 {目鍵[1]} 卡上沒有帳')
        else:
            庫 = Z.具名量庫()
            U = 單數(Q[1])
            家 = list({v: (主, v) for v in 帳.名.get(主, {}).values()}.items())
            小計 = []
            for 物, k in 家:
                if 物 == U:
                    continue
                r = Z.換算(物, U, 邊)
                if r is None and 上位類合計:
                    from 常識 import 集合 as _集
                    q_ = _集.屬於(物, U)
                    容_ = {單數(str(t[0])) for _, t in 事實 if t.名 == 'rate' and len(t) >= 1}
                    if q_.get('值') == 1 and q_.get('方式') == '類' and (not {單數(物), 單數(U)} & 容_):
                        r = (F(1), set(), '上位類')
                if r is None:
                    if k in 買來的:
                        continue
                    raise 拒(f'{主} 的 {物} 換不成 {U}，不知道該不該算進去')
                係, 行, 路 = r
                v = _解(帳.方程, 帳.起(k) if 起問 else 帳.末(k))
                if 期數換算 and _率換期數(行, U, 事實):
                    if 帳.事件數.get(k):
                        raise 拒(f'{主} 的 {物} 帳上有自己的事件，不全是率累積的，不能 ÷ 率換成 {U} 的期數')
                    if (v * 係).denominator != 1:
                        raise 拒(f'用率換成的 {U} 期數不是整數（{Z._分(v * 係)}）')
                用 |= 行
                小計.append(庫.存(f"{主}.{物}@{('起' if 起問 else '末')}→{U}", v * 係, sorted(行) or [f'{主} 的 {物} 帳'], f'帳本結算後換算 {路}（×{Z._分(係)}）', 主, 時))
            if not 小計:
                raise 拒(f'所求的帳（{主} 的 {U}）卡上沒有，也沒有換得過去的帳')
            名 = 庫.存(f'{主}.{U}@{時}', sum((庫.值(n) for n in 小計)), 小計, '相加', 主, 時)
            x = 庫.值(名)
            樹 = 庫.樹(名)
    except 拒 as e:
        return {'status': '拒', 'reason': f'守恆帳本：{e}'}
    for i, t in 事實:
        if 剩買開 and t.名 == 'price' and (i not in 用) and any((p[2] == i for p in 單價.values())) and _剩買物(單數(t[0]), list(原行.values())):
            return {'status': '拒', 'reason': f'守恆帳本：{單數(t[0])} 的單價沒用到，原句說拿剩下的錢盡量買（個數＝剩 ÷ 單價 取整）［缺積木：交 預算帳 剩買］'}
        if i in 用 or (t.名 in ('price',) and any((p[2] == i for p in 單價.values()))):
            continue
        if t.名 == 'have' and len(t) >= 3 and (單數(t[0]) in 東西):
            if any((i == e[3] for e in 邊)) and i not in 用:
                return {'status': '拒', 'reason': f'守恆帳本：有換算沒用到（{_印(t)[:40]}）'}
            continue
        if any((是數(a) for a in t)) or any((isinstance(a, 呼) for a in t)):
            return {'status': '拒', 'reason': f'守恆帳本：有事實讀不懂或沒用到（{t.名}）'}
    if x <= 0:
        return {'status': '拒', 'reason': '守恆帳本：答案不是正數'}
    if Z.非整數不行(x, Q[1]):
        return {'status': '拒', 'reason': f'守恆帳本：{單數(Q[1])} 的個數不是整數'}
    _r = _說.交({'status': 'ok', 'value': Z._分(x), '積木': '守恆帳本', '樹': 樹}, 原卡, x, 格式=Z._分)
    if _本題報告:
        from 分層 import 守門只報告 as _只報
        _r = _只報.附(_r, list(_本題報告))
    return _r
