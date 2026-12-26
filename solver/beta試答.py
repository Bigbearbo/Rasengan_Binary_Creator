# -*- coding: utf-8 -*-
"""Beta 新概念（使用者 12-19 22:41／22:43；12-20 15:40 擴充為可帶主線 HEAD）。

兩種執行模式（自動偵測）：
1. 獨立 HEAD 底層模式（Space 上存在 ../solver_beta/手搓算術/語法模組 時）：
   啟動一支常駐子程序（--worker），sys.path 指向 solver_beta（主線 HEAD，與正式版 solver/ 完全隔離，
   不污染主程序的 sys.modules）：先跑 HEAD 事實表，若拒答再掛上 solver/beta 的 Beta 模組重試。
2. 同行程相容模式（本機抽驗或 HEAD 與正式版相同、沒有 solver_beta/手搓算術 時）：
   沿用原做法，暫時把 beta/Beta清單.json 的模組掛到目前主線讀句／讀問卡最後面，跑完立刻還原。
"""
import atexit
import importlib
import json
import os
import subprocess
import sys
import threading

SOLVER_DIR = os.path.dirname(os.path.abspath(__file__))
BETA_DIR = os.path.join(SOLVER_DIR, "beta")
SOLVER_BETA_DIR = os.path.join(os.path.dirname(SOLVER_DIR), "solver_beta")
_鎖 = threading.Lock()
_載 = None
_proc = None
_備 = None          # 暖好的替補：正在用的那支逾時被砍，直接換上它，下一題不用等重新載入（12-26 使用者 14:27「速度變慢」、14:46 看到「逾時 20 秒」）
_備鎖 = threading.Lock()
首題秒 = 90
一題秒 = 45          # 不會的題要算兩遍（HEAD 一遍、掛 Beta 模組一遍），20 秒常常不夠
# 三題各叫醒一段：平常的、要靠舊路和樹讀者的（第一次另開一支程式要等十幾秒）、最後答不出來的
暖身題們 = ("Tom has 12 apples. He gives 5 to Ann. How many apples does Tom have now?",
         "A tricycle has 3 wheels. There are 7 tricycles in a park and 5 bicycles with 2 wheels. How many wheels are there in total?",
         "A zeb of 9 glorps daxes 4 of them. How many wugs fep?")


def 底版():
    """若包內有獨立的 solver_beta/手搓算術（主線 HEAD），回短 commit hash（9 碼）；否則回空字串。"""
    if not os.path.isdir(os.path.join(SOLVER_BETA_DIR, "手搓算術", "語法模組")):
        return ""
    p = os.path.join(SOLVER_BETA_DIR, "FROZEN_COMMIT.txt")
    try:
        return _帶時(SOLVER_BETA_DIR, open(p, encoding="utf-8").read().strip()[:9])
    except OSError:
        return "HEAD"


def _帶時(資料夾, h):
    """12-21 使用者 03:44「head目前的hash只能看出版本差…加一下時間訊息？例如21_03=21號3點」：打包寫的 FROZEN_TIME.txt（提交時間 日_時）接在 hash 後。"""
    try:
        t = open(os.path.join(資料夾, "FROZEN_TIME.txt"), encoding="utf-8").read().strip()
        return f"{h}（{t}）" if t else h
    except OSError:
        return h


def 清單():
    p = os.path.join(BETA_DIR, "Beta清單.json")
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        return json.load(f).get("模組", [])


def _載入():
    """回 (句讀者們, 問讀者們, 載入失敗們)；只載一次。"""
    global _載
    if _載 is not None:
        return _載
    if BETA_DIR not in sys.path:
        sys.path.insert(0, BETA_DIR)
    句, 問, 壞 = [], [], []
    for m in 清單():
        名 = m.get("名") or m.get("檔")
        try:
            mod = importlib.import_module(os.path.splitext(m["檔"])[0])
            if m.get("讀句函式"):
                句.append(("Beta·" + 名, getattr(mod, m["讀句函式"])))
            if m.get("讀問函式"):
                問.append(("Beta·" + 名, getattr(mod, m["讀問函式"])))
        except Exception as e:      # noqa: BLE001
            壞.append(f"{名}: {type(e).__name__}")
    _載 = (句, 問, 壞)
    return _載


def _殺子():
    global _proc
    if _proc is not None:
        try:
            _proc.kill()
        except Exception:       # noqa: BLE001
            pass
        try:
            _proc.wait(timeout=2)
        except Exception:       # noqa: BLE001
            pass
        _proc = None


atexit.register(_殺子)


def _殺備():
    global _備
    with _備鎖:
        p, _備 = _備, None
    if p is not None:
        try:
            p.kill()
        except Exception:       # noqa: BLE001
            pass


