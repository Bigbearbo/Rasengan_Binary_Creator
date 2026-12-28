# -*- coding: utf-8 -*-
import io
import json
import re
import subprocess
import sys
import tokenize
from functools import lru_cache
from pathlib import Path
根 = Path(__file__).resolve().parent.parent
太常見 = {'a', 'an', 'the', 'of', 'in', 'on', 'at', 'to', 'is', 'are', 'and', 'or', 'for', 'with', 'by', 'as', 'it', 'they', 'he', 'she', 'has', 'have', 'had', 'from', 'one', 'all', 'no', 'not', 'now', 'then', 'there'}
入口 = 'from 基本.查 import 字式, 字的用處, 用處的字；基本行的「用處」「數」「角」行'

def 攤(x) -> list:
    return [x] if isinstance(x, str) else [z for y in (x.values() if isinstance(x, dict) else x) for z in 攤(y)] if isinstance(x, (list, dict)) else []

@lru_cache(None)
def 概念們() -> dict:
    表 = json.loads((根 / '基本/登記.json').read_text(encoding='utf-8'))['用處']
    出 = {}
    for 名, 字們 in 表.items():
        字 = [w for w in 攤(字們) if re.fullmatch("[a-z][a-z' -]*", w) and w not in 太常見]
        if 字:
            出[名] = sorted(set(字), key=len, reverse=True)
    return 出

@lru_cache(None)
def _式(名: str):
    return re.compile('(?i)(?<![\\w-])(?:' + '|'.join(map(re.escape, 概念們()[名])) + ')(?![\\w-])')

@lru_cache(None)
def 字串們(檔: Path) -> tuple:
    出 = []
    try:
        for t in tokenize.generate_tokens(io.StringIO(檔.read_text(encoding='utf-8', errors='replace')).readline):
            if t.type == tokenize.STRING and (not t.string.lstrip('rRbBfFuU').startswith(('"""', "'''"))) and ('放行' not in t.line):
                出.append((t.start[0], re.sub('\\\\[bsdwB]', ' ', t.string)))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass
    return tuple(出)

@lru_cache(None)
def 叫得到的() -> tuple:
    登 = ''.join(((根 / f).read_text(encoding='utf-8') for f in ('描述入口.json', '部件登記.json') if (根 / f).exists()))
    名們 = set(re.findall('[\\w.]+(?=[:\\"])', 登))
    return tuple((p for p in sorted([*根.glob('*.py'), *(根 / '概念').glob('*.py')]) if not p.name.startswith(('測試_', '自測_')) and (p.stem in 名們 or f'概念.{p.stem}' in 名們)))

def 掃(名: str) -> dict:
    出 = {}
    for p in 叫得到的():
        if (中 := [(n, s) for n, s in 字串們(p) if _式(名).search(s)]):
            出[p.relative_to(根).as_posix()] = 中
    return 出

def 新的(底: str) -> list:
    差 = subprocess.run(['git', '-c', 'core.quotepath=off', 'diff', '-U0', '--relative', 底, '--', '*.py'], cwd=根, capture_output=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0)).stdout.decode('utf-8', 'replace')
    加, 檔, 行 = ({}, '', 0)
    for l in 差.splitlines():
        if l.startswith('+++ '):
            檔 = l[6:]
        elif (m := re.match('@@ -\\S+ \\+(\\d+)', l)):
            行 = int(m[1])
        elif l.startswith('+'):
            加.setdefault(檔, set()).add(行)
            行 += 1
    出 = []
    for 檔, 行們 in 加.items():
        p = 根 / 檔
        if p.name.startswith(('測試_', '自測_')) or 檔.startswith(('基本/', '工具/', '分層/')) or (not p.exists()):
            continue
        串 = [(n, s) for n, s in 字串們(p) if n in 行們]
        出 += [(檔, n, 名, m[0]) for 名 in 概念們() for n, s in 串 if (m := _式(名).search(s))]
    return 出

def 比夾(新根: Path, 舊根: Path) -> list:
    出 = []
    for p in sorted([*新根.glob('*.py'), *(新根 / '概念').glob('*.py')]):
        舊 = 舊根 / p.relative_to(新根)
        if p.name.startswith(('測試_', '自測_')) or (舊.exists() and 舊.read_bytes() == p.read_bytes()):
            continue
        有 = {s for _, s in 字串們(舊)} if 舊.exists() else set()
        出 += [(p.relative_to(新根).as_posix(), n, 名, m[0]) for 名 in 概念們() for n, s in 字串們(p) if s not in 有 and (m := _式(名).search(s))]
    return 出

def 印提醒(件: list) -> None:
    for 檔, n, 名, 字 in 件[:40]:
        print(f'  {檔}:{n} 自己認「{字}」；這是「{名}」，共用表已經有')
    if 件:
        print(f'【提醒，不擋】新寫的自己認 {len(件)} 處。改用 {入口}；共用的少了什麼，跟管基本讀者的人說，不要自己補一份')

def 共用讀法(詞們: list) -> list:
    出 = []
    for 名, 字 in 概念們().items():
        if any((w == 名 or (len(w) > 1 and (not w.isascii()) and (w in 名)) or w in 字 for w in 詞們)):
            出.append(f"  {名}：{'、'.join(字[-8:])}")
    return [*出, f'  用法：{入口}'] if 出 else []

def main(a: list) -> int:
    if a[:1] == ['新的']:
        件 = 新的(a[1] if len(a) > 1 else 'HEAD')
        印提醒(件)
        return 1 if 件 else 0
    if a:
        for 檔, 中 in sorted(掃(a[0]).items(), key=lambda x: -len(x[1])):
            print(f'{len(中):3} {檔}：' + '、'.join((f'{n}' for n, _ in 中[:12])))
        return 0
    表 = sorted(((len(r), sum(map(len, r.values())), 名) for 名 in 概念們() if (r := 掃(名))), reverse=True)
    print(f'新入口叫得到 {len(叫得到的())} 支。每個概念有幾支自己認：')
    for 支, 處, 名 in 表:
        print(f"{支:4} 支 {處:5} 處  {名}（{'、'.join(概念們()[名][-5:])}）")
    return 0
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main(sys.argv[1:]))
