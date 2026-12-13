# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
原拆解檔 = HERE / '使用者示範拆解.md'
輸出檔 = HERE / '示範拆解_螺旋語.md'
ARITY = {'+': 2, '-': 2, '*': 2, '/': 2, '=': 2, '≤': 2, '人': 2, '新': 2, '設': 1, '事': 2, '問': 1, '量': 2, '速率': 1, '規格': 1, '包數': 1, '耗時': 2, '高': 1, '個數': 1, '金額': 2, '交貨': 1, '失敗': 1, '居住': 2, '賣': 4, '走': 2, '注水': 2, '增加': 2, '滿': 1}
運算 = {'+', '-', '*', '/'}
比較 = {'=', '≤'}
_TOK = re.compile('\\s*(<=|≤|=|[()+\\-*/,]|[^\\s()+\\-*/,=<≤]+)')

def 切詞(s):
    out, pos = ([], 0)
    s = s.rstrip()
    while pos < len(s):
        m = _TOK.match(s, pos)
        if not m:
            raise ValueError(f'切不開：{s[pos:pos + 10]!r}')
        out.append(m.group(1))
        pos = m.end()
    return out

class _中綴:

    def __init__(self, s):
        self.t = ['≤' if x == '<=' else x for x in 切詞(s)]
        self.i = 0

    def 看(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def 取(self):
        x = self.t[self.i]
        self.i += 1
        return x

    def 式(self):
        e = self.加()
        if self.看() in 比較:
            op = self.取()
            e = [op, e, self.加()]
        return e

    def 加(self):
        e = self.乘()
        while self.看() in ('+', '-'):
            op = self.取()
            e = [op, e, self.乘()]
        return e

    def 乘(self):
        e = self.原()
        while self.看() in ('*', '/'):
            op = self.取()
            e = [op, e, self.原()]
        return e

    def 原(self):
        x = self.取()
        if x == '(':
            e = self.加()
            if self.取() != ')':
                raise ValueError('括號沒關')
            return e
        if self.看() == '(':
            self.取()
            args = [self.加()]
            while self.看() == ',':
                self.取()
                args.append(self.加())
            if self.取() != ')':
                raise ValueError('呼叫括號沒關')
            if ARITY.get(x) != len(args):
                raise ValueError(f'概念 {x} 登記 {ARITY.get(x)} 個參數，這裡給 {len(args)}；先登記 ARITY')
            return [x] + args
        return x

    def 完(self):
        if self.i != len(self.t):
            raise ValueError('多餘的詞：' + ' '.join(self.t[self.i:]))

def 讀中綴(s):
    p = _中綴(s)
    e = p.式()
    p.完()
    return e

def 印(e):
    if isinstance(e, str):
        return e
    return '(' + ' '.join((印(x) for x in e)) + ')'

def 讀螺旋(s):
    t = re.findall('\\(|\\)|[^\\s()]+', s)
    pos = 0

    def go():
        nonlocal pos
        x = t[pos]
        pos += 1
        if x == '(':
            lst = []
            while t[pos] != ')':
                lst.append(go())
            pos += 1
            return lst
        if x == ')':
            raise ValueError('多一個 )')
        return x
    e = go()
    if pos != len(t):
        raise ValueError('括號外還有東西')
    return e

def 平(e):
    if isinstance(e, str):
        return [e]
    out = []
    for x in e:
        out += 平(x)
    return out

def 螺旋轉波蘭(s):
    return ' '.join(平(讀螺旋(s)))

def 波蘭轉螺旋(s):
    t = s.split()
    pos = 0

    def go():
        nonlocal pos
        x = t[pos]
        pos += 1
        n = ARITY.get(x, 0)
        if n == 0:
            return x
        return [x] + [go() for _ in range(n)]
    e = go()
    if pos != len(t):
        raise ValueError('波蘭式多出詞：' + ' '.join(t[pos:]))
    return 印(e)

def _字母(i):
    return chr(ord('A') + i)

def 轉程式(文字):
    行 = [l.strip() for l in 文字.strip().splitlines() if l.strip() and (not l.strip().startswith('#'))]
    類序, 成員數 = ([], {})
    人名 = {}
    for l in 行:
        h, _, rest = l.partition(' ')
        if h == '人':
            人名[rest.strip()] = rest.strip()
            類序.append(rest.strip()) if rest.strip() not in 類序 else None
            成員數[rest.strip()] = 1
        elif h == '新':
            c = rest.strip()
            if c not in 類序:
                類序.append(c)
            成員數[c] = 成員數.get(c, 0) + 1
    字 = {c: _字母(i) for i, c in enumerate(類序)}

    def 代號(c, n=None):
        return 字[c] + (str(n) if 成員數[c] > 1 else '')

    def 換名(e):
        if isinstance(e, str):
            if e in 人名:
                return 代號(人名[e])
            m = re.fullmatch('(.+)\\.(\\d+)', e)
            if m and m.group(1) in 成員數 and (m.group(1) not in 人名):
                if not 1 <= int(m.group(2)) <= 成員數[m.group(1)]:
                    raise ValueError(f'{e} 超過宣告個數')
                return 代號(m.group(1), m.group(2))
            return e
        return [e[0]] + [換名(x) for x in e[1:]]
    宣告, 中間, 問 = ([], [], [])
    seen = {}
    for l in 行:
        h, _, rest = l.partition(' ')
        rest = rest.strip()
        if h == '人':
            宣告.append(['人', 代號(rest), rest])
        elif h == '新':
            seen[rest] = seen.get(rest, 0) + 1
            宣告.append(['新', 代號(rest, seen[rest]), rest])
        elif h == '設':
            for x in rest.split():
                宣告.append(['設', x])
        elif h == '事':
            t, _, expr = rest.partition(' ')
            中間.append(['事', t, 換名(讀中綴(expr))])
        elif h == '等':
            中間.append(換名(讀中綴(rest)))
        elif h == '問':
            問.append(['問', 換名(讀中綴(rest))])
        else:
            raise ValueError(f'看不懂的行首：{l}')
    改名 = []
    for c in 類序:
        if 成員數[c] > 1:
            改名.append(f'{c}：{字[c]} → ' + '、'.join((f'{字[c]}{k}' for k in range(1, 成員數[c] + 1))))
    return ([印(e) for e in 宣告 + 中間 + 問], 改名)

class _無值(Exception):
    pass

def _葉(e):
    return isinstance(e, str) or e[0] not in 運算 | 比較

def _數(s):
    try:
        return Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None

def 算(e, env):
    if isinstance(e, str):
        v = _數(e)
        if v is not None:
            return v
        if e in env:
            return env[e]
        raise _無值(e)
    if e[0] in 運算:
        a, b = (算(e[1], env), 算(e[2], env))
        return {'+': a + b, '-': a - b, '*': a * b, '/': a / b if b else None}[e[0]]
    k = 印(e)
    if k in env:
        return env[k]
    raise _無值(k)

def _葉們(e, acc):
    if isinstance(e, str):
        if _數(e) is None:
            acc.append(e)
    elif e[0] in 運算 | 比較:
        for x in e[1:]:
            _葉們(x, acc)
    else:
        acc.append(印(e))
    return acc

def 解(螺旋行):
    es = [讀螺旋(l) for l in 螺旋行]
    env, 問 = ({}, None)
    eqs = []
    for e in es:
        if isinstance(e, str):
            continue
        if e[0] in 比較:
            eqs.append(e)
        elif e[0] == '問':
            問 = e[1]
    for _ in range(50):
        動 = False
        for e in eqs:
            未 = sorted({k for k in _葉們(e, []) if k not in env})
            if len(未) != 1:
                continue
            k = 未[0]

            def g(v):
                env2 = dict(env)
                env2[k] = Fraction(v)
                return 算(e[1], env2) - 算(e[2], env2)
            g0, g1, g2 = (g(0), g(1), g(2))
            if g1 - g0 == 0 or g2 - g1 != g1 - g0:
                continue
            env[k] = -g0 / (g1 - g0)
            動 = True
        if not 動:
            break
    v = 算(問, env)
    return int(v) if v.denominator == 1 else float(v)
範例 = [('一', 'train-46', 1920, '\n設 a b aw bw p pm\n等 a = 20\n等 b = 3*a\n等 aw = a*6\n等 bw = b*6\n等 p = aw+bw\n等 pm = p*4\n問 pm\n'), ('二', 'train-144', 8, '\n新 butcher\n新 butcher\n新 butcher\n設 a\n事 t1 交貨(butcher.1)\n事 t2 交貨(butcher.2)\n事 t3 交貨(butcher.3)\n等 規格(package) = 4\n等 包數(butcher.1) = 10\n等 包數(butcher.2) = 7\n等 包數(butcher.3) = a\n等 總貨重 = (包數(butcher.1)+包數(butcher.2)+包數(butcher.3))*規格(package)\n等 總貨重 = 100\n問 a\n'), ('三', 'train-213', 250, '\n人 Mike\n人 Ted\n等 量(Mike,t1) = 50\n等 量(Ted,t1) = 量(Mike,t1)*2\n等 量(Mike,t2) = 60\n等 量(Ted,t2) = 量(Mike,t2)-20\n等 總共 = 量(Mike,t1)+量(Ted,t1)+量(Mike,t2)+量(Ted,t2)\n問 總共\n'), ('四', 'train-870', 5, '\n新 cake\n事 t1 失敗(oven)\n等 耗時(assemble,usual) = 1\n等 耗時(bake,usual) = 1.5\n等 耗時(decorate,usual) = 1\n等 耗時(assemble,t1) = 耗時(assemble,usual)\n等 耗時(bake,t1) = 耗時(bake,usual)*2\n等 耗時(decorate,t1) = 耗時(decorate,usual)\n等 總共 = 耗時(assemble,t1)+耗時(bake,t1)+耗時(decorate,t1)\n問 總共\n'), ('五', 'train-983', 3, '\n人 Carter\n新 dog\n人 Betty\n等 高(dog.1) = 24\n等 高(Carter) = 2*高(dog.1)\n等 高(Betty) = 高(Carter)-12\n問 高(Betty)/12\n'), ('六', 'train-1009', 25, '\n新 island\n新 alligator\n事 t1 居住(alligator.1,island.1)\n等 雄 = 0.5*個數(alligator.1)\n等 雌 = (1-0.5)*個數(alligator.1)\n等 幼 = 0.4*雌\n等 成雌 = (1-0.4)*雌\n等 成雌 = 15\n問 雄\n'), ('七', 'train-1107', 2, '\n人 Roman\n人 Dorothy\n新 coin\n設 a\n事 t2 賣(Roman,Dorothy,coin.1,3)\n等 金額(Roman,t1) = 0\n等 金額(Roman,t2) = 12\n等 收入 = 金額(Roman,t2)-金額(Roman,t1)\n等 單價 = 收入/3\n等 20 = a*單價\n等 剩 = a-3\n問 剩\n'), ('八', 'train-1313', 55, '\n人 Frank\n新 maze\n設 x\n事 t1 走(Frank,maze.1)\n等 平均前 = 50\n等 總前 = 平均前*4\n等 平均後 = (總前+45+x)/(4+1)\n等 平均後 <= 60\n問 x\n'), ('九', 'train-1627', 390, '\n新 hose\n新 hose\n事 t1 注水(hose.1,pool)\n事 t2 增加(hose.2,pool)\n事 t3 滿(pool)\n等 速率(hose.1) = 50\n等 速率(hose.2) = 70\n等 量(pool,t1) = 0\n等 量(pool,t2) = 量(pool,t1)+速率(hose.1)*3\n等 量(pool,t3) = 量(pool,t2)+(速率(hose.1)+速率(hose.2))*2\n問 量(pool,t3)\n')]
倉鼠詞層 = '__internal__/詞層'
語法根 = '__internal__/語法模組'

def _卡(*行):
    return [l if '"' in l else l + '. "x" #1' for l in 行]
倉鼠卡 = {'一': ('直', _卡('have(piano, minute, 20, day)', 'have(violin, minute, mul(3, have(piano, minute, ?, day)), day)', 'ask(mul(mul(add(have(piano, minute, ?, day), have(violin, minute, ?, day)), 6), 4))')), '二': ('序', _卡('have(owner, butcher, 3, -)', 'have(package, pound, 4, -)', 'have(first butcher, package, 10, delivered)', 'have(second butcher, package, 7, delivered)', 'have(three butchers, pound, 100, delivered)', 'ask(have(third butcher, package, ?, delivered))')), '三': ('直', _卡('have(mike, seed, 50, morning)', 'have(ted, seed, mul(2, have(mike, seed, ?, morning)), morning)', 'have(mike, seed, 60, afternoon)', 'have(ted, seed, sub(have(mike, seed, ?, afternoon), 20), afternoon)', 'ask(add(add(have(mike, seed, ?, morning), have(ted, seed, ?, morning)), add(have(mike, seed, ?, afternoon), have(ted, seed, ?, afternoon))))')), '四': ('直', _卡('have(assemble, hour, 1, usual)', 'have(bake, hour, 1.5, usual)', 'have(decorate, hour, 1, usual)', 'have(bake, hour, mul(2, have(bake, hour, ?, usual)), failed day)', 'ask(add(add(have(assemble, hour, ?, usual), have(bake, hour, ?, failed day)), have(decorate, hour, ?, usual)))')), '五': ('直', _卡('have(dog, inch, 24, -)', 'have(carter, inch, mul(2, have(dog, inch, ?, -)), -)', 'have(betty, inch, sub(have(carter, inch, ?, -), 12), -)', 'ask(div(have(betty, inch, ?, -), 12))')), '六': ('直', _卡('equation(mul(sub(1, 0.4), mul(0.5, have(alligator, alligator, ?, -))), 15)', 'ask(mul(0.5, have(alligator, alligator, ?, -)))')), '七': ('直', _卡('equation(mul(have(roman, coin, ?, start), div(12, 3)), 20)', 'ask(sub(have(roman, coin, ?, start), 3))')), '八': ('直', _卡('have(frank, minute, 45, now)', 'equation(div(add(add(mul(4, 50), 45), have(frank, minute, ?, more)), 5), 60)', 'ask(have(frank, minute, ?, more))')), '九': ('直', _卡('have(pool, gallon, 0, t1)', 'rate(hose a1, gallon, 50, hour)', 'rate(hose a2, gallon, 70, hour)', 'have(pool, gallon, add(have(pool, gallon, ?, t1), mul(rate(hose a1, gallon, ?, hour), 3)), t2)', 'have(pool, gallon, add(have(pool, gallon, ?, t2), mul(add(rate(hose a1, gallon, ?, hour), rate(hose a2, gallon, ?, hour)), 2)), t3)', 'ask(have(pool, gallon, ?, t3))'))}
缺詞表 = {'一': [('每天→每週→每月 的累積鏈（速率×天數×週數）', '式乘×2＋式加（已有）；缺的是『把 a→aw→pm 的單位換算自動寫成鏈』，可由 時間鏈詞＋換算行 組出；這裡用式直接寫，沒缺詞')], '二': [], '三': [('同時 while／twice as much（倍數）', '倍數＝式乘（已有）、比較少 20＝式減（已有），不缺')], '四': [('平常值覆寫（usually → 某日覆寫）', '擁有（usual 時點）＋擁有（failed day 時點，值寫成 式乘(2, usual 那格)）；缺『自動把沒覆寫的步驟沿用 usual』的詞：可由 方程（失敗日＝usual）＋比較倍 組出')], '五': [('符號單位換算 "→ft（問 in feet）', '已有 單位走一步（單位搜尋）可算，但本卡 `have(foot, inch, 12)`＋ask(have(betty, foot, ?)) 被拒『所求的期初未知』；可組詞『換單位』＝式除(量, 換算格)（已有 式除），這裡直接用 div(…, 12)')], '六': [('補集猜測 juveniles→adult＝(1−0.4)×雌', '已有 方程反推詞／反解（equation＋ask）、式剩下（1−r）；子集鏈詞 的反向（已知子集求母體）沒有：可由 子集比例鏈詞（正向）＋方程反推詞 組出')], '七': [('交易事件→單價＝收入÷件數、總值＝a×單價', '已有 式除、方程反推詞；試過 sell(roman, dorothy, coin, 3, 12, dollar) 被拒『(疑 歧義 多值 buy／sell)』，缺詞『賣出單價』＝式除(收入, 件數)（可由 收入詞／購買的反向＋式除 組出）；起始 $0 預設也要詞『未提＝0』')], '八': [('平均反推總量、進行中的那一份＋1、≤ 取邊界', '已有 式乘／式加／式除／方程反解；≤ 的『取最大』沒有詞（用 equation 取邊界＝60 後反解）；可由 比跳（≤ 守門）＋方程 組出')], '九': [('增加來源（add another hose 時速率相加）、容器預設空', '式加（速率A1＋A2，已有）＋擁有 0（已有）＋加積（已有，期初＋速率×時間）；不缺')]}

def 倉鼠跑(號):
    import os
    import subprocess
    sys.dont_write_bytecode = True
    for p in (倉鼠詞層, 語法根, 語法根 + '\\資訊句', 語法根 + '\\正版卡'):
        if p not in sys.path:
            sys.path.insert(0, p)
    import 組譯 as A
    import 詞表 as W
    模, 卡 = 倉鼠卡[號]
    if 模 == '序':
        import 序數餘量詞 as SO
        局 = SO.讀(卡)
        e = SO.編(局, 卡)
        r = SO.答(卡)
        值, 判 = (r['值'], r['判'])
    else:
        e = A.編任一(卡)
        out = subprocess.run([os.path.join(倉鼠詞層, 'word_run.exe')], input=A.包(e), capture_output=True, text=True, encoding='utf-8').stdout.strip()
        m = re.match('(ANS|REFUSE) (\\S+)', out)
        判, 值 = (m.group(1), m.group(2)) if m else ('ERR', out)
    行, 詞們 = ([], [])
    for ins in e['程式']:
        w = W.詞們[ins[0]]
        參 = []
        for (kind, 槽名), v in zip(w['槽'], ins[1:]):
            參.append(f"{槽名}={(e['常數'][v] if kind == 'k' else e['格'][v])}")
        行.append(f"({w['詞']} " + ' '.join(參).replace('Fraction', '') + ')')
        if w['詞'] not in 詞們:
            詞們.append(w['詞'])
    return {'判': 判, '值': 值, '詞': 詞們, '程式': 行, '卡': 卡}

def 原拆解():
    txt = 原拆解檔.read_text(encoding='utf-8')
    out = {}
    for m in re.finditer('^## 例(.)：(.*?)\\n(.*?)(?=^## |\\Z)', txt, re.S | re.M):
        b = re.search('```\\n(.*?)```', m.group(3), re.S)
        out[m.group(1)] = (m.group(2).strip(), b.group(1).strip() if b else m.group(3).strip())
    return out

def 驗收():
    rep, ok = ([], True)
    for 號, 題, 標答, 文 in 範例:
        螺, _ = 轉程式(文)
        波 = [螺旋轉波蘭(l) for l in 螺]
        圓1 = [波蘭轉螺旋(p) for p in 波] == 螺
        圓2 = [螺旋轉波蘭(波蘭轉螺旋(p)) for p in 波] == 波
        值 = 解(螺)
        對 = abs(值 - 標答) < 1e-09
        鼠 = 倉鼠跑(號)
        鼠對 = 鼠['判'] == 'ANS' and abs(float(Fraction(鼠['值'])) - 標答) < 1e-09
        ok &= 圓1 and 圓2 and 對 and 鼠對
        rep.append(f"例{號} {題}：值={值} 標答={標答} {('OK' if 對 else 'X')}｜螺旋→波蘭→螺旋 {('逐字圓回' if 圓1 else 'X')}｜波蘭→螺旋→波蘭 {('逐字圓回' if 圓2 else 'X')}｜倉鼠VM={鼠['判']} {鼠['值']} {('OK' if 鼠對 else 'X')}")
    return (rep, ok)
衝突 = '## 和 螺旋語互轉.py（資訊句）的格式對照與衝突（只列，不改它）\n\n`螺旋語互轉.py` 走的是資訊句（`資訊句\\解析.py`）：`概念（參數，…）。` 中文式、`concept(arg, …).` 英文式，函數呼叫寫法，句尾有句號，參數個數是「變種表」。本檔走 LISP 前綴 `(概念 參數 …)`。\n\n| 項目 | 資訊句（螺旋語互轉.py） | 本檔（拆解螺旋語） | 衝突程度 |\n|---|---|---|---|\n| 括號位置 | `rate(Weng, usd, 12, hour).` 名在括號外 | `(速率 A1)` 名在括號內第一個 | 純寫法差，可機械轉；不能直接餵 `parse_one` |\n| 句尾 | 句號結尾，後面接 `「原句」#n` | 無 | 轉換時補／去 |\n| 參數分隔 | `，`／`, ` | 空白 | 同上 |\n| 速率 | `速率（主體，分子單位，值，分母單位）` 4 參數，是「事實句」 | `(速率 A1)` 1 參數，是「取值函數」，值另由等式給 | 同名不同義，真正衝突；對接時 `(= (速率 A1) 50)` 應轉成 `速率（A1，gallon，50，hour）` |\n| 持有量 | `擁有（主體，物，值，時點）`，值是參數之一 | `(量 pool t3)` 取值函數，值在等式裡 | 同上：資訊句把「值」放進參數，本檔把「值」放在 `=` 的另一邊 |\n| 等式 | `方程（左式，右式）` | `(= 左 右)`、`(≤ 左 右)` | 名不同；≤ 資訊句沒有（條件／門檻另有概念） |\n| 四則 | `加（）` `乘（）`…（B11 組合層）或 `比較差／比較倍` | `+ - * /` 二元 | 名不同；`比較差／比較倍` 是 概念詞表 的「比較／倍數」，本檔沒用，直接寫成式 |\n| 問句 | `問題（所求概念（…？））` 用 `？` 當未知 | `(問 式)` ＋ `(設 x)` 宣告未知 | 資訊句用 `？` 佔位，本檔用具名未知量（使用者「set a」） |\n| 主體寫法 | 人名原樣（Weng、frank），小寫化 | 代號 A、B…（人和物用代號），同類多個 A1、A2 | 命名層不同；代號表要隨句附 |\n| 時間 | 時點是參數（`當`、`+t`、句序預設） | `t1`、`t2` 當原子 | 值域相容，可對上 |\n| 事件 | `移轉／變化／購買…` 概念 | `(事 t 動作)` 動作名是題目裡的詞，不進計算 | 本檔事件只記錄；要算時須改成資訊句的 `移轉` 等 |\n| 宣告 | 無（`解析.ZH` 概念表登記） | `(人 A Mike)` `(新 A1 hose)` `(設 x)` | 資訊句沒有「宣告」概念；`定義` 用途不同 |\n| 概念名 | 概念表 24＋增補，英文式 have/rate/… | 概念詞表 名稱＋題目詞，沒登記的函數要先進 ARITY | `量`、`耗時`、`金額`、`高`、`包數` 都不在資訊句概念表（會回「未讀」） |\n\n結論：兩者結構同源（概念＋層），但資訊句是「事實句」風格，本檔是「等式／取值」風格。要接軌時，加一層「等式 → 事實句」改寫（`(= (速率 A1) 50)` → `速率（A1，…，50，…）`）；這次不改 `螺旋語互轉.py`。\n'

def 建文件():
    原 = 原拆解()
    rep, ok = 驗收()
    L = ['# 九例示範拆解 → 螺旋語（三層對照）', '', '來源：`使用者示範拆解.md`（ 親手拆的九例，唯讀）； 原話：「再轉換一下，把一些框框補上，調整順序，就是螺旋語轉化的示範，也可以不補框框當成波蘭式。命名規則…同類東西又出現了，原本的A變成A1」。', '程式：`拆解轉螺旋語.py`（拆解行 → 螺旋語 → 波蘭式，能圓回；本檔由它產生）。', '', '規則：人和物用代號，同類第一次出現叫 A，第二個同類出現時原本的 A 改名 A1、新的 A2，依此類推（只有一個就叫 A）。時間點 t1、t2…。順序：宣告（人／新／設）→ 事件與等式 → 問。運算和概念名放前面，括號只是補框框；去框框就是波蘭式（靠 ARITY 表固定參數個數）。', '「拆解行」是我把使用者的短句整理成機器可讀的一行一件事（人／新／設／事／等／問），算是第零層。', '']
    for 號, 題, 標答, 文 in 範例:
        螺, 改 = 轉程式(文)
        波 = [螺旋轉波蘭(l) for l in 螺]
        標, 原文 = 原.get(號, ('', ''))
        L += [f'## 例{號}：{標}（標答 {標答}；算得 {解(螺)}）', '', '### 一、使用者原拆解', '```', 原文, '```', '', '### 二、拆解行（機器可讀）', '```', 文.strip(), '```', '']
        if 改:
            L += ['命名紀錄（同類又出現 → 改名）：' + '；'.join(改), '']
        L += ['### 三、螺旋語（補框框、調順序）', '```'] + 螺 + ['```', '', '### 四、波蘭式（去框框）', '```'] + 波 + ['```', '']
        鼠 = 倉鼠跑(號)
        L += ['### 五、倉鼠程式（主要輸出；VM 算出）', '倉鼠卡（資訊句英文式，交 `組譯.編任一`）：', '```'] + 鼠['卡'] + ['```', f"詞程式（組譯編出，VM 逐詞執行）：用到的已有詞＝{'、'.join(鼠['詞'])}", '```'] + 鼠['程式'] + ['```', f"VM 值：**{鼠['判']} {鼠['值']}**（標答 {標答}）", '']
        if 缺詞表.get(號):
            L += ['要組合的新詞：' + '；'.join((f'{a}→{b}' for a, b in 缺詞表[號])), '']
    L += ['## 九例對倉鼠詞：已有詞與缺詞', '', '| 例 | 用到的已有詞 | 缺／要組合的新詞（可由哪些已有詞組出） |', '|---|---|---|']
    for 號, 題, 標答, 文 in 範例:
        鼠 = 倉鼠跑(號)
        L.append(f"| {號} {題} | {'、'.join(鼠['詞'])} | " + ('；'.join((f'{a}：{b}' for a, b in 缺詞表.get(號, []))) or '無') + ' |')
    L += ['', '## 驗收', ''] + [f'- {r}' for r in rep] + ['', f"總結：{('九例全過' if ok else '有未過')}。螺旋語層用 `拆解轉螺旋語.解()` 算（Fraction、只剩一個未知就解；≤ 取邊界）；倉鼠層用 倉鼠\\詞層 的 組譯＋word_run.exe（VM）算，兩邊都等於標答。倉鼠卡是資訊句英文式，所以螺旋語層（等式風格）和倉鼠層（事實句風格）的差異見下表。", '', 衝突]
    輸出檔.write_text('\n'.join(L) + '\n', encoding='utf-8')
    return (rep, ok)
if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) == 3 and sys.argv[1] == '波':
        print(螺旋轉波蘭(sys.argv[2]))
    elif len(sys.argv) == 3 and sys.argv[1] == '螺':
        print(波蘭轉螺旋(sys.argv[2]))
    else:
        rep, ok = 建文件()
        print('\n'.join(rep))
        print('全過' if ok else '有未過')
