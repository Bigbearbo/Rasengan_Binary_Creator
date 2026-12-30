# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import logging
import re
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import 具名實體
from 常識 import 中文數
from 基本.中文 import 詞庫
表 = json.loads(Path(__file__).with_name('對照表.json').read_text(encoding='utf-8'))
_切 = json.loads((Path(__file__).parents[2] / '常識' / '切小還是變成.json').read_text(encoding='utf-8'))
表['切小'], 表['做成別的'] = (_切['切小']['中'], _切['變成別的']['中'])
表['量詞']['時間'] += ''.join((f' 個{w}' for w in 表['前面能加個的時間'].split()))

class 塊:
    __slots__ = ('字', '位', '類', 'k')

    def __init__(我, 字, 位, 類):
        我.字, 我.位, 我.類, 我.k = (字, 位, frozenset(類), 0)

    def 是(我, *類):
        return any((c in 我.類 for c in 類))

    def __repr__(我):
        return f'{我.字}@{我.位}{sorted(我.類)}'

class 連名(塊):
    __slots__ = ()

class 數下的(塊):
    __slots__ = ()

class 量詞作保的(連名):
    __slots__ = ('型',)

class 鐘面(塊):
    __slots__ = ('值', '原')

@lru_cache(1)
def 詞類() -> dict:
    出 = {}

    def 記(詞們, 類):
        for w in 詞們.split():
            出.setdefault(w, set()).add(類)
    for k, v in 表['動作'].items():
        記(v, '動')
    for k, v in 表['介詞'].items():
        記(v, '介')
    for k, v in 表['情形'].items():
        記(v, '情形')
    for k in ('方向', '並列', '方位', '做完', '每', '各', '指', '其中', '合', '剩', '連著', '性質', '倍', '一樣', '相差', '其餘', '除了', '以外', '時間詞', '多少', '顏色樣子', '只數動作', '問', '還不會的'):
        v = 表[k]
        記(' '.join(v) if isinstance(v, dict) else v, k)
    for v in 表['連詞'].values():
        記(v, '連詞')
    記(' '.join(表['代名詞']), '代')
    for v in 表['量詞'].values():
        記(v, '量詞')
    記(表['離'], '離')
    記(表['語助'], '語助')
    記(' '.join(表['多少沒說死'].values()), '沒說死')
    記('的', '的')
    for 程 in 表['程度']['字'].split():
        記(' '.join((程 + w for w in (表['程度']['樣子'] + ' ' + 表['程度']['只接這個字'].get(程, '')).split())), '怎麼樣')
    記(' '.join(中文數._表['也是半'][1:]), '數')
    記(表['姓後面的稱呼'], '名')
    return 出

@lru_cache(1)
def _繁簡() -> dict:
    d = json.loads(Path(__file__).with_name('繁簡.json').read_text(encoding='utf-8'))
    return str.maketrans(d['繁'], d['簡'])

def _簡(s: str) -> str:
    return s.translate(_繁簡())

@lru_cache(1)
def _器():
    import jieba
    import jieba.posseg
    jieba.setLogLevel(logging.ERROR)
    器 = jieba.Tokenizer()
    器.initialize()
    for w in 詞類():
        if len(w) > 1:
            器.add_word(_簡(w), 200000)
    for w in 表['只給斷詞器的詞'].split():
        器.add_word(_簡(w), 300000, 'v')
    for w in 詞庫.整詞們():
        器.add_word(_簡(w), 300000 if 詞庫.查(w)['型別'] == ['人'] else 100000, 'n')
    for w in 詞庫.詞表的長詞():
        if not 器.FREQ.get(_簡(w)):
            器.add_word(_簡(w), 50, 'n')
    for w in 表['一下一個的'].split():
        器.add_word(_簡(w), 300000, 'n')
    for w in 表['斷詞器不要的詞'].split():
        器.del_word(_簡(w))
    for w in 表['外國名字'].split():
        器.add_word(_簡(w), 300000, 'nr')
    for a in 表['人名頭'].split():
        for b in 表['人名第二字'].split():
            器.add_word(_簡(a + b), 300000, 'nr')
    return jieba.posseg.POSTokenizer(器)
_數 = re.compile(f"(?:[{''.join(中文數._表['個'])}]|(?<![0-9])[0-9](?:\\.[0-9])?) ?{中文數._表['幾成']}(?:[{''.join(中文數._表['個'])}半](?=[的是都了後，。、；？！]|$)|(?! ?[0-9{中文數._表['這些字前面的不是幾成']}]))|[0-9]+/[0-9]+|[0-9][0-9,]*(?:\\.[0-9]+)?%?|[{中文數.字}]+分之[{中文數.字}]+|[{中文數.字}]+|半")
_班 = re.compile(f"[{中文數.字}0-9]+年(?:[{中文數.字}0-9]+|[{表['班名'].replace(' ', '')}])班|[{中文數.字}0-9] ?年級")

def _量在(句, i):
    if 句[i:i + 1] in 表['數後面不用量詞'].split():
        return ''
    量 = next((句[i:i + n] for n in (3, 2, 1) if len(句[i:i + n]) == n and '量詞' in 詞類().get(句[i:i + n], ())), '')
    if i and 句[i - 1:i + 1] in 表['一樣'].split() and (句[i + 1:i + 3] != '東西'):
        return ''
    if len(量) > 1 and 量[0] == '個' and any((詞庫.查(w)['從'] in ('整詞', 'COW') and 詞庫.查(w)['靠'] == w and ('時間' not in 詞庫.查(w)['型別']) for w in (句[i + 1:i + len(量) + n] for n in (1, 2)))):
        return '個'
    return 量
_虛 = {'只數動作', '連詞', '並列', '介', '多少', '情形', '各', '每', '指', '做完'}

def _含類(字, 類) -> bool:
    return 字 in 表['動作'][類].split()

def _在名詞的位置(出, n, 句) -> bool:
    if n + 1 < len(出) and 出[n + 1].是('量詞') and (not 出[n + 1].是('動')) and (出[n + 1].位 == 出[n].位 + len(出[n].字)):
        return True
    前, 後 = (出[n - 1] if n else None, 出[n + 1] if n + 1 < len(出) else None)
    頭 = 前 is None or bool(re.search('[，；、：]\\s*$', 句[:出[n].位]))
    if not 頭 and (前.是('量詞') and _後面數東西(前) or 前.是('指', '每', '並列') or (前.是('介') and (not 前.是('動', '方向')))):
        return True
    if 後 is not None and 後.是('方位') and (not 後.是('方向')):
        return True
    return (頭 or 前.是('時間詞', '語助', '連著')) and 後 is not None and 後.是('動', '介', '情形', '時間詞', '並列', '只數動作') and (not 後.是('做完', '方向'))

def _一個意思(字, 性) -> bool:
    前, 後 = (詞類().get(c, set()) for c in (字[:1], 字[1:]))
    return len(字) == 2 and 性[:1] == 'v' and bool(前 & {'動', '方向', '量詞'}) and (not 前 & {'只數動作', '情形', '合'}) and (not 後 & {'方向', '做完', '介', '還不會的', '只數動作', '問', '數', '連詞'}) and (not any((_含類(字[1], k) for k in ('有', '是')))) and (字[0] not in 表['後面接著做的'].split()) and (字[0] not in 表['看後面才是動作']) and (詞庫.查(字)['從'] not in ('整詞', 'COW')) and (詞庫.是動詞(字) or bool(_器().FREQ.get(_簡(字))))

def _像動作(句, b, 字) -> bool:
    後 = 句[b:].lstrip()
    if any((後.startswith(w) for w in 表['一樣'].split())):
        return False
    return bool(_數.match(後)) or any((後.startswith(w) and 詞類()[w] & set(表['看後面才是動作'][字].split()) for w in (後[:2], 後[:1]) if w in 詞類())) or 後[:1] in 表['緊跟著就是動作'].split()

def _動加尾(字) -> int:
    if len(字) > 2 and '動' in 詞類().get(字[0], ()) and 詞類().get(字[1], set()) & {'做完', '方向'} and ('動' not in 詞類().get(字[:2], ())):
        return 1
    if len(字) == 2 and 詞庫.查(字[0])['從'] == '單字' and 詞類().get(字[1], set()) & {'動', '的', '介', '情形'} and (字[1] in 表['動作']['是'].split() + 表['動作']['有'].split() + ['的']) or (len(字) == 2 and 詞庫.查(字[0])['從'] == '單字' and (詞類().get(字[1], set()) & {'連詞', '並列', '相差'} or 字[1] in (表['介詞']['比'] + ' ' + 表['介詞']['給']).split())):
        return 1
    return 0

def _沒見過(t) -> bool:
    return not t.類 - {'名', '不懂', '人名', '不認得的動', '動'} and t.字 not in 詞類() and (not 詞庫.查(t.字)['型別'])

def _像人的位置(左, 右, a, b, 句) -> bool:
    if {a.字, b.字} <= set(表['名字用字']) and a.字 + b.字 not in 表['不是人名'].split():
        return not (左 and 左[-1].是('數', '問', '每', '量詞'))
    if 左 and 左[-1].字 == 表['就是'] and 右 and 右[0].是('的') and (not 詞庫.查(a.字 + b.字)['型別']):
        return True
    return (not 左 or 左[-1].是('並列', '介', '語助', '連著', '時間詞') or 句[a.位 - 1] in '，。；、：') and (not 右 or 右[0].是('動', '方位', '時間詞', '的', '並列', '介', '情形', '只數動作', '各', '數', '每', '問', '多少', '合', '剩') or (左 and 左[-1].字 in 表['介詞']['比'].split() and 右[0].是('性質')))

