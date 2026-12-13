# -*- coding: utf-8 -*-
import copy
from . import 對應, 說
from . import 轉換層 as C
字母 = 'ABCDEFGH'
值位 = {'擁有': 2, '變化': 2, '移轉': 3, '每組': 2, '分配': 2, '單價': 1, '速率': 2, '比較倍': 3, '比較差': 3}
誰位 = {'擁有': 0, '變化': 0}
物位 = {'擁有': 1, '變化': 1, '移轉': 2, '每組': 1}
拒因白話 = [('解不出', 'I cannot work out the answer from what I read: something the question needs was never given a number.', '照我讀到的算不出來：題目要用到的某個量，我沒有讀到數字。'), ('有事實沒用到', 'One fact I read is not connected to what the question asks, so I may have read something wrong.', '我讀到的一句事實和題目問的東西接不上，可能有地方讀錯了。'), ('非整數答案', 'My reading gives an answer that is not a whole number, which looks wrong for this problem.', '照我的讀法算出來不是整數，看起來不對。'), ('答案為負', 'My reading gives a negative answer, which looks wrong.', '照我的讀法算出來是負的，看起來不對。'), ('沒有這個帳', 'The question asks about something I did not find in the facts.', '題目問的東西，我在事實裡沒找到。'), ('率沒有乘上量', "The question seems to ask for a 'per each' amount where a total is expected.", '題目問的地方我讀成了「每一個多少」，但那裡應該是一個總量。'), ('問題不是剛好一個', 'I did not find exactly one question.', '我沒有讀到剛好一個問題。'), ('有未讀句', 'There is a sentence I could not read.', '有一句我讀不懂。')]

def L(語, en, zh):
    return en if 語 == 'en' else zh

def 活(parsed):
    return [s for s in parsed if not s.get('略過')]

def 算(parsed, 開=None):
    return C.答(活(parsed), 開=C.寬 if 開 is None else 開, 行守門=C.層守門(活(parsed)))

def 拒因說(r, 語='en'):
    why = str(r.get('reason') or '')
    for k, en, zh in 拒因白話:
        if k in why:
            return L(語, en, zh)
    return L(語, 'I cannot answer with my current reading (' + why + ').', '照目前的讀法我答不出來（' + why + '）。')

def 解釋(parsed, 語='en'):
    問 = [s for s in 活(parsed) if s.get('概念') == '問題']
    if len(問) != 1:
        return None
    事 = [s for s in 活(parsed) if s.get('概念') != '問題']
    符 = {'加': ' + ', '減': ' − ', '乘': ' × ', '除': ' ÷ '}

    def 走(x, 頂=False):
        c = x.get('概念') if isinstance(x, dict) else None
        if c is None:
            return str(x)
        if c in 符 and len(x['參數']) >= 2:
            s = 符[c].join((走(q) for q in x['參數']))
            return s if 頂 else '(' + s + ')'
        if c == '負':
            return '−' + 走(x['參數'][0])
        r = C.答(事 + [dict(概念='問題', 參數=[x], 句號=問[0].get('句號'))], 開=C.寬, 守門=False)
        return str(r['value']) if r['status'] == 'ok' else '?'
    r = 算(parsed)
    左 = 走(問[0]['參數'][0], 頂=True)
    return f"{左} = {r['value']}" if r['status'] == 'ok' else 左

def 出題(parsed, 語='en'):
    題 = []
    for f in 對應.點['出題']:
        題 += f(parsed, 語) or []
    for q in 題:
        q.setdefault('型', '選')
    return sorted(題, key=lambda q: q.get('句號') or 0)

def 填題(parsed, k, 位, 語, 種):
    s = parsed[k]
    問 = L(語, f'''Sentence #{s.get('句號')}: "{s.get('原文') or ''}"\nI read: {說.句說(s, 語)}.\n''', f"第 {s.get('句號')} 句：「{s.get('原文') or ''}」\n我讀成：{說.句說(s, 語)}。\n")
    問 += {'數': L(語, 'What is the right number? Answer with just the number.', '正確的數是多少？只回數字。'), '誰': L(語, 'Who does it belong to? Answer with just the name.', '這是誰的？只回名字。'), '物': L(語, 'What thing is being counted? Answer with one word.', '數的是什麼東西？只回一個詞。')}[種]
    return {'來源': '追問', '句號': s.get('句號'), '行': [k], '型': '填', '問': 問, '改法': ('填', k, 位)}

