# -*- coding: utf-8 -*-
r"""引擎：一題一個總入口（引擎線第一任 12-03；使用者 09:10「最好是能把整個程式包在一起，叫引擎?」）。

開發方式＝接主程式接口：本檔只包裝、串接現成的各路，不重寫任何讀題／解題邏輯。
  英文讀解   語法模組\英文讀解.py 的 解()（英文樣板_A1二九 已接在裡面）     → 主答；拒答時可能帶「通報答」
  倉鼠雙算   倉鼠\詞層\讀解轉倉鼠.py 的 跑(題, 讀解結果)                       → 英文讀解有答時，同一份等式交倉鼠 VM 再算一次核對
  程式讀題   讀題整合研究\考v2_程式讀題.py 的 主線()（規則先答 → 逐句多路 → 現金守門 → 積木補答；
             它尾端的「英文讀解補答」在這條路裡關掉＝英文讀解=0，因為英文讀解已經是引擎的第一路）
  混合入口   資訊句\混合入口.py 的 入口()（W109事件、具名閱讀合計 依團隊參數；混合段的模型呼叫給空回覆＝不叫模型、不花錢）
  正版卡／方言／只問未知 這幾條吃「人寫的卡」，不是讀英文題文，不進引擎（成績表 也只拿它們當診斷）。

順序（實測決定，理由見 _順序說明）：英文讀解（倉鼠雙算核對）→ 程式讀題 → 混合入口 → 都拒才看通報欄。

介面：
  import 引擎; r = 引擎.解(題文, 開關=None)
  r = {"答": Fraction|None, "欄": "主"|"通報"|"拒", "路": 哪一路答的, "步驟": [可讀逐行], "標記": [【推測】…],
       "拒因": str, "各路": {路名: {判, 答, 通報答, 標記, 拒因}}}
  開關：list，例 ["--不要引擎程式讀題", "--不要讀解_捨去餘數", "英文讀解_十二任=0"]；
        --不要引擎<路名>（路名＝英文讀解／倉鼠雙算／程式讀題／混合入口）關掉某一路；其餘照各路原有的 --不要X／環境變數／團隊參數。
        也可以直接寫在命令列（引擎讀 sys.argv）。

命令列（在 語法模組\ 底下）：
  python -B -X utf8 引擎.py 解 "題文"                          印答案、欄、路、標記、步驟
  python -B -X utf8 引擎.py 量 --題集=開發|外池|驗收半 [--存 檔]  成績一律「總 N：答／對／錯／拒」，主答欄、通報欄分開列；驗收半只印總數
  python -B -X utf8 引擎.py 各路 --題集=開發|外池 [--路=名 [--依引擎 量存檔]] --出 檔.jsonl
        每條路各自跑（--路 只跑那一路＝「該路單獨跑」；--依引擎 只跑引擎由這一路答的題，等價驗證省時）
  python -B -X utf8 引擎.py 等價 --題集=開發|外池 --引擎 量存檔 --各路 檔1 [檔2 …]   引擎答的每題 vs 該路單獨跑，印差幾題
  python -B -X utf8 引擎.py 快照 --出 檔   （實驗小助手 引擎段用）開發／外池逐題判分＋驗收半只計數
  快照加 --增量基準 舊.json --影響清單 清單.json 進行影子增量；需鎖版，驗收半仍全跑。
  快照 --引擎覆蓋 覆蓋.json   額外保存開發及外池的函式、族與詞碼索引；驗收半不追蹤。
  快照影響 --基準 舊.json --覆蓋 覆蓋.json --出 清單.json   用鎖版差異產生詞碼影子清單。
  python -B -X utf8 引擎.py 比 舊.json 新.json                    轉移與退步；最後一行「引擎結果 {json}」；有退步 exit 1
  python -B -X utf8 引擎.py 只題 --只題=a,b --出 檔               二分用：只跑這幾題（只限開發／外池）
重量測（量／各路／快照 全量）一開始自動向記憶體排程申請（排程守門）；--不排程 只限測試。
後備總時限（12-04 X 第十一任，使用者 08:31 拒答慢路）：英文讀解拒答後，程式讀題＋混合入口 合用一個總時限（預設 5 秒），
  在另一個常駐子程序跑（時間到不砍它、讓它繼續暖身，下一題再用）；時間到＝「後備逾時」當拒答（有通報答照進通報欄）。
  秒數：環境變數 引擎後備秒 ＞ 團隊參數 後備總時限秒（預設 5）；批次指令（量／各路／等價／快照／只題／工作模式）改讀
  後備總時限秒_全量（預設 2；批次先等後備 worker 暖身完，暖身不吃時限）。0＝舊路：同程序跑、沒時限。
  快照 worker 開起來先暖身（解一題拒答題＋兩條後備路）才算 ready，暖身不吃 --逐題逾時（批37 冷啟動 61 秒逐題逾時的根因）。
"""
import collections
import contextlib
import hashlib
import json
import os
import re
import sys
import time
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
倉鼠詞層 = HERE.parent.parent / "倉鼠" / "詞層"
團隊 = HERE.parent.parent / "團隊系統"
for _p in (HERE, HERE / "英文階梯", HERE / "資訊句", HERE / "讀題整合研究", 倉鼠詞層):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
os.environ.setdefault("英文讀解", "1")     # 同 量切半／外池：英文讀解預設開（--不要英文讀解／團隊參數 英文讀解_開 照舊有效）

路名們 = ("英文讀解", "倉鼠雙算", "程式讀題", "混合入口")
主答序 = ("英文讀解", "程式讀題", "混合入口")
缺量前綴 = "【缺量："     # 12-04 X 第十二任：英文讀解拒因以此開頭＝題目缺資訊（例 英文樣板_A1四十七.缺量標記「【缺量：每包幾個】」），不交後備路
_順序說明 = """（引擎線第一任 12-03 實測，各路單獨跑）開發半 556：英文讀解 答 212／對 212／錯 0；程式讀題 答 102／對 87／錯 15；
混合入口（不叫模型）同程式讀題。兩路都答的 79 題有 15 題答案不同，15 題全是英文讀解對 → 英文讀解先答（6 種排列：英文讀解先 對 235／錯 0，
程式讀題或混合入口先 對 220／錯 15）。英文讀解拒的「通報題」裡程式讀題答了 9 題全對 → 程式讀題、混合入口排在通報欄前面。
倉鼠雙算只核對、不另出答案：開發半「讀解與倉鼠不同」20 題全是【捨去餘數】（卡不帶捨去，VM 給捨去前的商），讀解全對 → 不擋，捨去後同值算一致。"""


def _開(名):
    return f"--不要引擎{名}" not in sys.argv


@contextlib.contextmanager
def _開關(開關):
    """暫時把 開關（list）加進 sys.argv／環境變數（名=值），離開時還原（同 外池._跑 的做法）。"""
    開關 = list(開關 or ())
    環 = [x for x in 開關 if "=" in x and not x.startswith("--")]
    原環 = {k: os.environ.get(k) for k in (x.split("=", 1)[0] for x in 環)}
    原argv = list(sys.argv)
    for x in 環:
        k, v = x.split("=", 1)
        os.environ[k] = v
    sys.argv = 原argv + [x for x in 開關 if x not in 環]
    try:
        yield
    finally:
        sys.argv = 原argv
        for k, v in 原環.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


