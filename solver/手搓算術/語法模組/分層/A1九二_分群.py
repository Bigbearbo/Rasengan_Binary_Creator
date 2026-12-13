# -*- coding: utf-8 -*-
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
擋尺 = ('驗收半', '隨機驗收', 'test', '測試', '盲測', '封存')

def _參(名, 預=None):
    for i, x in enumerate(sys.argv):
        if x == 名 and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
        if x.startswith(名 + '='):
            return x.split('=', 1)[1]
    return 預
_擋類 = [('百分', '%|percent'), ('分數', '\\bhalf\\b|\\bhalves\\b|\\bquarter\\b|\\bthird\\b|\\bfourth\\b|\\bfifth\\b|\\bfraction\\b|\\d+/\\d+'), ('倍', '\\btwice\\b|\\bdouble|\\btriple|\\bthrice\\b|\\btimes (?:as|more|less|bigger|larger|longer|faster|older|the)\\b'), ('比較', '\\bmore\\b|\\bless\\b|\\bfewer\\b|\\bthan\\b'), ('序數時序', '\\bfirst\\b|\\bsecond half\\b|\\bnext\\b|\\bprevious\\b|\\blast (?:week|month|year|time|night|day)\\b'), ('剩其餘', '\\bremaining\\b|\\bthe rest\\b|\\bthe others?\\b|\\bof them\\b'), ('年齡', '\\bolder\\b|\\byounger\\b|\\byears? old\\b|\\bage\\b'), ('均分合計', '\\bsplit\\b|\\bequally\\b|\\bevenly\\b|\\btogether\\b|\\bcombined\\b|\\baverage\\b'), ('商業', '\\bprofit|\\bgain\\b|\\bdiscount|\\boff\\b|\\btax\\b|\\btip\\b|\\binterest\\b|\\bincrease|\\bdecrease')]

def 擋詞類(q):
    import 英文讀解_A1八七 as z
    s = z._正規(q)
    if not z._擋全.search(s):
        return []
    return [名 for 名, p in _擋類 if re.search(p, s, re.I)] or ['其他擋詞']

def 階段(因):
    if 因 is None:
        return '可答'
    if '湊不出' in 因:
        return '對位-無路徑'
    if re.search('所求單位|最後一句|所求裡有數字|how long|所求|問句|條件', 因):
        return '所求'
    if re.search('沒讀成量|後面沒有物|square|each 找不到|for N|帳本沒有量|量太多|數字壞|同句 .* 帶率', 因):
        return '帳本'
    if '湊不出' in 因:
        return '對位-無路徑'
    if '多條路徑' in 因:
        return '對位-多路徑'
    if '組合太多' in 因:
        return '帳本'
    return '守門'

def DP診斷(q):
    import 英文讀解_A1八七 as z
    舊擋, 舊問 = (z._擋全, z._問擋)
    z._擋全 = re.compile('(?!x)x')
    z._問擋 = re.compile('(?!x)x')
    未讀 = []
    try:
        因 = z.拒因(q)
        if 因 and '沒讀成量' in 因:
            s = z._正規(q)
            句們 = z._句(s)
            try:
                量們 = z._帳本(句們[:-1] + [句們[-1]])
            except Exception:
                量們 = []
            吃 = ' '.join((str(x[2]) for x in 量們))
            for m in re.finditer("(?<![\\w.])(\\$?)(\\d+(?:\\.\\d+)?(?:/\\d+)?)((?:\\s+[A-Za-z'-]+){0,2})", s):
                if not re.search('(?<![\\d.])' + re.escape(m.group(2)) + '(?![\\d])', 吃):
                    未讀.append((m.group(1) + m.group(2) + m.group(3)).strip())
    finally:
        z._擋全, z._問擋 = (舊擋, 舊問)
    return (階段(因), 因 or '', 未讀)

def _骨(片):
    t = re.sub('\\$?\\d+(?:\\.\\d+)?(?:/\\d+)?', 'N', 片.lower())
    return t

def _主拒因類(因):
    因 = 因 or ''
    for k, p in [('題身句讀不出', '讀不出|丟失'), ('問句', '問句|所求'), ('未用', '未用|沒用到'), ('矛盾', '矛盾'), ('守門', '守門|拒')]:
        if re.search(p, 因):
            return k
    return 因[:20] or '（空）'

def _已救(q):
    import 英文讀解_A1八七 as z87
    import 英文讀解_A1八八 as z88
    import 英文讀解_A1八九 as z89
    import 英文讀解_A1九十 as z90
    import 英文讀解_A1九一 as z91
    for z in (z87, z88, z89, z90, z91):
        try:
            if z.解(q) is not None:
                return True
        except Exception:
            pass
    return False

