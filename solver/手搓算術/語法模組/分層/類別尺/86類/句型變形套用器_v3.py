# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path
from typing import Any
_過去分詞表: dict[str, str] = {'put': 'put', 'placed': 'placed', 'packed': 'packed', 'stored': 'stored', 'kept': 'kept', 'arranged': 'arranged', 'distributed': 'distributed', 'bought': 'bought', 'sold': 'sold', 'made': 'made', 'baked': 'baked', 'painted': 'painted', 'collected': 'collected', 'picked': 'picked', 'found': 'found', 'added': 'added', 'removed': 'removed', 'donated': 'donated', 'shared': 'shared', 'ate': 'eaten', 'carried': 'carried', 'loaded': 'loaded', 'gathered': 'gathered', 'earned': 'earned', 'spent': 'spent', 'read': 'read', 'wrote': 'written'}
_主格轉受格: dict[str, str] = {'He': 'him', 'She': 'her', 'They': 'them', 'We': 'us', 'I': 'me', 'It': 'it', 'he': 'him', 'she': 'her', 'they': 'them', 'we': 'us', 'it': 'it'}
_非施事者句首詞: set[str] = {'There', 'Each', 'Every', 'Some', 'After', 'Before', 'Then', 'Later', 'Today', 'Yesterday', 'Tomorrow', 'Inside', 'Outside', 'Here', 'Both', 'All', 'Many', 'One', 'Two', 'Three', 'Four', 'Five', 'Now', 'Soon', 'Still', 'Next', 'Finally', 'First', 'Second', 'Third', 'Altogether', 'If', 'When', 'While', 'Because', 'Since', 'Although', 'Though'}
_DISCOURSE_OR_DET: set[str] = {'The', 'A', 'An', 'There', 'Each', 'Every', 'All', 'Some', 'Many', 'Both', 'One', 'Two', 'Three', 'Four', 'Five', 'After', 'Before', 'Then', 'Now', 'Later', 'Soon', 'Still', 'Next', 'Finally', 'Yesterday', 'Today', 'Tomorrow', 'Inside', 'Outside', 'First', 'Altogether'}
_RE_NUMS = re.compile('\\d+(?:\\.\\d+)?')
_RE_PREP_SUBJ_PRON = re.compile('\\b(by|to|from|with|for)\\s+(He|She|They|We|I|It)\\b')
_RE_BAD_NON_AGENT = re.compile('\\b(?:by|to|from|with)\\s+(?:' + '|'.join(sorted(_非施事者句首詞)) + ')\\b')

def _正規化代名詞受格(文: str) -> str:
    return _RE_PREP_SUBJ_PRON.sub(lambda m: f'{m.group(1)} {_主格轉受格[m.group(2)]}', 文)

