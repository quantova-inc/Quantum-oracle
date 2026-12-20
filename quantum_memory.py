import io, json, os, time

STORE = os.environ.get("QM_STORE",
                       os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "quantum_memory.json"))
# how long a carried reading may be used before silence becomes the answer
MAX_AGE = 7 * 24 * 3600


def load():
    try:
        return json.load(io.open(STORE, encoding="utf-8"))
    except Exception:
        return {}


def save(mem):
    try:
        io.open(STORE, "w", encoding="utf-8").write(
            json.dumps(mem, ensure_ascii=False, indent=1))
    except Exception:
        pass


def remember(mem, cid, rec):
    """Keep this reading if the network actually answered."""
    if not rec.get("tier") or rec["tier"] == "none":
        return mem
    mem[cid] = {
        "at": time.time(),
        "tier": rec.get("tier"),
        "chain_id": rec.get("chain_id"),
        "height": rec.get("height"),
        "endpoint": rec.get("endpoint"),
        "version": rec.get("version"),
        "build_pinned": bool(rec.get("build_pinned")),
        "running_commit": rec.get("running_commit"),
    }
    return mem


def carry(mem, cid, rec):
    """Where the network is silent, carry the last reading and say its age."""
    if rec.get("tier") and rec["tier"] != "none":
        return rec, False
    prev = mem.get(cid)
    if not prev:
        return rec, False
    age = time.time() - prev.get("at", 0)
    if age > MAX_AGE:
        rec["note"] = ("the network has not answered for %d days, which is "
                       "long enough to be the finding rather than an outage"
                       % int(age / 86400))
        return rec, False
    rec["tier"] = prev.get("tier")
    rec["chain_id"] = prev.get("chain_id")
    rec["endpoint"] = prev.get("endpoint")
    rec["stale"] = True
    rec["stale_hours"] = round(age / 3600.0, 1)
    rec["note"] = ("the endpoint did not answer on this pass, so the tier is "
                   "carried from the last reading %.1f hours ago. The code "
                   "below was still read fresh." % (age / 3600.0))
    return rec, True
