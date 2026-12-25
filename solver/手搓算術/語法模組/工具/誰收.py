# -*- coding: utf-8 -*-
import ast
import json
import sys
import time
from pathlib import Path
模 = Path(__file__).resolve().parents[1]
取的 = {'取', '取欄', '全部', '寫過'}
帳檔 = '概念/行成事實.py'

def _字們(點) -> set:
    return {x.value for x in ast.walk(點) if isinstance(x, ast.Constant) and isinstance(x.value, str)}

def _叫什麼(點) -> str:
    return 點.func.attr if isinstance(點.func, ast.Attribute) else getattr(點.func, 'id', '')

def 讀到(原始碼: str) -> set:
    出 = set()
    for 點 in ast.walk(ast.parse(原始碼)):
        if isinstance(點, ast.Assign) and any((getattr(t, 'id', '') == '_會' for t in 點.targets)) and isinstance(點.value, ast.Dict):
            出 |= {k.value for k in 點.value.keys if isinstance(k, ast.Constant)}
        elif isinstance(點, ast.Call) and _叫什麼(點) in 取的:
            出 |= set().union(*map(_字們, 點.args)) if 點.args else set()
        elif isinstance(點, ast.For) and any((isinstance(x, ast.Call) and _叫什麼(x) in 取的 for x in ast.walk(點))):
            出 |= _字們(點.iter)
        elif isinstance(點, (ast.GeneratorExp, ast.ListComp, ast.SetComp)) and any((isinstance(x, ast.Call) and _叫什麼(x) in 取的 for x in ast.walk(點))):
            出 |= set().union(*(_字們(g.iter) for g in 點.generators))
        elif isinstance(點, ast.Compare) and any((isinstance(x, ast.Call) and _叫什麼(x) in ('種類', '_種') for x in (點.left, *點.comparators))):
            出 |= _字們(點)
    return 出

def 不用管(原始碼: str) -> set:
    return next((_字們(點.value) for 點 in ast.walk(ast.parse(原始碼)) if isinstance(點, ast.Assign) and any((getattr(t, 'id', '') == '_不用管' for t in 點.targets))), set())

def 查(登記: dict, 讀檔, 今天: str) -> list:
    收件 = {k: v for k, v in 登記.get('收件', {}).items() if k != '說明'}
    寫的 = {}
    for 名, p in 登記['部件'].items():
        for 種 in p.get('寫', ()):
            寫的.setdefault(種, []).append(名)
    for 種 in 登記.get('都能寫', ()):
        寫的.setdefault(種, []).append('每一支都能寫')
    出, 讀過 = ([], {})
    跳 = 不用管(讀檔(帳檔))
    for 種 in dict.fromkeys([*寫的, *收件, *sorted(跳)]):
        誰寫, 格 = (寫的.get(種, []), 收件.get(種))
        記 = lambda 擋, 話, 種=種, 誰寫=誰寫: 出.append((擋, 種, 誰寫, 話))
        if 格 is None:
            記(True, '寫了，可是「收件」沒寫誰收' if 誰寫 else f'{帳檔} 的 _不用管 有它，「收件」沒交代')
            continue
        if sum((k in 格 for k in ('誰收', '只給人看', '還沒接'))) != 1:
            記(True, '「誰收」「只給人看」「還沒接」要剛好寫一個')
            continue
        if not 誰寫 and 種 not in 跳:
            記(False, '登記了收件，可是沒有零件寫這種行，可以拿掉')
        for 檔 in 格.get('誰收', ()):
            if 檔 not in 讀過:
                文 = 讀檔(檔)
                讀過[檔] = None if 文 is None else 讀到(文)
            if 讀過[檔] is None:
                記(True, f'說 {檔} 會收，沒有這支檔')
            elif 種 not in 讀過[檔]:
                記(True, f'說 {檔} 會收，那支程式沒有拿這種行')
        if '還沒接' in 格:
            日 = str(格.get('哪天再看') or '')
            try:
                time.strptime(日, '%Y-%m-%d')
            except ValueError:
                記(True, f'還沒接，「哪天再看」要寫成 2026-12-28 這種（現在是「{日}」）')
                continue
            記(日 < 今天, f"還沒人收：{格['還沒接']}（{格.get('主人', '沒寫主人')}，{日} 再看{('，過了' if 日 < 今天 else '')}）")
    return 出

