# -*- coding: utf-8 -*-
# GLERX quantum readiness oracle. glerx.com
"""A cache keyed on things that cannot change."""
import hashlib, io, json, os, threading, time

DIR = os.environ.get("QC_DIR",
                     os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                  ".quantum_cache"))
TTL_REFS = 6 * 3600
_lock = threading.Lock()
_mem = {}


def _path(kind, key):
    h = hashlib.sha256(key.encode("utf-8")).hexdigest()[:40]
    d = os.path.join(DIR, kind)
    return d, os.path.join(d, h + ".json")


def get(kind, key, ttl=None):
    with _lock:
        hit = _mem.get((kind, key))
    if hit is not None:
        if ttl is None or (time.time() - hit[0]) < ttl:
            return hit[1]
    d, p = _path(kind, key)
    try:
        rec = json.load(io.open(p, encoding="utf-8"))
    except Exception:
        return None
    if ttl is not None and (time.time() - rec.get("at", 0)) >= ttl:
        return None
    with _lock:
        _mem[(kind, key)] = (rec.get("at", 0), rec.get("v"))
    return rec.get("v")


def put(kind, key, value):
    with _lock:
        _mem[(kind, key)] = (time.time(), value)
    d, p = _path(kind, key)
    try:
        os.makedirs(d, exist_ok=True)
        tmp = p + ".tmp"
        io.open(tmp, "w", encoding="utf-8").write(
            json.dumps({"at": time.time(), "v": value}, ensure_ascii=False))
        os.replace(tmp, p)
    except Exception:
        pass
    return value


def size():
    tot = n = 0
    for base, _d, files in os.walk(DIR):
        for f in files:
            n += 1
            try:
                tot += os.path.getsize(os.path.join(base, f))
            except OSError:
                pass
    return tot, n
