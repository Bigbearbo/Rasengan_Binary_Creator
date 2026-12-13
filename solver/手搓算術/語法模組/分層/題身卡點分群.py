# -*- coding: utf-8 -*-
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD))
擋 = ('驗收半', '隨機驗收', 'test', '測試', '盲測', '封存')
預設入 = '__internal__/A1八二_群表.jsonl'
預設出 = '__internal__/題身卡點分群'
連線 = '__internal__/連線.json'
_數字詞 = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million dozen dozens couple pair'.split()
_功能 = set("a an the this that these those each every all both some any no none another other others such same\nof in on at by with from to for into onto over under than as per about after before during between among through\nand or but if when while then so because since until once also still just only even already again\nis are was were be been being am do does did has have had having will would can could should must may might\nhe she him her his hers it its they them their theirs we us our i me my you your who whom whose which what where how why\nnot never more most less least much many few fewer less half twice thrice double triple third quarter fourth fifth\nthere here now later first second last next rest remaining total altogether together left over\ntheir's each's".split()) | {'one-half', 'one-third', 'one-fourth', 'one-fifth'}
_人稱 = {'he', 'she', 'him', 'her', 'his', 'hers', 'himself', 'herself'}
_句首功能 = {w.capitalize() for w in _功能} | {'Now', 'Then', 'Later', 'Last', 'On', 'In', 'At', 'After', 'Before', 'During', 'Yesterday', 'Today', 'Tomorrow', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'There', 'Here', 'How', 'What', 'Of', 'For', 'If'}
_月星期 = set('January February March April May June July August September October November December\nMonday Tuesday Wednesday Thursday Friday Saturday Sunday Mr Mrs Ms Dr'.split())
_動詞原 = 'be have do go get give take make find buy sell sold pay spend earn cost charge weigh hold contain need want use eat drink bake cook\ncut slice share split divide give receive lose lost gain win play read write draw paint pick plant grow harvest collect catch fish\nrun walk swim ride drive fly travel jog hike bike skate climb jump visit arrive leave stay move carry bring send mail deliver pack\nfill empty pour add remove put place set open close break fix build make wash clean wear order serve sit count save keep throw\ndrop spill steal borrow lend owe rent hire work study teach learn watch sleep rest start stop finish begin end continue produce lay\nsew knit print copy type call text email donate gather grab trade exchange swap dig mow trim tip fold wrap roll stack row repair\nrise drop increase decrease double triple raise lower reduce shrink grow expand marry age turn become remain seem look take\nsing dance score tie beat host invite attend hire fire train row ring wrap stuff dye bottle load unload lift lay hatch feed decide download upload prepare organize plan expect hope love like enjoy sign attend complete return lease own sort label ship purchase distribute assign separate cover fence plow mix combine renovate ask tell say pass hand grill'.split()
_不規則 = {'gave': 'give', 'gives': 'give', 'given': 'give', 'ate': 'eat', 'eaten': 'eat', 'bought': 'buy', 'sold': 'sell', 'paid': 'pay', 'spent': 'spend', 'took': 'take', 'taken': 'take', 'made': 'make', 'found': 'find', 'got': 'get', 'lost': 'lose', 'won': 'win', 'ran': 'run', 'swam': 'swim', 'rode': 'ride', 'drove': 'drive', 'flew': 'fly', 'wrote': 'write', 'drew': 'draw', 'grew': 'grow', 'threw': 'throw', 'kept': 'keep', 'left': 'leave', 'brought': 'bring', 'sent': 'send', 'put': 'put', 'cut': 'cut', 'set': 'set', 'had': 'have', 'has': 'have', 'did': 'do', 'does': 'do', 'went': 'go', 'goes': 'go', 'saw': 'see', 'sat': 'sit', 'stood': 'stand', 'began': 'begin', 'broke': 'break', 'wore': 'wear', 'built': 'build', 'caught': 'catch', 'taught': 'teach', 'held': 'hold', 'dug': 'dig', 'stole': 'steal', 'lent': 'lend', 'slept': 'sleep', 'sang': 'sing', 'spoke': 'speak', 'chose': 'choose', 'was': 'be', 'were': 'be', 'is': 'be', 'are': 'be', 'am': 'be', 'been': 'be', 'earns': 'earn', 'costs': 'cost', 'weighs': 'weigh'}
_動詞集 = set(_動詞原) | set(_不規則)

