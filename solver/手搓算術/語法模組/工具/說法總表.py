# -*- coding: utf-8 -*-
import json
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
這 = Path(__file__).resolve()
分層 = next((p / '分層' for p in 這.parents if (p / '分層').is_dir()), None)
題庫 = ('漏搬題_真標答_1225.jsonl', 'Neon全_1219.jsonl', '其他尺_1225.jsonl')
誰 = {'還沒做的': 12, '打折後多少錢': 2, '漲跌': 2, '平均': 2, '最少要': 1, '餘數': 1, '和差': 6, '幾成是哪幾個': 1, '每份多少再乘': 1, '兩天比多少': 6, '比例分配': 3, '混合': 3, '相向同向': 8, '時刻和休息': 8, '容量': 8, '逗號which': 11, '如果多或少': 6, '海平面': 8, '戶頭': 2, '一開始有': 7, '一列分數': 4, '多了一句': 5, '省略那樣東西': 9, '只出現一次的動作': 7, '周長面積': 4, '年齡': 11, '分數的分數': 9, '單位換算': 2, '找錢': 2, '兩種票': 5, '中位數': 4, '機率': 3, '一直加減': 7, '分著給': 9}

def 讀(p) -> list:
    return [json.loads(x) for x in open(p, encoding='utf-8') if x.strip()]

def 是誰(概念: str) -> str:
    return next((f'opus{n}' for k, n in 誰.items() if 概念.startswith(k)), '還沒分')

def 切(題: str) -> tuple:
    句 = [s for s in re.split('(?<=[.?!])\\s+', 題.strip()) if s]
    問 = [s for s in 句 if s.endswith('?')] or 句[-1:]
    return ([s for s in 句 if s != 問[-1]], 問[-1])

def 骨架(doc) -> str:
    出 = []
    for t in doc:
        if t.is_punct or t.is_space or t.pos_ == 'DET':
            continue
        if t.pos_ == 'ADJ' and t.lower_ not in ('many', 'much', 'more', 'less', 'fewer', 'left', 'total', 'each', 'other', 'remaining'):
            continue
        w = '數' if t.pos_ == 'NUM' else '名' if t.pos_ in ('NOUN', 'PROPN') else '他' if t.pos_ == 'PRON' and t.lower_ not in ('how', 'what', 'which', 'who') else t.lemma_.lower() if t.pos_ in ('VERB', 'AUX') else t.lower_
        if not (出 and 出[-1] == w and (w in ('名', '他'))):
            出.append(w)
    return ' '.join(出)

def 動作(doc) -> set:
    出 = set()
    for t in doc:
        if t.pos_ == 'VERB':
            小 = [c.lower_ for c in t.children if c.dep_ == 'prt' or (c.dep_ in ('prep', 'advmod') and c.i == t.i + 1 and (c.lower_ in ('in', 'out', 'off', 'away', 'back', 'up', 'down', 'into', 'over')))]
            出.add(' '.join([t.lemma_.lower(), *小[:1]]))
    return 出

