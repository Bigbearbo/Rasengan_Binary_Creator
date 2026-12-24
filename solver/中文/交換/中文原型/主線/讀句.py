# -*- coding: utf-8 -*-
import json, os, re
from fractions import Fraction as F
庫 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '詞庫.json'), encoding='utf-8'))

class 拒(Exception):
    pass

def _建表(庫):
    表 = {}

    def 登(詞們, 類, 值=None):
        for w in 詞們.split():
            表.setdefault(w, {})[類] = 值 if 值 is not None else w
    for 名, 念 in 庫['概念'].items():
        登(念['詞'], '動', 名)
    for 向, 詞 in 庫['補語'].items():
        登(詞, '補', 向)
    for w, 角 in 庫['角色詞'].items():
        登(w, '角', 角)
    登(庫['方位'], '方')
    for 點, 詞 in 庫['時點'].items():
        登(詞, '時', 點)
    登(庫['略'], '略')
    登(庫['合'], '合')
    登(庫['擋'], '擋')
    登(庫['連'], '連')
    登(庫['群'], '群')
    for 性, 詞 in 庫['人'].items():
        登(詞, '人', 性)
    for w, 性 in 庫['代'].items():
        登(w, '代', 性)
    登(庫['全'], '全')
    for w in ('的', '是', '倍', '各', '各自', '每人', '每個人', '每位', '每', '單價', '多', '少', '多少', '著', '了', '這', '那', '其中', '自己'):
        登(w, '字')
    return 表
詞表 = _建表(庫)
量詞們 = sorted(set(庫['量詞'].split()), key=len, reverse=True)
處尾 = tuple(庫['處尾'].split())
錢字 = set(庫['錢'].split())
_中 = '零一二兩三四五六七八九十百千'
_數式 = re.compile(f"(?P<數>[0-9]+(?:\\.[0-9]+)?|幾|多少|一些|有些|若干|[{_中}]+)(?P<量>{'|'.join(map(re.escape, 量詞們))})?")
_每式 = re.compile(f"每(?P<數>[0-9]+|[{_中}]+)?(?P<量>{'|'.join(map(re.escape, [q for q in 量詞們 if q not in ('人', '位')]))})")

def 轉數(s):
    if s in ('幾', '多少'):
        return '?'
    if s in ('一些', '有些', '若干'):
        return '某'
    if re.fullmatch('[0-9.]+', s):
        return F(s)
    位 = {c: i for i, c in enumerate('零一二三四五六七八九')}
    位['兩'] = 2
    總 = 段 = 0
    for c in s:
        if c in 位:
            段 = 位[c]
        else:
            總 += (段 or 1) * {'十': 10, '百': 100, '千': 1000}[c]
            段 = 0
    return F(總 + 段)

def _起動(片):
    for 長 in (5, 4, 3, 2):
        w = 片[:長]
        if len(w) == 長 and w in 詞表 and (not {'人'} >= set(詞表[w])):
            return True
    頭 = 詞表.get(片[:1], {})
    return '動' in 頭 and len(片) > 1 and (片[1] in '了著給' or 片[1].isdigit() or '補' in 詞表.get(片[1], {}) or (片[1:2] in '把被從'))

def _量後名(文, i):
    頭 = 詞表.get(文[i:i + 1], {})
    if 文[i:i + 1].isdigit() or 文[i:i + 1] in '、幾後時又再還並與和跟而都就進往去來' or _起動(文[i:]) or any((k in 頭 for k in ('角', '略', '補', '代', '字'))):
        return ''
    if any((文.startswith(w, i) for w in 全人 if w not in 物人)):
        return ''
    j = i + 1
    while j < len(文):
        if 文[j].isdigit() or 文[j] == '幾' or _起動(文[j:]) or (文[j] in '給送和跟與的在從把被後又再還並時進到往就先') or (文[j + 1:j + 2] in ('走', '掉') and j >= i + 2):
            return 文[i:j]
        j += 1
    return 文[i:]
角首 = {w for w in 庫['角色詞'] if len(w) == 1} | set('的了又再也還先')
全人 = [w for 詞 in 庫['人'].values() for w in 詞.split() if len(w) > 1]
物人 = set('學生 旅客 乘客 客人 朋友 同學 小朋友 老師 工人'.split())
方尾 = tuple(庫['方位'].split())

def _去方(w):
    for f in sorted(方尾, key=len, reverse=True):
        if w.endswith(f) and len(w) > len(f):
            return w[:-len(f)]
    return w

def 不是問(題):
    return re.sub('(?:又?過了?|這|前|隔了?)(?:好)?幾(?:天|週|個月|年|分鐘|個?小時)(?:後|以後|之後)?|幾(?:天|週|個月|年|分鐘|個?小時)(?:後|以後|之後)', '後來', 題)

