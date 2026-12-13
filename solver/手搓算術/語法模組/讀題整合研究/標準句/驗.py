# -*- coding: utf-8 -*-
import collections, json, re, sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, '__internal__/團隊系統')
sys.path.insert(0, str(HERE))
from 排程守門 import 守門
守門('標準句', '標準句 驗收：改寫句逐句多路讀＋判句', mb=700, 分=8)
import 工具 as T
_詞數 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'dozen': 12, 'half': 0.5, 'twice': 2, 'double': 2, 'triple': 3, 'thrice': 3, 'quarter': Fraction(1, 4), 'third': Fraction(1, 3), 'once': 1, 'pair': 2, 'couple': 2}
_百分比 = '(?P<百分比>\\s*(?:%|percent\\b|per\\s+cent\\b))?'
_阿拉伯數 = re.compile('(?<![\\w.])(?P<符號>(?<!-)[+-])?(?:\\$(?(符號)|(?P<錢後符號>[+-])?))?(?P<數>\\d+(?:,\\d{3})*(?:\\.\\d+)?|\\.\\d+)(?:\\s*/\\s*(?P<分母>\\d+))?' + _百分比)
_文字詞 = re.compile('\\b(?P<詞>[a-z]+)\\b' + _百分比)

def 數們(s):
    s = s.lower().replace('−', '-')
    out = collections.Counter()

    def 收數(m):
        符號 = m['符號'] or m['錢後符號'] or ''
        數 = Fraction(符號 + m['數'].replace(',', ''))
        if m['分母'] is not None:
            數 /= int(m['分母'])
        out[數, bool(m['百分比'])] += 1
        return ' '
    for m in _文字詞.finditer(_阿拉伯數.sub(收數, s)):
        if m['詞'] in _詞數:
            out[Fraction(_詞數[m['詞']]), bool(m['百分比'])] += 1
    return out

def 檢數(原, 新):
    o, n = (數們(原), 數們(新))

    def 差(左, 右):
        return [f'{數}%' if 百分比 else int(數) if 數.denominator == 1 else float(數) for 數, 百分比 in 左 if (數, 百分比) not in 右 and (數, 百分比) != (1, False)]
    return (差(n, o), 差(o, n))

def 判一(r, 新句們):
    got, n = T.讀句(r['全句'], r['句號'], 新句們)
    if got is None:
        return ('切句對不上', [])
    return (T.判(got, r['卡行']) or '沒讀', got)

def main():
    a = sys.argv[1:]
    進 = next((x.split('=', 1)[1] for x in a if x.startswith('--改寫=')))
    出 = next((x.split('=', 1)[1] for x in a if x.startswith('--出=')))
    rows = [json.loads(l) for l in open(HERE / 進, encoding='utf-8')]
    res = []
    for i, r in enumerate(rows, 1):
        d = {'id': r['id'], '群': r['群'], '原句': r['原句'], '卡行': r['卡行'], '原判': r['原判'], '家': r.get('家')}
        rw = r.get('改寫')
        d['原句讀判'], d['原句讀'] = 判一(r, None)
        if rw == 'UNKNOWN':
            d['結果'] = 'UNKNOWN'
        elif not rw:
            d['結果'] = '沒回／格式錯：' + str(r.get('擋') or '')[:40]
        else:
            句們 = [x['s'] for x in rw]
            d['標準句'] = 句們
            d['型'] = [x.get('p') for x in rw]
            全文 = ' '.join(句們)
            try:
                多, 少 = 檢數(r['原句'], 全文)
            except ZeroDivisionError:
                d['結果'] = '擋：無效數字（分母為零）'
                res.append(d)
                continue
            d['多出數字'] = 多
            d['少數字'] = 少
            if 多:
                d['結果'] = '擋：多出數字'
            else:
                j, got = 判一(r, 句們)
                d['標準句讀'] = got[:6]
                d['標準句判'] = j
                d['結果'] = {'一致': '讀對', '部分': '部分', '讀錯': '讀錯', '沒讀': '沒讀', '切句對不上': '切句對不上'}.get(j, j)
                if 少 and d['結果'] == '讀對':
                    d['少數字警告'] = True
        res.append(d)
        if i % 20 == 0:
            print(f'  {i}/{len(rows)}', flush=True)
    (HERE / 出).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    彙(res)

def 彙(res):
    c = collections.Counter((d['結果'].split('：')[0] for d in res))
    print('總計', len(res), dict(c))
    o = collections.Counter((d['原句讀判'] for d in res))
    print('原句直接讀（現行）', dict(o))
    print('多出數字被擋', sum((1 for d in res if d['結果'].startswith('擋'))), '；少數字警告', sum((1 for d in res if d.get('少數字警告'))))
    by = collections.defaultdict(collections.Counter)
    for d in res:
        by[d['群'] if not d['群'].startswith('其他動詞') else '其他動詞'][d['結果'].split('：')[0]] += 1
    for g, v in sorted(by.items(), key=lambda kv: -sum(kv[1].values())):
        print(f'  {g:10s} {sum(v.values()):3d} {dict(v)}')
if __name__ == '__main__':
    main()