def _裡面是代(出, 句):
    for n, t in enumerate(出):
        前 = 出[n - 1] if n else None
        比著 = next((x for x in 出[max(0, n - 1):n + 2] if x is not t and x.字 in 表['介詞']['比'].split()), None)
        if t.是('方位') and t.是('代') and (前 is not None and (not 前.是('時間詞', '語助', '連著', '還不會的', '介')) and (前.位 + len(前.字) == t.位) or not (n + 1 < len(出) and 出[n + 1].是('動', '時間詞', '只數動作', '情形', '合', '剩') or (n + 1 < len(出) and 出[n + 1].是('的') and (前 is None or 前.是('時間詞', '語助') or 前.位 + len(前.字) < t.位)) or 比著 is not None)):
            t.類 = t.類 - {'代'}
        elif t.是('方位') and t.是('代'):
            t.類 = frozenset({'代'})

def _一些全部(出, 句):
    for n, t in enumerate(出):
        if t.字 in 表['單字的全部'].split() and n + 1 < len(出) and 出[n + 1].是('動') and (not 出[n + 1].是('名', '量詞')) and (not (n and 出[n - 1].是('量詞', '的'))):
            t.類 = frozenset({'只數動作'})
        if t.是('沒說死'):
            前 = 出[n - 1] if n else None
            後 = 出[n + 1] if n + 1 < len(出) else None
            是數 = 後 is not None and (後.是('的') or (後.是('名') and (not 後.是('動')))) or (後 is not None and (not 後.是('動', '介', '情形', '只數動作', '合', '方向')))
            尾 = next((n + 1 + i for i, x in enumerate(出[n + 1:]) if not x.是('動', '方向', '做完', '只數動作')), n)
            if t.字 in 表['多少沒說死']['some'].split() and 後 is not None and 後.是('動') and (尾 + 1 < len(出)) and 出[尾].是('的') and 出[尾 + 1].是('名'):
                t.類 = frozenset({'數'})
                continue
            if 前 is not None and t.字 not in 表['多少沒說死']['all'].split() and (前.是('動', '方向', '做完', '人名', '代') or 詞庫.查(前.字)['型別'][:1] == ['人']) and (後 is None or (後.是('連詞', '動') and (not 後.是('名'))) or 後.位 > t.位 + len(t.字)):
                t.類 = frozenset({'數', '自己就是一份'})
                continue
            t.類 = frozenset({'數'} if 是數 else {'數', '自己就是一份'} if t.字 not in 表['多少沒說死']['all'].split() else {'只數動作'})

def _不是人名(出, 句):
    for t in 出:
        if not t.是('人名') or len(t.字) < 2 or t.字[-1] in 表['名字用字'] or (set(t.字) <= set(表['譯名用字'])):
            continue
        型 = set(詞庫.查(t.字)['型別'])
        if len(t.字) == 2 and (not ('顏色樣子' in 詞類().get(t.字[0], ()) and '性質' not in 詞類()[t.字[0]] or ('植物' in 型 and t.字[0] not in 表['人名頭'].split() + [表['開頭是小']]))):
            continue
        if 型 and (not 型 & {'人', '一群人'}):
            t.類 = frozenset({'名'})

def _是人名(出, 句):
    for t in 出:
        if t.字 in 表['不是人名'].split():
            t.類 = t.類 - {'人名'} or frozenset({'名'})
            continue
        if len(t.字) == 2 and t.類 & {'名', '不懂', '不認得的動'} and (t.字 not in 詞類()) and (set(t.字) <= set(表['名字用字']) or (t.字[0] in 表['人名頭'].split() and t.字[1] in 表['名字用字'])) and (詞庫.查(t.字)['從'] not in ('整詞', 'COW')):
            t.類 = frozenset({'人名'})
        elif len(t.字) == 3 and t.字[0] in 表['姓'].split() and (set(t.字[1:]) <= set(表['名字用字'])) and t.類 & {'名', '不懂', '不認得的動'} and (t.字 not in 詞類()) and (詞庫.查(t.字)['從'] in ('', '單字')):
            t.類 = frozenset({'人名'})

def _句首語氣(出, 句):
    for n, t in enumerate(出[:-1]):
        if t.字 in 表['句首只是語氣'].split() and (not n or 句[t.位 - 1] in '，。；、：') and (not 出[n + 1].是('的')) and (出[n + 1].字 not in 表['是…的'].split()):
            t.類 = frozenset({'語助'})

def _黏前面的字(出, 句):
    for n in range(len(出) - 2, -1, -1):
        t, 後 = (出[n], 出[n + 1])
        if t.字 in 表['黏在名詞前面的'].split() and 後.類 == {'名'} and (後.位 == t.位 + len(t.字)) and (not (n and 出[n - 1].是('動') and (not 出[n - 1].是('介')))):
            出[n:n + 2] = [塊(t.字 + 後.字, t.位, {'名'})]

def _站在名詞的位置(出, 句):
    for n, t in enumerate(出):
        if t.是('不認得的動') and _在名詞的位置(出, n, 句):
            t.類 = frozenset({'名'})

def _黏回去(出, 句) -> list:
    合 = []
    for n, t in enumerate(出):
        前 = 合[-1] if 合 else None
        貼 = 前 is not None and 前.位 + len(前.字) == t.位
        if 貼 and 前.字 in 表['姓'].split() and (not (前.是('量詞') and len(合) > 1 and 合[-2].是('數', '問', '每'))) and (t.字 in 表['姓後面的稱呼'].split() or (t.是('人名') and len(t.字) == 2)):
            合[-1] = 塊(前.字 + t.字, 前.位, {'人名'})
            continue
        if 貼 and t.字 == 表['們'] and 前.是('名', '人名'):
            合[-1] = 塊(前.字 + t.字, 前.位, 前.類)
            continue
        if 貼 and 前.是('名') and (len(前.字) > 1) and (len(t.字) == 1) and t.是('人名') and (詞庫.查(t.字)['從'] == '單字'):
            合[-1] = 塊(前.字 + t.字, 前.位, {'名'})
            continue
        if 貼 and 前.字 in 表['複姓'].split() and (t.是('人名') or (set(t.字) <= set(表['名字用字']) and len(t.字) < 3)) or (貼 and 前.是('人名') and (len(前.字) == 2) and (前.字[0] in 表['姓'].split()) and (len(t.字) == 1) and (t.字 in 表['名字用字']) and (not t.類 - {'名', '不懂'}) and (not (t.字 in 表['名字後面是住的地方'].split() and _是名字(前.字, 0))) and (not (n + 1 < len(出) and 出[n + 1].是('量詞')))):
            合[-1] = 塊(前.字 + t.字, 前.位, {'人名'})
            continue
        if 貼 and len(前.字) == len(t.字) == 1 and (_沒見過(前) or 前.類 == {'名'}) and _沒見過(t) and _像人的位置(合[:-1], 出[n + 1:], 前, t, 句):
            合[-1] = 塊(前.字 + t.字, 前.位, {'人名'})
            continue
        if 貼 and t.類 == 前.類 == {'名'} and (n + 1 < len(出)) and 出[n + 1].是('方位') and (詞庫.查(前.字)['型別'][:1] == ['人']) and (set(詞庫.查(t.字)['型別']) & {'容器', '家具', '穿戴'}):
            合.append(t)
            continue
        if 貼 and _是頭銜(前.字) and 具名實體.中文拆(t.字) and ('人' in 詞庫.查(t.字)['型別']):
            合.append(塊(t.字, t.位, {'人名'}))
            continue
        if 貼 and t.字 in 表['說的是有幾個'].split() and 前.是('名') and 詞庫.查(前.字)['靠']:
            合.append(塊(t.字, t.位, {'只數動作'}))
            continue
        if 貼 and t.是('名') and 前.是('名') and all((詞庫.查(x.字)['靠'] == x.字 for x in (前, t))) and (詞庫.查(t.字)['型別'][:1] == ['人']) and ({*詞庫.查(前.字)['型別'][:1]} & {'東西', '食物', '飲料', '讀物', '穿戴', '植物'} or 前.字 in 表['價錢這個詞'].split()):
            合.append(t)
            continue
        if 貼 and len(t.字) > 1 and (t.類 == {'名'}) and 詞庫.是動詞(t.字) and (詞庫.查(t.字)['從'] in ('', '單字')) and (詞庫.查(前.字)['型別'][:1] == ['人']) and (詞庫.查(前.字)['靠'] == 前.字):
            合.append(塊(t.字, t.位, {'動', '不認得的動'}))
            continue
        if 貼 and t.字 in 表['男女'].split() and 前.是('名') and (詞庫.查(前.字)['靠'] == 前.字) and set(詞庫.查(前.字)['型別']) & {'人', '一群人'}:
            合.append(t)
            continue
        if 貼 and t.類 == {'名'} and (t.字 in (表['價錢這個詞'] + ' ' + 表['一樣東西的量']).split()):
            合.append(t)
            continue
        if 前 and (具名實體.中文拆(前.字) or 具名實體.中文拆(t.字)) and (前.類 == {'名'}) and (t.類 == {'名'}) and (not 詞庫._cow(t.字)) and (not 詞庫._cow(前.字)) and (詞庫.查(前.字)['靠'] != 前.字):
            合.append(t)
            continue
        if 前 and t.類 == 前.類 == {'名'} and (not _班.fullmatch(t.字)) and (not _班.fullmatch(前.字)) and (前.位 + len(前.字) == t.位):
            合[-1] = 塊(前.字 + t.字, 前.位, t.類)
        elif 貼 and len(合) > 1 and 合[-2].是('量詞') and 前.是('動') and (len(前.字) == 1) and _含類(前.字, '移動') and (t.類 == {'名'}) and (詞庫.查(t.字)['型別'][:1] == ['東西']):
            合[-1] = 塊(前.字 + t.字, 前.位, {'名'})
        elif 貼 and 前.類 == {'名'} and (len(前.字) > 1) and t.是('量詞') and (not t.是('動', '介', '方位', '名')) and (not (n + 1 < len(出) and 出[n + 1].是('名') and (出[n + 1].位 == t.位 + len(t.字)))) and (len(t.字) == 1):
            合[-1] = 塊(前.字 + t.字, 前.位, {'名'})
        elif 貼 and len(前.字) > 1 and (len(t.字) == 1) and ('名' in t.類) and 前.類 & {'不認得的動', '不懂'} and (詞庫.查(t.字)['從'] == '單字'):
            合[-1] = 塊(前.字 + t.字, 前.位, {'名'})
        else:
            合.append(t)
    for k, t in enumerate(合):
        if k > 1 and t.是('人名') and (合[k - 1].位 + len(合[k - 1].字) == t.位) and 合[k - 1].是('量詞') and _後面數東西(合[k - 1]) and 合[k - 2].是('數', '問', '每') and (詞庫.查(t.字)['型別'] or not (k + 1 < len(合) and 合[k + 1].是('動'))):
            t.類 = frozenset({'名'})
        t.k = k
    return 合