def _是動詞(w):
    w = w.lower()
    if w in _動詞集:
        return True
    for 尾, 換 in (('ies', 'y'), ('es', ''), ('s', ''), ('ed', ''), ('ed', 'e'), ('d', ''), ('ing', ''), ('ing', 'e'), ('ied', 'y')):
        if w.endswith(尾) and len(w) > len(尾) + 1:
            b = w[:-len(尾)] + 換
            if b in _動詞集:
                return True
            if 尾 in ('ed', 'ing') and len(b) > 2 and (b[-1] == b[-2]) and (b[:-1] in _動詞集):
                return True
    return False
_數字 = re.compile('^\\$?\\d[\\d,]*(?:\\.\\d+)?%?$|^\\d+/\\d+$|^\\d+(?:st|nd|rd|th)$')

def _詞化(s):
    s = s.strip().rstrip('.!?')
    s = re.sub('(\\d),(\\d{3})', '\\1\\2', s)
    return re.findall("\\$?\\d+(?:\\.\\d+)?%?|\\d+/\\d+|[A-Za-z]+(?:'[a-z]+)?(?:-[A-Za-z]+)*|[,;:()]", s)

def 骨架(句):
    ts = _詞化(句)
    out = []
    名詞中 = False
    for i, t in enumerate(ts):
        低 = t.lower()
        首 = i == 0
        if _數字.match(t) or (低 in _數字詞 and 低 not in ('couple',)) or re.match('^(?:one|two|three|four|five|six|seven|eight|nine|ten)-(?:half|halves|third|thirds|fourth|fourths|quarter|quarters|fifth|fifths)$', 低):
            類 = ('<錢>', '錢') if t.startswith('$') else ('<N>', 'N')
            if t.endswith('%'):
                類 = ('<N>%', 'N')
            if out and out[-1][1] == 'N' and (類[1] == 'N'):
                continue
            out.append(類)
            名詞中 = True
            continue
        if t in (',', ';', ':', '(', ')'):
            out.append((t, '詞'))
            名詞中 = False
            continue
        if 低 in _人稱:
            out.append(('<人>', '人'))
            名詞中 = 低 in ('his', 'her')
            continue
        if t[0].isupper() and (not (首 and t in _句首功能)) and (t not in _月星期) and (t not in ('I',)):
            if not (out and out[-1][1] == '人'):
                out.append(('<人>', '人'))
            名詞中 = t.endswith("'s")
            continue
        if 低.endswith("'s"):
            out.append(('<人>', '人')) if not (out and out[-1][1] == '人') else None
            名詞中 = True
            continue
        if t in _月星期:
            out.append((t, '詞'))
            continue
        if 低 in _功能:
            out.append((低, '詞'))
            名詞中 = 低 in ('a', 'an', 'the', 'every', 'some', 'any', 'another', 'these', 'those', 'this', 'that', 'such', 'other', 'their', 'its', 'our', 'my', 'your')
            continue
        pk = out[-1][1] if out else ''
        pt = out[-1][0] if out else ''
        像動詞 = _是動詞(低) or (低.endswith('ed') and len(低) > 4)
        if 名詞中:
            動 = False
        elif pk == '物':
            動 = 像動詞 and 低 not in ('left', 'set', 'cut')
        else:
            動 = 像動詞 or pk == '人' or pt in ('they', 'who', 'it', 'to', 'will', 'would', 'can', 'could', 'did', 'does', 'do', 'not', 'also', 'each', 'both', 'all')
        if 動:
            out.append((低, '詞'))
            名詞中 = False
            continue
        if pk == '物' and (not 名詞中):
            continue
        if not pk == '物':
            out.append(('<物>', '物'))
        名詞中 = False
    細 = ' '.join((x[0] for x in out))
    粗 = ' '.join((x[0] for x in out if x[1] == '詞'))
    return (細, 粗)
