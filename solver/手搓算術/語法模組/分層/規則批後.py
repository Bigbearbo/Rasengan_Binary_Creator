# -*- coding: utf-8 -*-
import json
from pathlib import Path
import re
import 等價檢查 as 對拍
import 規則驗收 as 驗
模式標記 = re.compile('規則對拍\\s+(搬表|補答)')
分尺 = ('開發半', '外池')
通過狀態 = {'樣本一致', '指定補答一致'}

def 登記要求(rows, commits):
    pending = {}
    for row in rows:
        version = row['commit']
        if not row['已批'] and any((c.startswith(version) or version.startswith(c) for c in commits)):
            modes = 模式標記.findall(' '.join((row[k] for k in ('開關', '吃吐', '結果'))))
            if modes:
                pending.setdefault(version, set()).update(modes)
    return {version: sorted(modes) for version, modes in pending.items()}

def _讀(目錄, 檔名):
    if not isinstance(檔名, str) or not re.fullmatch('[A-Za-z0-9_.-]+(?:\\.判分)?\\.json', 檔名):
        raise ValueError('憑據須是計畫目錄內的 JSON 檔名')
    path = (目錄 / 檔名).resolve()
    if path.parent != 目錄.resolve():
        raise ValueError('憑據指向計畫目錄之外')
    return 對拍.read_json(path)

def 固定待批(rows, 新版, 目錄, 祖先):
    out = {}
    for 版, 模式 in 登記要求(rows, [r['commit'] for r in rows]).items():
        try:
            計畫 = _讀(目錄, f'{版}.json')
        except (OSError, ValueError):
            continue
        if isinstance(計畫, dict) and '固定兩臂' in 計畫 and 祖先(版, 新版):
            out[版] = 模式
    return out

def _同版(快照, 版):
    actual = 快照['版']
    if any((not isinstance(s, str) or not re.fullmatch('[a-f0-9]{8,40}', s) for s in (actual, 版))):
        return False
    return actual.startswith(版) or 版.startswith(actual)

def 驗一份(版, 模式們, 舊, 新, 新版, 目錄, *, 祖先=None):
    if len(模式們) != 1:
        raise ValueError('同一提交有兩種規則對拍模式')
    模式 = 模式們[0]
    計畫 = _讀(目錄, f'{版}.json')
    if 計畫['格式'] != '批後規則對拍-v1' or 計畫['模式'] != 模式 or 計畫['尺'] not in 分尺:
        raise ValueError('計畫模式不同或未指定可逐題的量尺')
    固定 = 計畫.get('固定兩臂')
    if 固定 is not None:
        舊版, 比對新版 = (固定[k] for k in ('舊版', '新版'))
        if 模式 != '搬表' or 計畫.get('同次匯出') is not True or any((not isinstance(c, str) or not re.fullmatch('[a-f0-9]{40}', c) for c in (舊版, 比對新版))) or (舊版 == 比對新版) or (not 比對新版.startswith(版)) or (祖先 is None) or (not 祖先(舊版, 比對新版)) or (not 祖先(比對新版, 新版)):
            raise ValueError('固定兩臂須為已進當批的搬表提交及其前版')
        舊判, 新 = (_讀(目錄, Path(計畫[k]).stem + '.判分.json') for k in ('舊', '新'))
        if (舊判['版'], 新['版']) != (舊版, 比對新版):
            raise ValueError('固定兩臂的判分提交不符')
        舊, 新版 = ({'版': 舊版, '快照': 舊判}, 比對新版)
    if 舊 is None:
        raise ValueError('沒有上一個引擎基準')
    左, 右 = (_讀(目錄, 計畫[k]) for k in ('舊', '新'))
    if not _同版(左, 舊['版']) or not _同版(右, 新版) or (not _同版(新, 新版)):
        raise ValueError('逐題快照版本不是當批引擎兩臂')
    舊判 = 舊['快照']
    if 舊判.get('未補驗') or 新.get('未補驗') or (not 舊判.get('資料指紋')) or (舊判['資料指紋'] != 新.get('資料指紋')) or (新['資料指紋'] != 計畫['資料指紋']):
        raise ValueError('當批兩臂尚未量完或沒有同一資料指紋')
    對拍.digest(新['資料指紋']['凍結SHA256'], '凍結資料指紋')
    if 計畫['口徑'] != 左['口徑'] or 計畫['口徑'] != 右['口徑']:
        raise ValueError('逐題快照口徑與計畫不符')
    要同次 = 計畫.get('同次匯出', False)
    if not isinstance(要同次, bool):
        raise ValueError('計畫同次匯出須為布林值')
    同次 = 要同次 or any(('引擎快照' in x for x in (左, 右))) or any(('規則觀察' in x for x in (舊判, 新)))
    for observations, grades in ((左, 舊判), (右, 新)):
        尺列 = grades[計畫['尺']]
        ids = 對拍.判分規則題序(尺列)
        題 = observations['題']
        完整 = list(題) == ids if '規則分組' in 尺列 else set(題) == set(ids)
        if not 完整:
            raise ValueError('逐題快照需完整涵蓋指定的可逐題量尺')
        if 同次:
            if observations.get('引擎快照') != {'尺': 計畫['尺'], '判分SHA256': 對拍.文件指紋(grades)} or grades.get('規則觀察') != {'尺': 計畫['尺'], '逐題SHA256': 對拍.文件指紋(observations['題'])}:
                raise ValueError('逐題觀察與當批判分憑據不符')
    有族, 有期望 = ('族對照' in 計畫, '期望' in 計畫)
    if 模式 == '搬表' and 有期望 or (模式 == '補答' and (有族 or not 有期望)):
        raise ValueError('計畫憑據與模式不相符')
    補件 = {k: _讀(目錄, 計畫[k]) for k in ('族對照', '期望', '影子選題') if k in 計畫}
    return 驗.驗(模式, 左, 右, **補件)

def 批後(要求, 舊, 新, 新版, 批, 計畫夾, 卡夾, *, 祖先=None):
    reports, cards = ([], [])
    for 版, 模式 in sorted(要求.items()):
        try:
            result = 驗一份(版, 模式, 舊, 新, 新版, 計畫夾, 祖先=祖先)
        except (ValueError, TypeError, KeyError, AttributeError, OSError, ZeroDivisionError) as exc:
            result = {'狀態': '不可比', '原因': str(exc)}
        reports.append({'提交': 版, '模式': 模式, **{k: result[k] for k in ('狀態', '原因', '題數', '影子選題') if k in result}})
        if result['狀態'] not in 通過狀態:
            cards.append({'提交': 版, '模式': 模式, **result})
    summary = {'結果': reports, '待審': [r['提交'] for r in cards]}
    if cards:
        dst = Path(卡夾) / f'批{批}.規則對拍.jsonl'
        payload = ''.join((json.dumps(row, ensure_ascii=False, sort_keys=True) + '\n' for row in cards)).encode()
        try:
            dst.parent.mkdir(parents=True, exist_ok=True)
            if dst.exists():
                if dst.read_bytes() != payload:
                    raise ValueError('同批已有不同規則對拍退回卡')
            else:
                with dst.open('xb') as stream:
                    stream.write(payload)
            summary['退回卡'] = str(dst)
        except (OSError, ValueError) as exc:
            summary['寫卡錯誤'] = str(exc)
    return summary