atexit.register(_殺備)


def _備一支():
    """背景開一支替補，先問它一題暖身。已經有活的就不開。"""
    global _備
    with _備鎖:
        if _備 is not None and _備.poll() is None:
            return
        try:
            p = _備 = _開子()
        except Exception:       # noqa: BLE001
            _備 = None
            return

    def _暖():
        try:
            for q in 暖身題們:
                p.stdin.write(json.dumps({"q": q}, ensure_ascii=False) + "\n")
                p.stdin.flush()
                p.答過 = bool(p.stdout.readline())
        except Exception:       # noqa: BLE001
            pass

    p.暖緒 = threading.Thread(target=_暖, daemon=True)
    p.暖緒.start()


def _拿備():
    """回暖好的替補；還在暖就等它（最多 首題秒）；沒有或壞了回 None。"""
    global _備
    with _備鎖:
        p, _備 = _備, None
    if p is None:
        return None
    p.暖緒.join(首題秒)          # 暖身那題的回答要先讀掉，不然下一題會讀到它
    if p.暖緒.is_alive() or p.poll() is not None or not getattr(p, "答過", False):
        try:
            p.kill()
        except Exception:       # noqa: BLE001
            pass
        return None
    return p


def _取子():
    global _proc
    if _proc is not None and _proc.poll() is None:
        return _proc
    _殺子()
    _proc = _拿備() or _開子()
    return _proc


def _開子():
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    return subprocess.Popen(
        [sys.executable, "-B", "-X", "utf8", os.path.abspath(__file__), "--worker",
         SOLVER_BETA_DIR, BETA_DIR, SOLVER_DIR],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        text=True, encoding="utf-8", errors="replace", bufsize=1, env=env,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )


def _試答子程序(q, 秒=一題秒):
    with _鎖:
        try:
            p = _取子()
            p.stdin.write(json.dumps({"q": q}, ensure_ascii=False) + "\n")
            p.stdin.flush()
        except Exception as e:      # noqa: BLE001
            _殺子()
            return {"判": "錯誤", "因": f"Beta 模組出錯（子程序啟動失敗 {type(e).__name__}）"}
        box = {}

        def _讀():
            try:
                box["line"] = p.stdout.readline()
            except Exception as e:  # noqa: BLE001
                box["err"] = e

        t = threading.Thread(target=_讀, daemon=True)
        t.start()
        # 剛開的子程序第一題要載入模組和編譯規則（閒的桌機量到 14 秒）；照 20 秒算，機器一忙就殺掉重開、永遠暖不起來（12-24 v1.34.0 冒煙）
        限 = 秒 if getattr(p, "答過", False) else max(秒, 首題秒)
        t.join(限)
        if t.is_alive():
            _殺子()
            _備一支()          # 平常已經有一支暖好的；沒有就趁現在開
            return {"判": "錯誤", "因": f"這題算太久（逾時 {限} 秒），下一題不受影響"}
        if "err" in box or not box.get("line"):
            _殺子()
            return {"判": "錯誤", "因": "Beta 模組出錯（子程序異常結束）"}
        p.答過 = True
        _備一支()          # 已經有活的就什麼都不做
        try:
            return json.loads(box["line"])
        except Exception as e:      # noqa: BLE001
            _殺子()
            return {"判": "錯誤", "因": f"Beta 模組出錯（回傳格式錯 {type(e).__name__}）"}


def 試答(q, 秒=一題秒):
    """回 事實表答 同形的 dict，多「Beta」欄（用到哪個 Beta 模組）與「底」欄（HEAD commit 短碼）；出錯回 判=錯誤。"""
    if 底版():
        return _試答子程序(q, 秒=秒)
    import 每句出事實 as 每
    from 指揮前置 import 事實表答
    句, 問, 壞 = _載入()
    if not (句 or 問):
        return {"判": "拒", "因": "Beta 沒有可用模組" + (f"（載入失敗：{'；'.join(壞)}）" if 壞 else "")}
    out = {}
    用 = []

    def _包(名, f):          # 讀成（回 None）就記下是哪個 Beta 模組
        def g(*a):
            r = f(*a)
            if r is None and 名 not in 用:
                用.append(名)
            return r
        return (名, g)

    句 = [_包(n, f) for n, f in 句]
    問 = [_包(n, f) for n, f in 問]

    def _跑():
        try:
            out["r"] = 事實表答(q)
        except Exception as e:      # noqa: BLE001
            out["e"] = e

    with _鎖:      # 卡清單是模組全域：同一時間只准一題掛 Beta 卡
        原句, 原問 = list(每._句讀者們()), list(每._問讀者們())
        每._句讀者快, 每._問讀者快 = 原句 + 句, 原問 + 問
        try:
            t = threading.Thread(target=_跑, daemon=True)
            t.start()
            t.join(秒)
        finally:
            每._句讀者快, 每._問讀者快 = 原句, 原問
    if t.is_alive():
        return {"判": "錯誤", "因": f"Beta 模組出錯（逾時 {秒} 秒）"}
    if "e" in out:
        e = out["e"]
        return {"判": "錯誤", "因": f"Beta 模組出錯（{type(e).__name__}）"}
    r = dict(out["r"])
    r["Beta"] = 用
    return r