def _時點(片):
    詞 = 庫['發生沒']
    有 = lambda 類: any((w in 片 for w in 詞[類].split()))
    動 = f"(?:[再又也就]|[^，。0-9]{{0,4}}?[給幫向跟])?(?:{'|'.join(詞['得失'].split())})"
    未 = 有('未來') or 有('打算') or (bool(re.search(f'(?:(?<![不機社誤])[想會要]|準備)(?:再|又|也)?{動}', 片)) and (not re.search('每|需要|只要|重要|一共要|總共要|共要', 片)))
    return {'未': bool(未), '成': 有('成真'), '兩可': bool(re.search(f"(?:{'|'.join(詞['兩可'].split())}){動}", 片))}

def 說時間(題):
    if re.search('比|相差|每|哪', 題):
        return 題
    詞 = 庫['時間']
    或 = lambda 類: '|'.join(sorted(詞[類].split(), key=len, reverse=True))
    段 = f"(?:{或('段')})?"
    式 = f"(?:[上下這本]個?(?:{或('日')})[一二三四五六日天]?{段}|(?:{或('日')})[一二三四五六日天末]{段}|[上下這本]個月|第[一二三四五六七八九十]+(?:{或('課')})[時前後]?{段}|(?:{或('場合')})(?:時|前|後|的時候)|(?:過了?)?(?:幾天|不久|隔天|第二天)後?)"
    return re.sub(f'(^|[，。！；])((?:[一-鿿]{{2,3}}(?={式}))?){式}(?![0-9的有])', '\\1\\2', 題)

def 稱呼(題):
    職 = [w for w in 庫['人']['?'].split() if len(w) > 1]
    尾 = '伯伯|叔叔|阿姨|爺爺|奶奶|先生|小姐'
    return re.sub(f"({'|'.join(職)})(?:{尾})(?![小阿])", '\\1', 題)

def 發生的(題):
    片 = re.split('([，。！？?；;])', 題)
    句 = 片[0::2]
    標 = 片[1::2] + ['']
    數 = f'[0-9{_中}]'
    問 = next((i for i in range(len(句) - 1, -1, -1) if re.search('幾|多少', 句[i])), None)
    if 問 is None:
        return 題
    未 = [i for i, x in enumerate(句) if i != 問 and re.search(數, x) and _時點(x)['未']]
    if re.search('平分|平均|每', 題):
        return 題
    if any((w in 句[問] for w in ('現在', '目前'))) and any((_時點(x)['兩可'] and re.search(數, x) for x in 句[:問])):
        raise 拒('決定了，但沒說做了沒')
    if not 未:
        return 題
    問句 = '，'.join(句[max([i + 1 for i in range(問) if 標[i] in '。！？?；;' or re.search(數, 句[i])] + [0]):問 + 1])
    if _時點(問句)['未'] or re.search('後|到時', 問句):
        return 題
    if any((_時點(x)['成'] for x in 句)):
        raise 拒('打算的事後來有沒有做，還不會')
    if not any((w in 問句 for w in 庫['時點']['今'].split() + ['今天'] if w != '最後')):
        raise 拒('有還沒發生的事，不清楚問的是現在還是以後')
    if any((i > 未[0] and i != 問 and (i not in 未) and re.search(數, x) for i, x in enumerate(句))):
        raise 拒('還沒發生的事後面又有別的數量，不清楚發生了沒')
    return ''.join((x + b for i, (x, b) in enumerate(zip(句, 標)) if i not in 未))

def 指現在(題):
    return re.sub('(?:之後|以後|後)?才?(?:變成|剩下|成為|是|有)?(?:現在|目前|剩下)的(?:數量|數目|樣子)', '', 題)

def 主人的(句, 題):
    for m in re.finditer(f'([一-鿿]{{2,4}})的(?=[0-9{_中}]+[一-鿿])', 句):
        for 長 in (4, 3, 2):
            人 = m[1][-長:]
            前 = 句[:m.end(1) - 長]
            if len(人) != 長 or (題.count(人) < 2 and 人 not in 全人) or (人 in 詞表 and '動' in 詞表[人]):
                continue
            核 = 前[:-1] if 前.endswith('了') else 前
            for n in (3, 2, 1):
                w = 核[-n:]
                根 = w[:-1] if len(w) > 1 and w[-1] in '走掉去' and (w not in 詞表) else w
                念 = 詞表.get(根, {}).get('動')
                if len(w) != n or not 念 or len(核) <= n:
                    continue
                誰, 物 = (核[:-n], 句[m.end():])
                if re.search('[從向跟和給被把]', 誰):
                    break
                if 念 in ('雙向', '取', '轉入', '買入'):
                    return f'{誰}從{人}那裡{w}了{物}'
                if 念 == '消去':
                    頭 = re.match('(?:後來|之後|接著|然後|隔天|最後|昨天|今天|早上|下午|晚上)?', 誰)[0]
                    return f'{頭}{人}被{誰[len(頭):]}{w}了{物}'
                break
    return 句