def _搬上車(出, 句):
    for n in range(len(出) - 1, 0, -1):
        t, 前 = (出[n], 出[n - 1])
        if len(t.字) == 2 and t.是('動', '名') and 前.是('動') and any((_含類(前.字, k) for k in 表['能搬上去的'].split())) and (not 前.是('方向', '介')) and (前.位 + len(前.字) == t.位) and ('方向' in 詞類().get(t.字[0], ())) and (set(詞庫.查(t.字[1])['型別']) & {'車', '地方', '容器'}):
            出[n:n + 1] = [塊(t.字[0], t.位, 詞類()[t.字[0]]), 塊(t.字[1], t.位 + 1, {'名'})]

def _什麼前後(出, 句):
    前後 = ' '.join((表['連詞'][k] for k in ('早於', '晚於', '當時'))).split()
    for n in range(len(出) - 1, -1, -1):
        t, 前, 後 = (出[n], 出[n - 1] if n else None, 出[n + 1] if n + 1 < len(出) else None)
        緊 = 前 is not None and 前.位 + len(前.字) == t.位
        if t.是('時間詞') and t.是('連詞'):
            t.類 = frozenset({'連詞'} if 緊 and (前.是('動', '名', '方向', '做完') or 前.字 in 表['幾歲的字'].split()) else {'時間詞'})
        elif t.是('時間詞') and len(t.字) > 1 and ('連詞' in 詞類().get(t.字[-1], ())) and 詞庫.查(t.字[:-1])['型別'] and 緊 and 前.是('動', '方向', '做完'):
            出[n:n + 1] = [塊(t.字[:-1], t.位, {'名'}), 塊(t.字[-1], t.位 + len(t.字) - 1, 詞類()[t.字[-1]])]
        elif 後 is not None and (t.是('名') or (t.是('時間詞') and 後.字 not in 表['連詞']['當時'].split())) and 後.是('連詞') and (後.字 in 前後) and (t.是('時間詞') or 詞庫.查(t.字)['從'] == '不是東西') and (後.位 == t.位 + len(t.字)) and (前 is None or 前.是('時間詞', '語助', '連著') or 句[t.位 - 1] in '，。；、：'):
            出[n:n + 2] = [塊(t.字 + 後.字, t.位, {'時間詞'})]

def _當什麼時(出, 句):
    for n, t in enumerate(出):
        if t.字 in 表['當什麼時'].split() and (not n or 出[n - 1].是('語助', '連著', '時間詞') or 句[t.位 - 1] in '，。；'):
            後 = []
            for x in 出[n + 1:]:
                if re.search('[，。；？！]', 句[t.位:x.位]):
                    break
                後.append(x)
            if 後 and any((x.字 in 表['連詞']['當時'].split() for x in 後[1:])):
                t.類 = frozenset({'語助'})

def _數得出幾個(出, 句):
    花量 = 表['數花的量詞'].split()
    for n in range(len(出) - 1, -1, -1):
        t, 甲, 量, 後, 再 = (出[n], *(出[k] if 0 <= k < len(出) else 塊('', -1, ()) for k in (n - 2, n - 1, n + 1, n + 2)))
        if not t.是('動'):
            continue
        花 = t.字 in 表['看後面才是動作'] and bool(詞庫.查(t.字)['型別'])
        數過 = 甲.是('數', '問', '每') and 量.是('量詞') and (量.字 not in 表['量詞']['時間'].split())
        數東西 = 數過 and any((量.字 in 表['量詞'][k].split() for k in ('數東西', '組', '裝')))
        型 = set(詞庫.查(後.字)['型別']) if 後.類 == {'名'} and 後.位 == t.位 + 2 else set()
        if 花 and (後.是('數', '每') and 再.字 in 花量 and (not 量.是('情形')) or (數東西 and (not (後.是('做完') or (後.是('數', '問') and 量.字 not in 花量))))) or (數過 and len(t.字) > 1 and (not t.是('名', '方向', '介', '情形')) and (詞庫.查(t.字)['從'] in ('整詞', 'COW')) and 詞庫.查(t.字)['型別']):
            t.類 = frozenset({'名'})
        elif 數東西 and 型 and (not 型 & {'人', '地方', '一群人'}) and (not 甲.是('每')) and (len(t.字) == 2) and (t.字 not in 表['心裡的動作'].split()) and (not t.是('方向', '情形', '介')) and (量.位 + len(量.字) == t.位):
            出[n:n + 2] = [塊(t.字 + 後.字, t.位, {'名'})]

def _沒有東西(出, 句):
    for n, t in enumerate(出):
        if t.字 in 表['沒有就是沒有'].split():
            if n + 1 < len(出) and 出[n + 1].是('動') and 詞庫.查(出[n + 1].字)['型別'] and (詞庫.查(出[n + 1].字)['靠'] == 出[n + 1].字) and (n + 2 == len(出) or (出[n + 2].是('做完') and (n + 3 == len(出) or 句[出[n + 2].位 + len(出[n + 2].字)] in '，。；？！'))):
                出[n + 1].類 = frozenset({'名'})
            後 = []
            for x in 出[n + 1:]:
                if re.search('[，。；？！、;?!]|(?<!\\d),|,(?!\\d{3})', 句[t.位:x.位]):
                    break
                後.append(x)
            後 = [x for x in 後 if not x.是('語助')]
            if not any((x.是('動', '介', '不懂') for x in 後)) and (not 後 or 後[0].是('名', '人名', '代', '做完', '數', '問', '顏色樣子')):
                t.類 = frozenset({'動'})
            else:
                t.類 = t.類 - {'動'}

def _的數量(出, 句):
    for n in range(len(出) - 2, 0, -1):
        的, t, 前 = (出[n], 出[n + 1], 出[n - 1])
        if 的.是('的') and t.字 in 表['說的是有幾個'].split() and (的.位 + len(的.字) == t.位) and 前.是('名') and 詞庫.查(前.字)['型別']:
            出[n:n + 2] = [塊(的.字 + t.字, 的.位, {'只數動作'})]

def _看了多久的書(出, 句):
    for n in range(4, len(出) - 1):
        動, 了, 數, 量, 的, 名 = 出[n - 4:n + 2] if n + 2 <= len(出) else [None] * 6
        if 的 is not None and 的.是('的') and 動.是('動') and 了.是('做完') and 數.是('數', '問') and 量.是('量詞') and (量.字 in 表['量詞']['時間'].split()) and 名.是('名') and (n + 2 == len(出) or re.search('[，。；？！]', 句[名.位:出[n + 2].位])):
            的.類 = frozenset({'語助'})

def _小某(出, 句):
    頭, 字們 = (表['開頭是小'], set(表['小後面是名字'].split()))
    for n in range(len(出) - 1, -1, -1):
        t = 出[n]
        二 = t.字 == 頭 and n + 1 < len(出) and (len(出[n + 1].字) == 1) and (出[n + 1].位 == t.位 + 1)
        名 = t.字 + 出[n + 1].字 if 二 else t.字
        if len(名) != 2 or 名[0] != 頭 or 名[1] not in 字們 or t.是('人名') or (詞庫.查(名)['從'] in ('整詞', 'COW')):
            continue
        前, 後 = (出[n - 1] if n else None, 出[n + 1 + 二] if n + 1 + 二 < len(出) else None)
        if 前 is not None and 前.位 + len(前.字) == t.位 and 前.是('量詞', '數', '每', '指', '的', '名') or 後 is None or (後.位 == t.位 + 2 and 後.是('名') and (not 後.是('動', '介', '時間詞')) and ((詞庫.查(後.字)['型別'] or [''])[0] not in ('人', '地方'))):
            continue
        出[n:n + 1 + 二] = [塊(名, t.位, {'人名'})]

def _多少車錢(出, 句):
    for n in range(len(出) - 2, 0, -1):
        前, 量, 名 = (出[n - 1], 出[n], 出[n + 1])
        if 前.是('問', '數') and 量.是('量詞') and (量.位 + len(量.字) == 名.位) and ((查 := 詞庫.查(量.字 + 名.字))['從'] == '整詞') and (查['靠'] == 量.字 + 名.字) and (查['型別'][:1] == ['錢']):
            出[n:n + 2] = [塊(量.字 + 名.字, 量.位, {'名'})]

