import hashlib, json


# fields that are allowed to differ, because they describe the run rather than
# the thing being read
VOLATILE = {"read_at", "written", "took_seconds", "height", "advancing",
            "stale_hours", "age_days", "crosscheck", "gates"}


def canon(obj, path=""):
    """A stable rendering of a result, with the volatile parts removed."""
    if isinstance(obj, dict):
        out = {}
        for k in sorted(obj):
            if k in VOLATILE:
                continue
            out[k] = canon(obj[k], path + "/" + k)
        return out
    if isinstance(obj, list):
        # a list of findings is compared as a set, because the order files are
        # walked in is a property of the filesystem and not of the chain
        try:
            return sorted((canon(x, path) for x in obj),
                          key=lambda v: json.dumps(v, sort_keys=True))
        except Exception:
            return [canon(x, path) for x in obj]
    if isinstance(obj, float):
        return round(obj, 6)
    return obj


def digest(doc):
    return hashlib.sha256(
        json.dumps(canon(doc), sort_keys=True, ensure_ascii=False)
        .encode("utf-8")).hexdigest()


def by_chain(doc):
    return dict((r.get("chain"), canon(r)) for r in doc.get("by", []))


def compare(a, b):
    """Every chain whose reading moved between two runs, and what moved."""
    ca, cb = by_chain(a), by_chain(b)
    same, drifted, only = [], [], []
    for cid in sorted(set(ca) | set(cb)):
        if cid not in ca or cid not in cb:
            only.append(cid)
            continue
        if ca[cid] == cb[cid]:
            same.append(cid)
            continue
        fields = []
        for k in sorted(set(ca[cid]) | set(cb[cid])):
            if ca[cid].get(k) != cb[cid].get(k):
                fields.append(k)
        drifted.append({"chain": cid, "fields": fields})
    return {"identical": len(same), "drifted": len(drifted),
            "only_in_one": only, "detail": drifted[:20],
            "digest_a": digest(a), "digest_b": digest(b),
            "deterministic": not drifted and not only}


def report(res):
    lines = []
    lines.append("%d chains identical, %d drifted" % (res["identical"], res["drifted"]))
    lines.append("digest a %s" % res["digest_a"][:32])
    lines.append("digest b %s" % res["digest_b"][:32])
    if res["deterministic"]:
        lines.append("DETERMINISTIC, the two runs agree on every field that "
                     "describes the source")
    else:
        lines.append("NOT DETERMINISTIC, these chains moved between runs")
        for d in res["detail"]:
            lines.append("   %-12s %s" % (d["chain"], ", ".join(d["fields"][:8])))
    return "\n".join(lines)
