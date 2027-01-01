# -*- coding: utf-8 -*-
import inspect
import os
import subprocess
import sys
from pathlib import Path
根 = Path(__file__).resolve().parent.parent
os.chdir(根)
sys.path.insert(0, str(根))
os.environ.setdefault('詞類帳寫', '0')
import 描述入口
import 接基本行
import 螺旋語 as 語
from 概念 import 算機率
函式 = [('行', '語.行("數", "3", "3", "10", "東西1", "幾個", "認數")', '組一行；格數不對就報錯'), ('取欄', '語.取欄(行們, "數")', '拿某一種行，變成 [{欄: 值}]。最常用'), ('拆', '語.拆(一行)', '一行 → (種, {欄: 值})'), ('改', '語.改(一行, 值="5")', '只改幾格，其他照舊'), ('取', '語.取(行們, "文")', '拿某一種行的內容，不分欄'), ('幾倍', '語.幾倍(d)', '20% 那種帶乘號的數，要乘多少')]
基本用 = ['詞', '數', '動', '角', '旁', '用處', '修', '代']
例句 = [('Tom has 5 pens.', 'How many pens does Tom have?'), ('Tom gives 3 pens to Ann.', 'How many pens does Ann have?'), ('Each box holds 6 cups. There are 4 boxes.', 'How many cups are there?'), ('Tom has 3 more pens than Ann. Ann has 4 pens.', 'How many pens does Tom have?'), ('Tom reads 30 pages.', 'How many pages does Tom read?'), ('5 boys and 4 girls played chess.', 'How many children played chess?'), ('A coat costs 120 dollars. It is on sale for 25% off.', 'How much does a customer pay?'), ('Tom has 20 dishes to wash. He washes 8 dishes.', 'How many dishes does he have left to wash?')]

def _交接段() -> list:
    行 = 描述入口.讀者自己('Anna works for 5 hours. Anna earns $30. How much does Anna earn per hour?')
    例 = [x for x in 行['行們'] if x.startswith(('(做量 ', '(移轉 ', '(做率 ', '衍生｜'))]
    直 = 語.版本表()['交接']['直取欄']
    return ['## 5 之二. 從別的行推出一行（整理層的零件，交接 v1）', '讀句子的零件只寫句子說的。要把幾行合起來才知道的（做了 5 小時、拿到 30 元 → 一小時 6 元），寫在 `整理_X.py`，不寫在讀句子的零件裡。', '- 檔案開頭寫 `交接版 = 1`，登記在 `整理.py` 的 `新增支們()`；回答問句問哪一格的登記在 `整理_問.py` 的 `支們()`', '- `補(行們, 回=None)` 收全部的行，只交新的行；看不到題目原文和問句', '- 每一行新事實配一行 `源`、一行 `衍生｜新號｜憑哪幾號｜規則｜誰寫的`；沒寫就整包不收，會留一行 `丟｜…｜原因`', '- 不准改、不准刪別人的行。要換成另一種寫法：舊的留著，多寫一行 `展開｜原號｜新號們｜規則｜誰寫的`', '- 要查知識去共用的表（`常識/`、`知識庫/`），不寫在自己的程式裡', '- `讀(問的, 行們, 回=None)` 只指出問的是哪一行的哪一格：`問格｜事實號｜欄｜誰寫的`，不交數字；現在能指的：' + '、'.join((f"`{k}` 的 {'、'.join(v)}" for k, v in 直.items())), '', '真的跑出來的（`整理_工錢.py`）：', '```', *例, '```', '']