class 通用句型變形套用器:

    def __init__(self, 樣板庫路徑: Path) -> None:
        self.樣板們: list[dict[str, Any]] = []
        for line in Path(樣板庫路徑).read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            r['_re'] = re.compile(r['正則'])
            self.樣板們.append(r)

    def _套用單規則(self, 題目: str, t: dict[str, Any], 原數: list[str]) -> tuple[dict[str, Any], tuple[int, int]] | None:
        m = t['_re'].search(題目)
        if not m:
            return None
        gd = m.groupdict()
        if 'subj' in gd and gd['subj'] in _非施事者句首詞:
            return None
        if 'a' in gd and gd['a'] in _非施事者句首詞 and (t['id'] == 'T86_passive_gives_some'):
            return None
        if 'verb' in gd and gd['verb']:
            gd['verb_pp'] = _過去分詞表.get(gd['verb'], gd['verb'])
        if 'cont' in gd and gd['cont']:
            gd['cont_low'] = gd['cont'][:1].lower() + gd['cont'][1:]
        if 'loc' in gd and gd['loc']:
            gd['loc_cap'] = gd['loc'][:1].upper() + gd['loc'][1:]
        if 'obj' in gd and gd['obj']:
            gd['obj_cap'] = gd['obj'][:1].upper() + gd['obj'][1:]
        if 'prep' in gd and gd['prep']:
            gd['prep_low'] = gd['prep'].lower()
        if 'det' in gd and gd['det']:
            gd['det_low'] = gd['det'].lower()
        if 'pro' in gd and gd['pro']:
            gd['pro_cap'] = gd['pro'][:1].upper() + gd['pro'][1:]
        if 'time' in gd and gd['time']:
            gd['time_cap'] = gd['time'][:1].upper() + gd['time'][1:]
        if 'subj' in gd and gd['subj']:
            gd['subj_obj'] = _主格轉受格.get(gd['subj'], gd['subj'])
        if 'head' in gd and gd['head']:
            _fw = gd['head'].split()[0]
            if _fw in _DISCOURSE_OR_DET:
                gd['head_low'] = gd['head'][:1].lower() + gd['head'][1:]
            else:
                gd['head_low'] = gd['head']
        try:
            新片段 = t['替換'].format(**gd)
        except KeyError:
            return None
        新片段 = _正規化代名詞受格(新片段)
        if _RE_BAD_NON_AGENT.search(新片段):
            return None
        新題 = 題目[:m.start()] + 新片段 + 題目[m.end():]
        if '{' in 新題 or '}' in 新題 or 新題 == 題目:
            return None
        if sorted(_RE_NUMS.findall(新題)) != 原數:
            return None
        return ({'變形ID': t['id'], '變形類型': t['類型'], '變形階': t['階'], '變形後題目': 新題}, (m.start(), m.end()))

    def 套用單題(self, 題目: str, 排除類型: set[str] | None=None) -> list[dict[str, Any]]:
        變體們: list[dict[str, Any]] = []
        原數 = sorted(_RE_NUMS.findall(題目))
        for t in self.樣板們:
            if 排除類型 and t['類型'] in 排除類型:
                continue
            res = self._套用單規則(題目, t, 原數)
            if res is not None:
                變體們.append(res[0])
        return 變體們

    def 展開複合變體(self, 題目: str, 排除類型: set[str] | None=None, 最多筆數: int=3) -> list[dict[str, Any]]:
        原數 = sorted(_RE_NUMS.findall(題目))
        題幹命中: list[tuple[dict[str, Any], dict[str, Any], tuple[int, int]]] = []
        問句規則: list[dict[str, Any]] = []
        for t in self.樣板們:
            if 排除類型 and t['類型'] in 排除類型:
                continue
            if t['類型'] == '問句殼':
                問句規則.append(t)
                continue
            res = self._套用單規則(題目, t, 原數)
            if res is not None:
                題幹命中.append((t, res[0], res[1]))
        複合們: list[dict[str, Any]] = []
        seen_text: set[str] = set()
        for t_body, v_body, _span in 題幹命中:
            mid_text = v_body['變形後題目']
            for t_q in 問句規則:
                res_q = self._套用單規則(mid_text, t_q, 原數)
                if res_q is None:
                    continue
                final_text = res_q[0]['變形後題目']
                if final_text in seen_text:
                    continue
                seen_text.add(final_text)
                複合們.append({'變形ID': f"{t_body['id']}+{t_q['id']}", '變形類型': f"{t_body['類型']}+問句殼", '變形階': 'S2', '變形後題目': final_text})
                if len(複合們) >= 最多筆數:
                    return 複合們
        return 複合們

    def 批量展開題組(self, 題組: list[dict[str, Any]], 排除類型: set[str] | None=None, 含複合: bool=False, 每題最多複合: int=2) -> list[dict[str, Any]]:
        產出: list[dict[str, Any]] = []
        for q in 題組:
            原題 = str(q.get('題目') or q.get('題') or '')
            if not 原題:
                continue
            for v in self.套用單題(原題, 排除類型=排除類型):
                產出.append({**q, '原題目': 原題, '題目': v['變形後題目'], '題': v['變形後題目'], '變形ID': v['變形ID'], '變形類型': v['變形類型'], '變形階': v['變形階']})
            if 含複合:
                for v in self.展開複合變體(原題, 排除類型=排除類型, 最多筆數=每題最多複合):
                    產出.append({**q, '原題目': 原題, '題目': v['變形後題目'], '題': v['變形後題目'], '變形ID': v['變形ID'], '變形類型': v['變形類型'], '變形階': v['變形階']})
        return 產出

def main(argv: list[str] | None=None) -> int:
    ap = argparse.ArgumentParser(description='通用句型變形樣板套用器 v3（大修版）')
    ap.add_argument('--句型庫', type=Path, required=True)
    ap.add_argument('--輸入題組', type=Path, required=False)
    ap.add_argument('--含複合', action='store_true')
    args = ap.parse_args(argv)
    器 = 通用句型變形套用器(args.句型庫)
    print(f'已載入 {len(器.樣板們)} 條通用句型變形樣板')
    if args.輸入題組:
        題們 = [json.loads(l) for l in args.輸入題組.read_text(encoding='utf-8').splitlines() if l.strip()]
        展開 = 器.批量展開題組(題們, 含複合=args.含複合)
        print(f'輸入 {len(題們)} 題 → 正交展開 {len(展開)} 個變體')
    return 0
if __name__ == '__main__':
    raise SystemExit(main())
