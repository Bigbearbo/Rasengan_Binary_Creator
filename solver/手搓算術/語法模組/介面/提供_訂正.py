# -*- coding: utf-8 -*-
import json, os, re, time
帳檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '訂正帳.jsonl')

def 全部():
    if not os.path.exists(帳檔):
        return []
    out = []
    for l in open(帳檔, encoding='utf-8'):
        try:
            out.append(json.loads(l))
        except ValueError:
            pass
    return out

class _鎖:

    def __enter__(self):
        self.p = 帳檔 + '.lock'
        for _ in range(300):
            try:
                os.close(os.open(self.p, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
                return self
            except FileExistsError:
                try:
                    if time.time() - os.path.getmtime(self.p) > 120:
                        os.remove(self.p)
                        continue
                except OSError:
                    pass
                time.sleep(0.1)
        raise TimeoutError('訂正帳鎖等不到')

    def __exit__(self, *a):
        try:
            os.remove(self.p)
        except OSError:
            pass

def 寫回(們):
    with open(帳檔, 'w', encoding='utf-8', newline='\n') as f:
        for r in 們:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

def 改一條(號, 改):
    with _鎖():
        們 = 全部()
        for r in 們:
            if r['號'] == 號:
                改(r)
        寫回(們)
        return next((r for r in 們 if r['號'] == 號), None)

def 交(輸入):
    try:
        樣, 改 = (str(輸入['樣式']), str(輸入['改成']))
        rx = re.compile(樣, re.I)
    except (KeyError, re.error) as e:
        return {'收': False, '因': f'樣式不合法：{e}'}
    例 = 輸入.get('例') or []
    if 例 and (not rx.search(str(例[0]))):
        return {'收': False, '因': '例句沒被樣式抓到'}
    if len(樣) < 8:
        return {'收': False, '因': '樣式太短（要片語級，不收單字）'}
    with _鎖():
        們 = 全部()
        if any((r['樣式'] == 樣 and r['改成'] == 改 for r in 們)):
            return {'收': False, '因': '已經有一樣的'}
        號 = f'訂-{len(們) + 1:04d}'
        新 = {'號': 號, '線': str(輸入.get('線', '?')), '樣式': 樣, '改成': 改, '例': 例, '依據': str(輸入.get('依據', '')), '狀態': '候選', '驗': None, '交': time.strftime('%Y-%m-%d %H:%M')}
        try:
            __import__('鎖追加_入口').追加(帳檔, json.dumps(新, ensure_ascii=False))
        except ImportError:
            with open(帳檔, 'a', encoding='utf-8', newline='\n') as f:
                f.write(json.dumps(新, ensure_ascii=False) + '\n')
    return {'收': True, '號': 號}

def 套(題, 狀態=('驗過',), 只=None):
    用 = []
    for r in 全部():
        if r.get('狀態') not in 狀態 or (只 and r['號'] not in 只):
            continue
        try:
            新 = re.sub(r['樣式'], r['改成'], 題, flags=re.I)
        except re.error:
            continue
        if 新 != 題:
            題 = 新
            用.append(r['號'])
    return [題, 用]