@contextlib.contextmanager
def _環(**kv):
    原 = {k: os.environ.get(k) for k in kv}
    os.environ.update({k: str(v) for k, v in kv.items()})
    try:
        yield
    finally:
        for k, v in 原.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def _分數(v):
    if v is None:
        return None
    try:
        return Fraction(str(v).replace(",", "").strip())
    except (ValueError, ZeroDivisionError):
        return None


_標記式 = re.compile(r"【([^】]+)】")


def 標記們(行們):
    """步驟裡的【…】→ 去掉細節的標記名（【捨去餘數 1】→【捨去餘數】；【推測：生字四類】照留）。依出現順序、不重複。"""
    out = []
    for x in 行們 or ():
        for m in _標記式.finditer(str(x)):
            t = "【" + m.group(1).split(" ")[0] + "】"
            if t not in out:
                out.append(t)
    return out


def _空(路, 因):
    return {"路": 路, "判": "拒", "答": None, "通報答": None, "步驟": [], "標記": [], "拒因": 因}


# ------------------------------------------------------------------ 各路（只呼叫現成的入口）
_模 = {}


def _ER():
    if "ER" not in _模:
        import 英文讀解 as ER
        _模["ER"] = ER
    return _模["ER"]


def 路_英文讀解(q):
    ER = _ER()
    if not ER.開():
        return _空("英文讀解", "英文讀解關（--不要英文讀解／團隊參數 英文讀解_開）")
    r = ER.解(q)
    ok = r.get("status") == "ok"
    通 = r.get("通報答") if not ok else None
    步 = list(r.get("過程") or [])
    if not ok and 通 is not None:
        步 = list(r.get("通報過程") or 步)
    return {"路": "英文讀解", "判": "答" if ok else "拒", "答": _分數(r.get("value")) if ok else None,
            "通報答": _分數(通), "步驟": 步, "標記": 標記們(步), "拒因": "" if ok else str(r.get("拒因", "")), "推測": bool(r.get("推測")),
            "_原": r}


def 路_倉鼠雙算(q, 讀解原=None):
    """讀解原＝英文讀解.解 的原結果（給了就不重讀）。回 判＝答（VM 值，已和讀解同值、VM＝參考）／拒（因）。"""
    if "RH" not in _模:
        import 讀解轉倉鼠 as RH
        _模["RH"] = RH
    RH = _模["RH"]
    x = RH.跑(q, 讀解原)
    ok = x.get("判") == "ANS"
    標 = list(x.get("通報") or [])
    步 = []
    if x.get("行"):
        步 = ["倉鼠卡：" + " ".join(x["行"])]
    if ok:
        步.append(f"倉鼠雙算：VM＝參考＝{x['值']}，和英文讀解同值" + ("；" + "".join(標) if 標 else ""))
    else:
        步.append(f"倉鼠雙算沒核對到：{x.get('因', '')}")
    return {"路": "倉鼠雙算", "判": "答" if ok else "拒", "答": _分數(x.get("值")) if ok else None, "通報答": None,
            "步驟": 步, "標記": 標, "拒因": "" if ok else str(x.get("因", "")), "不同": str(x.get("因", "")).startswith("讀解與倉鼠不同"),
            "鼠值": x.get("鼠值")}


def _安靜匯入(名):
    with contextlib.redirect_stdout(sys.stderr):
        return __import__(名)


def 路_程式讀題(q):
    if "K" not in _模:
        _模["K"] = _安靜匯入("考v2_程式讀題")
    K = _模["K"]
    with _環(英文讀解="0"):        # 主線 尾端的 英文讀解補答 關掉：英文讀解是引擎自己的第一路
        r = K.主線(q)
    ok = r.get("status") == "ok"
    步 = [f"程式讀題（{r.get('路由', '')}）"] + [f"  {x}" for x in (r.get("lines") or [])] + list(r.get("過程") or [])
    因 = "" if ok else "；".join(str(x) for x in (r.get("路由"), r.get("逐句多路拒因"), (r.get("守門") or "")) if x)
    return {"路": "程式讀題", "判": "答" if ok else "拒", "答": _分數(r.get("value")) if ok else None, "通報答": None,
            "步驟": 步, "標記": 標記們(步), "拒因": 因, "路由": r.get("路由")}


def _空呼叫(*_a, **_k):
    return ""


def 路_混合入口(q):
    if "H" not in _模:
        _模["H"] = _安靜匯入("混合入口")
    H = _模["H"]
    try:
        with contextlib.redirect_stdout(sys.stderr):
            h = H.入口({"原文": q, "題號": None}, 題目=q, 呼叫=_空呼叫)
    except Exception as e:      # noqa: BLE001  讀不通一律拒
        return _空("混合入口", f"例外 {type(e).__name__}: {str(e)[:80]}")
    f = h.get("final") or {}
    ok = f.get("status") == "ok"
    步 = [f"混合入口（{h.get('路由', '')}；混合段不叫模型）"] + ([str(f.get("標註"))] if f.get("標註") else [])
    return {"路": "混合入口", "判": "答" if ok else "拒", "答": _分數(f.get("value")) if ok else None, "通報答": None,
            "步驟": 步, "標記": 標記們(步), "拒因": "" if ok else str(f.get("拒答原因") or h.get("路由", "")), "路由": h.get("路由")}


_路函式 = {"英文讀解": 路_英文讀解, "程式讀題": 路_程式讀題, "混合入口": 路_混合入口}


_計時器 = None


def _計路(名, 函式, *args):
    if _計時器 is None:
        return 函式(*args)
    t = time.perf_counter()
    try:
        return 函式(*args)
    finally:
        列 = _計時器[名]
        列["次"] += 1
        列["秒"] += time.perf_counter() - t


def _跑路(名, q):
    """讀不通一律拒，不丟例外（舊版鎖版下某路的模組還不存在＝ModuleNotFoundError，也是拒）。"""
    try:
        return _計路(名, _路函式[名], q)
    except Exception as e:      # noqa: BLE001
        return _空(名, f"例外 {type(e).__name__}: {str(e)[:80]}")


def _公開(x):
    return {k: (str(v) if isinstance(v, Fraction) else v) for k, v in x.items() if k in ("判", "答", "通報答", "標記", "拒因", "路由", "不同")}


# ------------------------------------------------------------------ 後備總時限（12-04 X 第十一任）
_批次 = False          # 批次指令設 True → 引擎後備秒 預設 0（舊路）
_後備預設秒 = 5.0
_後備全量預設秒 = 2.0     # 批次／全量（量、快照、工作模式…）：暖後 後備答的 81 題 後備最慢 0.47 秒（X 第十一任兩臂實測）
_後備路們 = ("程式讀題", "混合入口")
_暖身題 = ("A jar holds 40 marbles. Tom gives away 10 marbles to his friend who then loses 3. "
         "How many marbles does the friend have?")


def _團隊參數(名, 預設):
    """讀團隊參數（同 記憶體排程._P）；載入失敗就用原值。"""
    try:
        import importlib.util as _u
        _m = sys.modules.get("團隊參數")
        if _m is None:
            _s = _u.spec_from_file_location("團隊參數", str(團隊 / "團隊參數.py"))
            _m = _u.module_from_spec(_s)
            _s.loader.exec_module(_m)
            sys.modules["團隊參數"] = _m
        return _m.get(名, 預設)
    except Exception:       # noqa: BLE001
        return 預設