_丟 = re.compile('第 (\\d+) 句讀不出[^：:]*?[：:]\\s*(.+)$')

def 卡點(過程, 通報=()):
    best = None
    for 行 in list(過程) + list(通報):
        if '讀不出' not in 行:
            continue
        m = _丟.search(行)
        if not m:
            continue
        n = int(m.group(1))
        if best is None or n < best[0]:
            best = (n, m.group(2).strip())
    return best

def 全卡點(過程, 通報=()):
    d = {}
    for 行 in list(過程) + list(通報):
        if '讀不出' not in 行:
            continue
        m = _丟.search(行)
        if m:
            d.setdefault(int(m.group(1)), m.group(2).strip())
    return sorted(d.items())
排除題 = {('隨機開發', 'train-373')}

def _呼叫():
    sys.path.insert(0, str(MOD))
    from 引擎服務 import 呼叫
    return 呼叫

def 跑(a):
    入 = a[a.index('--入') + 1] if '--入' in a else 預設入
    尺們 = (a[a.index('--尺') + 1] if '--尺' in a else '隨機開發,尺二').split(',')
    尺們 = [x for x in 尺們 if x not in 擋]
    試 = int(a[a.index('--試') + 1]) if '--試' in a else None
    rows = [json.loads(l) for l in open(入, encoding='utf-8') if l.strip()]
    rows = [r for r in rows if r.get('判') == '拒' and r['尺'] in 尺們 and ((r['尺'], r['題號']) not in 排除題)]
    改 = None
    if '--改寫' in a:
        import importlib
        改 = importlib.import_module('英文讀解_' + a[a.index('--改寫') + 1]).改寫
    if 試:
        rows = rows[:試]
    呼 = _呼叫()
    狀 = 呼(連線, '/status', {}, timeout=15)
    out = []
    for i, r in enumerate(rows, 1):
        題 = r['題']
        if 改:
            try:
                題 = 改(題) or 題
            except Exception:
                題 = r['題']
        try:
            回 = 呼(連線, '/er', {'question': 題, 'rules': 狀['rules']})['result']['r']
        except Exception as e:
            print('服務失敗（停手，最後一題）', r['尺'], r['題號'], e, file=sys.stderr)
            break
        if 回.get('status') == 'ok':
            continue
        k = 卡點(回.get('過程') or [], 回.get('通報') or [])
        全 = 全卡點(回.get('過程') or [], 回.get('通報') or [])
        out.append({'尺': r['尺'], '題號': r['題號'], '題': r['題'], '拒因': 回.get('拒因', ''), '卡序': k[0] if k else None, '卡句': k[1] if k else None, '讀不出句數': len(全), '讀不出句': [x[1] for x in 全]})
        if i % 100 == 0:
            print(f'  {i}/{len(rows)}', flush=True)
    return out
_切子句 = re.compile(',?\\s*;\\s*|,\\s+(?:and|but|then|so|while|which)\\s+|\\s+(?:and then|and|but|then|so|while|which)\\s+|,\\s+|:\\s+')
_標記 = {'each', 'every', 'per', 'than', 'as', 'twice', 'half', 'of', 'for', 'from', 'to', 'in', 'at', 'more', 'less', 'fewer', 'times', 'total', 'left', 'rest', 'remaining', 'if', 'after', 'before', 'both', 'all', 'together', 'a', 'the', 'that'}

