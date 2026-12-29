# -*- coding: utf-8 -*-
import os
import time

def _鎖(fd):
    try:
        import msvcrt
        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        return True
    except ImportError:
        import fcntl
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except OSError:
            return False
    except OSError:
        return False

def _放(fd):
    try:
        import msvcrt
        os.lseek(fd, 0, 0)
        msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
    except ImportError:
        import fcntl
        fcntl.flock(fd, fcntl.LOCK_UN)
    except OSError:
        pass

def 追加(路徑, 行, 等=10.0):
    路徑 = str(路徑)
    行 = ''.join((str(x).rstrip('\r\n') + '\n' for x in 行)) if isinstance(行, (list, tuple)) else 行.rstrip('\r\n') + '\n'
    if not 行.strip():
        return
    資料 = 行.encode('utf-8')
    旗 = os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, 'O_BINARY', 0)
    鎖fd = None
    try:
        鎖fd = os.open(路徑 + '.lock', os.O_RDWR | os.O_CREAT | getattr(os, 'O_BINARY', 0), 420)
        t0 = time.time()
        while not _鎖(鎖fd):
            if time.time() - t0 > 等:
                os.close(鎖fd)
                鎖fd = None
                break
            time.sleep(0.01)
    except OSError:
        鎖fd = None
    try:
        fd = os.open(路徑, 旗, 420)
        try:
            os.write(fd, 資料)
        finally:
            os.close(fd)
    finally:
        if 鎖fd is not None:
            _放(鎖fd)
            os.close(鎖fd)

def 讀行們(路徑):
    if not os.path.exists(路徑):
        return
    with open(路徑, encoding='utf-8', errors='replace', newline=None) as f:
        for l in f:
            yield l
