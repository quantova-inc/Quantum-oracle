import concurrent.futures as fut
import hashlib, json, re, sys, urllib.request

RAW = "https://raw.githubusercontent.com/%s/%s/%s"
UA = {"User-Agent": "GLERX-quantum-verifier/1.0 (independent check)"}

# The schemes, written out again from the standards rather than imported, so a
# mistake in the scanner's table cannot travel into the check of that table.
SCHEMES = {
    "ml-dsa":   ["mldsa", "ml dsa", "dilithium", "crystalsdilithium"],
    "ml-kem":   ["mlkem", "ml kem", "kyber", "crystalskyber"],
    "slh-dsa":  ["slhdsa", "slh dsa", "sphincs", "sphincsplus"],
    "fn-dsa":   ["fndsa", "fn dsa", "falcon"],
    "xmss":     ["xmss", "xmssmt"],
    "lms":      ["lms", "hss", "lmots"],
    "winternitz": ["winternitz", "wots"],
    "frodo":    ["frodo", "frodokem"],
    "bike":     ["bike"],
    "hqc":      ["hqc"],
    "classic-mceliece": ["mceliece", "classicmceliece"],
    "picnic":   ["picnic"],
    "sqisign":  ["sqisign"],
}

CRYPTO = re.compile(r"sign|verif|key|signature|crypto|cipher|digest|hash|"
                    r"encapsulat|kem|scheme|proof|commit", re.I)

WORD = re.compile(r"[A-Za-z][A-Za-z0-9_]*")
CAMEL = re.compile(r"[A-Z]+(?![a-z])|[A-Z][a-z0-9]*|[a-z0-9]+")


def pieces(raw):
    """Every reading of one identifier, whole and broken."""
    out = {raw.lower(), re.sub(r"[^a-z0-9]", "", raw.lower())}
    for part in raw.split("_"):
        if part:
            out.add(part.lower())
            out.add(re.sub(r"[^a-z0-9]", "", part.lower()))
    bits = CAMEL.findall(raw)
    for i in range(len(bits)):
        out.add(bits[i].lower())
        if i + 1 < len(bits):
            out.add((bits[i] + bits[i + 1]).lower())
    return out


def words(text):
    out = set()
    for raw in WORD.findall(text or ""):
        out |= pieces(raw)
    return out


def present(scheme, path, text):
    """Whether this scheme really appears in this file, decided independently."""
    names = SCHEMES.get(scheme, [scheme])
    flat_path = re.sub(r"[^a-z0-9]", "", (path or "").lower())
    bag = words(text)
    seg_bag = set()
    for seg in re.split(r"[/]+", path or ""):
        if seg:
            seg_bag |= pieces(seg)
        for sub in re.split(r"[._\-]+", seg):
            if sub:
                seg_bag |= pieces(sub)
    for n in names:
        flat = re.sub(r"[^a-z0-9]", "", n)
        if flat in seg_bag:
            return True, "named by the path"
        if len(flat) >= 6 and flat in flat_path:
            return True, "named inside the path"
        if flat in bag:
            if CRYPTO.search(text or ""):
                return True, "named in a file that does cryptographic work"
            return False, "named, but nothing cryptographic in the file"
    return False, "not present"


def blob(text):
    b = text.encode("utf-8") if isinstance(text, str) else text
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(b))
    h.update(b)
    return h.hexdigest()


def fetch(repo, commit, path):
    req = urllib.request.Request(RAW % (repo, commit, path), headers=UA)
    with urllib.request.urlopen(req, timeout=30) as f:
        return f.read().decode("utf-8", "replace")


def check(claim):
    """One claim from the scanner, answered without using any of its code."""
    out = dict(claim)
    out["agrees"] = None
    out["verifier"] = None
    try:
        text = fetch(claim["repo"], claim["commit"], claim["path"])
    except Exception as e:
        out["verifier"] = "the file could not be fetched, %s" % type(e).__name__
        return out
    got = blob(text)
    out["blob_recomputed"] = got
    out["blob_matches"] = (got == claim.get("blob")) if claim.get("blob") else None
    ok, why = present(claim.get("scheme"), claim.get("path"), text)
    out["verifier"] = why
    out["agrees"] = bool(ok)
    return out


def run(receipts, workers=8, limit=None):
    rs = receipts[:limit] if limit else receipts
    with fut.ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(check, rs))


def report(results):
    agree = [r for r in results if r.get("agrees") is True]
    differ = [r for r in results if r.get("agrees") is False]
    failed = [r for r in results if r.get("agrees") is None]
    hashes = [r for r in results if r.get("blob_matches") is False]
    return {"checked": len(results), "agree": len(agree),
            "disagree": len(differ), "unreachable": len(failed),
            "hash_mismatches": len(hashes),
            "disagreements": differ[:40], "bad_hashes": hashes[:20]}