def 卡子句(句):
    段 = [x.strip() for x in _切子句.split(句) if x and x.strip()]
    for x in 段:
        if re.search('\\d|\\b(?:' + '|'.join(_數字詞) + ')\\b|\\b(?:half|twice|double|triple)\\b', x, re.I):
            return x
    return 段[0] if 段 else 句
_特徵表 = [('倍數比較 twice／N times as many … as', '(?i)\\b(?:twice|thrice|double|triple|\\d+(?:\\.\\d+)? times|\\w+ times|half|one-half)\\s+(?:as many|as much|the (?:number|amount|size|price|cost|age))\\b|\\btimes (?:more|as|the|fewer|less)\\b'), ('差值比較 N more／fewer … than', '(?i)\\b(?:\\d+(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten) (?:more|less|fewer|older|younger|taller|shorter)\\b.*\\bthan\\b|\\b(?:more|less|fewer) \\w+ than\\b'), ('while／whereas 並置兩主詞', '(?i),\\s*(?:while|whereas)\\b|\\bwhile\\b'), ('關係子句 which／who／that＋數', '(?i)\\b(?:of which|of whom|which|who|whose)\\b|\\bthat (?:is|are|was|were|has|have|costs?|weighs?|takes?)\\b'), ('並列第二動作 , and 〈他/它/they〉V', '(?i)\\band (?:he|she|they|it|his|her|their)\\b|,\\s*and\\s+(?:[a-z]+s|[a-z]+ed|[a-z]+ing)\\b'), ('每／單價 each／per／every／a （率）', '(?i)\\b(?:each|per|every|apiece|a (?:day|week|month|year|hour|minute|pound|piece|dozen|bag|box))\\b|/\\s*(?:hour|day|week|month|second|minute|pound)'), ('百分比／分數 %／N/M／fraction', '%|percent|\\b\\d+/\\d+\\b|\\b(?:half|third|quarter|fourth|fifth|tenth)s?\\b'), ('列舉 X, Y, and Z（三項以上）', '(?i)\\b\\w+,\\s+\\w+(?: \\w+)?,?\\s+and\\s+'), ('時間／頻率 every N days／N times／on Monday', '(?i)\\b(?:times|days?|weeks?|months?|years?|hours?|minutes?|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\\b'), ('總計 total／in all／together／combined', '(?i)\\b(?:total|in all|altogether|together|combined|sum|in total)\\b'), ('助動／情態 can／will／would／has to／wants to', '(?i)\\b(?:can|could|will|would|should|must|has to|have to|wants? to|needs? to|plans? to|decides? to|decided to)\\b'), ('存在 there is／are', '(?i)\\bthere (?:is|are|was|were)\\b')]
_特徵 = [(n, re.compile(p)) for n, p in _特徵表]

def 特徵們(句):
    return [n for n, p in _特徵 if p.search(句)]

def 主特徵(句):
    t = 特徵們(句)
    return t[0] if t else '(無特徵：單純 主詞＋動詞＋數)'
_助動 = {'has', 'have', 'had', 'is', 'are', 'was', 'were', 'am', 'be', 'been'}

def 主動詞(整):
    ws = 整.split()
    for i, w in enumerate(ws):
        if w.startswith('<') or not w.isalpha():
            continue
        if w == 'there':
            return 'there+be'
        if w in _助動 or _是動詞(w):
            if w in _助動:
                return {'has': 'have', 'had': 'have', 'is': 'be', 'are': 'be', 'was': 'be', 'were': 'be', 'am': 'be', 'been': 'be'}.get(w, w)
            b = _不規則.get(w)
            if b:
                return b
            for 尾, 換 in (('ies', 'y'), ('ied', 'y'), ('ing', ''), ('ed', ''), ('es', ''), ('s', '')):
                if w.endswith(尾) and w[:-len(尾)] + 換 in _動詞集:
                    return w[:-len(尾)] + 換
            return w
    return '(無動詞)'