def 題內詞(句們):
    物, 人 = (set(), {})
    全 = '，'.join(句們)
    for 句 in 句們:
        for m in _數式.finditer(句):
            if not m['量'] or m.end() >= len(句):
                continue
            尾 = 句[m.end():]
            尾 = 尾.split('的')[-1]
            名 = _量後名(尾, 0) if 尾 else ''
            if re.fullmatch('[一-鿿]花|花[生瓶盆束瓣燈環籃]', 尾):
                物.add(尾)
                continue
            if 名 and 名 == 尾 and (名 not in 詞表 or 名 in 物人) and (len(名) <= 6) and (尾[0] not in '裡上') and (_去方(名) == 名):
                物.add(名)
        頭 = re.match('[一-鿿]{1,4}', 句)
        for 起 in {0} | {m.end() for m in re.finditer('給|跟|和|從|向|比|把|被|問|與|後來|接著|然後|起初|原本|開始|早上|下午', 句)}:
            for 長 in (4, 3, 2):
                w = 句[起:起 + 長]
                if len(w) == 長 and re.fullmatch('[一-鿿]+', w) and (全.count(w) >= 2 or (長 < 4 and False)) and (not _含詞(w)) and (not (全.count(w[:-1]) > 全.count(w) and len(w) > 2 and (w[-1] in '一有原又先再把被給拿'))) and (not {'角', '補', '字', '略'} & set(詞表.get(w[0], {}))) and (not w[0] in '投騎坐搭開走跑') and (len(re.findall(re.escape(w) + f"[一-鿿]{{0,2}}?(?:{'|'.join(處尾)})", 全)) < 全.count(w)) and (not any((w[-1] == p[0] and w + p[1:] in 全 for p in 全人))):
                    人[w] = 全.count(w)
                    break
    return (物, set(人))

def _含詞(w):
    if w in 詞表 or w.endswith(處尾) or w.endswith(方尾):
        return True
    if re.search(f"[{_中}幾](?:{'|'.join(map(re.escape, 量詞們))})", w):
        return True
    for i in range(len(w)):
        for 長 in (1, 2, 3):
            s = w[i:i + 長]
            if len(s) == 長 and s in 詞表 and (not (長 == 1 and i in (1, 2) and (len(w) <= 3) and (s in '福順成發長生開進回上中美'))):
                return True
    return False

class 塊(dict):
    __getattr__ = dict.get
_斷 = None

def 詞界(句):
    global _斷
    if _斷 is None:
        import logging, jieba, jieba.posseg as P
        jieba.setLogLevel(logging.ERROR)
        器 = jieba.Tokenizer()
        器.initialize()
        for w in 詞表:
            if len(w) > 1:
                器.add_word(w, 200000)
        _斷 = P.POSTokenizer(器)
    出, i = ({}, 0)
    for t in _斷.cut(句):
        w, 性 = (t.word, t.flag)
        if len(w) > 1 and w not in 詞表 and re.fullmatch('[一-鿿]+', w) and (not re.search(f'[{_中}幾]', w)) and (w[0] not in 角首) and (w[-1] not in '裡上中內下前後時'):
            後 = 句[i + len(w):]
            接 = not 後 or any((後[:k] in 詞表 for k in (1, 2, 3))) or 後[0].isdigit()
            會切 = any(({'動', '補'} & set(詞表.get(c, {})) for c in w))
            if 性 == 'nr' and len(w) in (2, 3) and 接 and (not _夾動(w)) and (w[0] not in '和跟與同及') and (not i or 句[i - 1] in '，的給和跟與'):
                出[i] = (w, '人')
            elif 會切 and 接 and (性[:1] == 'n') and (性 != 'nr') and (not re.search('每|新|' + '|'.join((q for q in 量詞們 if len(q) == 1 and q in '枝杯斤顆瓶')), w)):
                出[i] = (w, '處' if w.endswith(處尾) else '物')
        i += len(w)
    return 出

def _夾動(w):
    return any(('動' in 詞表.get(c, {}) for c in w[:1]))