def _worker_main(beta_solver_root, beta_dir, solver_dir):
    global BETA_DIR
    BETA_DIR = beta_dir
    real_out = sys.stdout
    sys.stdout = sys.stderr   # 隔離模組內任何 print，避免污染 JSON-lines 通訊
    mod_dir = os.path.join(beta_solver_root, "手搓算術", "語法模組")
    for fl in ("--不要引擎程式讀題", "--不要引擎混合入口", "--不要引擎倉鼠雙算", "--不要G1事件橋"):
        if fl not in sys.argv:
            sys.argv.append(fl)
    os.environ["引擎後備秒"] = "0"
    os.environ["G1事件橋"] = "0"
    os.environ.setdefault("英文讀解", "1")
    nltk_dir = os.path.join(solver_dir, "nltk_data")
    if os.path.isdir(nltk_dir):
        os.environ["NLTK_DATA"] = nltk_dir + os.pathsep + os.environ.get("NLTK_DATA", "")
    # 先載入正式 solver 的 團隊參數 替身（只讀 團隊參數_公開.json），再把 solver_beta 排到 sys.path 最前面
    sys.path.insert(0, solver_dir)
    try:
        import 團隊參數  # noqa: F401
    except Exception:    # noqa: BLE001
        pass
    for p in (beta_dir, os.path.join(mod_dir, "工具"), mod_dir):
        if p not in sys.path:
            sys.path.insert(0, p)
    head_short = ""
    try:
        head_short = _帶時(beta_solver_root, open(os.path.join(beta_solver_root, "FROZEN_COMMIT.txt"), encoding="utf-8").read().strip()[:9])
    except OSError:
        head_short = "HEAD"
    import 每句出事實 as 每
    from 指揮前置 import 事實表答
    句底, 問底, _壞 = _載入()

    def _整(r, 用):
        return {
            "判": r.get("判"),
            "答": None if r.get("答") is None else str(r.get("答")),
            "因": str(r.get("因") or ""),
            "表": str(r.get("表")) if r.get("表") is not None else None,
            "來源": str(r.get("來源") or ""),
            # 態、缺什麼、卡在哪、逐句拒因：少了這幾格，Beta 分不出「拒答」和「不會」，還會把舊版的理由當成現在的（使用者 12-26 07:05、07:35；15:21 GPT 分析）
            **{k: r[k] for k in ("單位", "答顯示", "答句", "答句自檢", "態", "缺什麼", "卡在哪", "逐句拒因", "答者") if k in r},
            **({"新路": {"因": str(r["新路"].get("因") or "")}} if r.get("新路") else {}),
            "Beta": 用,
            "底": head_short,
        }

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            q = json.loads(line)["q"]
            # 1. 先跑主線 HEAD（不掛 Beta 卡）
            r = 事實表答(q)
            if r.get("判") == "答" and r.get("答") is not None:
                resp = _整(r, [])
            elif 句底 or 問底:
                # 2. HEAD 拒答 → 掛 Beta 模組再跑一次
                用 = []

                def _包(名, f):
                    def g(*a):
                        rv = f(*a)
                        if rv is None and 名 not in 用:
                            用.append(名)
                        return rv
                    return (名, g)

                句 = [_包(n, f) for n, f in 句底]
                問 = [_包(n, f) for n, f in 問底]
                原句, 原問 = list(每._句讀者們()), list(每._問讀者們())
                每._句讀者快, 每._問讀者快 = 原句 + 句, 原問 + 問
                try:
                    r2 = 事實表答(q)
                finally:
                    每._句讀者快, 每._問讀者快 = 原句, 原問
                resp = _整(r2, 用)
            else:
                resp = _整(r, [])
        except Exception as e:      # noqa: BLE001
            resp = {"判": "錯誤", "因": f"Beta 模組出錯（{type(e).__name__}: {str(e)[-220:]}）", "Beta": [], "底": head_short}
        real_out.write(json.dumps(resp, ensure_ascii=False) + "\n")
        real_out.flush()


if __name__ == "__main__" and len(sys.argv) >= 5 and sys.argv[1] == "--worker":
    _worker_main(sys.argv[2], sys.argv[3], sys.argv[4])