def 欄題(parsed, k, 語):
    s = parsed[k]
    c = s.get('概念')
    選 = []
    if c in 值位:
        選.append((L(語, 'The number is wrong.', '數字不對。'), ('追問', 填題(parsed, k, 值位[c], 語, '數'))))
    if c in 誰位:
        選.append((L(語, 'It belongs to someone else.', '不是這個人（主體）的。'), ('追問', 填題(parsed, k, 誰位[c], 語, '誰'))))
    if c in 物位:
        選.append((L(語, 'It is counting a different thing.', '數的不是這種東西。'), ('追問', 填題(parsed, k, 物位[c], 語, '物'))))
    選.append((L(語, 'This should not be counted at all.', '這一行根本不該算進去。'), ('略過', [k])))
    選.append((L(語, 'Actually it is right.', '其實沒錯。'), ('確認', [k])))
    問 = L(語, f'''Sentence #{s.get('句號')}: "{s.get('原文') or ''}"\nI read: {說.句說(s, 語)}.\nWhat is wrong with my reading?''', f"第 {s.get('句號')} 句：「{s.get('原文') or ''}」\n我讀成：{說.句說(s, 語)}。\n哪裡讀錯了？")
    return {'來源': '追問', '句號': s.get('句號'), '行': [k], '型': '選', '問': 問, '選項': dict(zip(字母, 選))}

def 哪一行題(parsed, 語):
    行 = [k for k, s in enumerate(parsed) if not s.get('略過') and s.get('概念') != '問題'][:7]
    選 = [(f"#{parsed[k].get('句號')} {說.句說(parsed[k], 語)}", ('追問', 欄題(parsed, k, 語))) for k in 行]
    選.append((L(語, 'None of these; I am not sure.', '都不是／不確定。'), ('停', '事實讀錯')))
    return {'來源': '追問', '句號': None, '行': [], '型': '選', '問': L(語, 'Which of these did I read wrong?', '哪一行我讀錯了？'), '選項': dict(zip(字母, 選))}

def 所求題(parsed, 語):
    帳, 見 = ([], set())
    for s in 活(parsed):
        if s.get('概念') in ('擁有', '變化') and len(s.get('參數', [])) >= 2 and ((s['參數'][0], s['參數'][1]) not in 見):
            見.add((s['參數'][0], s['參數'][1]))
            帳.append((s['參數'][0], s['參數'][1]))
    選 = []
    for o, i in 帳[:5]:
        x = dict(概念='擁有', 參數=[o, i, '？', '現在'])
        選.append((說.式說(x, 語), ('改問', x)))
    for i in sorted({i for _, i in 帳}):
        誰 = [o for o, j in 帳 if j == i]
        if len(誰) >= 2 and len(選) < 7:
            x = dict(概念='加', 參數=[dict(概念='擁有', 參數=[o, i, '？', '現在']) for o in 誰])
            選.append((L(語, f"the total {i} of {', '.join(map(str, 誰))}", f"{'、'.join(map(str, 誰))}的{i}合計"), ('改問', x)))
    選.append((L(語, 'None of these.', '都不是。'), ('停', '所求讀錯')))
    return {'來源': '追問', '句號': None, '行': [], '型': '選', '問': L(語, 'What does the question ask for?', '題目問的是哪一個？'), '選項': dict(zip(字母, 選))}

def 沒用到題(parsed, r, 語):
    import re
    m = re.search('有事實沒用到.*第 (\\d+) 句', str(r.get('reason') or ''))
    if not m:
        return None
    n = int(m.group(1))
    行 = [k for k, x in enumerate(parsed) if x.get('句號') == n and x.get('概念') != '問題' and (not x.get('略過'))]
    if not 行:
        return None
    白 = '; '.join((說.句說(parsed[k], 語) for k in 行))
    原 = parsed[行[0]].get('原文') or ''
    問 = L(語, f'Sentence #{n}: "{原}"\nI read: {白}.\nBut the way I read the question, this is never used. Which is it?', f'第 {n} 句：「{原}」\n我讀成：{白}。\n可是照我讀的問題，這一句用不到。是哪一種？')
    選 = {'A': (L(語, 'The question does need it; you read the question wrong.', '題目要用到它；是問題讀錯了。'), ('追問', 所求題(parsed, 語))), 'B': (L(語, 'It is extra information; the answer does not need it.', '它是多給的資訊，答案用不到。'), ('略過', 行)), 'C': (L(語, 'You read this sentence wrong.', '這一句讀錯了。'), ('追問', 欄題(parsed, 行[0], 語)))}
    return {'來源': '沒用到', '句號': n, '行': 行, '型': '選', '問': 問, '選項': 選}

