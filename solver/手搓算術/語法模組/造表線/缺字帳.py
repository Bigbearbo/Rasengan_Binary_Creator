# -*- coding: utf-8 -*-
import json, re, collections
Z = {json.loads(l)['題號']: json.loads(l) for l in open('區量.jsonl')}
Q = {json.loads(l)['題號']: json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf8') if l.strip()}
帳 = collections.defaultdict(lambda: {'題數': 0, '拒因類': collections.Counter(), '例句': []})
for i, z in Z.items():
    if z['值'] is not None:
        continue
    因 = z['拒因']
    字們 = []
    類 = None
    m = re.match('(分數事件的|率的|錢的)?(?:動詞)?方向不知：([a-z]+)', 因)
    if m:
        字們 = [m.group(2)]
        類 = (m.group(1) or '') + '動詞方向不知'
    m = re.match('做動作的人沒有這個東西的帳，也不能算到別人的帳上：([a-z]+)', 因)
    if m:
        字們 = [m.group(1)]
        類 = '做動作的人沒有帳'
    m = re.match('有記號沒被格子取走（(.+?)）', 因)
    if m:
        類 = '記號沒被取走'
        for 段 in m.group(1).split(' '):
            w = 段.split(':')[-1].split('：')[-1]
            if re.fullmatch('[a-z]+', w):
                字們.append(w)
    for w in set(字們):
        e = 帳[w]
        e['題數'] += 1
        e['拒因類'][類] += 1
        if len(e['例句']) < 3:
            q = re.sub('\\s+', ' ', Q[i]['題目']).strip()
            s = next((x for x in re.split('(?<=[.?!]) ', q) if re.search('\\b' + w[:max(3, len(w) - 2)], x.lower())), q)
            e['例句'].append({'題號': i, '句': s[:160], '標答': Q[i]['標答']})
out = [{'字': w, '題數': e['題數'], '拒因類': dict(e['拒因類']), '例句': e['例句']} for w, e in sorted(帳.items(), key=lambda x: -x[1]['題數'])]
json.dump(out, open('缺字帳.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('卡在字的拒題', sum((e['題數'] for e in out)), '（不同的字', len(out), '）')
for e in out[:30]:
    print(e['題數'], e['字'], dict(e['拒因類']), '|', e['例句'][0]['句'][:90])