def 切(句, 物詞, 人詞):
    出, i, 生 = ([], 0, '')
    界 = 詞界(句)

    def 收生():
        nonlocal 生
        if 生:
            出.append(塊(種='生', 文=生))
            生 = ''
    while i < len(句):
        if (q := re.match(f'第[0-9{_中}]+[一-鿿]', 句[i:])):
            收生()
            出.append(塊(種='人' if q[0][-1] in '組班隊位個人排' else '詞', 文=q[0], 類=None if q[0][-1] in '組班隊位個人排' else {'略': q[0]}))
            i += q.end()
            continue
        if i in 界 and (not 生) and (not any((界[i][0].startswith(w) or w.startswith(界[i][0]) for w in 物詞 | 人詞))):
            w, 種 = 界[i]
            出.append(塊(種=種, 文=w))
            i += len(w)
            continue
        m = _數式.match(句, i)
        每量 = False
        if 句[i] == '每' and (q := _每式.match(句, i)):
            m, 每量 = (q, True)
        長詞 = max((長 for 長 in range(2, 9) if 句[i:i + 長] in 詞表 and i + 長 <= len(句)), default=0)
        if m and (not 每量) and (長詞 >= m.end() - i) and (not 句[i].isdigit()) and ('字' not in 詞表[句[i:i + 長詞]]):
            m = None
        if m and (m['量'] or 每量 or m['數'] in ('幾', '多少', '一些', '有些', '若干') or m['數'][0].isdigit()) and (not (生 and (m['數'] or 'x') in '一十千百')):
            收生()
            數, 量, j = (轉數(m['數'] or '一'), m['量'], m.end())
            if 句[j:j + 1] == '倍':
                出.append(塊(種='倍', 數=數, 文=句[i:j + 1]))
                i = j + 1
                continue
            修 = ''
            物 = ''
            if 量 not in ('元', '塊錢', '倍'):
                片 = 句[j:]
                候 = [w for w in 物詞 | set(人詞 if False else ()) if w in 片[:len(w) + 4] and (not re.search('[給送放被把]', 片[:片.find(w)])) and (not (_去方(w).endswith(處尾) and '的' in 片[:片.find(w)])) and (not any((p in 片[:片.find(w)] for p in 人詞 | set(全人))))]
                if 候:
                    w = min(候, key=lambda w: (片.find(w), -len(w), w))
                    k = 片.find(w)
                    修 = 片[:k].rstrip('的')
                    物 = w
                    j += k + len(w)
                    if 修 and (修 in 詞表 or 修[0] in '和跟' or _起動(修) or re.search(f'[0-9幾{_中}]', 修)):
                        修, 物, j = ('', '', m.end())
                elif 片 and 片[0] not in '了著，':
                    物 = _量後名(片, 0)
                    j += len(物)
                    if re.search('的|裝', 物[1:]):
                        raise 拒(f'物名讀不懂：{物}')
            elif 句[j:j + 1] == '的' or not 量:
                pass
            出.append(塊(種='量', 數=數, 位=量, 物=物, 修=修, 文=句[i:j], 每=每量))
            i = j
            continue
        中 = None
        for 長 in range(min(8, len(句) - i), 0, -1):
            w = 句[i:i + 長]
            if w in 人詞:
                中 = 塊(種='人', 文=w)
                break
            if w in 物詞:
                中 = 塊(種='物', 文=w)
                break
            if w in 詞表:
                c = 詞表[w]
                中 = 塊(種='詞', 文=w, 類=c)
                break
            前塊 = 出[-1] if 出 else None
            起頭 = not 生 and (前塊 is None or '角' in (前塊.類 or {}) or 前塊.文 == '的' or any((k in (前塊.類 or {}) for k in ('略', '時', '補', '動', '連'))) or (前塊.種 == '人'))
            if 長 >= 2 and w.endswith(處尾) and 起頭 and (w[0] not in 角首) and (not {'角', '補', '字', '略'} & set(詞表.get(w[0], {}))) and (not re.search(f'[幾{_中}0-9]', w)) and (not _夾詞(w[1:])) and (not w[0] in '用把給') and (not any((p in w for p in 人詞))):
                中 = 塊(種='處', 文=w)
                break
        if 中:
            收生()
            出.append(中)
            i += len(中.文)
        else:
            生 += 句[i]
            i += 1
    收生()
    return 出

def _夾詞(w):
    return any((w[i:i + 長] in 詞表 for 長 in (1, 2, 3) for i in range(len(w) - 長 + 1) if w[i:i + 長] not in 處尾 and (not 詞表.get(w[i:i + 長], {}).get('量'))))
後跟 = {'給', '到', '在'}

def _類(b):
    return b.類 or {} if b else {}