def 確認題(parsed, r, 語='en'):
    行 = [f'#{n} {白}' for n, 白, _ in 說.讀法(活(parsed), 語)]
    算法 = 解釋(parsed, 語)
    問 = L(語, 'Here is how I read the problem:\n', '我是這樣讀這一題的：\n') + '\n'.join(行) + '\n' + L(語, f'My working: {算法}. Is this reading right?', f'我的算法：{算法}。這樣讀對嗎？')
    選 = {'A': (L(語, 'Yes, that is what the problem says.', '對，題目就是這個意思。'), ('不改',)), 'B': (L(語, 'No, the question asks for something else.', '不對，題目問的不是這個。'), ('追問', 所求題(parsed, 語))), 'C': (L(語, 'No, one of the facts is wrong.', '不對，有一句事實讀錯了。'), ('追問', 哪一行題(parsed, 語)))}
    return {'來源': '確認', '句號': None, '行': [], '型': '選', '問': 問, '選項': 選}

def 短文(parsed, 題目=None):
    if 題目:
        return 題目
    句 = {}
    for s in parsed:
        if s.get('句號') is not None and s.get('原文'):
            句.setdefault(s['句號'], s['原文'])
    return ' '.join((句[n] for n in sorted(句)))

def 測驗題(parsed, 語='en'):
    from .原句 import 找數, 找詞, 是數
    人 = sorted({str(s['參數'][0]) for s in 活(parsed) if s.get('概念') in ('擁有', '變化') and s.get('參數')})
    物 = sorted({str(s['參數'][1]) for s in 活(parsed) if s.get('概念') in ('擁有', '變化') and len(s.get('參數', [])) > 1})
    題 = []
    for k, s in enumerate(parsed):
        c, p, 原, n = (s.get('概念'), s.get('參數', []), s.get('原文') or '', s.get('句號'))
        if s.get('略過') or s.get('已確認') or c not in ('擁有', '變化') or (len(p) < 3) or (not 原):
            continue
        o, i, v = (str(p[0]), str(p[1]), p[2])
        引 = L(語, f'Sentence: "{原}"\n', f'句子：「{原}」\n')

        def 選題(種, 問, 候, 期, 位):
            候 = [x for x in 候 if x][:5]
            if 期 not in 候 or len(候) < 2:
                return
            選 = [(x, ('不改',) if x == 期 else ('填', k, 位, x)) for x in 候] + [(L(語, 'none of these', '都不是'), ('不改',))]
            題.append({'來源': '測驗', '句號': n, '行': [k], '型': '選', '種': 種, '問': 引 + 問, '選項': dict(zip(字母, 選)), '期望': 字母[候.index(期)]})
        if not 找詞(原, o) and len(人) >= 2:
            選題('誰', L(語, f'Whose {i} is this sentence talking about?', f'這一句說的是誰的{i}？'), 人, o, 0)
        if not 找詞(原, i) and len(物) >= 2:
            選題('物', L(語, f'What is being counted in this sentence?', '這一句數的是什麼東西？'), 物, i, 1)
        if c == '變化' and isinstance(v, str) and 是數(v):
            減 = v.strip().startswith('-')
            選 = {'A': (L(語, 'more', '變多'), ('不改',) if not 減 else ('填', k, 2, v.strip().lstrip('+-'))), 'B': (L(語, 'fewer', '變少'), ('不改',) if 減 else ('填', k, 2, '-' + v.strip().lstrip('+-'))), 'C': (L(語, 'the same', '不變'), ('略過', [k]))}
            題.append({'來源': '測驗', '句號': n, '行': [k], '型': '選', '種': '方向', '期望': 'B' if 減 else 'A', '選項': 選, '問': 引 + L(語, f'After what happens in this sentence, does {o} have more or fewer {i} than before?', f'這一句發生之後，{o}的{i}變多還是變少？')})
        if isinstance(v, str) and 是數(v) and (not 找數(原, v.lstrip('+-'))):
            題.append({'來源': '測驗', '句號': n, '行': [k], '型': '填', '種': '數', '期望': v.lstrip('+-'), '改法': ('填', k, 2), '問': 引 + L(語, f'According to this sentence, how many {i} is it for {o}? Answer with just the number.', f'照這一句，{o}的{i}是多少？只回數字。')})
    return 題

def 模擬算(parsed):
    import re
    卡, 放 = (copy.deepcopy(parsed), [])
    for _ in range(4):
        r = 算(卡)
        if r['status'] == 'ok':
            return (r['value'], 放)
        m = re.search('有事實沒用到.*第 (\\d+) 句', str(r.get('reason') or ''))
        if not m or len(放) >= 3:
            return (None, 放)
        放.append(int(m.group(1)))
        for x in 卡:
            if x.get('句號') == 放[-1] and x.get('概念') != '問題':
                x['略過'] = True
    return (None, 放)
單位說法 = {'usd': ('dollars', ('$', 'dollar')), 'cent': ('cents', ('¢', 'cent'))}

