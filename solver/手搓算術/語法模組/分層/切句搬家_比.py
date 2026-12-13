# -*- coding: utf-8 -*-
import json, os, re, sys
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, D)
os.chdir(D)
題庫 = os.path.join(D, '資訊句', '自動放積木', '資料', 'gsm8k_train_官方.jsonl')
函式們 = [('英文讀解', '_切句'), ('英文讀解', '_三一句們'), ('英文讀解', '_三五句'), ('英文讀解', '_四六句'), ('拆解前處理', '分句'), ('拆解前處理', '題拆'), ('英文讀解_代指段', '_切句'), ('英文讀解_比率表', '_切句'), ('英文樣板_A1三十', '_句們'), ('英文樣板_A1三十一', '_句們'), ('英文樣板_A1三十三', '_句們'), ('英文樣板_A1三十五', '_句'), ('英文樣板_A1五十四', '_句們'), ('英文樣板_A1五十五', '_句們'), ('英文樣板_A1四十七', '_句們50'), ('英文樣板_A1四十八', '_句'), ('英文讀解_A1七九', '_句'), ('英文讀解_A1八五', '_句們'), ('英文讀解_七一反推', '_句'), ('英文讀解_七五合計', '_句'), ('英文讀解_七六虛化', '_句們'), ('英文讀解_五二守', '_句'), ('英文讀解_合乘', '_句'), ('英文讀解_問句', '_切'), ('英文讀解_四八守', '_句'), ('英文讀解_後備吸收', '_句'), ('英文讀解_摘取來源', '_句們'), ('英文讀解_正規化六二', '_句們'), ('英文讀解_雙解', '_句們'), ('英文讀解_背景', '_句')]
原式 = {'(?<=[.?!])\\s+': '舊', '(?<=[.!?])\\s+': '舊', '(?<=[.!])\\s+': '舊無問號', '(?<=[.?])\\s+': '舊無驚嘆', '(?<=[.?!])\\s': '舊單空白', '(?<=[.!?])(\\s+)': '舊留空白', '(?<=[.?!;])\\s+': '舊含分號', '(?<=[.?!])\\s+(?=[A-Z])': '舊前瞻大寫', '(?<=[.!?])\\s+(?=[A-Z])': '舊前瞻大寫', '(?<=[.?!])\\s+(?=[A-Z\\d])': '舊前瞻大寫數', '(?<=[.?!])\\s+(?=[A-Z0-9])': '舊前瞻大寫零九', '(?<=[.?!])\\s+(?=[A-Z$\\d])': '舊前瞻錢數', '(?<=[.!?])\\s+(?=[A-Z$\\d])': '舊前瞻錢數', '(?<=[.!?])\\s+(?=[A-Z$\\d\\"\'])': '舊前瞻錢數引號', '(?<!\\bMr\\.)(?<!\\bMs\\.)(?<!\\bMrs\\.)(?<!\\bDr\\.)(?<=[.!?])\\s+': '舊稱謂', '(?<!\\bMr\\.)(?<!\\bMrs\\.)(?<!\\bMs\\.)(?<!\\bDr\\.)(?<=[.?!])\\s+(?=[A-Z$\\d])': '舊稱謂前瞻錢數', '(?<!\\bMr\\.)(?<!\\bMrs\\.)(?<!\\bMs\\.)(?<!\\bDr\\.)(?<=[.?!])\\s+(?=[A-Z$\\d(])': '舊稱謂前瞻錢數括號', '(?<!\\bMr\\.)(?<!\\bMrs\\.)(?<!\\bMs\\.)(?<!\\bDr\\.)(?<!\\bSt\\.)(?<=[.!?])\\s+(?=[A-Z$\\d\\"\'])': '舊稱謂St前瞻錢數引號'}

def 題們():
    return [json.loads(l)['question'] for l in open(題庫, encoding='utf-8') if l.strip()]

def 跑(qs):
    import importlib
    出 = {}
    for 模, 名 in 函式們:
        f = getattr(importlib.import_module(模), 名)
        列 = []
        for q in qs:
            try:
                列.append(repr(f(q)))
            except Exception as e:
                列.append('例外:' + type(e).__name__)
        出[f'{模}.{名}'] = 列
    return 出