def 主(考題: str, 成績: str, 出檔: str) -> None:
    import spacy
    sys.path.insert(0, str(這.parents[1]))
    from 文法部件 import _主線的動向, 動型
    向 = _主線的動向()

    def 標(k):
        字 = k.split()
        return 動型(字[0], 小詞=tuple(字[1:]))[0] + ('' if k in 向 else '（詞網猜的）')
    語 = spacy.load('en_core_web_sm', disable=['ner'])
    庫問, 庫動 = (Counter(), Counter())
    全 = [切(d['題目']) for f in 題庫 for d in 讀(分層 / f)]
    for d in 語.pipe([q for _, q in 全], batch_size=256):
        庫問[骨架(d)] += 1
    for d in 語.pipe([' '.join(a) for a, _ in 全], batch_size=256):
        庫動.update(動作(d))
    果 = {d['題號']: d['verdict'] for d in 讀(成績)}
    考 = 讀(考題)
    問表, 動表 = (defaultdict(list), defaultdict(list))
    for d in 考:
        敘, 問 = 切(d['題目'])
        項 = (d['題號'].split('·', 1)[-1], 果[d['題號']], 問, d['題目'])
        問表[骨架(語(問))].append(項)
        for v in 動作(語(' '.join(敘))):
            動表[v].append(項)

    def 排(表, 庫, 共用的人):
        行 = []
        for k, v in 表.items():
            概 = Counter((x[0] for x in v))
            不會 = [x for x in v if x[1] != '對']
            行.append((len(不會), 庫[k], k, 概, len(v) - len(不會), len(v), 不會 or v, 共用的人 if len(概) > 1 else 是誰(next(iter(概)))))
        return sorted(行, key=lambda x: (-min(x[0], 1), -x[1], -x[0]))
    問行, 動行 = (排(問表, 庫問, 'opus11'), 排(動表, 庫動, 'opus6'))
    N = sum(庫問.values())
    序 = [n for _, n in 庫問.most_common()]
    出 = ['# 說法總表（程式產生，不要手改）', '', f"{time.strftime('%m-%d %H:%M')} 用 {Path(成績).name} 產生。工具：`工具/說法總表.py`。**接說法之前先查這張，有人接的不要再寫一次。**", '', f'- 題庫 {N} 題的問句有 {len(庫問)} 種問法；前 100 種占 {sum(序[:100]) / N:.0%}，前 500 種占 {sum(序[:500]) / N:.0%}，只出現一次的 {序.count(1)} 種', f'- 考題 {len(考)} 句：問法 {len(問行)} 種，一句都沒對過的 {sum((1 for x in 問行 if not x[4]))} 種；動作字 {len(動行)} 個，一句都沒對過的 {sum((1 for x in 動行 if not x[4]))} 個', '- 只列一句都沒對過的。對過的（`have`、`buy`、`How many … are left`）已經接上，那些題不會是卡在別的字', '- 沒對過也不一定就是這個說法害的，動手前先跑例句看卡在哪', f'- 動作字多了還是少了，只看一張共用的表：`英文階梯/概念表_分/移轉_得失.jsonl`（還有 移轉_不動帳、移轉_動詞列，現在 {len(向)} 個字）。標「詞網猜的」＝表裡沒有這個字。**補字補在那裡，不要自己另開一張**', '- 照題庫出現次數排，常見的先接；題庫 0 次的先放著', '']
    for 名, 行 in (('一、問句', 問行), ('二、敘述裡的動作字', 動行)):
        出 += [f'## {名}（只列一句都沒對過的）', '', f"| 說法 | 題庫幾次 | 會／考了 | {('誰接' if 名[0] == '一' else '現在標成哪一類 | 誰接')} | 哪些概念 | 不會的例句 |", '|---|---|---|---|---|---|' + '---|' * (名[0] == '二')]
        for 不, 庫, k, 概, 會, 總, 例, 人 in 行:
            if not 會:
                出.append(f"| `{k}` | {庫} | {會}／{總} | {(人 if 名[0] == '一' else 標(k) + ' | ' + 人)} | {'、'.join((c for c, _ in 概.most_common(4)))}{('…' if len(概) > 4 else '')} | {例[0][2 if 名[0] == '一' else 3][:110].replace('|', '／')} |")
        出.append('')
    Path(出檔).write_text('\n'.join(出), encoding='utf-8', newline='\n')
    print('\n'.join(出[4:8]))
    沒 = [x[2] for x in 動行 if not x[4] and x[2] not in 向]
    print('動作字一句都沒對過、共用表也沒有的', len(沒), '個')
    for 名, 行 in (('問句', 問行), ('動作', 動行)):
        print(名, '共用的', sum((1 for x in 行 if len(x[3]) > 1)), '種；一句都沒對過的', sum((1 for x in 行 if len(x[3]) > 1 and (not x[4]))), '種；分給', Counter((x[7] for x in 行 if not x[4])).most_common(12))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    主(*sys.argv[1:4])