def _譯名(出, 句):
    字們 = set(表['譯名用字'])
    像 = lambda w: 2 <= len(w) <= 4 and set(w) <= 字們 and (w not in 詞類()) and (w not in 表['不是人名'].split()) and (詞庫.查(w)['從'] == '' or (詞庫.查(w)['從'] == '單字' and 詞庫.查(w)['型別'] == ['動物'] and (_器().tokenizer.FREQ.get(_簡(w), 0) < 50)))
    for n in range(len(出) - 2, -1, -1):
        甲, 乙 = (出[n], 出[n + 1])
        if 甲.是('人名') and 乙.是('人名') and (甲.位 + len(甲.字) == 乙.位) and (len(甲.字 + 乙.字) <= 5) and (set(甲.字 + 乙.字) <= 字們):
            出[n:n + 2] = [塊(甲.字 + 乙.字, 甲.位, {'人名'})]
    for n in range(len(出) - 2, -1, -1):
        甲, 乙, 三 = (出[n], 出[n + 1], 出[n + 2] if n + 2 < len(出) else None)
        if len(甲.字) == 1 and 甲.字 in 字們 and _沒見過(甲) and (甲.位 + 1 == 乙.位) and (not n or re.search('[，。；？！]', 句[出[n - 1].位:甲.位])):
            if len(乙.字) == 1 and 乙.是('情形', '動') and (乙.字 in 字們) and (三 is not None) and (三.位 == 乙.位 + 1) and 三.是('動', '只數動作', '時間詞', '的', '介'):
                出[n:n + 2] = [塊(甲.字 + 乙.字, 甲.位, {'人名'})]
            elif 乙.是('動', '介', '時間詞', '情形', '的'):
                出[n] = 塊(甲.字, 甲.位, {'人名'})
    for n in range(len(出) - 1, -1, -1):
        t = 出[n]
        if t.是('人名') and (查 := 詞庫.查(t.字))['靠'] not in ('', t.字) and (查['型別'][:1] in (['食物'], ['飲料'])) and (詞庫.查(t.字[:-len(查['靠'])])['從'] in ('整詞', 'COW')) and ((詞庫.查(t.字[:-len(查['靠'])])['型別'] or [''])[0] in ('食物', '植物')):
            出[n] = 塊(t.字, t.位, {'名'})
            continue
        if t.是('人名') or not t.類 <= {'名', '不懂', '不認得的動', '動'}:
            continue
        if 像(t.字):
            出[n] = 塊(t.字, t.位, {'人名'})
            continue
        稱 = next((w for w in 表['稱呼後面接名字'].split() if t.字.startswith(w) and 像(t.字[len(w):])), None)
        if 稱:
            出[n:n + 1] = [塊(稱, t.位, {'名'}), 塊(t.字[len(稱):], t.位 + len(稱), {'人名'})]

def _誰在做(出, 句):
    字們 = set(表['譯名用字']) | set(表['名字用字'])
    for n in range(len(出) - 3, -1, -1):
        甲, 乙 = (出[n], 出[n + 1])
        if len(甲.字) == 1 and 甲.是('名', '不懂', '人名') and (甲.字 not in 詞類()) and (乙.字 == '比') and (乙.位 == 甲.位 + 1) and (not n or re.search('[，。；？！]', 句[出[n - 1].位:甲.位])):
            尾 = re.split('[，。；？！]', 句[乙.位:])[0]
            if not any((t.是('多少', '性質', '倍') for t in 出[n + 2:] if t.位 < 乙.位 + len(尾))):
                出[n:n + 2] = [塊(甲.字 + '比', 甲.位, {'人名'})]
    for n, t in enumerate(出):
        if not (t.類 <= {'名', '不懂', '不認得的動'} and 2 <= len(t.字) <= 4 and (sum((c not in 字們 for c in t.字)) <= 1) and (t.字 not in 詞類()) and (t.字 not in 表['不是人名'].split())) or (n and (not re.search('[，。；？！]', 句[出[n - 1].位:t.位]))):
            continue
        查 = 詞庫.查(t.字)
        if 查['從'] or 查['靠'] or 查['型別'] or (是整個名詞(t.字) and _器().tokenizer.FREQ.get(_簡(t.字), 0) > 50):
            continue
        k = n + 1
        while k < len(出) and (出[k].是('時間詞', '介', '方位', '只數動作') and (not 出[k].是('動')) or 出[k].字 == '在' or (出[k].是('名') and 出[k - 1].是('介'))) and (k < n + 5):
            k += 1
        if k < len(出) and 出[k].是('動') and (出[k].字 in 表['要有人做的用掉'].split() or any((_含類(出[k].字, x) for x in ('有', '拿到', '交出去', '用錢換進來', '用錢換出去')))) and (not re.search('[，。；？！]', 句[t.位:出[k].位])):
            出[n] = 塊(t.字, t.位, {'人名'})

def _比誰(出, 句):
    if not any((t.是('人名', '代') for t in 出)):
        return
    for n in range(len(出) - 2, -1, -1):
        尾 = next((k for k in range(n + 1, min(n + 5, len(出))) if 出[k].是('多少', '性質')), None) if 出[n].字 in 表['介詞']['比'].split() and 出[n].是('介') else None
        串 = 出[n + 1:尾] if 尾 else []
        名 = ''.join((t.字 for t in 串))
        if 1 < len(名) <= 4 and 出[尾].位 == 串[0].位 + len(名) and all((t.類 <= {'名', '不懂', '不認得的動'} for t in 串)) and (名 not in 詞類()) and (詞庫.查(名)['從'] in ('', '單字')) and (not 詞庫.查(名)['型別']) and (len(串[-1].字) == 1 or 詞庫.查(串[-1].字)['從'] not in ('整詞', 'COW')):
            出[n + 1:尾] = [塊(名, 串[0].位, {'人名'})]

def _需要幾個(出, 句):
    for n, t in enumerate(出[:-1]):
        後 = 出[n + 1]
        同句 = [x for x in 出 if not re.search('[，。；？！]', 句[min(x.位, t.位):max(x.位, t.位)])]
        先要 = next((x.位 for x in 同句 if x.字 in 表['後面要先有前面'].split() and x.位 > t.位), len(句))
        別的動 = [x for x in 同句 if x is not t and x.位 < 先要 and x.是('動') and (not x.是('只數動作', '介', '合', '量詞')) and (not (x.是('方向') and any((y.是('動') and y.位 + len(y.字) == x.位 for y in 同句))))]
        單位 = 出[n + 2].字 if n + 2 < len(出) else ''
        if t.字 in 表['需要多少'].split() and t.是('情形') and 後.是('數', '問') and (not (單位 in [*表['量詞']['錢'].split(), '錢'] and (not any((x.位 < t.位 and (x.是('人名', '代') or 詞庫.查(x.字)['型別'][:1] == ['人']) for x in 同句))))) and (not 別的動 or (all((x.位 < t.位 for x in 別的動)) and 單位 not in (表['量詞']['時間'] + ' ' + 表['量詞']['錢']).split() + ['錢'])):
            t.類 = frozenset({'動', '需要'})
        elif t.字 in 表['上下限'].split() and 後.是('動', '情形') and (not 後.是('量詞')):
            t.類 = frozenset({'只數動作'})
        elif '動' in 詞類().get(t.字, ()) and t.類 == {'名'} and 後.是('剩') and (後.位 == t.位 + len(t.字)) and _含類(t.字, '用掉'):
            t.類 = frozenset({'動'})

def _12幅畫(出, 句):
    for n in range(len(出) - 2, -1, -1):
        t = 出[n]
        if t.是('名') and len(t.字) > 2 and _含類(t.字[-1], '用掉') and ('動' in 詞類().get(t.字[-1], ())) and 出[n + 1].是('做完') and (詞庫.查(t.字[:-1])['從'] in ('整詞', 'COW')):
            出[n:n + 1] = [塊(t.字[:-1], t.位, {'名'}), 塊(t.字[-1], t.位 + len(t.字) - 1, 詞類()[t.字[-1]])]
    for n, t in enumerate(出):
        前, 後 = (出[n - 1] if n else None, 出[n + 1] if n + 1 < len(出) else None)
        if '動' in 詞類().get(t.字, ()) and _含類(t.字, '用掉') and (後 is not None) and (後.位 == t.位 + len(t.字)) and (詞庫.查(後.字)['型別'][:1] == ['錢']):
            t.類 = frozenset({'動'})
        elif t.字 in 表['哪一種活動'].split() and n > 1 and (前.字 in 表['數活動的量詞'].split()) and 前.是('量詞') and 出[n - 2].是('數', '問', '每', '指'):
            t.類 = frozenset({'名'})
        elif t.字 in 表['也是東西的動作'].split() and 前 is not None and 前.是('量詞') and (n > 1) and 出[n - 2].是('數', '問', '每') and (前.字 not in (表['量詞']['度量'] + ' ' + 表['量詞']['時間']).split()) and (not (後 is not None and (not re.search('[，。；？！、]', 句[t.位:後.位])) and 後.是('做完', '方向', '數', '名'))):
            t.類 = frozenset({'名'})
        elif t.類 == {'方向'} and '動' in 詞類().get(t.字, ()) and (後 is not None) and 後.是('做完') and (n + 3 < len(出)) and 出[n + 2].是('數', '問') and (出[n + 3].字 in (表['量詞']['度量'] + ' ' + 表['量詞']['時間']).split()) and (not (前 is not None and 前.是('動') and (前.位 + len(前.字) == t.位))):
            t.類 = 詞類()[t.字]

def _黏著幾倍(出, 句):
    倍, 對半 = (表['倍'].split(), 表['對半'].split())
    for n in range(len(出) - 2, -1, -1):
        t, 後 = (出[n], 出[n + 1])
        if t.字[-1:] + 後.字 in 對半 and t.位 + len(t.字) == 後.位 and (len(t.字) == 1 or (t.字 not in 詞類() and 詞庫.查(t.字[:-1])['型別'])):
            出[n:n + 2] = [塊(字, 位, 類) for 字, 位, 類 in ((t.字[:-1], t.位, {'名'}), (t.字[-1:] + 後.字, 後.位 - 1, {'只數動作'})) if 字]
    for n in range(len(出) - 1, -1, -1):
        t = 出[n]
        if t.字 in 詞類() or t.是('人名') or len(t.字) < 3:
            continue
        頭 = next((w for w in (表['變成幾倍']['變成'] + ' ' + 表['變成幾倍']['多了']).split() if t.字.startswith(w) and t.字[-1] in 倍 and 中文數.值(t.字[len(w):-1])), '')
        if 頭:
            出[n:n + 1] = [塊(頭, t.位, 詞類().get(頭) or {'動'}), 塊(t.字[len(頭):-1], t.位 + len(頭), {'數'}), 塊(t.字[-1], t.位 + len(t.字) - 1, {'倍'})]
            continue
        半 = next((w for w in 對半 if w in t.字), '')
        i = t.字.find(半) if 半 else -1
        前, 後 = (t.字[:i], t.字[i + len(半):]) if 半 else ('', '')
        if 半 and (not 前 or 詞庫.查(前)['型別']) and ('動' in 詞類().get(後, {'動'} if not 後 else ())):
            出[n:n + 1] = [塊(字, 位, 類) for 字, 位, 類 in ((前, t.位, {'名'}), (半, t.位 + i, {'只數動作'}), (後, t.位 + i + len(半), 詞類().get(後))) if 字]