def 原文寫法(parsed, 詞, 題目=None, 沒有=None):
    from .原句 import 找詞
    文 = 短文(parsed, 題目)
    if str(詞).lower() in 單位說法 and any((x in 文 for x in 單位說法[str(詞).lower()][1])):
        return 單位說法[str(詞).lower()][0]
    for w in (str(詞), str(詞).replace('_', ' ')):
        位 = 找詞(文, w)
        if 位:
            return 文[位[0][0]:位[0][1]]
    return str(詞) if 沒有 is None else 沒有

def 說不出的代號(parsed, 題目=None):
    from .原句 import 是數
    名 = set()

    def 走(x):
        if isinstance(x, dict):
            for q in x.get('參數', []):
                走(q)
        elif isinstance(x, list):
            for q in x:
                走(q)
        elif isinstance(x, str) and x.strip() and (not 是數(x)) and (not __import__('re').fullmatch('[\\d\\s./+*%()-]+', x)) and (x not in ('？', '?', '—', '-', '起', '現在', 'start', 'now', 'all', '全部')):
            名.add(x.strip())
    for s in parsed:
        if s.get('概念') != '未讀':
            走(s)
    return {x for x in 名 if 原文寫法(parsed, x, 題目, 沒有='') == ''}

def 能說(q, 不出):
    import re
    字 = re.sub('"[^"]*"|「[^」]*」', ' ', q.get('問', '')) + ' ' + ' '.join((v[0] for v in (q.get('選項') or {}).values()))
    return not any((re.search('(?<![A-Za-z_])' + re.escape(u) + '(?![A-Za-z_])', 字, re.I) for u in 不出))

def 模擬題(parsed, 語='en', 題目=None):
    from .原句 import 找詞, 是數
    from . import 守恆層 as K
    人 = sorted({str(s['參數'][0]) for s in 活(parsed) if s.get('概念') in ('擁有', '變化') and s.get('參數')})
    物 = sorted({str(s['參數'][1]) for s in 活(parsed) if s.get('概念') in ('擁有', '變化') and len(s.get('參數', [])) > 1})
    題 = []
    for k, s in enumerate(parsed):
        c, p, 原, n = (s.get('概念'), s.get('參數', []), s.get('原文') or '', s.get('句號'))
        if s.get('略過') or s.get('已確認') or c not in ('擁有', '變化') or (len(p) < 3) or (not 原):
            continue
        格 = []
        for f in 對應.點['候選格']:
            格 += f(parsed, k, s, 人, 物) or []
        for 種, 位, 候 in 格:
            現 = str(p[位]).lstrip('+') if 種 == '方向' else str(p[位])
            果 = {}
            for x in 候:
                卡 = copy.deepcopy(parsed)
                卡[k]['參數'][位] = x
                果[x] = 模擬算(卡)[0]
            可 = [x for x in 候 if 果[x] is not None]
            if not 可 or (len({果[x] for x in 可}) < 2 and 果.get(現) is not None):
                continue
            可 = sorted(可, key=lambda x: x != 現)[:2]
            引 = L(語, f'In the sentence "{原}", ', f'在「{原}」這一句裡，')
            問字 = 對應.問('問法', 種, dict(parsed=parsed, p=p, 原=原, 可=可, 語=語, 題目=題目))
            if 問字 is None:
                continue
            問, 字 = (引 + 問字[0], 問字[1])
            選 = [(字[x], ('不改',) if x == 現 else ('填', k, 位, x)) for x in 可] + [(L(語, 'Something else.', '都不是。'), ('自由', k, 位, 種))]
            題.append({'來源': '測驗', '句號': n, '行': [k], '型': '選', '種': 種, '問': 問, '選項': dict(zip(字母, 選)), '期望': 字母[可.index(現)] if 現 in 可 else None, '模擬': {x: 果[x] for x in 候}})
    return 題 + [q for q in 測驗題(parsed, 語) if q.get('種') == '數']

def 拒因題(parsed, 語='en', 題目=None):
    r = 算(parsed)
    if r['status'] == 'ok':
        return []
    for f in 對應.點['拒因題']:
        q = f(parsed, str(r.get('reason') or ''), 語, 題目)
        if q:
            return q
    return []
引導順序 = ['雙卡:誰', '誰', '雙卡:物', '物', '雙卡:數', '數', '兩個數', '雙卡:時點', '方向', '之前有沒有', '比例層', '容器層', '雙卡:算不算', '問誰的', '雙卡:所求', '用不用']

