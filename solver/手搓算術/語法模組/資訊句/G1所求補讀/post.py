# -*- coding: utf-8 -*-
import sys, os, json, collections
OUT = sys.argv[1]
MOD = '__internal__/資訊句'
sys.path.insert(0, MOD)
import 解析, 程式腦
D = json.load(open(os.path.join(OUT, 'repair_raw.json'), encoding='utf-8'))
res = D['res']

def run(lines):
    try:
        r = 程式腦.solve(解析.parse(lines))
        return (r['status'], r.get('value'), r.get('拒答原因'))
    except Exception as e:
        return ('refused', None, f'例外：{type(e).__name__}')
ok = [r for r in res if r['ok']]
flip = []
brain = collections.Counter()
for r in ok:
    s0 = run(r['facts'] + [r['orig_ask']])
    s1 = run(r['facts'] + [r['new_ask']])
    r['brain_before'], r['brain_after'] = (s0[0], s1[0])
    r['brain_after_why'] = s1[2]
    brain[r['grp'], s0[0], s1[0]] += 1
    if r['grp'] == 'wide_held' and s0[0] != 'ok' and (s1[0] == 'ok'):
        flip.append(r['id'] + '/' + r['read'])
bad = collections.Counter((r['why'] for r in res if not r['ok']))
grp = collections.Counter(((r['grp'], r['ok']) for r in res))

def short(a):
    return a.split(' "')[0] if a else a
exs = [r for r in ok if r['grp'] == 'wide_held']
pick = []
for want in ('have(', 'rate(', None):
    for r in exs:
        if r in pick:
            continue
        if want is None or short(r['new_ask']).startswith('ask(' + want):
            pick.append(r)
            break
result = {'任務': 'G1-B8 所求補讀（只重寫 ask 行，事實行不動）', '身分': 'Claude子代理（G1 所求補讀）2026-11-27', '請求數': {'wide_held': sum((1 for r in res if r['grp'] == 'wide_held')), 'wide_correct_controls': sum((1 for r in res if r['grp'] == 'wide_correct_controls'))}, '範圍守門': D['skipped'] or '全部通過', '模型': 'nvidia NIM z-ai/glm-5.3-flash → nemotron-3.5-lightning 備援（max_tokens 1600）', '呼叫數': D['calls'], '呼叫細節': {'有回覆的呼叫依模型': dict(collections.Counter((json.loads(l).get('model', 'z-ai/glm-5.3-flash') for l in open(os.path.join(OUT, 'cache.jsonl'), encoding='utf-8') if json.loads(l).get('reply')))), '回覆空白（思考吃光 1600 token）': sum((1 for l in open(os.path.join(OUT, 'cache.jsonl'), encoding='utf-8') if not json.loads(l).get('reply') and (not json.loads(l).get('err')))), '被擋 429（不計入呼叫數）': '首輪 glm 用完退避仍 429 的 77 筆＋第二輪 glm 先試被擋 754 次', '另計': '首輪中途停掉時約 12 個飛行中請求沒記到'}, '模型說明': '指定 glm-5.3-flash；18:41 起 glm 整個模型持續 429（同金鑰預設 nemotron 正常），之後每筆先試 glm 一次、被擋就改輝達官網預設 nvidia/nemotron-3.5-lightning-30b-a3b', '合格數': {'wide_held': grp['wide_held', True], 'wide_correct_controls': grp['wide_correct_controls', True]}, '不合格原因分布': dict(bad.most_common()), '程式驗收': ['新 ask 由 解析.parse_one 讀成 問題 概念、所求是單一概念（不含 加減乘除負）', '所求主體（第一參數）原樣出現在同讀法事實行；其他字詞在事實行或問句原文出現', '所求要有 ? 未知欄（have 的值欄一定是 ?）；三欄位的 target_identity／unit 要和 ask 裡寫的一致', 'ask 內的數都出現在問句原文或事實行', '事實行 sha256 與 Codex 請求 input_lines_sha256 相符（事實行未動）'], '程式腦重算（額外）': {'合格筆數': len(ok), '拒→有答案（wide_held）': len(flip), '題號前5': flip[:5], '前後狀態分布': {f'{g}|{a}→{b}': n for (g, a, b), n in brain.most_common()}, '說明': '只用 程式腦.solve(解析.parse(事實行＋新 ask))，沒加讀題_LLM 外層守門；不判對錯、不讀標答'}, '例子': [{'id': r['id'], 'read': r['read'], '原ask': short(r['orig_ask']), '新ask': short(r['new_ask']), '三欄位': {k: r['fields'].get(k) for k in ('target_identity', 'unit', 'time_or_activity_scope')}, '驗收': '合格', '程式腦': f"{r['brain_before']}→{r['brain_after']}"} for r in pick], '不讀 gold／test': True}
json.dump(result, open(os.path.join(OUT, 'result.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
md = ['# G1-B8 所求補讀（給視窗GPT）', '', '寫：Claude子代理（G1 所求補讀）2026-11-27。來源：電腦Codex `B8-GOAL-REPAIR.json`（703 筆 wide_held＋13 筆對照）。', '', '## 做法', '- 每筆只重寫該讀法最後一行 ask(...)；事實行逐字不動（sha256 與請求的 input_lines_sha256 相符）。句尾出處 `"問句原文" #n` 照舊。', '- 模型：輝達官網 glm-5.3-flash（前約 45 筆）；glm 被持續 429 後改同平台 nemotron-3.5-lightning；提示給原題、問句、全部事實行、原 ask，加 2 個正例 ask 範本（train-2203、train-4138）。', '- 程式驗收（不看標答）：主線 `解析.parse_one` 能讀成 ask 且所求是單一概念（無 add/sub/mul/div/neg）；所求主體名原樣出現在同讀法事實行，其他字在事實行或問句原文；ask 內的數都在問句原文或事實行出現。', '- 範圍守門 `範圍守門.可用` 全部通過；不讀 gold、不讀 test。下表只列合格的。', '', f"合格：wide_held {grp['wide_held', True]}／{result['請求數']['wide_held']}，對照 {grp['wide_correct_controls', True]}／{result['請求數']['wide_correct_controls']}。不合格原因：" + '，'.join((f'{k} {v}' for k, v in bad.most_common())) + '。', '', '替換方式：取該題該讀法的 lines，把最後一行換成「新 ask」欄（完整行，含出處）。', '', '| id | read | 組 | 新 ask（完整行） | target_identity | unit | time_or_activity_scope |', '|---|---|---|---|---|---|---|']
for r in ok:
    f = r['fields']
    cell = lambda s: str(s).replace('|', '\\|')
    md.append(f"| {r['id']} | {r['read']} | {('對照' if r['grp'] != 'wide_held' else '拒答組')} | `{cell(r['new_ask'])}` | {cell(f.get('target_identity'))} | {cell(f.get('unit'))} | {cell(f.get('time_or_activity_scope'))} |")
open(os.path.join(OUT, 'B8所求補讀.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print(json.dumps(result, ensure_ascii=False, indent=1)[:3000])