def _名字連在一起(出, 句):
    貼 = lambda n: 出[n].位 + len(出[n].字) == 出[n + 1].位
    for n in range(len(出) - 2, -1, -1):
        t, 後 = (出[n], 出[n + 1])
        if 貼(n) and t.是('動') and (not t.是('介', '情形', '方向')) and (len(t.字) > 1) and (_含類(t.字, '做出') or _含類(t.字, '做')) and (後.字 in 表['工作的名字'].split()) and (not n or re.search('[，。；？！]', 句[出[n - 1].位:t.位]) or 出[n - 1].是('量詞', '的', '指')):
            出[n:n + 2] = [連名(t.字 + 後.字, t.位, {'名'})]
        elif n and 出[n - 1].是('量詞') and (n + 2 < len(出)) and 貼(n) and t.是('名', '人名') and (後.字 in 表['做什麼用的'].split()) and 貼(n + 1) and 出[n + 2].是('名'):
            出[n:n + 3] = [連名(t.字 + 後.字 + 出[n + 2].字, t.位, {'名'})]
        elif t.字.isascii() and t.字.isalpha() and (詞庫.查(t.字 + 後.字)['從'] == '整詞') and (not 句[t.位 + len(t.字):後.位].strip()):
            出[n:n + 2] = [塊(t.字 + 後.字, t.位, {'名'})]
        elif 貼(n) and t.是('人名') and 後.是('名') and (後.字 in 表['行政區'].split()):
            出[n:n + 2] = [連名(t.字 + 後.字, t.位, {'名'})]
    for m in reversed([*re.finditer('「([^「」]+)」', 句)]):
        內 = [n for n, t in enumerate(出) if m.start() < t.位 < m.end()]
        if 內 and 出[內[0]].位 == m.start() + 1 and (not any((出[n].是('數', '問') for n in 內))):
            尾 = 內[-1] + 1
            連 = 尾 < len(出) and 出[尾].位 == m.end() and 出[尾].是('名')
            出[內[0]:尾 + 連] = [連名(m[0][1:-1] + (出[尾].字 if 連 else ''), m.start() + 1, {'名'})]

def _店名(出, 句):
    for n, t in enumerate(出):
        if not (t.是('名') and t.字 in 表['店名的尾'].split() and (n + 1 < len(出)) and 出[n + 1].是('動', '每', '情形', '有', '時間詞')):
            continue
        頭 = next((k for k in range(n, -1, -1) if not k or re.search('[，。；？！]', 句[出[k - 1].位:出[k].位])), 0)
        串 = 出[頭:n]
        if 1 < len(串) <= 5 and 串[0].是('名', '不認得的動') and (not 串[0].是('人名', '代')) and (not 詞庫.查(串[0].字)['型別']) and (not any((x.是('人名', '代', '介', '的', '數', '問', '每', '做完', '情形', '時間詞', '並列') for x in 串))):
            出[頭:n + 1] = [連名(句[串[0].位:t.位 + len(t.字)].replace(' ', ''), 串[0].位, {'名'})]
            return

def _量詞作保(出, 句) -> list:
    for n, t in enumerate(出[2:], 2):
        量, 數, 後 = (出[n - 1], 出[n - 2], 出[n + 1] if n + 1 < len(出) else None)
        if 量.是('量詞') and t.字 in 表['一下一個的'].split():
            出[n - 1] = 數下的(量.字, 量.位, {'量詞'})
            出[n - 1].k = 量.k
        停 = 後 is None or 後.是('並列', '連詞') or re.search('[，。；？！、]', 句[t.位 + len(t.字):後.位])
        if not (停 and 量.是('量詞') and 數.是('數', '問', '每') and (t.類 <= {'名', '不懂', '人名'}) and (type(t) is 塊) and (len(t.字) > 1) and (量.位 + len(量.字) == t.位)) or _班.fullmatch(t.字) or 具名實體.中文拆(t.字):
            continue
        if any((詞類().get(c, set()) & {'介', '並列', '的', '情形', '做完', '代', '數', '問', '連詞', '語助'} for c in t.字)) or 詞庫.是動詞(t.字) or [*_器().cut(_簡(t.字))][0].flag[:1] in 'vad':
            continue
        查 = 詞庫.查(t.字)
        if 查['從'] == '不是東西' or 查['靠'] == t.字:
            continue
        新 = 量詞作保的(t.字, t.位, {'名'})
        新.k, 新.型 = (t.k, 查['型別'][0] if 查['型別'] else 詞庫.量詞說的(量.字))
        出[n] = 新
    return 出

def _是頭銜(字) -> bool:
    return 字 in 表['稱呼後面接名字'].split() or (詞庫.查(字)['型別'][:1] == ['人'] and 字[-1] in 表['一定是頭銜的字尾'].split())

def _照這樣的速度(出, 句):
    for w in 表['照舊的話'].split():
        for m in re.finditer(re.escape(w) + '(?=[，,])', 句):
            for t in 出:
                if m.start() <= t.位 < m.end():
                    t.類 = frozenset({'語助'})

def _哪一餐(出, 句):
    for n, t in enumerate(出[:-1]):
        if t.字 in 表['哪一餐'].split() and (_含類(出[n + 1].字, '用掉') or _含類(出[n + 1].字, '做出')) and 出[n + 1].是('動') and (not (n and (not re.search('[，。；？！]', 句[出[n - 1].位:t.位])) and 出[n - 1].是('量詞', '數', '問', '每', '的', '介', '動'))):
            後 = []
            for x in 出[n + 2:]:
                if re.search('[，。；？！]', 句[t.位:x.位]):
                    break
                後.append(x)
            if any((x.是('數', '問') for x in 後)):
                t.類 = frozenset({'時間詞'})

def _擁有的(出, 句):
    for n in range(len(出) - 2, 0, -1):
        前, t, 後 = (出[n - 1], 出[n], 出[n + 1])
        if t.字 in 表['擁有就是誰的'].split() and 後.是('的') and (前.位 + len(前.字) == t.位) and (t.位 + len(t.字) == 後.位) and (前.是('人名', '代') or (前.是('名', '不懂') and 詞庫.查(前.字)['型別'][:1] in ([], ['人'], ['一群人']))):
            出[n:n + 2] = [塊(t.字 + 後.字, t.位, {'的'})]

def _要幾元(出, 句):
    for n, t in enumerate(出):
        if t.字 not in 表['要多少錢'].split() or not t.是('情形'):
            continue
        後 = [x for x in 出[n + 1:n + 5] if not x.是('合', '只數動作')][:2]
        要錢 = len(後) > 1 and 後[0].是('數', '問') and (後[1].字 in 表['量詞']['錢'].split() or 後[1].字 == '錢')
        要多久 = len(後) > 1 and 後[0].是('數', '問') and (後[1].字 in 表['量詞']['時間'].split()) and (出.index(後[1]) + 1 == len(出) or re.search('[，。；？！]', 句[後[1].位:出[出.index(後[1]) + 1].位]))
        if not 要錢 and (not 要多久):
            continue
        前 = []
        for x in reversed(出[:n]):
            if re.search('[，。；？！、;?!]|(?<!\\d),|,(?!\\d{3})', 句[x.位 + len(x.字):出[n - len(前)].位]):
                break
            前.append(x)
        if any((x.是('動') and (not x.是('合', '只數動作')) for x in 前)):
            t.類 = frozenset({'語助'})
        elif 要錢 and (not any((x.是('人名', '代') or 詞庫.查(x.字)['型別'][:1] == ['人'] for x in 前))):
            t.類 = frozenset({'動', '值多少'})

def _幾分(出, 句):
    for n, t in enumerate(出):
        if t.字 == '分' and t.是('量詞'):
            是量 = n and 出[n - 1].是('數', '問') and (句[t.位 + 1:t.位 + 2] not in 表['分到哪裡'].split())
            t.類 = frozenset({'量詞'} if 是量 else t.類 - {'量詞'})

def _要了得了(出, 句):
    for n, t in enumerate(出):
        if t.字 == '打' and t.是('量詞'):
            t.類 = frozenset({'量詞'} if n and 出[n - 1].是('數', '問', '每', '指') and (not (n + 1 < len(出) and 出[n + 1].是('做完'))) else {'動'})
        if t.字 in 表['後面有了或幾分才是動作'] and (not t.是('值多少', '語助')):
            後 = 出[n + 1] if n + 1 < len(出) else None
            再 = 出[n + 2] if n + 2 < len(出) else None
            是動 = 後 is not None and (後.是(*表['後面有了或幾分才是動作'][t.字].split()) or (t.字 == '得' and 後.是('數', '問') and (再 is not None) and (再.字 == '分')))
            t.類 = frozenset({'動'}) if 是動 else t.類 - {'動'} or frozenset({'情形'})