def 核鍵(細):
    return ' '.join((w for w in 細.split() if not w.startswith('<') and (w in _標記 or (w.isalpha() and w not in _功能) or w in ('it',))))

def 分群(列, 層):
    g = defaultdict(list)
    for r in 列:
        if r.get('卡句'):
            整, _ = 骨架(r['卡句'])
            子 = 卡子句(r['卡句'])
            子細, _ = 骨架(子)
            r['骨架'], r['子句'], r['子句骨架'], r['核'] = (整, 子, 子細, 核鍵(子細))
            r['主動詞'] = 主動詞(整)
            r['特徵'] = 特徵們(r['卡句'])
            r['主特徵'] = 主特徵(r['卡句'])
            g[{'整句': 整, '子句': 子細, '核': r['核'], '動詞': r['主動詞'], '特徵': r['主特徵']}[層]].append(r)
        else:
            r['骨架'] = r['子句'] = r['子句骨架'] = r['核'] = None
            g['(題身沒有讀不出的句子｜拒因：' + re.split('[：:（(]', r['拒因'])[0][:14] + ')'].append(r)
    return sorted(g.items(), key=lambda kv: -len(kv[1]))

def 表(群們, 前, 全例, 層):
    行 = [f'# 題身卡點分群（層＝{層}）', '', '群鍵＝卡點的句型骨架（<人>＝人名／he／she，<物>＝名詞片語，<N>＝數，<錢>＝金額；動詞與功能詞保留）。層：整句＝整句骨架；子句＝長句切子句後第一個含數字的子句；核＝子句裡只留動詞與句型標記詞（each／per／than／of／for…）。', '']
    總 = sum((len(v) for _, v in 群們))
    行.append(f'拒答題共 {總} 題，{len(群們)} 群。')
    行.append('')
    行.append('| # | 題數 | 群 | 最大的 3 個子骨架（子句層，括號＝題數） | 3 個例句 |')
    行.append('|---|---|---|---|---|')
    for n, (k, v) in enumerate(群們[:前], 1):
        例 = '；'.join((((x['子句'] if 層 in ('子句', '核') else x['卡句']) or x['題'][:60]).replace('|', '/') for x in v[:3]))
        子 = Counter((x.get('子句骨架') for x in v if x.get('子句骨架'))).most_common(3)
        子文 = '<br>'.join((f'`{s}`（{c}）' for s, c in 子)) if 層 in ('動詞', '核') else ''
        行.append(f'| {n} | {len(v)} | `{k}` | {子文} | {例} |')
    行.append('')
    行.append('## 各群題號')
    for n, (k, v) in enumerate(群們[:前], 1):
        號 = [f"{x['尺']}:{x['題號']}" for x in (v if 全例 else v[:30])]
        行.append(f'- {n}. `{k}`（{len(v)}）：' + '、'.join(號) + ('…' if not 全例 and len(v) > 30 else ''))
    return '\n'.join(行)

def 主():
    a = sys.argv
    出 = a[a.index('--出') + 1] if '--出' in a else 預設出
    前 = int(a[a.index('--前') + 1]) if '--前' in a else 30
    層 = a[a.index('--層') + 1] if '--層' in a else '動詞'
    if '--重用' in a:
        列 = [json.loads(l) for l in open(出 + '_逐題.jsonl', encoding='utf-8') if l.strip()]
    else:
        列 = 跑(a)
    if '--計句' in a:
        總 = sum((r.get('讀不出句數', 0) for r in 列))
        print(f'【計句】題數 {len(列)}（仍拒）｜讀不出句總數 {總}')
        for r in 列:
            print(f"  {r['尺']}:{r['題號']} {r.get('讀不出句數', 0)}")
    群們 = 分群(列, 層)
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for r in 列:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    md = 表(群們, 前, '--全例' in a, 層)
    Path(出 + f'_群表_{層}.md').write_text(md, encoding='utf-8')
    print(md[:6000])
if __name__ == '__main__':
    主()
