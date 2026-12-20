import re

ROLE = [
    (r"falcon|dilithium|kyber|sphincs|ml[-_]?dsa|ml[-_]?kem|slh[-_]?dsa|"
     r"fn[-_]?dsa|xmss|\blms\b|winternitz|ntru|saber|mceliece|sumhash|"
     r"pqc|pqcrypto|liboqs|\boqs\b|post[-_]?quantum",
     ["accounts", "exposure", "hash"]),
    (r"crypto|primitive|cipher|dsa|kem|sig", ["accounts", "exposure", "hash"]),
    (r"vm\b|virtual|execution|runtime|wasm|evm", ["contracts"]),
    (r"lang|compiler|codegen|contract|smart", ["contracts"]),
    (r"consensus|qrc|bft|finality|validator|stake", ["consensus"]),
    (r"sdk|client|core\.(js|py|rs|go)|cli|wallet|api", ["accounts", "recovery"]),
    (r"p2p|net|transport|gossip|discovery", ["transport"]),
    (r"bridge|relay|ibc|settle|peg", ["bridges"]),
    (r"prover|zk|snark|stark|proof", ["proofs"]),
    (r"da\b|blob|availability|codec|store", ["da"]),
    (r"spec|conformance|vector|policy", []),
]


SIBLINGS = {
    "intersectmbo": ["input-output-hk", "iohk", "cardano-foundation"],
    "input-output-hk": ["intersectmbo", "iohk"],
    "minaprotocol": ["o1-labs", "o1labs"],
    "o1-labs": ["minaprotocol"],
    "paritytech": ["w3f", "web3-foundation", "polkadot-fellows"],
    "near": ["near-one", "nearprotocol"],
    "near-one": ["near", "nearprotocol"],
    "mystenlabs": ["mysten-labs"],
    "anza-xyz": ["solana-labs", "solana-foundation"],
    "solana-labs": ["anza-xyz", "solana-foundation"],
    "algorand": ["algorandfoundation", "algorand-foundation"],
    "quantova": ["quantova-inc"],
    "quantova-inc": ["quantova"],
    "cosmos": ["lfdt-ibc", "cosmwasm"],
    "lfdt-ibc": ["cosmos"],
}

FOUNDATION = re.compile(r"(^|[-_])(base|core|primitives|common|foundation|"
                        r"lib|libs|utils)([-_]|$)", re.I)


def role_of(repo):
    """Which layers a repository serves, by what it is called."""
    name = (repo or "").rsplit("/", 1)[-1].lower()
    out = []
    for pat, layers in ROLE:
        if re.search(pat, name):
            for l in layers:
                if l not in out:
                    out.append(l)
    if not out and FOUNDATION.search(name):
        out = ["accounts", "exposure", "hash"]
    return out


# A repository that is documentation, a website, a list or a fork of somebody
# else's project is not part of the stack being measured.
SKIP = re.compile(
    r"^(awesome|docs?|website|www|blog|brand|media|\.github|examples?|"
    r"tutorial|workshop|paper|whitepaper|roadmap|landing)", re.I)
SKIP_WORDS = re.compile(r"awesome|website|documentation|tutorial|example", re.I)


def is_stack(repo, description=""):
    name = (repo or "").rsplit("/", 1)[-1]
    if SKIP.search(name) or SKIP_WORDS.search(name):
        return False
    if SKIP_WORDS.search(description or ""):
        return False
    return True


def org_of(repo):
    return (repo or "").split("/")[0]


PRIORITY = [
    (r"crypto|primitive|pqc|dsa|kem|mldsa|dilithium|kyber|falcon|sphincs|"
     r"xmss|lms|winternitz|ntru|mceliece|sumhash|liboqs|post[-_]?quantum", 0),
    (r"vm\b|virtual|execution|runtime", 1),
    (r"consensus|ouroboros|bft|finality", 1),
    (r"lang|compiler|codegen", 2),
    (r"prover|zk|snark|stark", 2),
    (r"spec|conformance", 3),
    (r"sdk|core\.|client|cli|wallet|api|adapter", 4),
]


def rank_of(repo):
    name = (repo or "").rsplit("/", 1)[-1].lower()
    for pat, n in PRIORITY:
        if re.search(pat, name):
            return n
    return 5


