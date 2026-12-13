# -*- coding: utf-8 -*-
import json
import random
import re
import sys
from fractions import Fraction
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = HERE.parent.parent
sys.path.insert(0, str(G))
sys.path.insert(0, str(HERE))
import 卡行 as K
import 變數句 as V
import 取題
報告 = Path('__internal__/報告')
符 = {'add': ' + ', 'sub': ' - ', 'mul': ' × ', 'div': ' ÷ '}
種子 = 33

def 數值(s):
    s = s.strip().replace(',', '').replace('$', '')
    pct = s.endswith('%')
    if pct:
        s = s[:-1]
    try:
        v = Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None
    return v / 100 if pct else v

def 顯(v):
    if v is None:
        return None
    if v.denominator == 1:
        return str(v.numerator)
    f = float(v)
    t = f'{f:.6f}'.rstrip('0').rstrip('.')
    return t if Fraction(t) == v else f'{v.numerator}/{v.denominator}（≈{f:.4g}）'

def 代號(i):
    s = ''
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(97 + r) + s
    return s

class 題解:

    def __init__(self, 卡):
        self.行 = []
        self.壞 = []
        for i, l in enumerate(卡):
            d = K.剖(l)
            if d is None:
                self.壞.append(l)
                continue
            self.行.append(d)
        內, _ = V.內聯([dict(d, _i=i) for i, d in enumerate(self.行)])
        self.行 = 內
        self.變數 = []
        self.鍵代號 = {}
        for d in self.行:
            if d['謂'] in ('ask', 'equation', '參考算法'):
                continue
            i = V._值位(d['參'])
            if i is None:
                continue
            k = V._鍵({'謂': d['謂'], '參': d['參']})
            c = 代號(len(self.變數))
            self.變數.append((c, k, d))
            self.鍵代號.setdefault(k, c)
        self.值 = {}
        self.算中 = set()

    def 長名(self, d, i=None):
        if i is None:
            i = V._值位(d['參'])
        return V._名(d['謂'], d['參'], i)

    def 變數值(self, c):
        if c in self.值:
            return self.值[c]
        if c in self.算中:
            return None
        self.算中.add(c)
        d = next((x for a, _, x in self.變數 if a == c))
        v = self.求(d['參'][V._值位(d['參'])])
        self.算中.discard(c)
        self.值[c] = v
        return v

    def 求(self, t):
        if isinstance(t, str):
            return 數值(t) if t.strip() not in ('?', '-') else None
        if '列' in t:
            return None
        f = t['謂']
        if f in 符:
            xs = [self.求(x) for x in t['參']]
            if any((x is None for x in xs)):
                return None
            r = xs[0]
            for x in xs[1:]:
                if f == 'add':
                    r = r + x
                elif f == 'sub':
                    r = r - x
                elif f == 'mul':
                    r = r * x
                else:
                    if x == 0:
                        return None
                    r = r / x
            return r
        if f == 'neg' and len(t['參']) == 1:
            x = self.求(t['參'][0])
            return None if x is None else -x
        if V._是引用(t):
            c = self.鍵代號.get(V._鍵(t))
            return self.變數值(c) if c else None
        return None

    def 寫(self, t, 展=False, 父=None):
        if isinstance(t, str):
            s = t.strip()
            return 'someone' if s == '-' else s
        if '列' in t:
            return '[' + ', '.join((self.寫(x, 展) for x in t['列'])) + ']'
        f = t['謂']
        if f in 符:
            parts = []
            for x in t['參']:
                s = self.寫(x, 展, f)
                if isinstance(x, dict) and x.get('謂') in 符:
                    if not (x['謂'] == f and f in ('add', 'mul')):
                        s = f'({s})'
                parts.append(s)
            return 符[f].join(parts)
        if V._是引用(t):
            c = self.鍵代號.get(V._鍵(t))
            if c is None:
                return '<' + V._名(f, t['參'], V._值位(t['參'])) + '>'
            if 展:
                v = self.變數值(c)
                if v is not None:
                    return 顯(v) if v >= 0 else f'({顯(v)})'
            return c
        return f'{f}(' + ', '.join((self.寫(x, 展) for x in t['參'])) + ')'

    def 式值(self, t):
        短 = self.寫(t)
        展 = self.寫(t, True)
        v = self.求(t)
        out = [短]
        if 展 != 短:
            out.append(展)
        if v is not None and (not out or 顯(v) != out[-1]):
            out.append(顯(v))
        return (' = '.join(out), v)

    def 變數行(self, c, d):
        i = V._值位(d['參'])
        長 = self.長名(d, i)
        t = d['參'][i]
        if t == '?':
            return f'{c} = {長} = ?'
        if isinstance(t, str):
            return f'{c} = {長} = {t}'
        s, _ = self.式值(t)
        return f'{c} = {長} = {s}'