def 驗模式(qs):
    import 句子成分 as 成
    壞 = 0
    for 式, 模式 in 原式.items():
        同 = 0
        for q in qs:
            for x in (q, q.strip(), q.lower(), re.sub('\\s+', ' ', q)):
                if 成.切句(x, 模式) != re.split(式, x) or 成.切句(x, 模式, maxsplit=1) != re.split(式, x, maxsplit=1):
                    break
            else:
                同 += 1
        print(f'模式 {模式:<14} ← {式}：{同}/{len(qs)}')
        壞 += 同 != len(qs)
    return 壞

def _標準化(樹, 去import):
    import ast

    class T(ast.NodeTransformer):

        def visit_Call(s, n):
            s.generic_visit(n)
            f = n.func
            if isinstance(f, ast.Attribute) and f.attr == 'split' and isinstance(f.value, ast.Name) and (f.value.id == 're') and n.args and isinstance(n.args[0], ast.Constant) and (n.args[0].value in 原式):
                模式 = 原式[n.args[0].value]
                return ast.Call(ast.Name('切句'), [n.args[1]] + ([] if 模式 == '舊' else [ast.Constant(模式)]) + n.args[2:], n.keywords)
            if isinstance(f, ast.Attribute) and f.attr == '切句' and isinstance(f.value, ast.Name) and (f.value.id == '_句成'):
                return ast.Call(ast.Name('切句'), n.args, n.keywords)
            if isinstance(f, ast.Attribute) and f.attr == '切句' and isinstance(f.value, ast.Name) and (f.value.id in ('_句號判定', '句號判定')):
                return ast.Call(ast.Name('切句'), n.args + [ast.Constant('句號')], n.keywords)
            return n

        def visit_Import(s, n):
            if 去import and any((a.name == '句子成分' for a in n.names)):
                return None
            return n
    return ast.dump(T().visit(樹))

def 結構比(基準='HEAD'):
    import ast, subprocess
    根 = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=D, capture_output=True, text=True, encoding='utf-8', creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).stdout.strip()
    名們 = subprocess.run(['git', '-c', 'core.quotepath=off', 'diff', '--name-only', 基準, '--', '.'], cwd=D, capture_output=True, text=True, encoding='utf-8', creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).stdout.split()
    壞 = 0
    for 名 in 名們:
        if not 名.endswith('.py') or '/分層/' in 名:
            continue
        舊 = subprocess.run(['git', 'show', f'{基準}:{名}'], cwd=根, capture_output=True, encoding='utf-8', creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).stdout
        新 = open(os.path.join(根, 名), encoding='utf-8').read()
        同 = _標準化(ast.parse(舊), True) == _標準化(ast.parse(新), True)
        print(f"結構 {('同' if 同 else '異')} {名}")
        壞 += not 同
    return 壞

def main():
    if sys.argv[1] == '結構':
        return 1 if 結構比(sys.argv[2] if len(sys.argv) > 2 else 'HEAD') else 0
    qs = 題們()
    if sys.argv[1] == '基線':
        out = sys.argv[sys.argv.index('--出') + 1]
        json.dump(跑(qs), open(out, 'w', encoding='utf-8'), ensure_ascii=False)
        print('基線寫入', out, len(qs), '題 ×', len(函式們), '函式')
        return 0
    基 = json.load(open(sys.argv[sys.argv.index('--基線') + 1], encoding='utf-8'))
    新 = 跑(qs)
    壞 = 驗模式(qs)
    for k, 列 in 新.items():
        if k not in 基:
            print(k, '基線沒有，略')
            continue
        異 = [i for i, (a, b) in enumerate(zip(基[k], 列)) if a != b]
        print(f'{k:<28} {len(qs) - len(異)}/{len(qs)}')
        for i in 異[:3]:
            print('   異', i, 基[k][i][:120], '→', 列[i][:120])
        壞 += bool(異)
    print('全部逐題相同' if not 壞 else f'有 {壞} 項不同')
    return 1 if 壞 else 0
if __name__ == '__main__':
    sys.exit(main())
