# -*- coding: utf-8 -*-
import sys, re, json, collections
義 = 'May|Will|Grant|Rose|Joy|Hope|Mark|June|Summer|Bill|Faith|Grace|Frank|Jack|Penny|Dawn|Autumn|Ivy|Lily|Daisy|Violet|Ruby|Pearl|Olive|Hazel|Ginger|Amber|Crystal|Drew|Chase|Pat|Sue|Rob|Dean|Baker|Carter|Cook|Miles|Sandy|Robin|Jay|April|August|Art|Rich|Gene|Christian|Jordan|Austin|Paris|Chelsea|Sydney'
小 = 'two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fifteen|twenty|thirty|forty|fifty'
類 = {'人': "\\b(?!The|A|An|If|How|In|On|At|There|Each|Every|She|He|They|It|After|When|What|Of|One|Two|Three|His|Her|For|This|Then|All|Half)[A-Z][a-z]+(?:'s)? (?:has|had|have|is|was|buys|bought|gave|gives|and|sold|sells|wants|needs|went|makes|made|works|ate|eats|[a-z]+ed|[a-z]+s)\\b", '人・多義': "(?<!in )(?<!In )(?<!of )(?<!last )(?<!on )(?<!by )\\b(?:%s)\\b(?='s| and| [a-z]+(?:s|ed)\\b| has| had| is| was| bought| sold| gave| made| went| ate)" % 義, '人・稱呼': '\\b(?:Mr|Mrs|Ms|Dr|Coach|Captain|Professor|Farmer|Officer)\\b\\.? [A-Z]', '人・親戚': '\\b(?:Aunt|Uncle|Grandma|Grandpa|Cousin) [A-Z]|\\b(?:his|her|their) (?:\\w+ )?(?:brother|sister|mother|mom|father|dad|friend|cousin|wife|husband|son|daughter|uncle|aunt)', '物・不規則': '\\b(?:mice|geese|children|men|women|people|teeth|feet|sheep|deer|leaves|loaves|knives|shelves|wolves|oxen|halves)\\b', '數・寫成字': '\\b(?:%s)\\b(?! of them)' % 小, '數・打': '\\bdozens?\\b', '幾成': '%|\\bpercent\\b|\\d/\\d|\\b(?:half|third|quarter|fourth|fifth|sixth|tenth)s?\\b', '其餘・另一半': "\\b(?:the rest|the others|remaining|the other half|are not|is not|aren't|left over)\\b", '倍數比較': '\\b(?:twice|triple|double|times as|times more|more than|less than|fewer than)\\b', '文法・關係子句': '\\b(?:who|whom|whose|which)\\b(?! of)', '文法・如果': '\\b(?:if|If|unless)\\b', '文法・代指 they/it': '\\b(?:they|them|it|its|those|these)\\b', '文法・分詞開頭': '(?:^|[.!?] )[A-Z][a-z]+ing [^.]*,', '文法・被動': '\\b(?:was|were|been|is|are) [a-z]+(?:ed|en) by\\b', '平均': '\\b[Aa]verage\\b', '時刻・年齡': "\\b(?:[ap]\\.?m\\b|o'clock|years old|years ago|years from)"}

def 層(q):
    n = len(re.findall('\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?|\\b(?:%s|half|twice|dozen)\\b' % 小, q))
    return '低' if n <= 2 else '中' if n <= 4 else '高'
if __name__ == '__main__':
    題 = {}
    for f in sys.argv[2:]:
        for l in open(f, encoding='utf-8'):
            d = json.loads(l)
            題[d.get('題目') or d.get('題')] = 1
    總 = collections.Counter()
    c = collections.defaultdict(collections.Counter)
    for q in 題:
        t = 層(q)
        總[t] += 1
        for k, p in 類.items():
            if re.search(p, q):
                c[k][t] += 1
    出 = {k: {t: round(c[k][t] / max(總[t], 1), 4) for t in '低中高'} for k in 類}
    json.dump({'題數': 總, '出現率': 出}, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('題數', dict(總))
    for k, v in 出.items():
        print('%-12s 低 %5.1f%%  中 %5.1f%%  高 %5.1f%%' % (k, *[100 * v[t] for t in '低中高']))
