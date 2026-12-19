# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path as _語法模組路
import sys as _語法模組sys
if str(_語法模組路(__file__).resolve().parents[1]) not in _語法模組sys.path:
    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[1]))
import 題文正規
from pathlib import Path
HERE = Path(__file__).resolve().parent
種子 = {'主詞群': {'說明': 'A and B／they／both／each other：把兩個主詞合成一組，they＝A＋B', '詞': ['and', 'both', 'they', 'together', 'the two', 'each of them']}, '時間點': {'說明': '把一題切成先後時段（每段先小計）', '詞': ['in the morning', 'in the afternoon', 'in the evening', 'at night', 'on (?:mon|tues|wednes|thurs|fri|satur|sun)day', 'the (?:next|following) (?:day|morning|week|month|year)', 'the (?:first|second|third) (?:day|morning|week|month|year)', 'later', 'then', 'next', 'finally', 'after that', 'yesterday', 'today', 'tomorrow', 'last (?:week|month|year)', 'at the end of the \\w+', 'before', 'after', 'now']}, '同時': {'說明': '一句拆成兩個子句，同一時點', '詞': ['while', 'and at the same time', 'at the same time', 'meanwhile', 'whereas', 'as']}, '倍數': {'說明': 'N 倍：twice as much as X → X 的 2 倍', '詞': ['twice', 'double', 'triple', '(?:two|three|four|five|six|seven|eight|nine|ten|\\d+) times (?:as (?:much|many|long|tall|big|old|heavy|fast) as|more than|the (?:number|amount|size|age))', 'half (?:as (?:much|many|long) as|of)', 'times as (?:much|many|long) as']}, '比較': {'說明': 'N fewer/more/less than X → X 減／加 N', '詞': ['\\d+ (?:fewer|less|more|greater|smaller|lower|higher) \\w* ?than', '(?:fewer|less|more|greater|older|younger|taller|shorter) than', '\\d+ (?:fewer|less|more)', 'difference', '(?:the )?same as', 'as many as', 'as much as']}, '總共': {'說明': '把各部分加總的詞', '詞': ['altogether', 'in all', 'in total', 'total', 'combined', 'sum', 'all together', 'together', 'overall', 'in both', 'in the whole', 'how many (?:\\w+ )?(?:are there|in all)', 'join', 'add']}, '規格': {'說明': '每個容器／單位的量：in N-pound packages、each holds、per', '詞': ['\\d+-\\w+ (?:packages?|bags?|boxes|packs?|bottles?|cartons?|crates?|cases?)', 'each (?:holds?|has|contains?|costs?|weighs?|bag|box|package|pack)', 'per', 'a (?:piece|pack|bag|box|package|bottle)', 'every', 'for each', 'each']}, '容器': {'說明': 'N 個容器 of 物：bags of cherry；每個容器的量＝總數÷容器數', '詞': ['bags?', 'boxes', 'box', 'packs?', 'packages?', 'bottles?', 'cartons?', 'crates?', 'cases?', 'baskets?', 'jars?', 'cans?']}, '增加動詞': {'說明': 'S VERB N more（沒寫物）：量增加的動詞', '詞': ['earned', 'got', 'found', 'received', 'bought', 'collected', 'picked', 'gained', 'made', 'won', 'saved', 'added', 'gets', 'earns']}, '製作加總': {'說明': '例四 train-870：make／prepare X 由各步驟（assemble、bake、decorate）組成，問「製作」＝各步驟加總（同動詞加總）', '詞': ['make', 'makes', 'making', 'prepare', 'build', 'assemble', 'bake', 'decorate', 'cook', 'it takes', 'takes', 'steps?']}, '平常值覆寫': {'說明': '例四：usually／normally＝預設值；One day … twice as long as usually 只覆寫那一天的那一個步驟，問 On that day 用覆寫後的值，其他步驟照平常', '詞': ['usually', 'normally', 'typically', 'on average', 'as usual', 'one day', 'on that day', 'that day', 'this time', 'today', 'than usual', 'as long as usually']}, '虛主詞': {'說明': '例四：It takes … 的 It 是虛主詞，指上一句的製作活動（不是新主體）', '詞': ['it takes', 'it took', 'it costs', 'it cost', 'it weighs']}, '屬性函數': {'說明': '例五 train-983：屬性當函數 tall(x)，比較句寫成函數間的等式（tall(A)＝tall(B)＋N）', '詞': ['taller than', 'shorter than', 'tall', 'height', 'heavier than', 'lighter than', 'older than', 'younger than', 'longer than', 'as tall as', 'as long as']}, '符號單位': {'說明': '例五：" 是英吋、\' 是英尺；只寫一次的單位整題沿用，問句指定單位時最後才換算', '詞': ['inch(?:es)?', 'feet', 'foot', 'ft', 'in\\.', 'yards?', 'centimeters?', 'meters?', 'cm']}, '一半其餘': {'說明': '例六 train-1009：Half＝0.5A、The rest＝(1−0.5)A；比例與其餘互補', '詞': ['half(?: of)?', 'a third', 'a quarter', '\\d+%', 'the rest', 'the others', 'the remaining', 'the other half', 'others']}, '補集': {'說明': '例六：adult females＝非 juveniles 的母體子集；不認得的名詞先當代號，補集要靠猜測補位或 WordNet 互補關係確認', '詞': ['adults?', 'juveniles?', 'females?', 'males?', 'boys', 'girls', 'men', 'women', 'not \\w+', 'other than', 'except', 'non-\\w+']}, '來源序數': {'說明': 'first／second／third + 名詞：有序的來源或對象', '詞': ['first', 'second', 'third', 'fourth', 'fifth', 'last']}, '未知': {'說明': '沒說的數量，要命名成 a、b…', '詞': ['some more', 'some', 'a few', 'several', 'a number of', 'a certain (?:number|amount)', 'how many more', 'how many', 'how much']}, '未完成移轉': {'說明': '不是獨立概念（）：＝「給」＋時間＋事件的組合。欠（owe／owed／owing）＝給、時間點未到、隱含之前有交易事件 E0；約好（promise／plan to／will…）＝給、時間點在未來、不隱含前交易。問現在不進帳本，問履行之後才執行給（英文讀解._讀承諾／_履行承諾；讀英文線第五任 12-03）', '詞': ['owe(?:s|d)?', 'promis(?:e|es|ed)', 'offer(?:s|ed)?', 'plan(?:s|ned)? to', 'intend(?:s|ed)? to', 'will', 'would', '(?:is|are|was|were|am) going to', 'want(?:s|ed)? to', 'hope(?:s|d)? to', 'agree(?:s|d)? to', 'should', 'could', 'might', 'may', 'must', 'need(?:s|ed)? to', 'expect(?:s|ed)? to', 'pledge(?:s|d)?', 'owing']}, '剩下': {'說明': '扣掉之後剩的量', '詞': ['left', 'remaining', 'the rest', 'remain(?:s|ed)?', 'is left', 'are left', 'leftover', 'left over', 'does not have', 'still has']}}