def 讀回檢查(d):
    try:
        s = V.說行(d)
        b = V.補尾(V.讀句(s))
    except Exception:
        return (None, None)
    同 = K.正規({'謂': d['謂'], '參': d['參']}) == K.正規({'謂': b['謂'], '參': b['參']})
    return (同, K.行字(d) == K.行字(b))

def 解題(題, 結果=None):
    ts = 題解(題['卡'])
    標 = 題.get('標答')
    組 = {}
    for d in ts.行:
        if d['謂'] == '參考算法':
            continue
        組.setdefault(d.get('引') or '（常識，題目沒說）', []).append(d)
    變數的行 = {id(d): c for c, _, d in ts.變數}
    out = []
    h = f"{題['題號']}\u3000標答 {標}"
    if 結果:
        h = ('★錯 ' if 結果['星'] else '') + h + '\u3000［' + 結果['括'] + '］'
    out.append(h)
    for n, (引, ds) in enumerate(組.items(), 1):
        out.append(f'{n} 原句：{引}')
        for d in ds:
            if id(d) in 變數的行:
                out.append('   ' + ts.變數行(變數的行[id(d)], d))
            elif d['謂'] == 'ask':
                a = d['參'][0]
                if V._是引用(a) if isinstance(a, dict) else False:
                    out.append(f"   問：{V._名(a['謂'], a['參'], V._值位(a['參']))} = ?")
                else:
                    s, _ = ts.式值(a)
                    out.append(f'   問：{s}')
            elif d['謂'] == 'equation' and len(d['參']) == 2:
                out.append(f"   方程：{ts.寫(d['參'][0])} = {ts.寫(d['參'][1])}")
            else:
                try:
                    out.append('   ' + V.說行(d))
                except Exception:
                    out.append('   ' + K.行字(d))
    for l in ts.壞:
        out.append(f'   （拆不了的行）{l[:100]}')
    算到 = None
    參 = [d for d in ts.行 if d['謂'] == '參考算法']
    if 參:
        t = 參[0]['參'][0]
        短 = ts.寫(t)
        展 = ts.寫(t, True)
        v = ts.求(t)
        算到 = v
        s = 短
        if 展 != 短:
            s += ' = ' + 展
        if v is not None and 顯(v) != s.split(' = ')[-1]:
            s += ' = ' + 顯(v)
        out.append(f'解（參考算法）：{s}')
    else:
        out.append('解（參考算法）：（卡沒有參考算法行）')
    對 = None
    if 算到 is not None and 標 not in (None, ''):
        標v = 數值(str(標))
        對 = 標v is not None and 算到 == 標v
        if not 對:
            out[-1] += f'\u3000（和標答 {標} 不同）'
    if 結果:
        out.append('程式：' + 結果['程'])
    總 = 同 = 逐 = 0
    for d in ts.行:
        if d['謂'] == '參考算法':
            continue
        a, b = 讀回檢查(d)
        總 += 1
        同 += bool(a)
        逐 += bool(b)
    return ('\n'.join(out), 對, 總, 同, 逐)

def 載(p):
    m = json.load(open(p, encoding='utf-8'))['結果']
    ks = list(m.keys())

    def 逐(k):
        v = m[k]
        return v.get('逐題（不含批次2）', v) if isinstance(v, dict) else {}
    return (ks, 逐)