def 成組(塊們):
    組, i, n = ([], 0, len(塊們))

    def 看(k):
        return 塊們[k] if 0 <= k < n else None

    def 是名(b):
        return b is not None and (b.種 in ('生', '人', '物', '處') or any((k in _類(b) for k in ('人', '代', '群'))))
    while i < n:
        b = 塊們[i]
        c = _類(b)
        w = b.文
        if b.種 == '生' and 看(i + 1) and ('補' in _類(看(i + 1))) and ('動' not in c) and (not w.endswith(處尾)) and (not (看(i + 1).文 in ('上', '下') and (not (看(i + 2) and (看(i + 2).種 == '量' or 看(i + 2).文 == '了'))))):
            if len(w) >= 2 and 組 and (組[-1].組 == '角'):
                組.append(塊(組='名', 名=w[:-1], 種='處', 文=w))
                b = 塊(b, 文=w[-1])
                w = b.文
            if len(w) == 1 and (not (組 and 組[-1].帶)):
                組.append(塊(組='影')) if not 組 else None
                塊們 = 塊們[:i] + [b] + 塊們[i + 1:]
        if w == '沒有':
            組.append(塊(組='動', 念='有', 文='有', 全文='沒有'))
            i += 1
            物 = 看(i).文 if 看(i) and 看(i).種 in ('物', '生') else ''
            組.append(塊(組='量', 數=F(0), 位=None, 物=物, 文='沒有' + 物))
            i += 1 if 物 else 0
            continue
        if '擋' in c:
            raise 拒(f'還不會的概念：{w}')
        if b.種 == '量':
            if 組 and 組[-1].組 == '量' and (not 組[-1].每) and (not b.每) and 看(i - 1) and (看(i - 1).種 == '量') and (組[-1].位 not in 錢字) and (b.位 not in 錢字) and (not 組[-1].物) and (組[-1].數 not in ('?', '某')) and (b.數 not in ('?', '某')):
                p = 組.pop()
                b = 塊(b, 數=p.數 * b.數, 文=p.文 + b.文)
            組.append(塊(b, 組='量'))
            i += 1
            continue
        if b.種 == '倍':
            組.append(塊(組='倍', 數=b.數, 文=w))
            i += 1
            continue
        if w == '幾':
            raise 拒('幾：沒有單位')
        前名 = any((g.組 in ('名', '量', '影') for g in 組))
        未知動 = b.種 == '生' and 前名 and (not (組 and (組[-1].組 in ('角', '連') or 組[-1].帶))) and 看(i + 1) and ('補' in _類(看(i + 1)) or 看(i + 1).文 in ('了', '著') or 看(i + 1).種 == '量')
        if w in ('要', '想') and 看(i + 1) and ('動' in _類(看(i + 1))):
            i += 1
            continue
        if w == '用' and 看(i + 1) and 看(i + 1).每:
            i += 1
            continue
        if c.get('動') == '有' and 看(i + 1) and (看(i + 1).文 == '的') and 組 and (組[-1].組 == '名') and 是名(看(i + 2)):
            名塊 = 組.pop()
            組.append(塊(名塊, 主有=名塊.名, 名=看(i + 2).文, 種='物'))
            i += 3
            continue
        if w == '給' and any((g.組 == '動' and (not g.帶) for g in 組)) and 看(i + 1) and 是名(看(i + 1)) and (not any((b2.種 == '量' for b2 in 塊們[i + 1:]))):
            組.append(塊(組='角', 角='給', 文=w))
            i += 1
            continue
        if '動' in c or 未知動 or ('補' in c and w in ('走', '來', '去', '回', '進', '開', '出') and ('角' not in c)) or (w == '給' and (not (組 and 組[-1].組 == '動'))):
            g = 塊(組='動', 念=c.get('動', '未知動' if 未知動 else '動身'), 文=w, 補=None, 全文=w)
            i += 1
            while i < n:
                x, y = (看(i), _類(看(i)))
                if x.文 == '了':
                    i += 1
                    continue
                if x.文 == '著':
                    g['著'] = True
                    i += 1
                    continue
                if x.文 == '給':
                    g['補'] = '給'
                    g['帶'] = '給'
                    i += 1
                    continue
                if '補' in y and (not (x.文 in ('上', '下') and False)):
                    g['補'] = y['補']
                    g['全文'] += x.文
                    i += 1
                    if 是名(看(i)) and (看(i).種 == '處' or 看(i).文.endswith(處尾) or (看(i + 1) and '方' in _類(看(i + 1)))):
                        g['帶'] = '從' if y['補'] == '離' else '到'
                    elif '角' in y and 是名(看(i)):
                        g['帶'] = '從' if y['補'] == '離' else y['角']
                    continue
                if '動' in y and y['動'] in ('動身', '有') and (x.文 in ('剩', '剩下', '有')) and (g.念 == '有'):
                    g['全文'] += x.文
                    i += 1
                    continue
                break
            if g.文.endswith('給'):
                g['帶'] = '給'
            if g.著 and g.念 not in ('有',):
                g['念'], g['存在'] = ('有', True)
            組.append(g)
            i += 1 if False else 0
            continue
        if '角' in c:
            下 = 看(i + 1)
            if w == '在' and 下 is None:
                i += 1
                continue
            組.append(塊(組='角', 角=c['角'], 文=w))
            i += 1
            continue
        if 是名(b):
            名, 種, 主有, 別 = (w, '人' if b.種 == '人' or c else b.種, None, None)
            i += 1
            if 種 == '人' and '人' in c and 看(i) and (看(i).種 in ('人', '生')) and (not _類(看(i))) and (看(i).種 == '人' or 2 <= len(看(i).文) <= 3):
                別, 名 = (名, 看(i).文)
                i += 1
            if b.種 == '生' and len(w) <= 2 and 看(i) and ('人' in _類(看(i))):
                名, 種 = (w + 看(i).文, '人')
                i += 1
            if '代' in c or '群' in c:
                if 看(i) and 看(i).文 == '自己':
                    i += 1
            while 看(i) and 看(i).文 == '的' and 是名(看(i + 1)):
                主有, 名, 種 = (名, 看(i + 1).文, 看(i + 1).種)
                i += 2
            if 種 == '人' and (not 主有) and 看(i) and (看(i).種 in ('處', '生')) and 看(i + 1) and ('方' in _類(看(i + 1))) and (len(看(i).文) <= 3):
                主有, 名, 種 = (名, 看(i).文, '處')
                i += 1
            if 看(i) and '方' in _類(看(i)):
                身 = 看(i).文[0] in '身手那這'
                i += 1
                if not 身:
                    種 = '處'
            elif 種 == '生' and 名.endswith(處尾):
                種 = '處'
            if 種 == '生' and 看(i) and (看(i).文 in ('了', '著') or (看(i).種 == '量' and (not any((g.組 in ('動', '角') for g in 組))))) and (not 主有):
                raise 拒(f'沒學過的動詞：{名}')
            if 種 == '生' and len(名) == 1 and (not 主有) and 看(i) and ('動' in _類(看(i))):
                raise 拒(f'沒學過的動詞：{名}{看(i).文}')
            組.append(塊(組='名', 名='群' if '群' in c else 名, 種=種, 主有=主有, 別=別, 群='群' in c, 文=w))
            continue
        i += 1
        if w.startswith(('拿到', '收到')) and '全' in c:
            組.append(塊(組='量', 數='得', 位=None, 物='', 文=w))
            continue
        if '全' in c and (not ('合' in c and (not (組 and 組[-1].組 == '角')))):
            組.append(塊(組='量', 數='全', 位=None, 物='', 文=w))
            continue
        if '時' in c:
            組.append(塊(組='時', 時=c['時'], 文=w))
            continue
        if w in ('各', '各自', '每人', '每個人', '每位'):
            組.append(塊(組='各', 文=w))
            continue
        if w in ('每', '單價'):
            組.append(塊(組='每', 文=w))
            continue
        if w in ('多', '少'):
            組.append(塊(組='多少', 文=w))
            continue
        if '合' in c:
            組.append(塊(組='合', 文=w))
            continue
        if '連' in c:
            組.append(塊(組='連', 文=w))
            continue
        if '方' in c:
            組.append(塊(組='名', 名='此處', 種='處', 文=w))
            continue
        if w in ('的', '是', '其中', '自己', '了', '這', '那', '著'):
            組.append(塊(組='字', 文=w))
            continue
        if '略' in c:
            continue
        if '補' in c:
            raise 拒(f'補語前面沒有動詞：{w}')
        raise 拒(f'不知道怎麼放：{w}')
    return 組
