# -*- coding: utf-8 -*-
import json
import os
import re
import subprocess
import sys
這裡 = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, 這裡)
import 螺旋宣告 as D
分層 = os.path.join(這裡, '分層')
旗標 = re.compile('["\'](--不要[^"\'\\s]+)["\']\\s*(?:not\\s+)?in\\b')
_非積木標記 = re.compile('^\\s*(?:#|r?[\\"\']{3})?\\s*非積木：', re.M)

def _非積木():
    try:
        return json.load(open(os.path.join(這裡, '宣告檢查_非積木.json'), encoding='utf-8'))
    except (OSError, ValueError):
        return {}
補法 = '補法（作者自己寫，不必找 L）：在 分層\\{檔} 模組層加 `螺旋宣告 = {{"名": …, "階": …, "吃": […], "禁": […], "寫": ["交卷"], "來源洞": ["train-N"], "開關": "--…", "前綴": …}}`（只寫字面值；多塊用 list），或寫一個 語法模組\\宣告\\<名>.json（同欄位，dict 或 list），跟積木檔一起提交。範例：宣告\\C八_反解一次子開關.json。'

def _git(*a):
    return subprocess.run(['git', '-C', 這裡, '-c', 'core.quotepath=false'] + list(a), capture_output=True)

def _舊版(p):
    rel = os.path.relpath(os.path.abspath(p), _頂()).replace('\\', '/')
    r = _git('show', 'HEAD:' + rel)
    return r.stdout.decode('utf-8', 'replace') if r.returncode == 0 else ''
_頂快取 = []

def _頂():
    if not _頂快取:
        _頂快取.append(_git('rev-parse', '--show-toplevel').stdout.decode('utf-8').strip())
    return _頂快取[0]

def _登記檔():
    try:
        R = json.load(open(os.path.join(分層, '積木登記表.json'), encoding='utf-8'))
    except (OSError, ValueError):
        return set()
    return {D.檔名(r.get('檔')) for r in R.get('主鏈積木', []) + R.get('殼內概念層', []) if r.get('檔')}

def 檢查(檔們, 提交檔=None, 比HEAD=True):
    try:
        產 = D.產生()
        宣告們 = 產['宣告']
    except SystemExit as e:
        return [f'螺旋宣告.py 產生失敗（{e}），先修好再提交']
    登記 = _登記檔()
    非 = _非積木()
    問題 = list(產.get('作者宣告錯誤', []))
    if 提交檔 is not None:
        查名們 = {D.檔名(p) for p in 檔們} | {os.path.basename(p) for p in 提交檔}

        def _有關(q):
            m = re.match('作者宣告 名 重複：(.+)（\\d+ 張）$', q)
            if not m:
                return True
            return any((d.get('名') == m.group(1) and (D.檔名(d.get('檔')) in 查名們 or os.path.basename(str(d.get('宣告來源', '')).split('：', 1)[-1]) in 查名們) for d in 宣告們))
        問題 = [q for q in 問題 if _有關(q)]
    資訊 = 檢查.資訊 = []
    for p in 檔們:
        if not re.search('[\\\\/]分層[\\\\/][^\\\\/]+\\.py$', os.path.abspath(p)):
            continue
        名 = os.path.basename(p)
        if 名.startswith('測試') or not os.path.exists(p):
            continue
        s = open(p, encoding='utf-8', errors='replace').read()
        if 名 in 非.get('整檔', {}) or _非積木標記.search('\n'.join(s.splitlines()[:10])):
            continue
        有答 = re.search('^def 答\\(', s, re.M)
        if 有答 or 名 in 登記:
            ds = D.檔宣告(名, 宣告們)
            if not ds:
                問題.append(f"{名}：有{('對外的 答 函式' if 有答 else '積木登記表登記')}，卻沒有螺旋宣告。" + 補法.format(檔=名))
            for d in ds:
                缺 = D.缺欄(d)
                if 缺:
                    問題.append(f"{名}：宣告「{d['名']}」缺 {'、'.join(缺)}（必填 {'、'.join(D.必填欄)}；來源洞＝為哪些洞做的，舊積木第一格寫 {D.舊註}）")
        if 比HEAD:
            新 = {f for f in set(旗標.findall(s)) - set(旗標.findall(_舊版(p))) if not ('{' in f and '}' in f)}
            for f in sorted(新):
                if f in 非.get('旗標', {}).get(名, {}):
                    continue
                if not any((f in str(d.get('開關', '')) for d in 宣告們)):
                    問題.append(f'{名}：新開關 {f} 沒寫進任何螺旋宣告的 開關 欄（舊檔裡長了新積木也要宣告）。' + 補法.format(檔=名))
    if 提交檔 is not None and 問題 == [] and any((re.search('[\\\\/]分層[\\\\/]', os.path.abspath(p)) for p in 檔們)):
        mine = {os.path.normcase(os.path.abspath(p)) for p in 提交檔}
        宣檔們 = [os.path.join(這裡, f) for f in ('螺旋宣告.py', '螺旋宣告.json')]
        查名 = {D.檔名(p) for p in 檔們}
        for d in 宣告們:
            來 = str(d.get('宣告來源', ''))
            if 來.startswith('作者宣告：宣告') and D.檔名(d.get('檔')) in 查名:
                宣檔們.append(os.path.join(這裡, 來.split('：', 1)[1]))
        for q in dict.fromkeys(宣檔們):
            沒追 = _git('ls-files', '--error-unmatch', '--', q).returncode != 0
            if (沒追 or _git('diff', '--quiet', 'HEAD', '--', q).returncode) and os.path.normcase(os.path.abspath(q)) not in mine:
                資訊.append(f'{os.path.relpath(q, 這裡)} 有沒提交的改動、卻不在這次提交的檔裡（多半是別人工作區的改動；若是你寫的宣告請一起提交）')
    return 問題

def main(a):
    sys.stdout.reconfigure(encoding='utf-8')
    if a[:1] == ['全部']:
        檔們 = [os.path.join(分層, f) for f in sorted(os.listdir(分層)) if f.endswith('.py')]
        問 = 檢查(檔們, 比HEAD=False)
    else:
        提交檔 = None
        if '--提交檔' in a:
            i = a.index('--提交檔')
            提交檔, a = (a[i + 1:], a[:i])
        問 = 檢查(a, 提交檔)
    for q in getattr(檢查, '資訊', []):
        print('ℹ ' + q)
    for q in 問:
        print('✗ ' + q)
    print(f'宣告檢查：{len(問)} 個問題')
    return 1 if 問 else 0
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