def 題們():
    d = json.loads((HERE / 'result_階梯.json').read_text(encoding='utf-8'))
    out = []
    for 階, rows in d['逐題'].items():
        for r in rows:
            out.append((階, r['題號'], r['題']))
    return out

def 句們(q):
    return [s.strip() for s in 題文正規.切句(q, '舊') if s.strip()]

def main():
    句 = [(階, 號, s) for 階, 號, q in 題們() for s in 句們(q)]
    表 = {}
    for 概念, d in 種子.items():
        詞 = []
        蓋 = set()
        例 = []
        for w in sorted(set(d['詞']), key=len, reverse=True):
            re_ = re.compile('(?<![\\w-])(?:' + w + ')(?![\\w-])', re.I)
            n = 0
            for i, (階, 號, s) in enumerate(句):
                if re_.search(s):
                    n += 1
                    蓋.add(i)
            詞.append({'詞': w, '句數': n})
        for i in sorted(蓋):
            if len(例) < 3 and 句[i][2] not in 例 and (12 < len(句[i][2]) < 90):
                例.append(句[i][2])
        表[概念] = {'說明': d['說明'], '詞數': len(詞), '蓋到句數': len(蓋), '詞': 詞, '例': 例}
    out = {'說明': __doc__.strip().split('\n')[0], '掃描句數': len(句), '概念': 表}
    (HERE / '概念詞表.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print('掃描句數', len(句))
    for k, v in 表.items():
        print(k, '詞', v['詞數'], '蓋到', v['蓋到句數'], '句', [(x['詞'][:18], x['句數']) for x in v['詞'] if x['句數']][:6])
if __name__ == '__main__':
    main()