D單 = 塊(組='量', 數=F(1), 位=None, 物='', 文='單價', 每=True)

def 切謂語(組):
    動位 = [i for i, g in enumerate(組) if g.組 == '動']
    if len(動位) >= 2 and 組[動位[0]].文 == '有' and (not any((g.組 == '名' for g in 組[:動位[0]]))) and any((g.組 == '量' for g in 組[動位[0]:動位[1]])):
        組 = 組[:動位[0]] + 組[動位[0] + 1:]
        動位 = [i for i, g in enumerate(組) if g.組 == '動']
    for a in 動位[1:]:
        if a + 2 < len(組) and 組[a + 1].文 == '的' and (組[a + 2].組 == '量') and (組[a - 1].組 == '名'):
            組 = 組[:a - 1] + [塊(組='角', 角='從', 文='的')] + [組[a - 1]] + 組[a + 2:]
            動位 = [i for i, g in enumerate(組) if g.組 == '動']
            break
    if len(動位) <= 1:
        return [組]
    段, 起 = ([], 0)
    for a, b in zip(動位, 動位[1:]):
        切點 = b
        for k in range(a + 1, b):
            if 組[k].組 == '角' and 組[k].角 not in 後跟:
                切點 = k
                break
            if 組[k].組 == '名' and 組[k].種 == '人' and (組[k - 1].組 not in ('角', '動', '連')):
                切點 = k
                break
        段.append(組[起:切點])
        起 = 切點
    段.append(組[起:])
    出 = []
    for k, 節 in enumerate(段):
        動 = next((g for g in 節 if g.組 == '動'), None)
        後 = 段[k + 1] if k + 1 < len(段) else None
        if 動 and 後 and (動.念 not in ('有', '動身', '轉出', '付', '找', '均', '比')) and (not any((g.組 == '量' or (g.組 == '名' and g.種 == '人') for g in 節[節.index(動):]))) and (not any((g.組 == '量' for g in 節))) and any((g.組 == '量' and g.數 != '?' for g in 後)) and (not any((g.組 == '角' for g in 後))):
            段[k + 1] = 節[:節.index(動)] + 後
            continue
        出.append(節)
    return 出