def main():
    import 取題
    入 = _參('--入', '__internal__/A1八二_群表.jsonl')
    尺們 = set((_參('--尺') or '隨機開發').split(','))
    if 尺們 & set(擋尺):
        sys.exit('不碰保留／測試尺')
    出 = _參('--出', '__internal__/A1九二_分群')
    前 = int(_參('--前', '8'))
    題 = []
    for l in open(入, encoding='utf-8'):
        d = json.loads(l)
        if d.get('尺') not in 尺們 or d.get('判') != '拒':
            continue
        號 = d['題號']
        if 號 == 'train-373' or not 號.startswith('train-') or 取題.是保留(號):
            continue
        if '--含已救' not in sys.argv and _已救(d['題']):
            continue
        題.append(d)
    print(f'拒答題 {len(題)}（{入}）', flush=True)
    群 = defaultdict(list)
    細 = Counter()
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for d in 題:
            q = d['題']
            階, 因, 未讀 = DP診斷(q)
            擋 = 擋詞類(q)
            if 階 == '帳本' and 未讀:
                鍵 = f"帳本：數字沒讀成量（{(_骨(未讀[0]).split()[1] if len(_骨(未讀[0]).split()) > 1 else '句尾')}…）"
                for x in 未讀:
                    細[_骨(x)] += 1
            elif 階 == '帳本' and '後面沒有物' in 因:
                數 = re.search('數字 (\\S+) 後面', 因).group(1)
                m = re.search('(?<![\\d.])' + re.escape(數) + '\\s*(\\S+)?', q)
                後 = m.group(1) or '' if m else ''
                if '/' in 數 or 後.lower() in ('percent', '%') or 後.startswith('%'):
                    類 = '分數／百分（N% of、N/M of）'
                elif 後.lower() in ('of', 'out'):
                    類 = 'N of the X（子集／部分）'
                elif 後.lower().startswith('time'):
                    類 = 'N times（次數／倍）'
                elif 後.lower() in ('more', 'less', 'fewer', 'extra'):
                    類 = 'N more/less（差量）'
                else:
                    類 = '其他（名詞片語讀不到）'
                鍵 = '帳本：數字後面沒有物－' + 類
            elif 階 == '帳本':
                鍵 = '帳本：' + re.sub('\\d+(?:\\.\\d+)?', 'N', 因)[:24]
            elif 階 == '守門':
                鍵 = '守門：' + re.sub('[\\d.]+|\\{.*|\\[.*', '', 因)[:22]
            elif 階 == '所求':
                鍵 = '所求：' + re.sub("\\{.*|\\[.*|'.*", '', 因)[:22]
            else:
                鍵 = 階
            r = {'題號': d['題號'], 'DP階段': 階, 'DP因': 因, '未讀': 未讀, '擋詞': 擋, '主拒因': d.get('拒因', ''), '鍵': 鍵, '題': q}
            群[階].append(r)
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('== DP 階段（擋詞關掉後）==')
    for k, v in sorted(群.items(), key=lambda kv: -len(kv[1])):
        print(f'{k}: {len(v)}')
    全 = [r for v in 群.values() for r in v]
    鍵計 = Counter((r['鍵'] for r in 全))
    print(f'== 前 {前} 群（DP 缺什麼）==')
    行 = []
    for k, n in 鍵計.most_common(前):
        例 = next((r for r in 全 if r['鍵'] == k))
        擋計 = Counter((x for r in 全 if r['鍵'] == k for x in r['擋詞'] or ['無擋詞']))
        主計 = Counter((_主拒因類(r['主拒因']) for r in 全 if r['鍵'] == k))
        s = f"{n:4d}  {k}｜擋詞 {dict(擋計.most_common(3))}｜主拒因 {dict(主計.most_common(2))}\n      例 {例['題號']}：{例['題'][:200]}｜DP因 {例['DP因'][:80]}｜未讀 {例['未讀'][:3]}"
        print(s)
        行.append(s)
    print('== 沒讀成數字的骨架 前 25 ==')
    for k, n in 細.most_common(25):
        print(f'{n:4d}  {k}')
    print('== 擋詞類（全拒答）==', Counter((x for r in 全 for x in r['擋詞'] or ['無擋詞'])).most_common())
    Path(出 + '_群表.md').write_text('\n'.join(行), encoding='utf-8')
if __name__ == '__main__':
    main()