def _後備秒():
    """環境變數 引擎後備秒 ＞ 團隊參數 後備總時限秒（批次／全量用 後備總時限秒_全量）＞ 預設（5／_後備全量預設秒）。
    使用者 09:00：「跑舊東西的秒數也能設成參數吧，這樣跑全量就好多了」。0＝沒時限（同程序跑舊路）。"""
    import math
    v = os.environ.get("引擎後備秒")
    if v is None or not str(v).strip():
        v = _團隊參數("後備總時限秒_全量", _後備全量預設秒) if _批次 else _團隊參數("後備總時限秒", _後備預設秒)
    秒 = float(v)
    if not math.isfinite(秒) or 秒 < 0:
        raise ValueError("引擎後備秒 必須是非負有限數")
    return 秒


def _開子程序(模式):
    """同 _快照工作：鎖版下用 runpy 讓子程序也吃同一把鎖；Windows 綁 Job（父死子死）。回 (Popen, job)。"""
    import subprocess
    cmd = [sys.executable, "-B", "-X", "utf8"]
    if os.environ.get("鎖版跑檔") and os.environ.get("鎖版根"):
        cmd.extend(["-c", "import runpy, sys; sys.argv.pop(0); runpy.run_path(sys.argv[0], run_name='__main__')"])
    cmd.extend([str(Path(__file__).resolve()), *sys.argv[1:], 模式])
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                         encoding="utf-8", env=env, start_new_session=os.name != "nt",
                         creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
    job = None
    if os.name == "nt":
        if str(團隊) not in sys.path:
            sys.path.insert(0, str(團隊))
        from 安全啟動 import 新工作, 綁
        job = 新工作()
        if not 綁(job, p):
            _收子程序(p, job)
            raise RuntimeError("引擎 worker 無法加入 Windows Job")
    return p, job


def _收子程序(p, job):
    if p is None:
        return
    if job is not None:
        from 安全啟動 import _k32, 收
        收(job)
        _k32()[2].CloseHandle(job)
    if os.name != "nt":
        import signal
        with contextlib.suppress(ProcessLookupError):
            os.killpg(p.pid, signal.SIGKILL)
    if p.poll() is None:
        p.kill()
    with contextlib.suppress(Exception):
        p.wait(timeout=5)
    for f in (p.stdin, p.stdout):
        with contextlib.suppress(Exception):
            f.close()


class _後備工作:
    """後備路常駐子程序：一題一行送、一行收，依序。總時限到了不砍（讓它暖身／把那題做完），記「欠」幾行回覆；
    下一題先把欠的回覆讀掉丟棄（也算在下一題的時限裡）。單題卡超過 硬上限 秒才砍掉重開。"""

    def __init__(self):
        self.p = self.job = None
        self.欠, self.送出時 = 0, None
        self.硬上限 = float(os.environ.get("引擎後備硬上限", 300))

    def _開(self):
        import queue
        import threading
        self.p, self.job = _開子程序("--後備工作模式")
        self.收件 = queue.Queue()
        self.欠, self.送出時 = 0, None
        p, 收件 = self.p, self.收件

        def 讀():
            try:
                for line in p.stdout:
                    收件.put(line)
            except (OSError, ValueError):
                pass
            收件.put("")          # EOF：子程序結束

        threading.Thread(target=讀, daemon=True).start()
        # worker 先暖身再印 READY（算一行欠的回覆）：互動時照總時限等、等不到就記逾時（worker 繼續暖）；
        # 批次（_批次）先等暖身完（上限 引擎預熱秒，預設 600），暖身不吃總時限，全量才不會前幾十題全逾時
        self.欠, self.送出時 = 1, time.monotonic()
        if _批次:
            self._收(time.monotonic() + float(os.environ.get("引擎預熱秒", 600)))

    def 關(self):
        p, job = self.p, self.job
        self.p = self.job = None
        self.欠, self.送出時 = 0, None
        _收子程序(p, job)

    def _收(self, 到期):
        import queue
        try:
            raw = self.收件.get(timeout=max(0.0, 到期 - time.monotonic()))
        except queue.Empty:
            if self.送出時 is not None and time.monotonic() - self.送出時 > self.硬上限:
                self.關()
            return None
        if not raw:
            self.關()
            raise RuntimeError("後備 worker 提早退出")
        self.欠 -= 1
        self.送出時 = time.monotonic() if self.欠 else None
        return raw

    def 跑(self, 名, q, 到期):
        """回 路結果 dict；時間到回 None。"""
        if self.p is None or self.p.poll() is not None:
            self.關()
            self._開()
        while self.欠:
            if self._收(到期) is None:
                return None
        self.p.stdin.write(json.dumps([名, q], ensure_ascii=False) + "\n")
        self.p.stdin.flush()
        self.欠, self.送出時 = 1, time.monotonic()
        raw = self._收(到期)
        if raw is None:
            return None
        x = json.loads(raw)
        x["答"] = _分數(x.get("答"))
        x["通報答"] = _分數(x.get("通報答"))
        return x


_後備存 = None


def _關後備():
    global _後備存
    if _後備存 is not None:
        w, _後備存 = _後備存, None
        w.關()


def _後備就緒():
    """批次：算總時限之前先把後備 worker 開好、等暖身完（暖身不算題目的時限；臂D 實測冷題等暖身 34 秒被記逾時）。"""
    global _後備存
    if _後備存 is None:
        _後備存 = _後備工作()
    w = _後備存
    if w.p is None or w.p.poll() is not None:
        w.關()
        w._開()


def _限時後備(名, q, 到期):
    global _後備存
    if _後備存 is None:
        _後備存 = _後備工作()
    try:
        return _後備存.跑(名, q, 到期)
    except Exception:
        _關後備()
        raise


def _後備迴圈():
    """--後備工作模式：讀 [路名, 題文]，同程序跑那條路（沒時限），回一行 json。"""
    os.environ["引擎後備秒"] = "0"
    out = sys.stdout
    with open(os.devnull, "w", encoding="utf-8") as sink, contextlib.redirect_stdout(sink):
        if os.environ.get("引擎預熱", "1") != "0":
            for 名 in _後備路們:
                with contextlib.suppress(Exception):
                    _跑路(名, _暖身題)
        out.write("READY\n")
        out.flush()
        for line in sys.stdin:
            名, q = json.loads(line)
            if 名 not in _後備路們:
                raise ValueError("後備 worker 只跑 程式讀題／混合入口")
            x = _跑路(名, q)
            out.write(json.dumps(x, default=str, ensure_ascii=False) + "\n")
            out.flush()


def _暖身():
    """快照 worker 開起來先暖身：解一題（英文讀解拒）＋兩條後備路各跑一次，把冷啟動載入（逐句多路讀題器、W109 讀者群）做完。
    暖身題不判分、不回報。"""
    with contextlib.suppress(Exception):
        _解(_暖身題)
    秒 = _後備秒()
    for 名 in _後備路們:
        if _開(名):
            if 秒:      # 後備在子程序跑：只確認後備 worker 暖好（本程序不另載後備路，省記憶體）
                with contextlib.suppress(Exception):
                    _限時後備(名, _暖身題, time.monotonic() + float(os.environ.get("引擎預熱秒", 600)))
            else:
                _跑路(名, _暖身題)


import atexit       # noqa: E402
atexit.register(_關後備)


# ------------------------------------------------------------------ 總入口
def 解(題文, 開關=None):
    with _開關(開關):
        return _解(題文)