def _幾點幾分(出, 句):
    for n in range(len(出) - 2, 0, -1):
        數, 點, 後 = (出[n - 1], 出[n], 出[n + 1])
        時 = 中文數.值(數.字) if 數.是('數') and 點.字 == '點' else None
        if 時 is None or not 時.isdigit() or int(時) > 24 or 句[點.位 + 1:後.位].strip():
            continue
        if 後.字[0] == '半' and len(後.字) > 1 and (動 := next((w for k in (3, 2, 1) if '動' in 詞類().get((w := 句[後.位 + 1:後.位 + 1 + k]), ())), '')):
            到 = next((k for k in range(n + 1, len(出)) if 出[k].位 >= 後.位 + 1 + len(動)), len(出))
            if 到 == len(出) and 出[-1].位 + len(出[-1].字) == 後.位 + 1 + len(動) or (到 < len(出) and 出[到].位 == 後.位 + 1 + len(動)):
                出[n + 1:到] = [塊('半', 後.位, {'數'}), 塊(動, 後.位 + 1, {'動'})]
                後 = 出[n + 1]
        再 = 出[n + 2] if n + 2 < len(出) else None
        if 後.字 == '半' and (not (再 is not None and 再.是('量詞') and (not 再.是('動')))):
            分, 尾, 收 = (30, 後.位 + 1, 1)
        elif 後.是('數') and 再 is not None and (再.字[:1] == '分') and (再.字 not in 表['量詞']['時間'].split()) and (幾 := 中文數.值(後.字)) and 幾.isdigit() and (int(幾) < 60) and (not 句[後.位 + len(後.字):再.位].strip()):
            分, 尾, 收 = (int(幾), 再.位 + 1, 2)
        else:
            continue
        新 = 鐘面(點.字, 點.位, {'量詞'})
        新.值, 新.原 = (str(Fraction(int(時) * 60 + 分, 60)), 句[數.位:尾])
        剩 = [塊(再.字[1:], 尾, 詞類().get(再.字[1:], ()))] if 收 == 2 and len(再.字) > 1 else []
        出[n:n + 1 + 收] = [新] + 剩

def _幾點的點(出, 句):
    for n, t in enumerate(出):
        if t.字 == '點' and n and 出[n - 1].是('數', '問'):
            t.類 = frozenset({'量詞'})
            if n + 1 < len(出) and 出[n + 1].是('方向', '介') and ('動' in 詞類().get(出[n + 1].字, ())) and (出[n + 1].字 not in 表['介詞']['到'].split()):
                出[n + 1].類 = frozenset({'動'})

def _開始(出, 句):
    for n, t in enumerate(出):
        if t.字 == '開始' and (not t.是('時間詞')):
            後 = 出[n + 1] if n + 1 < len(出) and (not re.search('[，。；？！]', 句[t.位:出[n + 1].位])) else None
            從 = 後 is not None and any((x.字 in 表['介詞']['從'].split() and (not re.search('[，。；？！]', 句[x.位:t.位])) for x in 出[:n]))
            t.類 = frozenset({'語助'} if 後 is not None and 後.是('動') and (not 後.是('方位')) or 從 else {'動'})

def _活動怎麼了(出, 句):
    for n in range(len(出) - 1, 0, -1):
        前, t = (出[n - 1], 出[n])
        if t.是('動') and t.字 in 表['哪一種活動'].split() and (n + 1 < len(出)) and (出[n + 1].位 == t.位 + len(t.字)) and (前.是('名') or _含類(前.字, '做')) and (前.位 + len(前.字) == t.位) and (not 前.是('介', '情形')) and (n < 2 or not 出[n - 2].是('名', '人名', '代')) and (not 詞庫.查(前.字)['型別']):
            出[n - 1:n + 1] = [塊(前.字 + t.字, 前.位, {'名'})]
    for n, t in enumerate(出):
        if t.是('動') and 詞庫.查(t.字)['從'] == '不是東西' and (not n or re.search('[，。；？！]', 句[出[n - 1].位:t.位])):
            後 = 出[n + 1:next((k for k in range(n + 1, len(出)) if re.search('[，。；？！]', 句[出[k - 1].位:出[k].位])), len(出))]
            if 後 and 後[-1].字 in 表['活動怎麼了'].split() and (not any((x.是('動', '名', '代', '人名') for x in 後[:-1]))):
                t.類 = frozenset({'名'})

def _節日的東西(出, 句):
    for n in range(len(出) - 2, -1, -1):
        t, 後 = (出[n], 出[n + 1])
        if t.字 in 表['節日'].split() and 後.類 == {'名'} and (後.位 == t.位 + len(t.字)) and (not set(詞庫.查(後.字)['型別']) & {'人', '一群人', '地方'}):
            出[n:n + 2] = [塊(t.字 + 後.字, t.位, {'名'})]

class 切著:

    def __init__(我, 句):
        我.句, 我.出, 我.蓋, 我.i = (句, [], {}, 0)
        我.問斷詞器(0)

    def 問斷詞器(我, j):
        詞們 = []
        for t in _器().cut(_簡(我.句[j:])):
            詞們.append((j, j + len(t.word), t.flag))
            j += len(t.word)
        for a, b, 性 in 詞們:
            我.蓋.update({x: (a, b, 性) for x in range(a, b)})

    def 看這塊(我):
        if 我.i > 我.蓋[我.i][0]:
            我.問斷詞器(我.i)
        我.a, 我.b, 我.性 = 我.蓋[我.i]
        我.字 = 我.句[我.i:我.b]

    def 收(我, 字, 位, *類):
        if 字.strip():
            我.出.append(塊(字, 位, 類 or 詞類().get(字, ())))

def 是整個名詞(字) -> bool:
    return len(字) > 1 and str(_器().word_tag_tab.get(_簡(字), '')).startswith(('n', 'vn')) and (not str(_器().word_tag_tab.get(_簡(字), '')).startswith(('nr', 'ns')))

def _後面數東西(t) -> bool:
    return t.是('數', '問', '每', '量詞') and (not (t.是('量詞') and t.字 in 表['量詞']['時間'].split()))

def _姓名多長(句, i) -> int:
    名字 = set(表['名字用字'])
    if 句[i:i + 1] in 表['少見的姓'].split() and len(句[i + 1:i + 3]) == 2 and (set(句[i + 1:i + 3]) <= 名字) and (not any((詞庫.查(句[i:i + n])['從'] in ('整詞', 'COW') or 句[i:i + n] in 詞類() for n in (2, 3)))):
        return 3
    姓 = next((n for n in (2, 1) if len(句[i:i + n]) == n and 句[i:i + n] in 表['複姓' if n == 2 else '姓'].split()), 0)
    if not 姓:
        return 0
    if (稱 := next((n for n in (3, 2) if 句[i + 姓:i + 姓 + n] in 表['姓後面的稱呼'].split()), 0)):
        return 姓 + 稱
    長 = next((n for n in ((2, 1) if 姓 == 2 else (2,)) if len(句[i + 姓:i + 姓 + n]) == n and set(句[i + 姓:i + 姓 + n]) <= 名字 | set(表['有姓才算的名字用字']) and set(句[i + 姓:i + 姓 + n]) & 名字), 0)
    if 姓 + 長 == 3 and _是名字(句, i) and any(('動' not in 詞類().get(句[i + 2:i + 2 + n], {'動'}) for n in (3, 2))):
        return 0
    return 姓 + 長 if 長 and (not (姓 == 1 and any((詞庫.查(句[i:i + n])['從'] in ('整詞', 'COW') or 句[i:i + n] in 詞類() for n in (2, 3))))) else 0

def _是名字(句, i) -> bool:
    兩 = 句[i:i + 2]
    return len(兩) == 2 and set(兩) <= set(表['名字用字']) and (兩 not in 表['不是人名'].split()) and ('只數動作' not in 詞類().get(兩[0], ())) and (兩 not in 詞類()) and (詞庫.查(兩)['從'] in ('', '單字'))

@lru_cache(None)
def _量詞字() -> frozenset:
    return frozenset((w for k, v in 詞類().items() if '量詞' in v for w in [k]))

def _代號(著):
    句, 出, i, 字 = (著.句, 著.出, 著.i, 著.字)
    號 = 具名實體.中文號(句, i, lambda 尾: 尾[:1] in _量詞字())
    if not 號 and len(字) > 1 and (i + 1 < 著.b) and 具名實體.中文號(句, i + 1) and 詞類().get(句[i], set()) & (_虛 | {'動'}) and (字 not in 詞類()) and (not 詞庫._cow(字)):
        著.收(句[i], i)
        return i + 1
    真詞 = 字 in 詞類() or 詞庫._cow(字) or (詞庫.查(字)['從'] == '整詞' and (not 具名實體.中文拆(字)))
    if not 號 or (not 號.isascii() and (_姓名多長(句, i) or (i == 著.a and len(字) > 1 and 真詞))):
        return None
    前 = 出[-1] if 出 else None
    if 前 is not None and 前.類 == {'名'} and (not 句[前.位 + len(前.字):i].strip()) and (i - 前.位 - len(前.字) <= 號.isascii()) and 詞庫.查(前.字)['型別'] and (not _是頭銜(前.字)):
        出.pop()
        著.收(句[前.位:i + 1], 前.位, '名')
        return i + 1
    j = i + 1 + (號.isascii() and 句[i + 1:i + 2] == ' ')
    for n in (4, 3, 2, 1):
        類 = 句[j:j + n]
        查 = 詞庫.查(類)
        if len(類) < n or 查['靠'] != 類 or 查['從'] not in (('整詞', 'COW') if n > 1 else ('單字',)) or 詞類().get(類, set()) & {'動', '介', '方位', '時間詞'}:
            continue
        if set(查['型別']) & {'容器', '家具'} and n > 1 and (not re.search(f'{具名實體._中號} ?{類}', 句.replace(號, ''))) and any((具名實體.中文號(句, k) and 句[k] != 號 for k in range(len(句)))):
            break
        if 類 in 表['自己有的'].split() + 表['親屬'].split() or (n == 1 and 詞庫.查(句[j:j + 2])['從'] in ('整詞', 'COW')):
            break
        if set(查['型別']) & {'容器', '車', '一群人', '地方', '家具'} or (n > 1 and (號.isascii() or '人' in 查['型別'])):
            著.收(句[i:j + n], i, '名')
            return j + n
    著.收(號, i, '人名', '代號')
    return i + 1

