# -*- coding: utf-8 -*-
import sys, json, zipfile, hashlib, collections
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / '資訊句')]
import 回饋修正 as FB
ZIP = '__internal__/視窗AI(APP)用\\20261127_給視窗GPT_世界引擎輸入包_資訊句.zip'
R1 = HERE / '回覆_qwen3.8-27b.jsonl'
PACK = HERE / '讀題包_盲寫25.jsonl'
CACHE = HERE / '回覆_三臂_nemotron.jsonl'
OUT = HERE / '結果_主幹_三臂重放.json'
設定 = {'乙_寬': dict(判官='寬', 說法=('拒因', '白話'), 改法='整張'), '乙_寬出處': dict(判官='寬出處', 說法=('拒因', '白話'), 改法='整張'), '乙_嚴': dict(判官='嚴', 說法=('拒因', '白話'), 改法='整張'), '丙_嚴': dict(判官='嚴', 說法=('定位', '拒因', '格式'), 改法='指出句')}
評判官 = ('寬', '寬出處', '嚴')

def 讀jsonl(p):
    return [json.loads(l) for l in Path(p).read_text(encoding='utf-8-sig').splitlines() if l.strip()]

def main():
    FB.setup()
    快取 = {d['k']: d['t'] for d in 讀jsonl(CACHE)}
    ST = collections.Counter()

    def 模型(prompt):
        t = 快取.get(hashlib.sha1(prompt.encode()).hexdigest())
        ST['快取中' if t is not None else '快取沒中'] += 1
        return t or ''
    probs = {d['id']: d['sentences'] for d in (json.loads(l) for l in zipfile.ZipFile(ZIP).open('problems.jsonl'))}
    pack = {r['key']: r['prompt'] for r in 讀jsonl(PACK)}
    第一 = {r['key'].split('|')[0]: (r['key'], r['answer']) for r in 讀jsonl(R1) if r['key'].endswith('|無經驗')}
    assert all((p.startswith('train-') for p in 第一))
    跑, 中 = ({}, {})
    for 名, kw in 設定.items():
        ST.clear()
        for p, (key, txt) in 第一.items():
            跑[名, p] = FB.回話迴圈(probs[p], txt, 來回=1, 模型=模型, 讀題提示=pack[key], 前置修補=False, **kw)
        中[名] = dict(ST)
    ST.clear()
    for p, (key, txt) in 第一.items():
        跑['乙_寬+前置修補', p] = FB.回話迴圈(probs[p], txt, 來回=1, 模型=模型, 讀題提示=pack[key], **設定['乙_寬'])
    中['乙_寬+前置修補'] = dict(ST)
    gold = json.load(zipfile.ZipFile(ZIP).open('gold.json'))

    def 分(j, g):
        if j['status'] != 'ok':
            return '拒'
        try:
            return '對' if F(str(j['value'])) == F(str(g).replace(',', '')) else '錯'
        except Exception:
            return '錯'
    評 = {jn: FB.取判官(jn) for jn in 評判官}
    前 = {p: {jn: 分(評[jn](probs[p], txt), gold[p]) for jn in 評判官} for p, (_, txt) in 第一.items()}
    統, 逐 = ({}, collections.defaultdict(dict))
    for 名 in list(設定) + ['乙_寬+前置修補']:
        d = {'快取': 中[名], '判官版本': 跑[名, next(iter(第一))]['判官版本'], '觸發': sum((1 for p in 第一 if len(跑[名, p]['回合']) > 1))}
        for jn in 評判官:
            後 = {p: 分(評[jn](probs[p], 跑[名, p]['卡']), gold[p]) for p in 第一}
            d[jn] = {'前': dict(collections.Counter((前[p][jn] for p in 第一))), '後': dict(collections.Counter(後.values())), '救': sorted((p for p in 第一 if 前[p][jn] != '對' and 後[p] == '對')), '掉對': sorted((p for p in 第一 if 前[p][jn] == '對' and 後[p] != '對')), '新錯': sorted((p for p in 第一 if 前[p][jn] != '錯' and 後[p] == '錯'))}
            for p in 第一:
                逐[p].setdefault(名, {})[jn] = 後[p]
        統[名] = d
    例 = {}
    for 名 in ('乙_寬', '乙_寬出處', '乙_嚴'):
        r = 跑[名, 'train-3029']
        例[名] = {'判官': r['判官'], '判官版本': r['判官版本'], '回話': (r['回合'][-1].get('回話') or '')[:600], '回覆': (r['回合'][-1].get('回覆') or '')[:600], 'status': r['status'], 'value': r['value'], '拒因': r['拒因'], '標答': gold['train-3029']}
    OUT.write_text(json.dumps({'統計': 統, '逐題': 逐, '例_3029': 例}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    for 名, d in 統.items():
        print(名, '快取', d['快取'], '觸發', d['觸發'], d['判官版本'])
        for jn in 評判官:
            print(f"   {jn}判 前{d[jn]['前']} 後{d[jn]['後']} 救{d[jn]['救']} 掉對{d[jn]['掉對']} 新錯{d[jn]['新錯']}")
    print(json.dumps(例, ensure_ascii=False, indent=1)[:3000])
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
