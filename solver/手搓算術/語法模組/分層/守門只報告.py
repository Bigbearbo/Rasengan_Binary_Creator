# -*- coding: utf-8 -*-
import sys as _sys
只報名單 = {}
螺旋宣告 = [{'名': '守門只報告', '檔': '分層\\守門只報告.py', '階': None, '吃': ['外層守門觸發（名、答案值、拒因）'], '禁': ['不改答案值、不讀參考算法'], '寫': ['答案 dict 的 守門報告 欄（list of {守門, 因, 值}）', '守門帳（守門記帳.記）'], '來源洞': ['：守門員負責報告就行；守門全關量測 12 題對→錯是積木順位不是守門'], '開關': ['--不要守門只報告', '--不要守門只報告_問差', '--不要守門只報告_問單位', '--不要守門只報告_上限', '--不要守門只報告_主人有量', '--不要守門只報告_合計名單', '--不要守門只報告_問差所求', '--不要守門只報告_所求主人', '--不要守門只報告_時點加總', '--不要守門只報告_量綱鏈品項', '--不要守門只報告_末帳拿走', '--不要守門只報告_帳本負餘額'], '註': '名單由量測決定；拒→錯的守門不放（先修根因）'}]
所有守門 = ['問差', '問單位', '上限', '主人有量', '合計名單', '問差所求', '所求主人', '時點加總', '量綱鏈品項', '末帳拿走', '帳本負餘額']

def _矛盾():
    av = set(_sys.argv)
    全關 = '--不要守門只報告' in av
    壞 = [n for n in 所有守門 if f'--守門只報告+{n}' in av and (全關 or f'--不要守門只報告_{n}' in av)]
    return 壞

def 生效():
    return {n: '只報告' if 只報(n) else '擋' for n in 所有守門}

def 只報(名):
    if '--不要守門只報告' in _sys.argv or f'--不要守門只報告_{名}' in _sys.argv:
        return False
    if f'--守門只報告+{名}' in _sys.argv:
        return True
    return 名 in 只報名單
_錯名 = [a for a in _sys.argv if a.startswith('--守門只報告+') and a.split('+', 1)[1] not in 所有守門]
if _錯名:
    raise SystemExit('守門只報告：不認得的守門名 ' + '、'.join(_錯名) + '（可用：' + '、'.join(所有守門) + '）')
if _矛盾():
    raise SystemExit('守門只報告：旗標矛盾（同一守門同時『+加入』與『不要』／全關）：' + '、'.join(_矛盾()))
if any((a.startswith('--守門只報告+') or a.startswith('--不要守門只報告') for a in _sys.argv)):
    print('守門只報告 生效狀態：' + '｜'.join((f'{k}={v}' for k, v in 生效().items())), flush=True)

def 放(名, 值, 因, 積木='外層'):
    帳 = _sys.modules.get('分層.守門記帳')
    if 帳 is not None:
        try:
            帳.記(名, 值, 因, 積木=積木)
        except Exception:
            pass
    if 帳 is not None and getattr(帳, '全關', False):
        return True
    return 只報(名)

def 附(r, 報):
    if not 報 or not isinstance(r, dict):
        return r
    return dict(r, 守門報告=list(r.get('守門報告') or []) + list(報))

def 一筆(名, 值, 因):
    return {'守門': 名, '因': str(因)[:160], '值': None if 值 is None else str(值)}