def _解(q):
    import G1引擎接線 as G1
    if not G1.開():
        return _原解(q)
    讀解收據 = []
    r = _原解(q, 讀解收據)
    橋 = G1.候選(q, 讀解收據[0] if 讀解收據 else {})
    主答 = r["答"] if r["欄"] == "主" else None
    判, 值, 因 = G1.合判(主答, 橋)
    r["G1合判"] = 判
    r["各路"][G1.NAME] = {"判": "答" if 橋["status"] == "ok" else "拒", "答": 橋.get("value"),
                           "拒因": 橋.get("reason", ""), "讀法": 橋.get("讀法", "")}
    r["步驟"].append(f"［G1事件橋］{判}：{因}")
    if 判 == "單解":
        r["通報"] = [f"【單解】{因}"]
        r["標記"].append("【單解】")
        if 主答 is None:
            r.update(答=值, 欄="主", 路=G1.NAME, 拒因="")
    elif 判 == "衝突":
        r["標記"].append("【G1雙解衝突】")
        r.update(答=None, 欄="拒", 路=None, 拒因=因)
    return r


def _原解(q, 讀解收據=None):
    各, 步 = {}, []
    結 = {"答": None, "欄": "拒", "路": None, "步驟": 步, "標記": [], "拒因": "", "各路": 各}
    英 = None
    後備秒, 到期, 逾時 = None, None, ""
    缺量 = ""
    for 名 in 主答序:
        if not _開(名):
            各[名] = {"判": "關", "拒因": f"--不要引擎{名}"}
            continue
        if 名 in _後備路們 and 缺量:
            各[名] = {"判": "拒", "拒因": f"不交後備：{缺量[:60]}"}
            continue
        if 名 in _後備路們:
            if 後備秒 is None:
                後備秒 = _後備秒()
                if 後備秒 and _批次:
                    with contextlib.suppress(Exception):
                        _後備就緒()
                到期 = time.monotonic() + 後備秒 if 後備秒 else None
            if 逾時:
                x = None
            elif 到期 is None:
                x = _跑路(名, q)
            else:
                try:
                    x = _計路(名, _限時後備, 名, q, 到期)
                except Exception as e:      # noqa: BLE001
                    x = _空(名, f"例外 {type(e).__name__}: {str(e)[:80]}")
            if x is None:
                逾時 = 逾時 or f"後備逾時（{後備秒:g} 秒；停在{名}）"
                各[名] = {"判": "拒", "拒因": 逾時}
                步.append(f"［{名}］沒答：{逾時}")
                continue
        else:
            x = _跑路(名, q)
        各[名] = _公開(x)
        if 名 == "英文讀解":
            英 = x
            if 讀解收據 is not None:
                讀解收據.append(x.get("_原") or {})
            # 12-04 X 第十二任（主 agent 修理件：NIM 第八輪 Maria／Kevin／Aisha「買 N 包、沒說每包幾個」英文讀解正確拒，
            #   後備程式讀題亂答 10／22／5）：拒因以 缺量前綴「【缺量：」開頭＝題目缺資訊，後備路不准補答（任何線都可用這個前綴）。
            #   關：--不要引擎缺量擋
            if x["判"] != "答" and str(x.get("拒因", "")).lstrip().startswith(缺量前綴) and "--不要引擎缺量擋" not in sys.argv:
                缺量 = str(x["拒因"]).lstrip()
        if x["判"] != "答":
            步.append(f"［{名}］沒答：{x['拒因'][:120]}")
            continue
        步.append(f"［{名}］答 {x['答']}")
        步.extend(x["步驟"])
        標 = list(x["標記"])
        if 名 == "英文讀解" and _開("倉鼠雙算"):
            try:
                y = _計路("倉鼠雙算", 路_倉鼠雙算, q, x["_原"])
            except Exception as e:      # noqa: BLE001
                y = dict(_空("倉鼠雙算", f"例外 {type(e).__name__}: {str(e)[:80]}"), 不同=False)
                y["步驟"] = [f"倉鼠雙算沒核對到：{y['拒因']}"]
            各["倉鼠雙算"] = _公開(y)
            步.append("［倉鼠雙算］" + y["步驟"][-1])
            標 += [t for t in y["標記"] if t not in 標]
            鼠 = _分數(y.get("鼠值"))
            if y["不同"] and "【捨去餘數】" in 標 and 鼠 is not None and Fraction(鼠.numerator // 鼠.denominator) == x["答"]:
                # 讀解的資訊句卡不帶「捨去」那一步，VM 算到的是捨去前的商（開發半 20/20 題都是這樣）→ 只比捨去後的整數
                步[-1] = f"［倉鼠雙算］VM＝參考＝{y['鼠值']}（捨去前的商），捨去餘數後＝{x['答']}，和英文讀解一致"
            elif y["不同"]:
                標.append("【雙算不同】")
        結.update(答=x["答"], 欄="主", 路=名, 標記=標)
        return 結
    if 英 is not None and 英.get("通報答") is not None:
        步.append(f"［通報欄］英文讀解 算得 {英['通報答']}，但有【丟失】／【未用】→ 照答進通報欄、主答欄拒")
        步.extend(英["步驟"])
        結.update(答=英["通報答"], 欄="通報", 路="英文讀解", 標記=標記們(英["步驟"]) + (["【後備逾時】"] if 逾時 else []), 拒因=英["拒因"])
        return 結
    結["拒因"] = next((各[n].get("拒因", "") for n in 主答序 if n in 各 and 各[n].get("判") == "拒"), "")
    if 逾時:
        結["標記"] = ["【後備逾時】"]
        結["拒因"] = f"{結['拒因']}；{逾時}" if 結["拒因"] and 逾時 not in 結["拒因"] else 逾時
    return 結


# ------------------------------------------------------------------ 題集與判分（題單全接 英文階梯\外池.py，標答修正帳照它的規則）
def _外池模():
    import 外池
    return 外池


def 題集(名):
    """[(題號, 題文, 標答, 子集名)]。開發＝切半 開發半；外池＝外池題；驗收半＝切半 驗收半（只准計數）。"""
    W = _外池模()
    if 名 == "開發":
        return [(號, q, g, 階) for 半, 階, 號, q, g in W.切半題() if 半 == "開發"]
    if 名 == "驗收半":
        return [(號, q, g, 階) for 半, 階, 號, q, g in W.切半題() if 半 == "驗收"]
    if 名 == "外池":
        return [(pid, q, g, s) for s, pid, q, g in W.外池題()]
    sys.exit(f"--題集 只接 開發／外池／驗收半（{名}）")


def 判(答, 標, 步驟=()):
    """判分一律接 外池._判（量尺唯一一份：對／錯／差＝捨去體例差／壞＝題壞／近＝四捨五入差／拒；讀英文十二、十四、十六）。"""
    if 答 is None:
        return "拒"
    return _外池模()._判({"status": "ok", "value": Fraction(答), "過程": list(步驟 or ())}, 標)


_判字 = {"對": "O", "錯": "X", "差": "D", "壞": "B", "近": "R"}       # R＝四捨五入差（讀英文十六，外池._判）
_字判 = {"O": "對", "X": "錯", "D": "差", "B": "壞", "R": "近", "-": "拒"}


def _答數(c):
    return sum(c.get(k, 0) for k in ("對", "錯", "差", "壞", "近"))


def 格(c):
    多 = (f"／捨去體例差 {c['差']}" if c.get("差") else "") + (f"／題壞 {c['壞']}" if c.get("壞") else "") + (f"／四捨五入差 {c['近']}" if c.get("近") else "")
    return f"總 {sum(c.values())}：答 {_答數(c)}／對 {c.get('對', 0)}／錯 {c.get('錯', 0)}{多}／拒 {c.get('拒', 0)}"


def 通格(c):
    多 = (f"／捨去體例差 {c['差']}" if c.get("差") else "") + (f"／題壞 {c['壞']}" if c.get("壞") else "") + (f"／四捨五入差 {c['近']}" if c.get("近") else "")
    return f"答 {_答數(c)}／對 {c.get('對', 0)}／錯 {c.get('錯', 0)}{多}"


def _參(名, 預=None):
    for i, a in enumerate(sys.argv):
        if a == 名 and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
        if a.startswith(名 + "="):
            return a.split("=", 1)[1]
    return 預


def _排程(做什麼, mb=900, 分=40):
    try:
        sys.path.insert(0, str(團隊))
        import 排程守門
        return 排程守門.守門("引擎線", 做什麼, mb=mb, 分=分)
    except SystemExit:
        raise
    except Exception as e:      # noqa: BLE001
        print("（排程守門 沒接上：", type(e).__name__, str(e)[:80], "）", flush=True)


def _計(題們, 存=None, 印進度=True):
    """跑 解 → (主欄計, 通報欄計, 路計, 標記計, 逐題)。"""
    主, 通 = collections.Counter(), collections.Counter()
    路 = collections.defaultdict(collections.Counter)
    標 = collections.Counter()
    逐 = []
    t0 = time.time()
    for i, (號, q, g, 子) in enumerate(題們):
        r = 解(q)
        j = 判(r["答"], g, r["步驟"]) if r["欄"] != "拒" else "拒"
        if r["欄"] == "主":
            主[j] += 1
            路[r["路"]][j] += 1
        else:
            主["拒"] += 1
            if r["欄"] == "通報":
                通[j] += 1
        for t in r["標記"]:
            標[t] += 1
        if 存 is not None:
            逐.append({"題號": 號, "子": 子, "標": str(g), "欄": r["欄"], "路": r["路"], "答": None if r["答"] is None else str(r["答"]),
                      "判": j, "標記": r["標記"], "各路": r["各路"]})
        if 印進度 and (i + 1) % 500 == 0:
            print(f"  …{i + 1}/{len(題們)}（{time.time() - t0:.0f} 秒）", file=sys.stderr, flush=True)
    return 主, 通, 路, 標, 逐


def 量():
    名 = _參("--題集") or sys.exit("要給 --題集=開發|外池|驗收半")
    題們 = 題集(名)
    _排程(f"引擎 量 {名}", mb=900, 分=max(5, len(題們) // 150))
    t0 = time.time()
    存 = _參("--存")
    if 名 == "驗收半" and 存:
        sys.exit("驗收半只准看總數，不存逐題")
    主, 通, 路, 標, 逐 = _計(題們, 存=存)
    print(f"引擎 {名}（{len(題們)} 題，{time.time() - t0:.0f} 秒）")
    print(f"  主答欄 {格(主)}")
    print(f"  通報欄 {通格(通)}（主答欄拒、英文讀解有算出值但有【丟失】／【未用】）")
    if 名 != "驗收半":
        for k in 主答序:
            if 路.get(k):
                print(f"  主答欄 由 {k} 答：{通格(路[k])}")
        if 標:
            print("  標記：" + "、".join(f"{k} {v}" for k, v in 標.most_common(12)))
    if 存:
        with open(存, "w", encoding="utf-8") as f:
            for x in 逐:
                f.write(json.dumps(x, ensure_ascii=False) + "\n")
        print(f"  逐題 → {存}")
    print("引擎成績 " + json.dumps({"題集": 名, "主": dict(主), "通報": dict(通)}, ensure_ascii=False))


def 各路():
    """每條路各自跑同一批題（--路=名 只跑那一路，給等價驗證用＝「該路單獨跑」）。倉鼠雙算 吃英文讀解的結果（同引擎）。"""
    名 = _參("--題集") or sys.exit("要給 --題集=開發|外池")
    if 名 == "驗收半":
        sys.exit("驗收半只准看總數，不跑各路逐題")
    出 = _參("--出") or sys.exit("要給 --出 檔.jsonl")
    只路 = _參("--路")
    題們 = 題集(名)
    依 = _參("--依引擎")
    if 依 and 只路:     # 等價驗證省時：只跑引擎由這一路答（主欄或通報欄）的題；該路照樣是獨立程序單獨跑
        要號 = {d["題號"] for d in map(json.loads, open(依, encoding="utf-8")) if d.get("路") == 只路
                or (只路 == "倉鼠雙算" and d.get("路") == "英文讀解" and d.get("欄") == "主")}
        題們 = [x for x in 題們 if x[0] in 要號]
    _排程(f"引擎 各路 {名} {只路 or '全'}", mb=900, 分=max(5, len(題們) // 100))
    要 = [只路] if 只路 else list(路名們)
    計 = collections.defaultdict(collections.Counter)
    秒 = collections.Counter()
    t0 = time.time()
    with open(出, "w", encoding="utf-8") as f:
        for i, (號, q, g, 子) in enumerate(題們):
            行 = {"題號": 號, "子": 子, "標": str(g)}
            英原 = None
            for p in 要:
                t = time.time()
                if p == "倉鼠雙算":
                    try:
                        x = 路_倉鼠雙算(q, 英原)
                    except Exception as e:      # noqa: BLE001
                        x = dict(_空("倉鼠雙算", f"例外 {type(e).__name__}: {str(e)[:80]}"), 不同=False)
                else:
                    x = _跑路(p, q)
                    if p == "英文讀解":
                        英原 = x.get("_原")
                秒[p] += time.time() - t
                d = _公開(x)
                d["判分"] = 判(x["答"], g, x["步驟"]) if x["判"] == "答" else "拒"
                d["通報判分"] = 判(x["通報答"], g, x["步驟"]) if x.get("通報答") is not None else None
                行[p] = d
                計[p][d["判分"]] += 1
            f.write(json.dumps(行, ensure_ascii=False) + "\n")
            if (i + 1) % 500 == 0:
                print(f"  …{i + 1}/{len(題們)}（{time.time() - t0:.0f} 秒）", file=sys.stderr, flush=True)
    for p in 要:
        print(f"{名} {p} 單獨：{格(計[p])}（每題 {秒[p] / max(1, len(題們)) * 1000:.0f} 毫秒）")


def 等價():
    """引擎 量 --存 的逐題 vs 各路單獨跑（各路 --路=X --出 檔）：引擎由 X 路答的題，答案要和 X 單獨跑逐題相同；通報欄比英文讀解的通報答。"""
    引 = _參("--引擎") or sys.exit("要給 --引擎 量存檔")
    檔們 = []
    a = sys.argv
    if "--各路" in a:
        for x in a[a.index("--各路") + 1:]:
            if x.startswith("--"):
                break
            檔們.append(x)
    單 = collections.defaultdict(dict)
    for p in 檔們:
        for l in open(p, encoding="utf-8"):
            d = json.loads(l)
            for k in 路名們:
                if k in d:
                    單[k][d["題號"]] = d[k]
    差, 數 = [], collections.Counter()
    for l in open(引, encoding="utf-8"):
        d = json.loads(l)
        if d["欄"] == "拒":
            continue
        k = d["路"]
        s = 單.get(k, {}).get(d["題號"])
        if s is None:
            數[f"{k} 沒有單獨跑的紀錄"] += 1
            continue
        單答 = s["答"] if d["欄"] == "主" else s.get("通報答")
        數[f"{k}（{d['欄']}欄）"] += 1
        if 單答 is None or Fraction(單答) != Fraction(d["答"]):
            差.append((d["題號"], k, d["欄"], d["答"], 單答))
        if d["欄"] == "主" and k == "英文讀解" and "倉鼠雙算" in 單:      # 倉鼠雙算 核對結果也要一樣
            s2 = 單["倉鼠雙算"].get(d["題號"])
            e2 = (d.get("各路") or {}).get("倉鼠雙算")
            if s2 is not None and e2 is not None and (s2.get("判") != e2.get("判") or s2.get("答") != e2.get("答")):
                差.append((d["題號"], "倉鼠雙算", "核對", e2.get("答"), s2.get("答")))
    print("引擎答的題（依路、欄）：" + "、".join(f"{k} {v}" for k, v in sorted(數.items())))
    print(f"和該路單獨跑不同：{len(差)} 題")
    for x in 差[:30]:
        print("  ", x)
    sys.exit(1 if 差 else 0)


# ------------------------------------------------------------------ 實驗小助手 引擎段
_尺名 = {"開發": "開發半", "外池": "外池", "驗收半": "驗收半"}


def _快照指紋(*欄):
    data = json.dumps(欄, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def _快照口徑():
    # 評分器由鎖版跑指定為磁碟版。選題清單仍須負責證明解題程式／知識的改動範圍。
    檔 = (Path(__file__), Path(_外池模().__file__))
    環境 = {k: v for k, v in os.environ.items() if not k.startswith("鎖版") and k != "MEMSCHED_HELD"}
    旗 = [a for a in sys.argv[2:] if a.startswith("--") and
         a.split("=", 1)[0] not in ("--出", "--增量基準", "--影響清單", "--快照收據", "--慢題秒", "--逐題逾時", "--引擎覆蓋", "--影子對拍")]
    import G1引擎接線 as G1
    口徑 = ([hashlib.sha256(p.read_bytes()).hexdigest() for p in 檔],
            sys.executable, sys.version, 旗, 環境, G1.開())
    return _快照指紋(*口徑)


def _增量來源(基準, 清單, 新版, 口徑):
    if not 基準 or not 清單 or not 新版:
        return None, "缺基準、已鎖版本或影響清單"
    try:
        raw = Path(基準).read_bytes()
        舊 = json.loads(raw)
        計畫 = json.loads(Path(清單).read_text(encoding="utf-8"))
        if (not isinstance(舊, dict) or not isinstance(計畫, dict) or
            not 舊.get("版") or 舊.get("未補驗") or 計畫.get("基準版") != 舊["版"] or
            計畫.get("目標版") != 新版 or 計畫.get("基準SHA256") != hashlib.sha256(raw).hexdigest() or
            舊.get("快照口徑") != 口徑 or 計畫.get("格式") != "引擎影響清單-v1" or
            not isinstance(計畫.get("依據"), str) or not 計畫["依據"].strip() or
            not isinstance(計畫.get("影響"), dict)):
            return None, "版本、快照雜湊、口徑或影響清單不符"
        if 計畫.get("模式") == "詞碼影子" and "--影子對拍" not in sys.argv:
            return None, "詞碼自動清單只用於影子對拍"
        return (舊, 計畫["影響"]), ""
    except (OSError, ValueError, UnicodeError):
        return None, "基準或清單讀取失敗"


def _可沿用(來源, 尺, 題們):
    import G1引擎接線 as G1
    if G1.開():
        return {}
    if 尺 == "驗收半" or 來源 is None:
        return {}
    舊, 影響 = 來源
    影 = 影響.get(尺)  # 缺欄或 null 表示未知，這把尺全跑。空陣列才表示明示沒有受影響題。
    if not isinstance(影, list) or any(not isinstance(i, str) for i in 影):
        return {}
    ids = {x[0] for x in 題們}
    if len(ids) != len(題們) or not set(影) <= ids:
        return {}
    d = 舊.get(尺)
    if not isinstance(d, dict):
        return {}
    names, 主, 通, 通位, 入 = (d.get(k) for k in ("ids", "判", "通報判", "通報位", "題面指紋"))
    if (not isinstance(names, list) or not isinstance(入, list) or
        any(not isinstance(x, str) for x in names + 入) or len(set(names)) != len(names) or
        not all(isinstance(x, str) for x in (主, 通, 通位)) or
        len({len(names), len(主), len(通), len(通位), len(入)}) != 1 or
        not set(主 + 通) <= _字判.keys() or not set(通位) <= {"0", "1"} or
        any(c != "-" for c, b in zip(通, 通位) if b == "0")):
        return {}
    影 = set(影)
    return {i: (f, a, b if t == "1" else None)
            for i, a, b, t, f in zip(names, 主, 通, 通位, 入) if i not in 影}


def _題面指紋(q, g, 階):
    # 題壞是一個 str 子類，和字面相同的普通標答不能混用。
    return _快照指紋(q, type(g).__name__, str(g), str(getattr(g, "原", "")), 階)


def _快照判(q, g):
    r = 解(q)
    j = 判(r["答"], g, r["步驟"]) if r["欄"] == "主" else "拒"
    k = 判(r["答"], g, r["步驟"]) if r["欄"] == "通報" else None
    return _判字.get(j, "-"), _判字.get(k, "-") if k is not None else None


def _路秒空():
    return {名: {"次": 0, "秒": 0.0} for 名 in 路名們}


def _計題(q, g, 取覆=False):
    global _計時器
    原, _計時器 = _計時器, _路秒空()
    try:
        總 = time.perf_counter()
        if 取覆:
            import 引擎細選 as 選
            覆 = 選.覆蓋()
            覆.題 = q
            with 覆:
                j, k = _快照判(q, g)
            return j, k, _計時器, time.perf_counter() - 總, 覆.收()
        j, k = _快照判(q, g)
        return j, k, _計時器, time.perf_counter() - 總
    finally:
        _計時器 = 原


def _工作迴圈():
    # 僅透過本機 pipe 交付題文與標答；題號不進 worker，解題過程也不寫磁碟。
    out = sys.stdout
    with open(os.devnull, "w", encoding="utf-8") as sink, contextlib.redirect_stdout(sink):
        if os.environ.get("引擎預熱", "1") != "0":
            _暖身()
        out.write("READY\n")
        out.flush()
        for line in sys.stdin:
            q, 值, 類別, 原標, *取覆 = json.loads(line)
            if 類別 == "_題壞標":
                g = _外池模()._題壞標(值)
                g.原 = Fraction(原標) if 原標 is not None else None
            elif 類別 == "_爭議標":
                g = _外池模()._爭議標(值)
                g.可 = frozenset(Fraction(x) for x in (原標 or "").split("|") if x)
            else:
                g = 值
            out.write(json.dumps(_計題(q, g, bool(取覆 and 取覆[0])), ensure_ascii=False) + "\n")
            out.flush()


class _快照工作:
    """同一程序依序解題；逾時把程序及其子程序一併收掉，下題才重開。"""

    def __init__(self, 秒):
        self.秒 = 秒
        self.p = None
        self.job = None

    def _開(self):
        import subprocess

        cmd = [sys.executable, "-B", "-X", "utf8"]
        if os.environ.get("鎖版跑檔") and os.environ.get("鎖版根"):
            # A direct script argument bypasses the inherited open_code hook.
            # run_path reads the script through io.open_code, which the existing lock hooks.
            cmd.extend(["-c", "import runpy, sys; sys.argv.pop(0); runpy.run_path(sys.argv[0], run_name='__main__')"])
        cmd.extend([str(Path(__file__).resolve()), *sys.argv[1:], "--引擎工作模式"])
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                  encoding="utf-8", env=env, start_new_session=os.name != "nt",
                                  creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        if os.name == "nt":
            if str(團隊) not in sys.path:
                sys.path.insert(0, str(團隊))
            from 安全啟動 import 新工作, 綁
            self.job = 新工作()
            if not 綁(self.job, self.p):
                self.關()
                raise RuntimeError("引擎 worker 無法加入 Windows Job")

    def 關(self):
        p = self.p
        if p is None:
            return
        if self.job is not None:
            from 安全啟動 import _k32, 收
            收(self.job)
            _k32()[2].CloseHandle(self.job)
            self.job = None
        if os.name != "nt":
            import signal
            with contextlib.suppress(ProcessLookupError):
                os.killpg(p.pid, signal.SIGKILL)
        if p.poll() is None:
            p.kill()
        p.wait(timeout=5)
        p.stdin.close()
        p.stdout.close()
        self.p = None

    def _等就緒(self):
        """worker 暖身完印 READY；暖身不吃逐題逾時，另有上限 引擎預熱秒（預設 600）。逾時＝這題記逾時、下題重開。"""
        import queue
        import threading
        self.預熱秒 = getattr(self, "預熱秒", [])
        p, 讀到, t = self.p, queue.Queue(maxsize=1), time.perf_counter()

        def 讀():
            try:
                讀到.put(p.stdout.readline())
            except (OSError, ValueError):
                讀到.put("")

        threading.Thread(target=讀, daemon=True).start()
        try:
            raw = 讀到.get(timeout=float(os.environ.get("引擎預熱秒", 600)))
        except queue.Empty:
            raw = ""
        self.預熱秒.append(round(time.perf_counter() - t, 3))
        if raw.strip() != "READY":
            self.關()
            return False
        return True

    def 跑(self, q, g, 取覆=False):
        import queue
        import threading

        if self.p is None:
            self._開()
            if not self._等就緒():
                return None
        p = self.p
        orig = getattr(g, "原", None)
        if type(g).__name__ == "_爭議標":     # 讀英文三十一（使用者 02:19 爭議題）：原標 欄改傳 可接受 清單
            orig = "|".join(sorted(str(x) for x in getattr(g, "可", ())))
        line = json.dumps([q, str(g), type(g).__name__, str(orig) if orig is not None else None, 取覆], ensure_ascii=False)
        讀到 = queue.Queue(maxsize=1)

        def 交換():
            try:
                p.stdin.write(line + "\n")
                p.stdin.flush()
                讀到.put(p.stdout.readline())
            except (OSError, ValueError):
                讀到.put("")

        thread = threading.Thread(target=交換, daemon=True)
        thread.start()
        try:
            raw = 讀到.get(timeout=self.秒)
        except queue.Empty:
            self.關()
            thread.join(timeout=1)
            return None
        if not raw:
            self.關()
            raise RuntimeError("引擎 worker 提早退出")
        return json.loads(raw)


def 快照():
    出 = _參("--出") or sys.exit("要給 --出 檔")
    _排程("引擎 快照（三把尺）", mb=900, 分=60)
    新版 = os.environ.get("鎖版跑", "")
    口徑 = _快照口徑()
    基準, 清單 = _參("--增量基準"), _參("--影響清單")
    來源, 因 = _增量來源(基準, 清單, 新版, 口徑)
    if (基準 or 清單) and 因:
        print(f"  增量回退全量：{因}", flush=True)
    存 = {"版": 新版, "快照口徑": 口徑}
    摘要 = {"版": 新版, "尺": {}, "回退": 因 if 基準 or 清單 else ""}
    收 = _參("--快照收據")
    覆檔 = _參("--引擎覆蓋")
    if 覆檔 and (基準 or 清單 or not 新版 or Path(覆檔).exists()):
        raise SystemExit("引擎覆蓋需要鎖版、完整重跑及新的輸出檔")
    覆蓋們 = {}
    詞碼們 = {}
    import math
    慢題秒 = float(_參("--慢題秒", 5))
    逾時秒 = float(_參("--逐題逾時", 0))
    if not math.isfinite(慢題秒) or 慢題秒 < 0 or not math.isfinite(逾時秒) or 逾時秒 < 0:
        raise SystemExit("慢題秒與逐題逾時須為非負有限數")
    if 逾時秒 and not 收:
        raise SystemExit("逐題逾時須同時指定 --快照收據")
    worker = _快照工作(逾時秒) if 逾時秒 else None
    待補 = 0
    t0 = time.perf_counter()
    try:
        for 名 in ("驗收半", "開發", "外池"):
            尺 = _尺名[名]
            題們 = 題集(名)
            公開 = 名 != "驗收半"
            取覆 = bool(覆檔 and 公開)
            if 取覆:
                import 引擎細選 as 選
                覆蓋們[尺] = {}
                詞碼們[尺] = 選.詞碼索引({號: q for 號, q, _, _ in 題們})
            可用 = _可沿用(來源, 尺, 題們)
            判字, 通字, 通位, 入 = [], [], [], []
            主, 通 = collections.Counter(), collections.Counter()
            沿用 = 0
            完成號 = []
            路計, 慢, 慢數, 逾時數, 逾時題 = _路秒空(), [], 0, 0, []
            for i, (號, q, g, 階) in enumerate(題們):
                if i and i % 500 == 0:
                    print(f"  {尺} …{i}/{len(題們)}（累計 {time.perf_counter() - t0:.0f} 秒）", flush=True)
                fp = _題面指紋(q, g, 階) if 公開 else None
                if 公開:
                    舊列 = 可用.get(號)
                else:
                    舊列 = None
                if 舊列 and 舊列[0] == fp:
                    _, j, k = 舊列
                    沿用 += 1
                else:
                    量 = worker.跑(q, g, 取覆) if worker else _計題(q, g, 取覆) if 收 or 取覆 else None
                    if worker and 量 is None:
                        逾時數 += 1
                        if 公開:
                            逾時題.append(號)
                        continue
                    if 量 is None:
                        j, k = _快照判(q, g)
                    else:
                        j, k, 各路, 這題秒, *覆 = 量
                        if 取覆:
                            覆蓋們[尺][號] = 覆[0]
                        for 路, 列 in 各路.items():
                            路計[路]["次"] += 列["次"]
                            路計[路]["秒"] += 列["秒"]
                        if 這題秒 >= 慢題秒:
                            慢數 += 1
                            if 公開:
                                慢.append({"題號": 號, "秒": 這題秒})
                完成號.append(號)
                主[_字判[j]] += 1
                if k is not None:
                    通[_字判[k]] += 1
                if 公開:
                    入.append(fp)
                    判字.append(j)
                    通字.append(k if k is not None else "-")
                    通位.append("1" if k is not None else "0")
            ids = 完成號
            d = {"雜湊": hashlib.sha256("|".join(ids).encode()).hexdigest()[:16], "計": dict(主), "通報計": dict(通)}
            if 公開:
                d.update(ids=ids, 判="".join(判字), 通報判="".join(通字), 通報位="".join(通位), 題面指紋=入)
            存[尺] = d
            待補 += 逾時數
            摘要["尺"][尺] = {"重跑": len(ids) - 沿用, "沿用": 沿用, "逾時": 逾時數,
                             "慢題數": 慢數, "各路已完成": 路計}
            if 公開:
                摘要["尺"][尺].update(逾時題=逾時題, 慢題=sorted(慢, key=lambda d: -d["秒"])[:20])
            if 逾時數:
                print(f"  {尺}：逐題逾時 {逾時數}，待補驗", flush=True)
            print(f"{尺}：主答欄 {格(主)}；通報欄 {通格(通)}", flush=True)
            if 基準 or 清單:
                print(f"  {尺}：重跑 {len(題們) - 沿用}、沿用 {沿用}", flush=True)
    finally:
        if worker:
            worker.關()
    if 待補:
        存["未補驗"] = 待補
    Path(出).write_text(json.dumps(存, ensure_ascii=False), encoding="utf-8")
    if 覆檔 and not 待補:
        import 引擎細選 as 選
        選._寫(覆檔, {"格式": 選.SCHEMA, "版": 新版, "快照口徑": 口徑,
                   "快照SHA256": 選._SHA(Path(出).read_bytes()), "尺": 覆蓋們, "詞碼": 詞碼們,
                   "詞碼SHA256": {尺: 選.詞碼指紋(索引) for 尺, 索引 in 詞碼們.items()}})
    摘要["秒"] = time.perf_counter() - t0
    摘要["未補驗"] = 待補
    if worker is not None:
        摘要["worker預熱秒"] = getattr(worker, "預熱秒", [])
    if 收:
        Path(收).write_text(json.dumps(摘要, ensure_ascii=False), encoding="utf-8")
    print(f"快照{'待補驗' if 待補 else '完成'}：總 {time.perf_counter() - t0:.0f} 秒", flush=True)
    if 待補:
        raise SystemExit(2)


def 比():
    """舊、新 兩份快照。退步＝開發半／外池 主答欄 對→錯、對→拒、拒→錯（逐題，列題號）；驗收半 對＋捨去體例差 減或錯增（只比總數）。
    差（捨去體例差）、壞（題壞）照 外池.比 不算退步。通報欄的變化只報告、不算退步（通報欄本來就是「有疑問照答」）。
    最後一行 `引擎結果 {json}`；有退步 exit 1。"""
    a = [x for x in sys.argv[2:] if not x.startswith("--")]
    舊, 新 = (json.load(open(p, encoding="utf-8")) for p in a[:2])
    if 舊.get("未補驗") or 新.get("未補驗"):
        raise SystemExit("快照有逐題逾時，待補驗後才能比")
    名稱 = _字判
    總, 退 = {}, []
    for 名 in ("驗收半", "開發半", "外池"):
        o, n = 舊.get(名), 新.get(名)
        if not o or not n:
            總[名] = {"無法對照": "少一邊"}
            continue
        if o["雜湊"] != n["雜湊"]:
            總[名] = {"無法對照": "題單不同（切半.json 或外池範圍變了）", "新": n["計"]}
            print(f"{名}：題單不同，無法對照（新 {格(collections.Counter(n['計']))}）")
            continue
        c0, c1 = collections.Counter(o["計"]), collections.Counter(n["計"])
        if 名 == "驗收半":
            總[名] = {"舊": dict(c0), "新": dict(c1), "通報舊": o.get("通報計"), "通報新": n.get("通報計")}
            print(f"{名}：舊 {格(c0)}｜新 {格(c1)}（只比總數）")
            if c1["對"] + c1["差"] + c1["近"] < c0["對"] + c0["差"] + c0["近"] or c1["錯"] > c0["錯"]:
                退.append(f"驗收半退步（對 {c0['對']}→{c1['對']}、錯 {c0['錯']}→{c1['錯']}）")
            continue
        移, 通移, 壞題 = collections.Counter(), collections.Counter(), []
        for i, (x, y) in enumerate(zip(o["判"], n["判"])):
            if x != y:
                k = f"{名稱[x]}→{名稱[y]}"
                移[k] += 1
                if k in ("對→錯", "對→拒", "拒→錯"):
                    壞題.append(o["ids"][i])
        for x, y in zip(o.get("通報判", ""), n.get("通報判", "")):
            if x != y:
                通移[f"{名稱[x]}→{名稱[y]}"] += 1
        總[名] = {"舊": dict(c0), "新": dict(c1), "轉移": dict(移), "通報轉移": dict(通移), "退步題": 壞題[:40], "退步數": len(壞題)}
        print(f"{名}：舊 {格(c0)}｜新 {格(c1)}｜轉移 " + ("、".join(f"{k} {v}" for k, v in sorted(移.items())) or "無")
              + "｜通報欄轉移 " + ("、".join(f"{k} {v}" for k, v in sorted(通移.items())) or "無"))
        if 壞題:
            退.append(f"{名}退步 {len(壞題)} 題")
            print("  退步：" + "、".join(壞題[:12]))
    print("引擎結果 " + json.dumps({"退步": 退, "尺": 總}, ensure_ascii=False))
    sys.exit(1 if 退 else 0)


def 只題():
    """二分用：{題號: 對／錯／拒}（主答欄）。只限開發半、外池的題號（驗收半拒給）。"""
    要 = [x for x in (_參("--只題") or "").split(",") if x]
    出 = _參("--出") or sys.exit("要給 --出 檔")
    池 = {x[0]: x for 名 in ("開發", "外池") for x in 題集(名)}
    out = {}
    for 號 in 要:
        if 號 not in 池:
            out[號] = None
            continue
        _, q, g, _ = 池[號]
        r = 解(q)
        out[號] = 判(r["答"], g, r["步驟"]) if r["欄"] == "主" else "拒"
    Path(出).write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))


def 印解(q):
    r = 解(q)
    答 = "—" if r["答"] is None else str(r["答"])
    print(f"答：{答}　欄：{r['欄']}　路：{r['路'] or '—'}　標記：{''.join(r['標記']) or '無'}")
    if r["拒因"]:
        print(f"拒因：{r['拒因']}")
    print("步驟：")
    for x in r["步驟"]:
        print("  " + x)
    print("各路：" + "；".join(f"{k} {v.get('判')}{' ' + str(v.get('答')) if v.get('答') is not None else ''}" for k, v in r["各路"].items()))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:]]
    cmd = a[0] if a else ""
    _批次 = cmd in ("量", "各路", "等價", "快照", "只題") or "--引擎工作模式" in a
    if "--後備工作模式" in a:
        _後備迴圈()
    elif "--引擎工作模式" in a:
        _工作迴圈()
    elif cmd == "解" and len(a) > 1:
        印解(next(x for x in a[1:] if not x.startswith("--")))
    elif cmd == "量":
        量()
    elif cmd == "各路":
        各路()
    elif cmd == "等價":
        等價()
    elif cmd == "快照":
        快照()
    elif cmd == "快照影響":
        import 引擎細選 as 選
        必 = [_參(名) for 名 in ("--基準", "--覆蓋", "--出")]
        if any(x is None for x in 必):
            raise SystemExit("快照影響要給 --基準、--覆蓋與--出")
        _排程("引擎快照自動挑題", mb=700, 分=5)
        選.交清單(題集, _題面指紋, *必)
    elif cmd == "比":
        比()
    elif cmd == "只題":
        只題()
    else:
        print(__doc__)