def _這班車(著):
    句, 出, i = (著.句, 著.出, 著.i)
    前 = 出[-1] if 出 else None
    if 句[i:i + 1] in '一兩' and ('量詞' in 詞類().get(句[i + 1:i + 2], ()) or 句[i + 1:i + 2] == '班') and (前 is not None) and (前.字 in '上下前後') and (前.位 + 1 == i) and (not (len(出) > 1 and 出[-2].位 + len(出[-2].字) == 前.位 and 出[-2].是('動', '剩', '名'))):
        出[-1] = 塊(前.字, 前.位, {'指'})
        著.收(句[i], i, '數')
        著.問斷詞器(i + 1)
        return i + 1
    if 句[i:i + 1] != '班' or 前 is None or (not 前.是('指', '每', '數', '問')) or 句[前.位 + len(前.字):i].strip():
        return None
    if any((句[i + 1:i + 1 + n] in 表['一班一班的'].split() or ('人' in 詞庫.查(句[i + 1:i + 1 + n])['型別'][:1] and 詞庫.查(句[i + 1:i + 1 + n])['靠'] == 句[i + 1:i + 1 + n]) for n in (3, 2, 1))):
        著.收('班', i, '量詞')
        著.問斷詞器(i + 1)
        return i + 1

def _譯名多長(著) -> int:
    i, 字們, b = (著.i, set(表['譯名用字']), 著.b)
    if i != 著.a or not 著.性.startswith('nr') or (not set(著.字) <= 字們):
        return 0
    while b in 著.蓋 and set((塊字 := 著.句[b:著.蓋[b][1]])) <= 字們 and (len(塊字) == 1 and 著.蓋[b][2][:1] == 'x' or 著.蓋[b][2].startswith('nr')) and (塊字 not in 詞類()):
        b = 著.蓋[b][1]
    if 詞類().get(著.句[b - 1], set()) & _虛 and 著.句[i:b] not in 表['外國名字'].split():
        return 0
    return b - i if 3 <= b - i <= 5 and (b - i > 3 or 著.句[i:b] in 表['外國名字'].split()) and (詞庫.查(著.句[i:b])['從'] in ('', '單字')) else 0

def _姓名(著):
    句, 出, i = (著.句, 著.出, 著.i)
    if (n := _譯名多長(著)) and (not (出 and _後面數東西(出[-1]))):
        著.收(句[i:i + n], i, '人名')
        return i + n
    if (n := _姓名多長(句, i)) and (not (出 and _後面數東西(出[-1]))):
        著.收(句[i:i + n], i, '人名')
        return i + n
    if not (出 and _後面數東西(出[-1])) and _是名字(句, i) and (著.字 != 句[i:i + 2]) and (著.性.startswith('nr') and (not (len(著.字) == 3 and 著.字[2] in 表['名字用字'] and (著.字[2] not in 表['名字後面是住的地方'].split()) and (著.i == 著.a) and (not any((句[i + 2:i + 2 + n] in 詞類() for n in (3, 2)))))) or len(著.字) == 1 or (詞庫.查(著.字)['從'] in ('', '單字') and 著.字 not in 詞類() and (len(著.字) == 3))):
        著.收(句[i:i + 2], i, '人名')
        return i + 2
    if 著.b - i > 1 and 詞類().get(句[i], set()) & _虛 and (著.字 not in 詞類()) and (_姓名多長(句, i + 1) or (_是名字(句, i + 1) and 詞庫.查(著.字)['從'] in ('', '單字'))):
        著.收(句[i], i)
        return i + 1
    return None

def _夾空格(著):
    for w in 表['夾空格的詞'].split('、'):
        for 樣 in (w, w.replace(' ', '')):
            if 著.句.startswith(樣, 著.i):
                著.收(w.replace(' ', ''), 著.i, '名')
                if 著.i + len(樣) < len(著.句):
                    著.問斷詞器(著.i + len(樣))
                return 著.i + len(樣)

def _班和數(著):
    句, i, 字 = (著.句, 著.i, 著.字)
    收 = 著.收
    if (m := _班.match(句, i)):
        收(m[0], i, '名')
        i = m.end()
        return i
    if (整 := next((w for v in 表['多少沒說死'].values() for w in v.split() if len(w) > 2 and 句.startswith(w, i)), '')):
        收(整, i, '沒說死')
        return i + len(整)
    if 句[i] == '第' and (m := _數.match(句, i + 1 + (句[i + 1:i + 2] == ' '))) and ('時間詞' not in 詞類().get(字, ())):
        收(句[i:m.end()].replace(' ', ''), i, '第幾')
        i = m.end()
        while 句[i:i + 1] == ' ':
            i += 1
        if (量 := _量在(句, i)):
            收(量, i)
            i += len(量)
        return i
    if 句[i] == 表['問'].split()[0] and 字 not in 詞類() and (著.b > i + 1) and (量 := _量在(句, i + 1)):
        收(句[i], i)
        收(量, i + 1)
        return i + 1 + len(量)
    m = _數.match(句, i)
    if m and (句[i].isdigit() or 句[m.end():m.end() + 1] in 表['倍'].split() or _量在(句, m.end()) or (句[m.end():m.end() + 1] == ' ' and _量在(句, m.end() + 1)) or (句[m.end():m.end() + 1] in 表['量詞前的大小'].split() and _量在(句, m.end() + 1)) or (句[m.end():m.end() + 1] in 表['數後面不用量詞'].split()) or (中文數.是分(m[0]) and (not m[0].endswith('%'))) or (m[0] == '半' and _量在(句, m.end()))):
        收(m[0], i, '數')
        i = m.end()
        while i < len(句) and 句[i] == ' ':
            i += 1
        if 句[i:i + 1] in 表['量詞前的大小'].split() and _量在(句, i + 1):
            收(句[i], i, '顏色樣子')
            i += 1
        if 句[i:i + 1] in 表['數後面不用量詞'].split():
            收(句[i], i, '名')
            i += 1
        elif (量 := _量在(句, i)):
            收(量, i)
            i += len(量)
        return i

def _東西黏動作(字, 出, i) -> int:
    for p in range(len(字) - 1, 0, -1):
        前, 後 = (字[:p], 字[p:])
        if not (詞庫.查(前)['從'] in ('整詞', 'COW') and p > 1 or (p == 1 and 詞庫.查(前)['從'] and (詞類().get(後, ()) == {'合'})) or (p == 1 and 詞庫.查(前)['從'] and 出 and 出[-1].是('量詞', '的') and (出[-1].位 + len(出[-1].字) == i))) or not 詞庫.查(前)['型別']:
            continue
        if '動' in 詞類().get(前, ()) and 前 not in 表['看後面才是動作']:
            continue
        if len(後) == 1 and 詞庫.查(後)['從'] == '單字' and 詞庫.查(後)['型別'] and (後 != 前):
            continue
        k = 0
        while k < len(後) and (n := next((n for n in (3, 2, 1) if len(後[k:k + n]) == n and {'動', '情形', '合'} & 詞類().get(後[k:k + n], set())), 0)):
            k += n
        if k == len(後):
            return p
        if 詞庫.查(前)['型別'][:1] == ['人'] and (動 := next((n for n in (3, 2, 1) if '動' in 詞類().get(後[:n], ())), 0)) and (詞庫.查(後[動:])['從'] in ('整詞', 'COW')):
            return p
    return 0

def _自己是一份(字) -> bool:
    return '分之' in 字 or 字 in 中文數._表['也是半']

def _動賓(字, 接的=False) -> bool:
    類 = 詞類().get(字[0], set())
    if 類 & {'方向', '做完', '介', '情形'} or (any((_含類(字[0], k) for k in ('有', '是', '移動'))) and 字[0] not in 表['搬得動東西的'].split() and (not 接的)) or (詞庫.查(字[0])['型別'] and (not 接的)) or (詞庫.查(字)['從'] == '不是東西'):
        return False
    return ('動' in 類 or 詞庫.是動詞(字[0])) and 詞庫.查(字[1:])['靠'] in (字[1:], 字[1:].rstrip('子')) and bool(詞庫.查(字[1:])['型別'])

def _不是(著):
    if 著.句[著.i:著.i + 2] != 表['說不是的字']:
        return None
    for k, 字 in enumerate(表['說不是的字']):
        著.收(字, 著.i + k)
    return 著.i + 2

def _兩樣黏著(著):
    字 = 著.字
    中間 = {**dict.fromkeys(表['並列'].split(), '並列'), **dict.fromkeys(表['介詞']['比'].split(), '介')}
    比 = next((k for k in range(1, len(字) - 1) if 字[k] in 中間), 0) if 著.i == 著.a else 0
    認得 = lambda x: 詞庫.查(x)['型別'] and 詞庫.查(x)['靠'] == x
    if not 比 or 字 in 詞類() or 詞庫.查(字)['從'] in ('整詞', 'COW') or (not 認得(字[:比])):
        return None
    後 = 字[比 + 1:]
    n = next((n for n in range(len(後), 0, -1) if 認得(後[:n]) and (n == len(後) or 詞類().get(後[n:], set()) & {'多少', '性質'})), 0)
    if not n:
        return None
    for x, 位, 類 in ((字[:比], 0, '名'), (字[比], 比, 中間[字[比]]), (後[:n], 比 + 1, '名')):
        著.收(x, 著.i + 位, *(() if x in 詞類() else (類,)))
    return 著.i + 比 + 1 + n