def _讀檔(檔: str):
    p = 模 / 檔
    return p.read_text(encoding='utf-8-sig') if p.is_file() else None

def _登記() -> dict:
    return json.loads((模 / '部件登記.json').read_text(encoding='utf-8'))

def 要擋() -> list:
    return [f'誰收：「{種}」{話}' for 擋, 種, _, 話 in 查(_登記(), _讀檔, time.strftime('%Y-%m-%d')) if 擋]

def 白開(登記: dict, 開著) -> list:
    收 = 登記.get('收件', {})
    return [(名, p['寫']) for 名, p in 登記['部件'].items() if 名 in 開著 and p.get('寫') and (not any(('誰收' in 收.get(種, {}) for 種 in p['寫'])))]

def _自測() -> int:
    帳 = '_會 = {"比較": 1}\n_不用管 = ("清",)\ndef f(桌):\n    說 = "價"\n    return 桌.取("比底")\n'
    檔們 = {帳檔: 帳}
    基 = {'部件': {'比較': {'寫': ['比較', '比底', '清']}, '群': {'寫': ['整']}}, '收件': {'比較': {'誰收': [帳檔]}, '比底': {'誰收': [帳檔]}, '清': {'只給人看': 'x'}, '整': {'還沒接': 'y', '哪天再看': '2026-12-28'}}}
    擋們 = lambda 登, 日='2026-12-25': [(種, 話) for 擋, 種, _, 話 in 查(登, 檔們.get, 日) if 擋]
    改 = lambda 種, 格: {**基, '收件': {k: v for k, v in {**基['收件'], 種: 格}.items() if v is not None}}
    題們 = [('都寫好了，不擋', 擋們(基) == []), ('拿掉比較的收件人要擋', [x[0] for x in 擋們(改('比較', None))] == ['比較']), ('說有人收、程式沒拿要擋', [x[0] for x in 擋們(改('整', {'誰收': [帳檔]}))] == ['整']), ('只是程式裡有那個字不算收', [x[0] for x in 擋們({**基, '部件': {**基['部件'], '價錢': {'寫': ['價']}}, '收件': {**基['收件'], '價': {'誰收': [帳檔]}}})] == ['價']), ('過期要擋', [x[0] for x in 擋們(基, '2026-12-29')] == ['整']), ('_不用管 沒交代要擋', [x[0] for x in 擋們({**改('清', None), '部件': {'比較': {'寫': ['比較', '比底']}, '群': {'寫': ['整']}}})] == ['清']), ('開著沒人收', 白開(基, {'比較', '群'}) == [('群', ['整'])])]
    敗 = [n for n, 好 in 題們 if not 好]
    print('誰收 自測：', len(題們), '條，敗', len(敗), *敗)
    return len(敗)
if __name__ == '__main__':
    if '--自測' in sys.argv:
        sys.exit(1 if _自測() else 0)
    果 = 查(_登記(), _讀檔, time.strftime('%Y-%m-%d'))
    for 擋, 種, 誰寫, 話 in sorted(果, key=lambda x: not x[0]):
        print('擋\u3000' if 擋 else '提醒', 種, f"（{'、'.join(誰寫) or '沒有零件寫'}）", 話)
    登 = _登記()
    print('—— 寫的行一種都沒人收的零件：', '、'.join((n for n, _ in 白開(登, set(登['部件'])))) or '沒有')
    print('擋', sum((x[0] for x in 果)), '提醒', sum((not x[0] for x in 果)))
    sys.exit(1 if any((x[0] for x in 果)) else 0)
