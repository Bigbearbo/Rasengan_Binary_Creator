# -*- coding: utf-8 -*-
import json, sys, time
from collections import Counter, defaultdict
from pathlib import Path
檔 = Path(__file__).with_name('卡標記.jsonl')
標記表 = {'讀對': '卡讀法正確（程式算不算得出另記）', '卡錯': '卡讀錯了（寫錯關係、漏句、數字錯）', '程式缺': '卡對、程式腦／分層缺功能而拒', '程式錯': '卡對、程式算錯', '插件錯': '積木／分層插件補答補錯', '標答可疑': '卡和程式都對、GSM8K 標答看起來有問題', '歧義': '原句兩種讀法都說得通', '壞題': '換說／產題做出的新題本身不合理', '負例': '固定拿來測守門／亂答的題', '已寫正版卡': '這題已有正版卡（寫在哪看備註）', '待查': '看過但還沒判定'}
import os
from contextlib import contextmanager
鎖檔 = 檔.with_suffix('.lock')

def _刪鎖(秒=5):
    t0 = time.time()
    while True:
        try:
            鎖檔.unlink(missing_ok=True)
            return True
        except PermissionError:
            if time.time() - t0 > 秒:
                return False
            time.sleep(0.01)

def _鎖內容():
    try:
        return json.loads(鎖檔.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None

@contextmanager
def 鎖(等=60, 用=10, 誰=''):
    t0 = time.time()
    while True:
        try:
            fd = os.open(鎖檔, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            now = time.time()
            os.write(fd, json.dumps({'誰': 誰, 'pid': os.getpid(), '開始': now, '到期': now + 用, '到期時間': time.strftime('%H:%M:%S', time.localtime(now + 用))}, ensure_ascii=False).encode('utf-8'))
            os.close(fd)
            break
        except (FileExistsError, PermissionError):
            c = _鎖內容()
            try:
                過期 = c is not None and time.time() > float(c.get('到期', 0)) or (c is None and time.time() - 鎖檔.stat().st_mtime > 用 + 5)
            except OSError:
                過期 = False
            if 過期:
                print(f'提醒：卡標記鎖已過聲明的到期時間，清掉接手（原本：{c}）', file=sys.stderr)
                _刪鎖()
                continue
            if time.time() - t0 > 等:
                raise SystemExit(f'卡標記被鎖住超過 {等} 秒，拿著的是：{c}（鎖檔 {鎖檔}）')
            time.sleep(0.05)
    try:
        yield
    finally:
        花 = time.time() - t0
        if not _刪鎖():
            print('提醒：放鎖時刪不掉鎖檔（有人一直開著），等它過聲明的到期時間後會被接手', file=sys.stderr)
        if 花 > 用:
            print(f'提醒：這次拿鎖用了 {花:.1f} 秒，超過聲明的 {用} 秒（下次 用= 報大一點）', file=sys.stderr)

def 讀():
    if not 檔.exists():
        return []
    out, 壞 = ([], 0)
    for l in 檔.read_text(encoding='utf-8').splitlines():
        if not l.strip():
            continue
        try:
            out.append(json.loads(l))
        except ValueError:
            壞 += 1
    if 壞:
        print(f'提醒：卡標記.jsonl 有 {壞} 行讀不了（碎行），略過', file=sys.stderr)
    return out

def 標(題, 標記, 備註='', 卡='', 身分=None, **欄):
    if not 身分:
        raise SystemExit('要給 --身分（誰標的）')
    if 標記 not in 標記表:
        print(f"提醒：「{標記}」不在標記表，照記。表：{'、'.join(標記表)}")
    r = {'題號': 題, '標記': 標記, '備註': 備註, '卡': 卡, '身分': 身分, '時間': time.strftime('%Y-%m-%d %H:%M')}
    r.update({k: v for k, v in 欄.items() if v})
    行 = (json.dumps(r, ensure_ascii=False) + '\n').encode('utf-8')
    with 鎖():
        with 檔.open('ab') as f:
            f.write(行)
    return r

def 標多(筆們, 身分):
    行 = b''.join(((json.dumps({'題號': t, '標記': m, '備註': b, '卡': k, '身分': 身分, '時間': time.strftime('%Y-%m-%d %H:%M')}, ensure_ascii=False) + '\n').encode('utf-8') for t, m, b, k in 筆們))
    with 鎖():
        with 檔.open('ab') as f:
            f.write(行)
    return len(筆們)

def 查(題):
    return [r for r in 讀() if r['題號'] == 題]

def 列(標記=None):
    rs = 讀()
    if 標記:
        return sorted({r['題號'] for r in rs if r['標記'] == 標記})
    by = defaultdict(set)
    for r in rs:
        by[r['標記']].add(r['題號'])
    return {k: len(v) for k, v in sorted(by.items(), key=lambda kv: -len(kv[1]))}
if __name__ == '__main__':
    a = sys.argv[1:]

    def opt(n):
        if n in a:
            i = a.index(n)
            v = a[i + 1]
            del a[i:i + 2]
            return v
        return ''
    卡, 身分 = (opt('--卡'), opt('--身分'))
    欄 = {k: opt('--' + k) for k in ('拒因大類', '拒因', '未讀理由', '用什麼判')}
    if not a:
        print(__doc__)
        sys.exit()
    cmd = a[0]
    if cmd == '標':
        print(標(a[1], a[2], a[3] if len(a) > 3 else '', 卡, 身分, **欄))
    elif cmd == '查':
        for r in 查(a[1]):
            print(r)
    elif cmd == '列':
        print(列(a[1] if len(a) > 1 else None))