def 拆修飾(組):
    先 = []
    有字 = 塊(組='動', 念='有', 文='有', 全文='有', 補=None)
    for i, g in enumerate(組):
        if g.組 == '動' and g.念 == '有' and (i + 3 < len(組)) and (組[i + 1].組 == '量') and (組[i + 1].數 != '?') and (組[i + 2].文 == '的') and (組[i + 3].組 == '名') and (not any((x.組 == '名' for x in 組[:i][-1:]))):
            起 = i - 1 if i and 組[i - 1].組 == '時' else i
            先.append([塊(組[i + 3], 種='處' if 組[i + 3].名.endswith(處尾) else 組[i + 3].種)] + 組[起:i + 2])
            組 = 組[:起] + [塊(組[i + 3], 種=先[-1][0].種)] + 組[i + 4:]
            break
    量位 = [i for i, g in enumerate(組) if g.組 == '量']
    動位 = [i for i, g in enumerate(組) if g.組 == '動']
    if len(量位) >= 2 and 動位:
        a = 量位[0]
        主動 = next((i for i in 動位 if i > a), None)
        分人 = 主動 and 組[主動].帶 == '給' and (主動 + 1 < len(組)) and (組[主動 + 1].組 == '量')
        if 主動 and (not 分人) and any((q > 主動 for q in 量位)) and (組[a].數 != '?') and (組[a].位 not in 錢字) and (not 組[a].每) and (not any((組[k].組 == '連' for k in range(a, 量位[1])))):
            頭 = 組[:a]
            if 頭 and 頭[-1].文 == '的' and (len(頭) >= 2) and (頭[-2].組 == '名'):
                名 = 頭[-2]
                前 = 頭[:-2]
                把 = bool(前 and 前[-1].組 == '角' and (前[-1].角 == '客'))
                先.append([名, 有字, 組[a]])
                組 = (前[:-1] + [塊(組='角', 角='從', 文='從'), 名] if 把 else 前 + [名]) + 組[a + 1:]
            elif any((g.組 == '角' and g.角 == '客' for g in 頭)):
                k = next((i for i, g in enumerate(頭) if g.組 == '角' and g.角 == '客'))
                if any((g.組 == '名' for g in 頭[:k])) and (not any((g.組 == '名' for g in 頭[k:]))):
                    先.append([g for g in 頭[:k]] + [有字, 組[a]])
                    組 = 頭[:k] + 組[a + 1:]
    return (先, 組)