def 雙卡題(parsed, 另, 語='en', 題目=None):
    from .原句 import 是數
    題 = []

    def 鍵(x):
        return (x.get('句號'), x.get('概念'))
    B = [x for x in 另 if x.get('概念') not in ('未讀',)]
    for k, a in enumerate(parsed):
        c, p, 原, n = (a.get('概念'), a.get('參數', []), a.get('原文') or '', a.get('句號'))
        if a.get('略過') or a.get('已確認') or c in ('未讀',):
            continue
        同 = [b for b in B if 鍵(b) == 鍵(a) and len(b.get('參數', [])) == len(p)]
        if c == '問題':
            if 同 and str(同[0]['參數']) != str(p):
                果 = {}
                for 名, 問 in (('A', a), ('B', 同[0])):
                    卡 = copy.deepcopy(parsed)
                    卡[k] = dict(copy.deepcopy(問), 句號=n, 原文=原)
                    果[名] = 模擬算(卡)[0]
                可 = [x for x in ('A', 'B') if 果[x] is not None]
                if 可 and (len({果[x] for x in 可}) == 2 or 果['A'] is None):
                    行 = {'A': a, 'B': dict(copy.deepcopy(同[0]), 句號=n, 原文=原)}
                    選 = [(L(語, 'It asks for ', '問的是') + 說.式說(行[x]['參數'][0], 語) + '.', ('不改',) if x == 'A' else ('換行', k, 行[x])) for x in 可]
                    選.append((L(語, 'Something else.', '都不是。'), ('不改',)))
                    題.append({'來源': '測驗', '句號': n, '行': [k], '型': '選', '種': '雙卡:所求', '問': L(語, f'What does the question "{原}" ask for?', f'「{原}」問的是什麼？'), '選項': dict(zip(字母, 選)), '期望': 'A' if 'A' in 可 else None, '模擬': 果})
            continue
        if not 同:
            if c in ('擁有', '變化', '移轉') and (not any((b.get('句號') == n and b.get('概念') in ('擁有', '變化', '移轉') for b in B))) and 原:
                卡 = copy.deepcopy(parsed)
                卡[k]['略過'] = True
                果 = {'算': 模擬算(parsed)[0], '不算': 模擬算(卡)[0]}
                if 果['算'] != 果['不算'] and (果['算'] is not None or 果['不算'] is not None):
                    問句 = next((x.get('原文') for x in parsed if x.get('概念') == '問題' and x.get('原文')), '')
                    選 = {'A': (L(語, 'Yes, it is needed.', '用得到。'), ('確認', [k])), 'B': (L(語, 'No, it is extra information.', '用不到，是多給的。'), ('略過', [k]))}
                    題.append({'來源': '測驗', '句號': n, '行': [k], '型': '選', '種': '雙卡:算不算', '選項': 選, '期望': 'A', '模擬': 果, '問': L(語, f'Is the information in the sentence "{原}" needed to answer the question "{問句}"?', f'要回答「{問句}」，用得到「{原}」這一句嗎？')})
            continue
        if any((str(b['參數']) == str(p) for b in 同)):
            continue
        b = min(同, key=lambda b: sum((str(x) != str(y) for x, y in zip(p, b['參數']))))
        差 = [j for j, (x, y) in enumerate(zip(p, b['參數'])) if str(x) != str(y)]
        if len(差) != 1 or not all((isinstance(q[差[0]], str) for q in (p, b['參數']))) or c not in ('擁有', '變化') or (not 原):
            continue
        j, 甲, 乙 = (差[0], p[差[0]], b['參數'][差[0]])
        果 = {}
        for v in (甲, 乙):
            卡 = copy.deepcopy(parsed)
            卡[k]['參數'][j] = v
            果[v] = 模擬算(卡)[0]
        可 = [v for v in (甲, 乙) if 果[v] is not None]
        if not 可 or (len({果[v] for v in 可}) < 2 and 果[甲] is not None):
            continue
        O, I = (原文寫法(parsed, p[0], 題目), 原文寫法(parsed, p[1], 題目))
        引 = L(語, f'In the sentence "{原}", ', f'在「{原}」這一句裡，')
        if j == 0:
            種, 問 = ('誰', 引 + L(語, f'whose {I} is it about?', f'說的是誰的{p[1]}？'))
            字 = {v: L(語, f"It is about {原文寫法(parsed, v, 題目)}'s {I}.", f'說的是{v}的。') for v in 可}
        elif j == 1:
            種, 問 = ('物', 引 + L(語, f'what is being counted for {O}?', f'{p[0]}的什麼東西？'))
            字 = {v: L(語, f'The {原文寫法(parsed, v, 題目)} are being counted.', f'數的是{v}。') for v in 可}
        elif j == 2 and 是數(甲) and 是數(乙):
            種, 問 = ('數', 引 + L(語, f'how many {I} is it for {O}?', f'{p[0]}的{p[1]}是多少？'))
            字 = {v: L(語, f"It is {v.lstrip('+')} {I}.", f"是 {v.lstrip('+')}。") for v in 可}
        elif j == 3 and c == '擁有':
            種, 問 = ('時點', 引 + L(語, f'is this how many {I} {O} had at the beginning, or how many {O} has at the end?', f'這是{p[0]}一開始有的，還是最後有的？'))
            名 = lambda v: L(語, 'at the beginning' if v in ('起', 'start') else 'at the end' if v in ('現在', 'now') else f'({v})', '一開始' if v == '起' else '最後' if v == '現在' else f'（{v}）')
            字 = {v: L(語, f'It is the amount {名(v)}.', f'是{名(v)}的量。') for v in 可}
        else:
            continue
        選 = [(字[v], ('不改',) if v == 甲 else ('填', k, j, v)) for v in 可] + [(L(語, 'Something else.', '都不是。'), ('自由', k, j, 種) if 種 in ('誰', '物') else ('不改',))]
        題.append({'來源': '測驗', '句號': n, '行': [k], '型': '選', '種': '雙卡:' + 種, '問': 問, '選項': dict(zip(字母, 選)), '期望': 字母[可.index(甲)] if 甲 in 可 else None, '模擬': 果})
    return 題

