import json, io, os, shutil, time

LEDGER = os.environ.get("QS_LEDGER",
                        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     "quantum_scanned.json"))


def load_ledger():
    """What was scanned, at which commit, and when."""
    try:
        return json.load(io.open(LEDGER, encoding="utf-8"))
    except Exception:
        return {}


def save_ledger(led):
    tmp = LEDGER + ".tmp"
    io.open(tmp, "w", encoding="utf-8").write(
        json.dumps(led, ensure_ascii=False, indent=1))
    os.replace(tmp, LEDGER)


def unchanged(led, repo, commit):
    """Whether this repository is already recorded at this exact commit."""
    prev = led.get(repo)
    return bool(prev and commit and prev.get("commit") == commit)


def record(led, repo, commit, findings, rejected):
    led[repo] = {"commit": commit, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                                       time.gmtime()),
                 "findings": findings, "rejected": rejected}
    return led


def discard(path):
    """Remove a working copy once its findings are written down."""
    if not path or not os.path.isdir(path):
        return 0
    size = 0
    for base, dirs, files in os.walk(path):
        for f in files:
            try:
                size += os.path.getsize(os.path.join(base, f))
            except OSError:
                pass
    shutil.rmtree(path, ignore_errors=True)
    return size


def footprint(root):
    """What the cache is holding right now, in bytes and directories."""
    if not root or not os.path.isdir(root):
        return 0, 0
    total, dirs = 0, 0
    for name in os.listdir(root):
        d = os.path.join(root, name)
        if not os.path.isdir(d):
            continue
        dirs += 1
        for base, _sub, files in os.walk(d):
            for f in files:
                try:
                    total += os.path.getsize(os.path.join(base, f))
                except OSError:
                    pass
    return total, dirs


def human(n):
    for unit in ("bytes", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return "%.1f %s" % (n, unit)
        n /= 1024.0