def 頁() -> str:
    版 = subprocess.run(['git', 'log', '-1', '--format=%h %ad', '--date=format:%m-%d %H:%M'], capture_output=True, text=True, encoding='utf-8').stdout.strip()
    欄 = 語.格式()['欄']
    出 = [f'# 零件協議一頁（底 {版}，程式自動產生，別手改）', '', '先看這頁就能動手。看不夠再去 `白板/派工單/` 翻細的。', '', '## 1. 先問自己：要不要寫零件', '- 只是一種**說法**沒讀懂 → 不寫零件，教讀者（`概念/行成事實.py`、換說法表）。大多數是這種', '- 真的多一種**算法**（機率、排法）→ 才寫零件，照第 2 節', '- 不收：讀整題的、看別句決定要不要讀的、換了題目自己算完的', '', '## 2. 零件只有兩個函式', '| 函式 | 收什麼 | 交什麼 |', '|---|---|---|', '| `讀(句, 底)` | 一句，和這句的基本行 | 這句說的事，寫成行；不歸它就交 `[]`；看不準交 `不懂` |', '| `補(行們, 回條們=())` | 指揮給的那幾種行 | `補好` 一行、還缺什麼的 `字條`、或 `不懂` |', '', '拿不到整題，也拿不到解題器。範本是真的在跑的 `概念/算機率.py`：', '```python', *inspect.getsource(算機率.讀).rstrip().split('\n'), '```', '登記在 `概念/部件登記.json`，照「機率」那一筆抄。', '', '## 3. 能用的函式（`import 螺旋語 as 語`），只有這些', '| 寫法 | 做什麼 |', '|---|---|', *(f'| `{例}` | {說} |' for 名, 例, 說 in 函式 if hasattr(語, 名)), '', '**沒有** `語.造行`、`語.拆行`、`語.是哪種`。欄名也要照下面的表，寫錯不會有人提醒你。', '', '## 4. 你會收到的基本行（真的讀者讀的）', f'`Tom gives 3 red pens to Ann.` 讀成：', '```', *(x for x in 接基本行.基本行('Tom gives 3 red pens to Ann.') if 語.拆(x)[0] in 基本用), '```', '| 行 | 欄（照順序） |', '|---|---|', *(f"| `{k}` | {'、'.join(欄[k])} |" for k in 基本用 if k in 欄), '', '## 5. 寫進事實表的樣子（真的讀者讀的）', '把這句的意思填對就好，不用管後面算不算得出來。先看底下有沒有同一個意思的；沒有就加一種，不要塞進意思不同的行，也不要把題目換個說法繞過去（）。加之前先在 `白板/派工單/事實種類_要加和要合的_1231.md` 登記一列，同意思的只收一種。`x`＝問的那個數，`空1`＝這句沒寫、等指揮補，`外`＝題目沒說的別人。每一行另外要附一行 `源`（從哪句哪個字讀來的），用 `概念/行成事實.py` 的 `寫.筆.寫(…)` 會自動附', '| 句子 | 事實 | 答 |', '|---|---|---|']
    for 身, 問 in 例句:
        r = 描述入口.讀者自己(f'{身} {問}')
        出.append(f"| {身} **{問}** | {'<br>'.join(('`' + x + '`' for x in [*r['行們'], *r['問行們']] if x.startswith('(') and (not x.startswith('(源'))))} | {(r['答'] if r['判'] == '答' else '不會：' + str(r['因'])[:40])} |")
    事 = [(k, d) for k, d in 語.版本表()['詞'].items() if d.get('參')]
    出 += ['', f'全部 {len(事)} 種事實和它的格子：' + '；'.join((f"`{k}`（{'、'.join(d['參'])}）" for k, d in 事)), '', *_交接段(), '## 6. 交件前跑這三個，少一個就不算交件', '| 指令（在 語法模組 資料夾） | 要看到 |', '|---|---|', '| `python 工具/叫了沒有的.py 你改的檔…` | `叫了沒有的 0 處` |', '| `python 工具/讀者跑檔.py 你的題.txt`（一行一題：`答案\\|題目`） | 真的讀者幾題對。**自己捏行來測的不算** |', '| `python 工具/守設計.py 看 <你的語法模組> --比 <底的語法模組>` | 沒有新的「擋」 |', '', '題目要換 5 個沒見過的動詞、加 3 句長得像但意思不同的。報告第一行寫：`讀者跑公開 200 句 幾→幾`。', '', '## 7. 找東西', '- 有沒有人寫過：`python 工具/查模組.py "drove out"`', '- 現在的底、誰在做什麼：`白板/現在狀態.md`', '- 分工：`白板/派工單/真題只差一句_分工_1227.md`', '- 還是找不到就在群組 @終端機 Claude 問，別猜']
    return '\n'.join(出) + '\n'
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    文 = 頁()
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(文, encoding='utf-8', newline='\n')
        print(f'寫好 {sys.argv[1]}，{len(文)} 字')
    else:
        print(文)