def 讀回話(文, 種, parsed):
    import re
    t = str(文).strip().strip('.!').strip()
    if 種 == '方向':
        return '減' if re.search('\\b(fewer|less|lower|decrease[sd]?|lose[s]?|lost)\\b|少', t, re.I) else '增' if re.search('\\b(more|increase[sd]?|gain[s]?|higher)\\b|多', t, re.I) else None
    m = re.search('(?:refers? to|is about|are about|belongs? to|is|are|指的是|說的是)\\s+(.+)$', t, re.I)
    x = (m.group(1) if m else t).strip().strip('"\'“”.')
    x = re.sub('^(?:the|a|an|his|her|their)\\s+', '', x, flags=re.I).strip()
    x = re.sub("(?:'s|的)$", '', x)
    if not x or len(x.split()) > 3:
        return None
    x = x.lower()
    已 = {str(s['參數'][0 if 種 == '誰' else 1]) for s in 活(parsed) if s.get('概念') in ('擁有', '變化') and len(s.get('參數', [])) > 1}
    for y in 已:
        if x == y or x.rstrip('s') == y or x == y + 'es':
            return y
    return x.rstrip('s') if 種 == '物' and x.endswith('s') and (not x.endswith('ss')) else x
雙問預設 = True

def 測驗(parsed, 回答, 語='en', 題目=None, 最多=8, 另一張卡=None, 雙問=None):
    文 = 短文(parsed, 題目)
    雙問 = 雙問預設 if 雙問 is None else 雙問
    原結果, 紀錄, 問過, 改 = (算(parsed), [], set(), 0)
    原算得出, 不一致, 可疑, 沒問, 不出 = (原結果['status'] == 'ok', 0, [], set(), 說不出的代號(parsed, 題目))

    def 問(q):
        a1 = str(回答(dict(q, 給模型=測驗題文(q, 文, 語)))).strip()
        鍵 = list(q.get('選項') or {})
        if not 雙問 or q.get('型') != '選' or a1.strip('. )').upper() not in 鍵:
            return (a1, True)
        轉 = 鍵[1:] + 鍵[:1]
        反 = dict(zip(鍵, [q['選項'][k] for k in 轉]))
        a2 = str(回答(dict(q, 選項=反, 反序=True, 給模型=測驗題文(dict(q, 選項=反), 文, 語)))).strip().strip('. )').upper()
        return (a1, a2 in 鍵 and 轉[鍵.index(a2)] == a1.strip('. )').upper())
    for _ in range(最多):
        候 = [q for q in (雙卡題(parsed, 另一張卡, 語, 題目) if 另一張卡 else []) + 出題(parsed, 語) + 模擬題(parsed, 語, 題目) + 拒因題(parsed, 語, 題目) if (q['來源'], q['句號'], str(q.get('種') or '').replace('雙卡:', ''), tuple(q['行'])) not in 問過 and (not (q['行'] and all((parsed[i].get('略過') for i in q['行']))))]
        for q in 候:
            if not 能說(q, 不出):
                沒問.add((q['來源'], q['句號'], q.get('種')))
        候 = [q for q in 候 if 能說(q, 不出)]
        if not 候:
            import re
            r = 算(parsed)
            m = re.search('有事實沒用到.*第 (\\d+) 句', str(r.get('reason') or '')) if r['status'] != 'ok' else None
            行 = [k for k, x in enumerate(parsed) if m and x.get('句號') == int(m.group(1)) and (x.get('概念') != '問題') and (not x.get('略過'))]
            問句 = next((x.get('原文') for x in parsed if x.get('概念') == '問題' and x.get('原文')), '')
            if not 行 or ('測驗', int(m.group(1)), '用不用', tuple(行)) in 問過:
                break
            原 = parsed[行[0]].get('原文') or ''
            候 = [{'來源': '測驗', '句號': int(m.group(1)), '行': 行, '型': '選', '種': '用不用', '期望': None, '問': L(語, f'Sentence: "{原}"\nIs the information in this sentence needed to answer the question "{問句}"?', f'句子：「{原}」\n要回答「{問句}」，用得到這一句的資訊嗎？'), '選項': {'A': (L(語, 'yes, it is needed', '用得到'), ('不改',)), 'B': (L(語, 'no, it is extra information', '用不到，是多給的'), ('略過', 行))}}]
        雙 = {(tuple(q['行']), q['種'].replace('雙卡:', '')) for q in 候 if str(q.get('種', '')).startswith('雙卡:')}
        候 = [q for q in 候 if str(q.get('種', '')).startswith('雙卡:') or (tuple(q['行']), q.get('種')) not in 雙]
        階 = lambda q: 引導順序.index(q.get('種') or q['來源']) if (q.get('種') or q['來源']) in 引導順序 else len(引導順序)
        q = sorted(候, key=lambda q: (階(q), q.get('句號') or 0))[0]
        問過.add((q['來源'], q['句號'], str(q.get('種') or '').replace('雙卡:', ''), tuple(q['行'])))
        a, 一致 = 問(q)
        期 = q.get('期望')
        if not 一致:
            不一致 += 1
            紀錄.append((q, a + '（正反序不一致，不採用）', False))
            continue
        不同 = 期 is not None and a.strip('. )').upper() != 期 if q['型'] == '選' else 期 is not None and a.replace(',', '').strip('.') != 期
        紀錄.append((q, a, 不同))
        if 原算得出:
            if 不同 or (q['型'] == '選' and 期 is None and (a.strip('. )').upper()[:1] not in ('', 'A'))):
                可疑.append((q.get('種') or q['來源'], q.get('句號')))
            continue
        if q['型'] == '選':
            是字母 = len(a.strip('. )')) == 1 and a.strip('. )').upper() in q['選項']
            改法 = q['選項'].get(a.upper()[:1], (None, ('不改',)))[1] if 是字母 else ('自由', q['行'][0], None, q.get('種'))
            if 改法[0] == '自由':
                話 = a if not 是字母 else str(回答(dict(q, 型='填', 給模型=測驗題文(dict(q, 型='填', 問=q['問'] + L(語, ' Answer in one short sentence.', '用一句短句回答。')), 文, 語)))).strip()
                v = 讀回話(話, q.get('種', '').replace('雙卡:', ''), parsed) if q.get('種', '').replace('雙卡:', '') in ('誰', '物', '方向') else None
                紀錄[-1] = (q, a if not 是字母 else a + ' → ' + 話, True)
                q = dict(q, 種=q.get('種', '').replace('雙卡:', ''))
                if v is not None:
                    parsed = copy.deepcopy(parsed)
                    kk = q['行'][0]
                    if q['種'] == '方向':
                        量 = str(parsed[kk]['參數'][2]).strip().lstrip('+-')
                        parsed[kk]['參數'][2] = '-' + 量 if v == '減' else 量
                    else:
                        parsed[kk]['參數'][0 if q['種'] == '誰' else 1] = v
                    改 += 1
            elif 改法[0] == '加行':
                parsed = copy.deepcopy(parsed)
                parsed[改法[1]:改法[1]] = copy.deepcopy(改法[2])
                改 += 1
            elif 改法[0] == '換行':
                parsed = copy.deepcopy(parsed)
                parsed[改法[1]] = copy.deepcopy(改法[2])
                改 += 1
            elif 改法[0] == '填':
                parsed = copy.deepcopy(parsed)
                parsed[改法[1]]['參數'][改法[2]] = 改法[3]
                改 += 1
            elif 改法[0] != '不改':
                parsed, _待, _停, 變 = 套用(parsed, q, a)
                改 += 變
        elif 不同 and a:
            parsed, _待, _停, 變 = 套用(parsed, q, a)
            改 += 變
    return {'紀錄': 紀錄, '卡': parsed, '結果': 算(parsed), '原結果': 原結果, '改了': 改, '不一致': 不一致, '可疑': 可疑, '沒問': len(沒問)}