def 填角色(組, 句, 承):
    g = 塊(主=[], 文=句, 承=承, 處主={}, 別={})
    角, 末 = (None, None)

    def 放(x):
        nonlocal 角, 末
        名 = x.名
        if x.別:
            g.別[x.別] = 名
        if x.主有 and x.種 == '處':
            g.處主[名] = x.主有
        k = 角
        if k is None and 末 and g.連:
            k = 末
        elif k is None:
            if x.種 == '物':
                k = '物'
            elif g.動 is None and g.量 is None and (not (g.主 and x.種 == '人')):
                k = '主'
            elif g.動 is None and x.種 == '人' and (g.量 is None):
                raise 拒(f'兩個主語：{g.主}、{名}')
            elif x.種 == '人' and g.動 == '轉入':
                raise 拒(f'{g.全文} 後面的 {名} 是什麼角色不清楚')
            elif x.種 == '人' and g.動 is None and (not g.主):
                k = '主'
            elif x.種 == '人':
                k = '給'
            elif x.種 == '處':
                k = '到'
            elif g.動 and (g.量 is None or g.價) and (x.種 == '生'):
                k = '物'
            else:
                raise 拒(f'讀不懂的字：{名}')
        if x.主有 and x.種 in ('物', '生'):
            g['物'] = 名
            名 = x.主有
            if k == '物':
                k = '主'
        elif k == '客':
            k = '物'
        if k == '跟':
            k = '從'
        if k == '主' and x.種 == '處':
            k = '題處'
        if k in ('主', '給', '從', '被', '比'):
            if g.get(k) and (not g.連):
                raise 拒(f'{k} 有兩個：{g[k]}、{名}')
            g[k] = (g.get(k) or []) + [名]
        else:
            if g.get(k) and g[k] != 名:
                raise 拒(f'{k} 有兩個：{g[k]}、{名}')
            g[k] = 名
        if x.種 == '處':
            g.setdefault('處們', []).append(名)
        角, 末, g['連'] = (None, k, False)
    for i, x in enumerate(組):
        下 = 組[i + 1] if i + 1 < len(組) else None
        if x.組 == '名':
            放(x)
        elif x.組 == '角':
            if 角 and 角 != '在':
                raise 拒(f'{角} 後面沒有東西')
            if x.角 == '跟' and g.動 is None and (末 == '主') and any((y.組 in ('各', '合', '量') for y in 組[i:])) and (not any((y.組 == '動' and y.念 in ('雙向', '轉入', '買入') for y in 組[i:]))):
                g['連'] = True
                continue
            角 = x.角
        elif x.組 == '動':
            if 角 == '被':
                角 = None
                g['被'] = []
            elif 角:
                raise 拒(f'{角} 後面沒有東西')
            if g.差 and (not g.比):
                g['差'] = None
            g.update(動=x.念, 動文=x.文, 全文=x.全文, 補=x.補, 存在=x.存在)
            角, 末 = (x.帶, None)
        elif x.組 == '量':
            if 角 == '客':
                角 = None
            elif 角 == '給' and x.數 not in ('?', '全') and (x.位 in ('位', '個', '名', '人')) and (下 and 下.組 in ('各', '量') or g.量):
                g['給數'] = x.數
                角 = None
                continue
            elif 角 and 角 in ('給', '比', '從') and g.動 and (g.承 is not None) and (角 == '給'):
                角 = None
            elif 角:
                raise 拒(f'{角} 後面接數量')
            if g.每 is True and x.每:
                g['每'] = None
            if x.每 and 下 and (下.組 == '字'):
                下 = 組[i + 2] if i + 2 < len(組) else None
            if x.每 and 下 and (下.組 == '量') and (下.位 in 錢字):
                g['每價'] = x
                continue
            if g.每價 and g.每價 is not True and (x.位 in 錢字):
                g['價'] = x
                g['價物'] = g.每價
                g['每價'] = True
                continue
            if x.每 and g.量 is not None and g.動 and 下 and (下.組 == '量'):
                g['每'] = x
                continue
            if x.每:
                g['每'] = x
                continue
            if g.每 and g.每 is not True and (g.量 is not None) and g.動:
                g['每量'] = x
                continue
            if g.每 is True:
                g['每'] = D單
                g['量'] = x
                continue
            if g.量 is None:
                g['量'] = x
            elif g.連 or (x.位 in 錢字 and g.量.位 not in 錢字):
                g['價' if not g.連 else '量二'] = x
                g['連'] = False
            elif g.量.位 in 錢字 and x.位 not in 錢字 and (g.價 is None):
                g['價'], g['量'] = (g.量, x)
            else:
                raise 拒(f'一句兩個數量：{x.文}')
        elif x.組 == '每':
            g['每'] = True
        elif x.組 == '倍':
            g['倍'] = x.數
        elif x.組 == '多少':
            if g.比 or (角 is None and g.動 is None and (not (下 and 下.組 == '動'))):
                g['差'] = x.文
                g['動'] = g.動 or '比'
            elif g.動:
                g['末多'] = x.文
        elif x.組 == '時':
            if 角 == '比' and 下 and (下.文 == '的'):
                pass
            elif 角 == '比':
                g['比'] = ['初']
                角 = None
            else:
                g['時'] = x.時
        elif x.組 == '合':
            g['合'] = True
        elif x.組 == '各':
            g['各'] = True
        elif x.組 == '連':
            g['連'] = True
        elif x.文 == '是':
            if any((y.組 == '倍' for y in 組[i:])):
                角 = '比'
        elif x.文 == '其中':
            g['其中'] = True
    if 角 and (not (角 == '到' or (角 == '給' and g.量 is None))):
        raise 拒(f'{角} 後面沒有東西')
    if g.差 and (not g.比) and (g.動 not in ('比',)):
        g['差'] = None
    if g.每 is True:
        raise 拒('每後面沒有量')
    return g

def 讀一句(句, 物詞, 人詞):
    先, 組 = 拆修飾(成組(切(句, 物詞, 人詞)))
    出 = [塊(填角色(x, 句, None), 前提=True) for x in 先]
    return 出 + [填角色(s, 句, k > 0) for k, s in enumerate(切謂語(組)) if s]