def _一般的詞(著):
    句, 出, i, a, b, 性, 字, 蓋 = (著.句, 著.出, 著.i, 著.a, 著.b, 著.性, 著.字, 著.蓋)
    收 = 著.收
    if len(字) > 1 and 字 not in 詞類() and (詞庫.查(字)['從'] in ('', '單字')) and (p := _東西黏動作(字, 出, i)):
        收(字[:p], i, '名')
        return i + p
    if len(字) > 1 and i == a and (字 not in 詞類()) and (詞庫.查(字)['靠'] != 字) and (not 詞庫.是動詞(字)) and (句[b:b + 1] == '的' or not (出 and 出[-1].是('量詞', '數') and (not _自己是一份(出[-1].字)))) and _動賓(字, 句[b:b + 1] == '的') and (not (字[0] in 表['做菜的動作'].split() and 詞庫.查(字[1:])['型別'][:1] == ['食物'] and (not (出 and (出[-1].是('人名', '代', '情形', '動') or 詞庫.查(出[-1].字)['型別'][:1] == ['人']))))):
        收(字[0], i, '動')
        著.問斷詞器(i + 1)
        return i + 1
    if len(字) == 2 and i == a and (字[0] in 表['搬得動東西的'].split()) and (詞庫.查(句[i + 1:b + 1])['靠'] in (句[i + 1:b + 1], 句[i + 1:b + 1].rstrip('子'))) and (b < len(句)):
        收(字[0], i)
        著.問斷詞器(i + 1)
        return i + 1
    if len(字) > 2 and 字 not in 詞類() and (字[0] in 表['坐什麼去'].split()) and ('動' in 詞類().get(字[0], ())) and (詞庫.查(字[1:])['型別'][:1] == ['車']):
        收(字[0], i, '動')
        收(字[1:], i + 1, '名')
        return b
    if len(字) > 2 and 字 not in 詞類() and 出 and 出[-1].是('量詞', '名', '人名') and (頭 := next((w for w in 表['心裡的動作'].split() if 字.startswith(w)), '')) and 詞庫.查(字[len(頭):])['型別']:
        收(頭, i, '動')
        收(字[len(頭):], i + len(頭), '名')
        return b
    if len(字) == 1 and 字 not in 詞類() and (b < len(句)) and (詞庫.查(句[i:i + 2])['從'] == '整詞') and (詞庫.查(句[i:i + 2])['型別'][:1] == ['人']) and ('動' in 詞類().get(句[i + 2:i + 3], ())):
        收(句[i:i + 2], i, '名')
        return i + 2
    if len(字) == 2 and 字 not in 詞類() and ('情形' in 詞類().get(字[0], ())) and ('動' in 詞類().get(字[1], ())) and (詞庫.查(字)['從'] in ('', '單字')):
        收(字[0], i)
        return i + 1
    if len(字) > 2 and 字 not in 詞類() and (尾 := next((w for w in 表['價錢這個詞'].split() if 字.endswith(w)), '')) and 詞庫.查(字[:-len(尾)])['型別']:
        收(字[:-len(尾)], i, '名')
        收(尾, b - len(尾), '名')
        return b
    if len(字) > 2 and i == a and (性 == 'n') and (字 not in 詞類()) and 詞類().get(字[0], set()) & {'方向', '介'} and (not 詞類().get(字[0], set()) & {'問', '數', '每', '指', '顏色樣子'}) and (not 詞類().get(字[-1], set()) & {'方位', '動'}) and 詞庫.查(字)['型別'] and _器().tokenizer.FREQ.get(_簡(字)):
        收(字, i, '名')
        return b
    if len(字) > 1 and 字[-1] == 表['成'] and (字 not in 詞類()) and (字[:-1] in 表['做成別的'].split() + 表['切小'].split() + 表['變成幾份'].split() or '動' in 詞類().get(字[:-1], ())):
        收(字[:-1], i, '動')
        收(字[-1], b - 1)
        return b
    if 字 in 表['看後面才是動作'] and (not _像動作(句, b, 字)):
        收(字, i, *(詞類()[字] - {'動'} or {'名'}))
    elif 字[:1] in 表['情形']['沒做'].split() and '動' in 詞類().get(字[1:], ()) and (句[b:b + 1] in 表['介詞']['到'].split()):
        收(字[:1], i)
        收(字[1:], i + 1)
    elif 字 in 詞類():
        收(字, i)
    elif i == a and len(字) > 2 and (頭 := next((字[:n] for n in (2, 1) if 詞類().get(字[:n], set()) & _虛), '')) and all((詞類().get(c, set()) & _虛 for c in 字[len(頭):])):
        收(頭, i)
        return i + len(頭)
    elif len(字) == 2 and 字[0] in 表['介詞']['受'].split() + 表['介詞']['被'].split()[:1] and (詞庫.查(字[1])['從'] == '單字'):
        收(字[0], i)
        收(字[1], i + 1, '名')
    elif len(字) > 1 and 字[-1] in ' '.join(表['多少'].values()).split() and any((t.是('介') and t.字 in 表['介詞']['比'].split() for t in 出[-3:])):
        收(字[:-1], i, *(['代'] if '代' in (詞類().get(字[:-1]) or ()) else ['人名' if 性.startswith('nr') or len(字) == 3 else '名']))
        收(字[-1], b - 1)
    elif len(字) > 2 and '動' in 詞類().get(字[0], ()) and (字[1] in 表['還不會的'].split()):
        收(字[0], i)
        收(字[1], i + 1)
        收(字[2:], i + 2, '名')
    elif 詞庫.查(字)['從'] in ('', '單字') and (n := _動加尾(字)):
        收(字[:n], i, *([] if 字[:n] in 詞類() else ['名']))
        i += n
        return i
    elif i == a and 性.startswith('nr') and (len(字) > 2) and ('動' in 詞類().get(字[0], ())) and 詞庫.查(字[1:])['型別']:
        i += 1
        收(字[0], i - 1)
        蓋.update({x: (i, b, 'n') for x in range(i, b)})
        return i
    elif i == a and len(字) > 1 and (性[:1] in 'nsfj') and (字[-1] in 表['方位'].split()) and (len(字) > 2 or 詞庫.查(字[:-1])['型別']):
        收(字[:-1], i, '名')
        收(字[-1], b - 1)
    elif i == a and (len(字) == 2 and 詞庫.查(字)['從'] in ('單字', '') or (len(字) > 2 and 字[0] not in '大小' and (詞庫.查(字)['靠'] == 字[1:]))) and (字[0] in 表['樣子從名詞拆']['字'].split()) and set(詞庫.查(字[1:])['型別']) & set(表['樣子從名詞拆']['哪幾種才拆'].split()):
        收(字[0], i, '顏色樣子')
        收(字[1:], i + 1, '名')
    elif len(字) > 1 and i == a and (n := next((n for n in range(len(字) - 1, 0, -1) if '動' in 詞類().get(字[:n], ()) and all((c in 詞類() and 詞類()[c] & {'方向', '介', '做完'} for c in [字[n:]]))), 0)):
        收(字[:n], i)
        收(字[n:], i + n)
    elif i == a and _一個意思(字, 性) and (not ('方位' in 詞類().get(字[0], ()) and 出 and (出[-1].位 + len(出[-1].字) == i) and set(詞庫.查(出[-1].字)['型別']) & {'地方', '家具', '容器'})):
        收(字, i, '動', '不認得的動')
    elif len(字) > 1 and i == a and (n := next((n for n in range(len(字) - 1, 0, -1) if 字[:n] in 詞類() and (字[n:] in 詞類() if 性[:1] in 'vrmdp' and '動' in 詞類()[字[:n]] else 性[:1] in 'vrmdp' or 字 in 表['斷詞器黏起來的虛字'].split() or 詞類()[字[:n]] & {'每', '指', '問'})), 0)):
        i += n
        收(字[:n], i - n)
        return i
    else:
        收(字, i, *(['動', '不認得的動'] if 性[:1] == 'v' and 詞庫.查(字)['從'] not in ('整詞', 'COW') and (len(字) > 1) else ['人名'] if 性.startswith('nr') and (not ((字[-1] in '子兒' or len(字) == 1) and 詞庫.查(字)['型別'])) or (len(字) == 2 and 字[0] in 表['人名頭'].split() and (字[1] in 表['人名第二字'].split())) else ['名'] if 性[:1] in 'nsjliz' or 詞庫.查(字)['型別'] else ['動', '不認得的動'] if 性 in ('v', 'vn', 'vi', 'vg') else ['不懂']))
    return b
from 基本.中文 import 只配jieba, 選類
切完再看 = (只配jieba._有筆, 選類.照('三部分'), 選類.照('打八折'), 選類.照('便宜了多少'), 選類.照('每賣一輛'), 只配jieba._切開的譯名, 選類.照('上了公車'), 選類.照('剩下的全給'), 選類.照('過不久'), 選類.照('之前放進'), 選類.照('收藏裡有'), 選類.照('誰對誰的比賽'), _黏著幾倍, _誰在做, _比誰, _名字連在一起, _店名, _12幅畫, _照這樣的速度, _幾點幾分, 選類.照('之後他'), _譯名, _多少車錢, _小某, _哪一餐, _看了多久的書, _的數量, _擁有的, 只配jieba._井深, 只配jieba._那本書, _幾點的點, _節日的東西, 選類.照('代號是東西'), _數得出幾個, _開始, _活動怎麼了, _什麼前後, _當什麼時, _沒有東西, _要幾元, 選類.照('左邊自己'), _要了得了, _需要幾個, _幾分, 選類.照('幾天下來'), _搬上車, 選類.照('新買的'), 選類.照('露營的人'), 選類.照('壞的東西'), _裡面是代, _一些全部, _不是人名, _是人名, _句首語氣, _黏前面的字, _站在名詞的位置, 選類.照('量詞當名詞'), 選類.照('很重的'), 選類.照('全部是誰的'), 選類.照('屬於誰的'), 選類.照('還差幾個'), 選類.照('打的是球'), 選類.照('當裝飾'), 選類.照('還把'), 選類.照('身上還有'), 選類.照('洗乾淨'), 選類.照('比一早'), 選類.照('倍還多'), 選類.照('長是多少'), 選類.照('長比寬多'), 選類.照('貼紙數是'), 選類.照('離考試還有'), 選類.照('比攪拌多'), 選類.照('兩站之間相距'))
切的步 = (_夾空格, _代號, _兩樣黏著, 只配jieba._牧場裡, _這班車, 只配jieba._認得的詞後面是人, _姓名, _班和數, 只配jieba._每和這後面, 只配jieba._黏在名字上的, 只配jieba._後面接著做的, _不是, _一般的詞)

def 切(句: str) -> list:
    著 = 切著(句)
    while 著.i < len(句):
        著.看這塊()
        if 著.性[:1] in 'xw' and (not re.search('\\w', 著.字)):
            著.i = 著.b
            continue
        著.i = next((k for f in 切的步 if (k := f(著)) is not None))
    for f in 切完再看:
        f(著.出, 句)
    return _量詞作保(_黏回去(著.出, 句), 句)