def 測驗題文(q, 文, 語='en'):
    頭 = L(語, 'Read the passage, then answer one short question about it. Do not solve the problem.\n\nPassage: ', '讀下面的短文，回答一個小問題。不要解題。\n\n短文：')
    尾 = '' if q['型'] == '填' else '\n' + '\n'.join((f'{k}. {v[0]}' for k, v in q['選項'].items())) + '\n' + L(語, 'Answer with one letter.', '只回一個字母。')
    return 頭 + 文 + L(語, '\n\nQuestion: ', '\n\n問題：') + q['問'] + 尾

def 下一題(parsed, 語='en', 問過=()):
    r = 算(parsed)
    for q in 出題(parsed, 語):
        if (q['來源'], q['句號']) not in 問過 and (not all((parsed[i].get('略過') or parsed[i].get('已確認') for i in q['行']))):
            return (q, r)
    if r['status'] == 'ok' and ('確認', None) not in 問過:
        return (確認題(parsed, r, 語), r)
    if r['status'] != 'ok' and (q := 沒用到題(parsed, r, 語)) is not None and ((q['來源'], q['句號']) not in 問過):
        return (q, r)
    return (None, r)

def 套用(parsed, 題, 回):
    新 = copy.deepcopy(parsed)
    if 題.get('型') == '填':
        _, k, 位 = 題['改法']
        v = str(回).strip().strip('.').replace('$', '').replace(',', '')
        if not v:
            return (新, None, None, False)
        舊 = 新[k]['參數'][位]
        新[k]['參數'][位] = '-' + v.lstrip('+-') if isinstance(舊, str) and 舊.strip().startswith('-') else v.lower()
        新[k]['已確認'] = True
        return (新, None, None, True)
    改 = 題['選項'].get(str(回).strip().upper()[:1], (None, ('不改',)))[1]
    if 改[0] == '確認':
        for i in 改[1]:
            新[i]['已確認'] = True
        return (新, None, None, True)
    if 改[0] == '略過':
        for i in 改[1]:
            新[i]['略過'] = True
        return (新, None, None, True)
    if 改[0] == '改值':
        for i, v in 改[1].items():
            新[i]['參數'][2] = v
            新[i]['已確認'] = True
        return (新, None, None, True)
    if 改[0] == '改問':
        for s in 新:
            if s.get('概念') == '問題':
                s['參數'] = [改[1]]
        return (新, None, None, True)
    if 改[0] == '追問':
        return (新, 改[1], None, False)
    if 改[0] == '停':
        return (新, None, 改[1], False)
    return (新, None, None, False)

