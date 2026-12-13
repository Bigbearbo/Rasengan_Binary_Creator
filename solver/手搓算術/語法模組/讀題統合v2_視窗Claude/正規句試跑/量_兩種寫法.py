# -*- coding: utf-8 -*-
import sys, os, json, re, time, random, collections
sys.dont_write_bytecode = True
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [GM, os.path.join(GM, '資訊句'), HERE]
from 分層 import 正規句 as N, 轉換層 as C
LEGACY = os.path.join(HERE, '兩種寫法_回覆_legacy76.jsonl')
CACHE = os.path.join(HERE, '兩種寫法_回覆_v2.jsonl')
OUT = os.path.join(HERE, 'result_兩種寫法.json')
參 = dict((a.split('=', 1) for a in sys.argv[1:] if '=' in a))
只快取 = '只快取' in sys.argv[1:]
重評舊 = '重評legacy' in sys.argv[1:]
家 = 參.get('家', 'nvidia')
上限 = int(參.get('上限', '999'))
模型 = 參.get('模型') or '未指定（服務商預設）'
設定 = {'max_tokens': 2500, 'timeout': 150}
計 = collections.Counter()

def 指紋(家, 模型, 提示文字, 設定):
    import hashlib
    h = hashlib.sha256(提示文字.encode('utf-8')).hexdigest()
    return (hashlib.sha256(json.dumps([家, 模型, h, 設定], ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:24], h[:16])

def 讀快取(path=None):
    快 = {}
    path = path or CACHE
    if os.path.exists(path):
        for l in open(path, encoding='utf-8'):
            if l.strip():
                x = json.loads(l)
                快[x['指紋']] = x
    return 快

def 取回覆(快, 題號, 寫法, 提示文字, 叫=None, 家=None, 模型=None, 設定=None, 存=None):
    家 = 家 or globals()['家']
    模型 = 模型 or globals()['模型']
    設定 = 設定 or globals()['設定']
    鍵, 提雜 = 指紋(家, 模型, 提示文字, 設定)
    if 鍵 in 快:
        計['命中'] += 1
        return (快[鍵]['改寫'], 快[鍵])
    if 叫 is None:
        return (None, None)
    t = 叫(提示文字)
    計['新呼叫'] += 1
    if t is None:
        return (None, None)
    列 = {'指紋': 鍵, '題號': 題號, '寫法': 寫法, '家': 家, '模型': 模型, '提示雜湊': 提雜, '設定': 設定, '改寫': t}
    快[鍵] = 列
    if 存:
        open(存, 'a', encoding='utf-8').write(json.dumps(列, ensure_ascii=False) + '\n')
    return (t, 列)

def 查鍵測試():
    計.clear()
    快 = {}
    次 = []
    假 = lambda p: (次.append(p), 'The a is 1 dollars. What is the a?')[1]
    p1 = N.提示('Tom has 1 dollar. How much?', '列式')
    取回覆(快, 't', '列式', p1, 叫=假, 家='x', 模型='m1')
    取回覆(快, 't', '列式', p1, 叫=假, 家='x', 模型='m1')
    同 = len(次) == 1 and 計['命中'] == 1 and (計['新呼叫'] == 1)
    取回覆(快, 't', '列式', p1, 叫=假, 家='x', 模型='m2')
    換模型 = len(次) == 2
    取回覆(快, 't', '列式', N.提示('Tom has 2 dollars. How much?', '列式'), 叫=假, 家='x', 模型='m1')
    改題文 = len(次) == 3
    取回覆(快, 't', '列式', p1 + ' ', 叫=假, 家='x', 模型='m1')
    改提示 = len(次) == 4
    取回覆(快, 't', '列式', p1, 叫=假, 家='x', 模型='m1', 設定={'max_tokens': 9})
    改設定 = len(次) == 5
    前 = 計['新呼叫']
    t, _ = 取回覆(快, 't', '列式', N.提示('另一題', '列式'), 叫=None, 家='x', 模型='m1')
    只重評 = t is None and 計['新呼叫'] == 前
    r = {'同請求命中': 同, '換模型不命中': 換模型, '改題文不命中': 改題文, '改提示不命中': 改提示, '改生成設定不命中': 改設定, '只重評時新呼叫=0': 只重評}
    print('查鍵測試', r)
    assert all(r.values())
    計.clear()
    return r

def 題目們():
    調過 = set(re.findall('"(train-\\d+)"', open(os.path.join(HERE, '試跑.py'), encoding='utf-8').read()))
    標 = {x['題號']: x['標答'] for x in json.load(open(os.path.join(HERE, '..', 'result_正版卡批次1_分層v033.json'), encoding='utf-8'))['逐題']}
    out = []
    for l in open(os.path.join(GM, '正版卡', '批次1_題目.jsonl'), encoding='utf-8'):
        d = json.loads(l)
        if d['題號'].startswith('train-') and d['題號'] not in 調過 and (d['題號'] in 標):
            out.append((d['題號'], d['question'], 標[d['題號']]))
    return out[:上限]

def 判(改寫, 題文, 標答, 漏數=False):
    句 = N.切句(改寫 or '')
    if len(句) < 2:
        return ('拒', '模型沒回句子', None)
    卡 = N.讀(句)
    未 = [s['參數'][0] for s in 卡 if s['概念'] == '未讀']
    if 未:
        return ('拒', '沒照樣子寫：' + 未[0][:80], None)
    if (g := N.出處守門(句, 題文)):
        return ('拒', '出處：' + g[:80], None)
    try:
        r = C.答(卡, 開=C.寬, 行守門=C.層守門(卡), 題文=題文)
    except Exception as e:
        return ('拒', '程式炸了：' + repr(e)[:80], None)
    if r['status'] != 'ok':
        return ('拒', '程式：' + str(r.get('reason'))[:80], None)
    if 漏數 and (g := N.漏數守門(句, 題文)):
        return ('拒', '漏數：' + g[:80], None)
    try:
        return ('對' if F(r['value']) == F(str(標答).replace(',', '')) else '錯', '', r['value'])
    except Exception:
        return ('錯', '', r['value'])

def main():
    if '查鍵測試' in sys.argv[1:]:
        return 查鍵測試()
    舊 = {}
    if 重評舊:
        for l in open(LEGACY, encoding='utf-8'):
            if l.strip():
                x = json.loads(l)
                舊[x['題號'], x['寫法']] = x['改寫']
    快 = 讀快取()
    叫 = None
    if not 只快取 and (not 重評舊):
        sys.path.insert(0, '__internal__/ai-call')
        import 免費AI池 as pool

        def 叫(提示文字):
            time.sleep(random.uniform(2, 5))
            for _ in range(8):
                try:
                    return re.sub('<think>.*?</think>', '', pool.ask(家, 提示文字, model=參.get('模型'), max_tokens=設定['max_tokens'], timeout=設定['timeout']) or '', flags=re.S).strip()
                except Exception:
                    計['重試'] += 1
                    time.sleep(random.uniform(40, 70) if '429' in repr(sys.exc_info()[1]) else random.uniform(4, 10))
                    print('重試', repr(sys.exc_info()[1])[:60], flush=True)
            return None
    寫法們 = ('事件', '列式')
    提 = {w: collections.Counter() for w in 寫法們}
    逐 = []
    統 = {w: collections.Counter() for w in 寫法們}
    因 = {w: collections.Counter() for w in 寫法們}
    統漏 = collections.Counter()
    變 = []
    for k, q, 標答 in 題目們():
        列 = {'題號': k, '標答': 標答}
        for w in 寫法們:
            if 重評舊:
                t = 舊.get((k, w))
                來 = 'legacy76（提示版本不明，11-29 早上 nemotron）'
            else:
                t, 行 = 取回覆(快, k, w, N.提示(q, w), 叫=叫, 存=CACHE)
                來 = 行['指紋'] if 行 else None
            if t is None:
                列[w] = {'判': '沒問到'}
                統[w]['沒問到'] += 1
                continue
            v, why, 值 = 判(t, q, 標答)
            統[w][v] += 1
            if v == '拒':
                因[w][why.split('：')[0]] += 1
            try:
                醒 = N.檢查(N.切句(t), q) if v != '拒' else []
            except Exception:
                醒 = []
            if 醒:
                提[w][v, '有提醒'] += 1
            elif v != '拒':
                提[w][v, '沒提醒'] += 1
            列[w] = {'判': v, '因': why, '值': 值, '改寫': t, '提醒': 醒, '回覆來源': 來}
            if w == '列式':
                v2, why2, _ = 判(t, q, 標答, 漏數=True)
                統漏[v2] += 1
                列[w]['判_加漏數守門'] = v2
                if v2 != v:
                    變.append((k, v, why2[:60]))
        逐.append(列)
    print('題數', len(逐), '｜服務商', 家, '｜模型', 模型, '｜回覆', 'legacy76 重評' if 重評舊 else 'v2 快取', '｜新呼叫', 計['新呼叫'], '命中', 計['命中'], '重試', 計['重試'])
    for w in 寫法們:
        print(f'  {w}寫法：', dict(統[w]), '｜拒的原因', dict(因[w]))
    print('  列式＋漏數守門：', dict(統漏), '｜因此改判的題：', 變)
    for w in 寫法們:
        print(f'  {w}寫法 提醒和對錯：', {f'{a}／{b}': n for (a, b), n in 提[w].items()})
    兩 = collections.Counter(((x['事件']['判'], x['列式']['判']) for x in 逐))
    print('  同一題（事件, 列式）：', 兩.most_common())
    out = OUT if not 重評舊 else OUT.replace('.json', '_legacy76.json')
    json.dump({'作者': '視窗Claude（程式）', '服務商': 家, '模型': 模型 if not 重評舊 else 'nvidia nemotron（legacy，實際模型名當時沒記）', '回覆來源': 'legacy76' if 重評舊 else 'v2 快取（鍵＝請求指紋）', '計數': dict(計), '統計': {w: dict(統[w]) for w in 統}, '列式加漏數守門': dict(統漏), '漏數守門改判': 變, '拒因': {w: dict(因[w]) for w in 因}, '逐題': 逐}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    main()
