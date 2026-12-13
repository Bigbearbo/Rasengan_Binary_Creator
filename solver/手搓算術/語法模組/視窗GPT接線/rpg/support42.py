# -*- coding: utf-8 -*-
from __future__ import annotations
import atexit
import hashlib
from pathlib import Path
import tempfile
import zipfile
ROOT = Path(__file__).resolve().parent
_runtime = None

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def runtime_path():
    global _runtime
    if _runtime is not None:
        return Path(_runtime.name)
    archive_path = ROOT / 'A88.zip'
    if sha(archive_path) != '8aef4a2be06426f30d736246de9f43309f7e69f1766c53628fd681d73a18dce3':
        raise ValueError('A88 archive does not match the pinned release')
    _runtime = tempfile.TemporaryDirectory(prefix='rpg_r42_a88_')
    atexit.register(_runtime.cleanup)
    root = Path(_runtime.name)
    with zipfile.ZipFile(archive_path) as archive:
        members = archive.infolist()
        names = [m.filename for m in members]
        if len(names) != len(set(names)):
            raise ValueError('duplicate original archive entry')
        for member in members:
            target = (root / member.filename).resolve()
            if not target.is_relative_to(root) or member.is_dir() or member.external_attr >> 16 & 61440 == 40960:
                raise ValueError('unsafe original archive entry')
        archive.extractall(root)
    expected = {}
    for line in (root / 'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        digest, name = line.split(maxsplit=1)
        name = name.lstrip('*')
        if name in expected or not (root / name).resolve().is_relative_to(root):
            raise ValueError('unsafe original manifest')
        expected[name] = digest
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    if len(expected) != 318 or actual != set(expected) | {'SHA256SUMS'}:
        raise ValueError('original A88 file set differs')
    for name, digest in expected.items():
        if sha(root / name) != digest:
            raise ValueError('original A88 digest mismatch: ' + name)
    return root