def 回報(前, 後, 語='en'):
    a = 前.get('value') if 前.get('status') == 'ok' else None
    b = 後.get('value') if 後.get('status') == 'ok' else None
    if b is None:
        return L(語, 'OK, I changed my reading. ', '好，我改了讀法。') + 拒因說(後, 語)
    if a is None:
        return L(語, f'OK. With that, I can now work it out: {b}.', f'好。這樣我就算得出來了：{b}。')
    if a == b:
        return L(語, f'OK. The answer stays {b}.', f'好。答案還是 {b}。')
    return L(語, f'OK. With that change the answer becomes {b} (it was {a}).', f'好。這樣改之後答案變成 {b}（原本是 {a}）。')

def 對話(parsed, 回答, 語='en', 最多=10):
    紀錄, 話, 問過, 停, 待 = ([], [], set(), None, None)
    for _ in range(最多):
        if 待 is not None:
            q, 待 = (待, None)
        else:
            q, _r = 下一題(parsed, 語, 問過)
            if q is None:
                break
            問過.add((q['來源'], q['句號']))
        a = 回答(q)
        紀錄.append((q, a))
        話.append(('程式', 題文(q, 語)))
        話.append(('對方', str(a)))
        前 = 算(parsed)
        parsed, 待, 停, 變 = 套用(parsed, q, a)
        if 停:
            break
        if 變:
            話.append(('程式', 回報(前, 算(parsed), 語)))
            問過.discard(('確認', None))
    r = 算(parsed)
    if r['status'] == 'ok':
        話.append(('程式', L(語, f"So the answer is {r['value']}.", f"所以答案是 {r['value']}。")))
    elif not 停:
        話.append(('程式', 拒因說(r, 語)))
    return {'紀錄': 紀錄, '話': 話, '卡': parsed, '結果': r, '停': 停}

def 題文(q, 語='en'):
    if q.get('型') == '填':
        return q['問']
    return q['問'] + '\n' + '\n'.join((f'{k}. {v[0]}' for k, v in q['選項'].items())) + '\n' + L(語, 'Answer with one letter.', '只回一個字母。')