def assemble(node_repo, org_repos, pinned=None, limit=10):
    """The repositories to read for one chain, with why each is included."""
    out = {}
    pinned = pinned or {}
    out[node_repo] = {"repo": node_repo, "why": "the node the network runs",
                      "layers": [], "commit": pinned.get(node_repo)}
    for full, desc, fork in org_repos:
        if full == node_repo or fork:
            continue
        if not is_stack(full, desc):
            continue
        layers = role_of(full)
        if not layers:
            continue
        out[full] = {"repo": full, "layers": layers,
                     "commit": pinned.get(full),
                     "rank": rank_of(full),
                     "why": "serves %s" % ", ".join(layers)}
    node = out.pop(node_repo)
    rest = sorted(out.values(), key=lambda x: (x.get("rank", 5), x["repo"]))

    stack_ranks = {0, 1, 2}
    core = [x for x in rest if x.get("rank", 5) in stack_ranks]
    kits = [x for x in rest if x.get("rank", 5) not in stack_ranks]

    def family(name):
        nm = name.rsplit("/", 1)[-1].lower()
        nm = re.sub(r"(^|[-_.])(js|ts|py|rs|go|java|kotlin|swift|php|net|dart|"
                    r"unity|android|ios|cpp|csharp)([-_.]|$)", "-", nm)
        nm = re.sub(r"[-_.]?(sdk|client|cli|api|helper|connect|adapter|"
                    r"wallet|indexer|abi)[-_.]?", "-", nm)
        return re.sub(r"[^a-z0-9]", "", nm)

    picked, seen = [], set()
    for x in core:
        f = family(x["repo"])
        if f and f in seen:
            continue
        seen.add(f)
        picked.append(x)
        if len(picked) >= limit:
            return [node] + picked

    # at most two bindings, because the second rarely says anything the first
    # did not and the slots are better spent elsewhere
    kit_slots = min(2, limit - len(picked))
    for x in kits:
        if kit_slots <= 0:
            break
        f = family(x["repo"])
        if f and f in seen:
            continue
        seen.add(f)
        picked.append(x)
        kit_slots -= 1
    return [node] + picked


import json as _json
import os as _os
import subprocess as _sp
import time as _time
import urllib.request as _url

CACHE = _os.environ.get("QS_CACHE",
                        _os.path.join(_os.path.expanduser("~"), ".glerx-quantum-orgs.json"))
TTL = 24 * 3600


def _load_cache():
    try:
        with open(CACHE, "r", encoding="utf-8") as fh:
            return _json.load(fh)
    except Exception:
        return {}


def _save_cache(c):
    try:
        with open(CACHE, "w", encoding="utf-8") as fh:
            _json.dump(c, fh)
    except Exception:
        pass


def org_repos(org, limit=100):
    """Every repository an organisation publishes, with whether it is a fork."""
    cache = _load_cache()
    hit = cache.get(org)
    if hit and (_time.time() - hit.get("at", 0)) < TTL:
        return [tuple(x) for x in hit["repos"]]

    rows = []
    for kind in ("orgs", "users"):
        url = "https://api.github.com/%s/%s/repos?per_page=%d&sort=pushed" % (
            kind, org, limit)
        try:
            req = _url.Request(url, headers={
                "User-Agent": "GLERX-quantum-oracle/1.0",
                "Accept": "application/vnd.github+json"})
            with _url.urlopen(req, timeout=30) as f:
                data = _json.load(f)
            rows = [(r["full_name"], r.get("description") or "", bool(r.get("fork")))
                    for r in data]
            break
        except Exception:
            continue

    if not rows:
        try:
            r = _sp.run(["gh", "api",
                         "%s/%s/repos?per_page=%d&sort=pushed" % ("orgs", org, limit),
                         "--jq", ".[] | [.full_name, (.description // \"\"), .fork] | @json"],
                        capture_output=True, text=True, timeout=90)
            if r.returncode == 0:
                rows = [tuple(_json.loads(line)) for line in r.stdout.splitlines() if line.strip()]
        except Exception:
            rows = []

    if rows:
        cache[org] = {"at": _time.time(), "repos": [list(x) for x in rows]}
        _save_cache(cache)
        return rows
    cache[org] = {"at": _time.time(), "repos": [], "failed": True}
    _save_cache(cache)
    raise LookupError("the organisation listing could not be read for %s, "
                      "which is almost always a rate limit" % org)
