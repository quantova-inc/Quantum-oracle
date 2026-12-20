import re
import quantum_context as CTX

# Where this question is decided. A hash in a download checksum or a vendored
# library decides nothing about the chain.
CONSENSUS_PATH = re.compile(
    r"(^|/)(crypto|hash|address|addr|account|signature|sig|key|block|tx|"
    r"transaction|consensus|merkle|state|ledger|script|protocol|primitives)"
    r"[a-z0-9_]*(/|\.|$)", re.I)

# A hash is named as a function, a constant or a type. A bare word in a
# parameter list is a variable that happens to be spelled like an algorithm.
USED_AS_HASH = (
    "{name}(", "{name}_", "{name}.", "{name}::", "{name}Sum", "{name}sum",
    "{name}New", "new{name}", "{name}Hash", "{name}hash", "hash{name}",
    '"{name}"', "'{name}'", "={name}", "= {name}", ":{name}", ": {name}",
)


HASHES = {
    "sha1":       {"bits": 160, "preimage": 160, "collision": 80, "cat": 1,
                   "note": "preimage holds at category 1, collisions broken classically"},
    "ripemd160":  {"bits": 160, "preimage": 160, "collision": 80, "cat": 1,
                   "note": "preimage holds at category 1, thin collision margin"},
    "ripemd-160": {"bits": 160, "preimage": 160, "collision": 80, "cat": 1,
                   "note": "preimage holds at category 1, thin collision margin"},
    "md5":        {"bits": 128, "preimage": 128, "collision": 64, "cat": 1,
                   "note": "collisions are trivially producible"},
    "sha256":     {"bits": 256, "preimage": 256, "collision": 128, "cat": 5,
                   "note": "category 5, the same bar as AES-256"},
    "sha-256":    {"bits": 256, "preimage": 256, "collision": 128, "cat": 5,
                   "note": "category 5, the same bar as AES-256"},
    "sha512":     {"bits": 512, "preimage": 512, "collision": 256, "cat": 5,
                   "note": "category 5 with a wide margin"},
    "sha3-256":   {"bits": 256, "preimage": 256, "collision": 128, "cat": 5,
                   "note": "category 5, the same bar as AES-256"},
    "sha3-512":   {"bits": 512, "preimage": 512, "collision": 256, "cat": 5,
                   "note": "category 5 with a wide margin"},
    "keccak256":  {"bits": 256, "preimage": 256, "collision": 128, "cat": 5,
                   "note": "category 5, the same bar as AES-256"},
    "keccak-256": {"bits": 256, "preimage": 256, "collision": 128, "cat": 5,
                   "note": "category 5, the same bar as AES-256"},
    "blake2b":    {"bits": 512, "preimage": 512, "collision": 256, "cat": 5,
                   "note": "category 5 with a wide margin"},
    "blake2s":    {"bits": 256, "preimage": 256, "collision": 128, "cat": 5,
                   "note": "category 5"},
    "blake3":     {"bits": 256, "preimage": 256, "collision": 128, "cat": 5,
                   "note": "category 5"},
    "poseidon":   {"bits": 256, "preimage": 256, "collision": 128, "cat": 5,
                   "note": "field sized, taken as 256 bits"},
    "rescue":     {"bits": 256, "preimage": 256, "collision": 128, "cat": 5,
                   "note": "field sized, taken as 256 bits"},
    "shake128":   {"bits": 256, "preimage": 128, "collision": 128, "cat": 1,
                   "note": "128 bit security strength, required by FIPS 203 in ML-KEM"},
    "shake256":   {"bits": 512, "preimage": 256, "collision": 256, "cat": 5,
                   "note": "256 bit security strength, category 5"},
}

# NIST's own floor for post quantum use is category 1, not category 5.
NIST_FLOOR_CATEGORY = 1
STRONG_CATEGORY = 5


def in_consensus_path(path):
    """Whether a file is close enough to the chain's own security to count."""
    p = (path or "").lower()
    if not CTX.ours(path) or CTX.exercising(path):
        return False
    if re.search(r"(^|/)(scripts?|tools?|ci|cmd|build|make|packaging|"
                 r"installer|release)(/|$)", (path or "").lower()):
        return False
    return bool(CONSENSUS_PATH.search(p))


def found(text, path=""):
    """Every hash named in one file, as the code spells it."""
    if path and not in_consensus_path(path):
        return {}
    low = (text or "").lower() + " " + (path or "").lower()
    out = {}
    for name, spec in HASHES.items():
        esc = re.escape(name).replace(r"\-", r"[-_]?")
        pat = r"(?<![0-9a-z])" + esc + r"(?![0-9a-z])"
        if not re.search(pat, low):
            continue
        # it has to be used as a hash and not merely spelled like one
        shapes = [f.replace("{name}", name).lower() for f in USED_AS_HASH]
        shapes += [f.replace("{name}", name.replace("-", "")).lower()
                   for f in USED_AS_HASH]
        hit_line = None
        for ln in (text or "").splitlines():
            ll = ln.lower()
            if not re.search(pat, ll):
                continue
            if any(sh in ll for sh in shapes):
                hit_line = ln
                break
        if hit_line is None and not re.search(pat, (path or "").lower()):
            continue
        if True:
            key = re.sub(r"[-_]", "", name)
            if key not in out or spec["bits"] < out[key]["bits"]:
                out[key] = dict(spec, named=name)
    return out


def weakest(all_found):
    """The shortest hash a chain depends on, which is the one that decides."""
    if not all_found:
        return None
    worst = min(all_found.values(), key=lambda s: (s["cat"], s["preimage"]))
    return {"bits": worst["bits"], "preimage": worst["preimage"],
            "collision": worst["collision"], "category": worst["cat"],
            "named": worst.get("named"), "note": worst["note"],
            "holds": worst["cat"] >= NIST_FLOOR_CATEGORY,
            "strong": worst["cat"] >= STRONG_CATEGORY}


def stage_for(summary):
    """The rung the hash layer sits on, from the measurement rather than a count."""
    if not summary:
        return 0, "no hash could be identified in the code read"
    if summary["strong"]:
        return 6, ("the weakest hash read is %s, %d bit preimage strength at "
                   "NIST category %d, the same bar as AES-256"
                   % (summary["named"], summary["preimage"], summary["category"]))
    if summary["holds"]:
        return 4, ("the weakest hash read is %s, %d bit preimage strength at "
                   "NIST category %d. That clears the post quantum floor and "
                   "sits below the category 5 bar, and its collision strength "
                   "is %d bits"
                   % (summary["named"], summary["preimage"], summary["category"],
                      summary["collision"]))
    return 1, ("the weakest hash read is %s, which does not clear the post "
               "quantum floor" % summary["named"])