def 主(ks, 逐, q):
    last = next((逐(k)[q] for k in reversed(ks) if q in 逐(k) and '拆不了另報' not in k), None) or next((逐(k)[q] for k in reversed(ks) if q in 逐(k)), {})
    first = None
    prev = ''
    for k in ks:
        r = 逐(k).get(q)
        if r and r.get('判') != '拒':
            first = k[len(prev) + 1:] if prev and k.startswith(prev) else k
            break
        prev = k
    return (last, first)

def 簡(名, r):
    s = f"{名} {r.get('判', '?')}"
    if r.get('判') != '拒' and r.get('值') is not None:
        s += f" {r.get('值')}"
    return s

def 批次33結果():
    方ks, 方逐 = 載(G / '分層/result_正版卡全部_方言_只問未知_批次33全.json')
    譯ks, 譯逐 = 載(G / '分層/result_正版卡全部_只問未知_批次33全.json')
    鼠 = json.load(open('__internal__/result_只問未知_批次33全.json', encoding='utf-8'))['結果']

    def 查(q):
        lm, bm = 主(方ks, 方逐, q)
        lt, bt = 主(譯ks, 譯逐, q)
        h = 鼠.get(q, {})
        星 = '錯' in (lm.get('判'), lt.get('判'), h.get('判'))
        括 = '｜'.join([簡('主鏈方言', lm), '翻譯 ' + 簡('', lt).strip(), '倉鼠 ' + 簡('', h).strip()])
        程 = f'主鏈方言 ' + (f"第一個答出的積木＝{bm}，答 {lm.get('值')}" if lm.get('判') != '拒' else f"拒（{lm.get('拒因')}）")
        if lt.get('判') != '拒':
            程 += f"｜翻譯 第一個答出的積木＝{bt}，答 {lt.get('值')}"
        if h.get('判') != '拒':
            程 += f"｜倉鼠 路：{h.get('路')}，答 {h.get('值')}"
        return {'星': 星, '括': 括, '程': 程}
    return 查

def 出(題們, 路徑, 標題, 查=None):
    塊 = []
    統 = [0, 0, 0, 0, 0]
    不同 = []
    for t in 題們:
        r = 查(t['題號']) if 查 else None
        s, 對, 總, 同, 逐 = 解題(t, r)
        塊.append((bool(r and r['星']), s))
        統[0] += 1
        統[1] += bool(對)
        if 對 is False:
            不同.append(t['題號'])
        統[2] += 總
        統[3] += 同
        統[4] += 逐
    塊.sort(key=lambda x: not x[0])
    頭 = f'{標題}\n錯題（★）在最前面。變數依出現順序取 a、b、c…，旁邊附長名（變數句.說卡 的名字）。\n檢查：{統[0]} 題；參考算法算出值＝標答 {統[1]} 題' + (f"（不同：{'、'.join(不同)}）" if 不同 else '') + f'；變數句 說→讀 圓回：結構同 {統[3]}／{統[2]} 行，逐字同 {統[4]}／{統[2]} 行。\n'
    Path(路徑).write_text(頭 + '\n'.join(('=' * 70 + '\n' + s for _, s in 塊)) + '\n', encoding='utf-8')
    print(路徑, 頭)
if __name__ == '__main__':
    開發 = list(取題.開發題(標答=True))
    V.學參數數([d for t in 開發 for d in (K.剖(l) for l in t['卡']) if d])
    查 = 批次33結果()
    t33 = []
    for l in open(G / '正版卡/批次33_題目.jsonl', encoding='utf-8'):
        k = json.loads(l)['題號']
        if not 取題.是保留(k):
            t33.append(取題.取(k, 標答=True))
    出(t33, 報告 / '批次33_解題過程_變數句.txt', '批次33 解題過程（變數句版；新題，train 隨機，卡＝子代理盲寫）', 查)
    抽 = random.Random(種子).sample(開發, 20)
    抽.sort(key=lambda t: int(t['題號'].split('-')[-1]))
    出(抽, 報告 / '開發20_解題過程_變數句.txt', f'開發20 解題過程（變數句版；取題.開發題 固定種子 {種子} 抽 20 題）')
