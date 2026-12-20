# -*- coding: utf-8 -*-
"""The whole stack a chain publishes, not only the repository its node is in.

A node repository holds a node. It does not hold the signing kit a wallet
calls, the virtual machine a contract runs in, the compiler that produced the
contract, or the primitives any of them are built on. Those live in their own
repositories, and a reader that opens only the node sees a chain with no key
handling, no contract verification and no hashing, and says so on the board.

That is what was happening. Quantova keeps its key handling in Q-Crypto, its
execution in QVM, its contract language in Quanta and its signing in QCore,
and every one of those layers read as classical because none of those
repositories had been opened.

So the stack is assembled first and read second. A chain's own organisation is
listed, the repositories that serve a layer of the stack are identified by
what they are, and each is read at the commit the chain pins it to where it
pins one. Repositories belonging to anybody else are left out, because the
work in them is not this chain's work.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import re

# What a repository is for, read from its name. A project names a repository
# after the thing inside it, and that is a better signal than guessing from
# file paths once the repository is already known to belong to the chain.
ROLE = [
    # A repository named after the scheme it implements names no role under
    # the old list, so the Falcon library one chain actually depends on was
    # dropped before it could be read. A scheme name is the clearest role
    # signal there is.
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


# Projects that publish their stack under more than one organisation. A chain
# is credited with work in these because it is the same project. Comparing
# owner names alone excluded Cardano's own cryptography library, which is
# named in this index's own documentation as the example, and did it twice.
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

# A repository called base, core or lib inside the chain's own house is its
# foundation layer, and that is where the primitives usually live. Cardano
# keeps its cryptography in cardano-base, which named no role at all.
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


# Which repositories to open first when an organisation publishes a hundred.
# A cryptography library decides what the chain can sign with, so it is read
# before the fifth language binding of the same client. NEAR publishes eleven
# json rpc clients and reading all of them says nothing the first one did not.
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
    """The repositories to read for one chain, with why each is included.

    org_repos is a list of (full_name, description, is_fork). A fork is left
    out whatever it is called, because its contents belong to the project it
    was taken from, and crediting a chain with them is the mistake this index
    exists to refuse.
    """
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

    # The stack is read before the bindings. A cryptography library, a virtual
    # machine, a consensus implementation or a compiler changes what the chain
    # can do. An eleventh language binding of the same client does not, and
    # NEAR publishes enough of them to fill every slot and crowd out the parts
    # that matter. So everything that serves a layer of the stack is taken
    # first, and client bindings share what is left between them.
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
import time as _time
import urllib.request as _url
import quantum_pinned as PINNED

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
    """Every repository an organisation publishes, with whether it is a fork.

    Named first, asked second. The listing is the one question plain git
    cannot answer, and the two ways to ask it both failed this index. A signed
    in command line tool worked on the machine it was built on and meant the
    reading depended on a credential, which a public index must never carry.
    The anonymous route needs nothing but allows sixty questions an hour, and
    this index asks more than a hundred, so a run ran out partway through and
    withheld every chain after that for a partial read.

    So the listing is pinned in quantum_pinned and read from there. That is a
    complete reading of a known set, it needs no account, it has no quota, and
    anybody can check it against the organisation. The anonymous listing is
    still tried where the pin is missing or old, and anything it finds beyond
    the pin is added, so the pin is a floor and never a ceiling.
    """
    key = (org or "").lower()
    pin = PINNED.repos(key)

    # A pin taken recently is used without asking anybody. This asked first
    # and fell back to the pin, which spent the sixty questions an hour on
    # organisations that were already written down, so the limit was reached
    # partway through a pass and the pin only ever rescued the tail of it.
    # Asking is for what is not pinned, and for a pin old enough to have
    # missed something. A project does not publish a new part of its stack
    # between one weekly pass and the next.
    if pin and _fresh_pin(key):
        return pin

    cache = _load_cache()
    hit = cache.get(key)
    fresh = hit and (_time.time() - hit.get("at", 0)) < TTL
    if fresh and hit.get("repos"):
        live = [tuple(x) for x in hit["repos"]]
        return _merge(pin, live)
    if fresh and hit.get("failed") and pin:
        # asked recently, refused recently, and the pin answers it anyway
        return pin

    live = []
    for kind in ("orgs", "users"):
        url = "https://api.github.com/%s/%s/repos?per_page=%d&sort=pushed" % (
            kind, org, limit)
        try:
            req = _url.Request(url, headers={
                "User-Agent": "GLERX-quantum-oracle/1.0",
                "Accept": "application/vnd.github+json"})
            with _url.urlopen(req, timeout=30) as f:
                data = _json.load(f)
            live = [(r["full_name"], r.get("description") or "",
                     bool(r.get("fork"))) for r in data]
            if live:
                break
        except Exception:
            continue

    if live:
        cache[key] = {"at": _time.time(), "repos": [list(x) for x in live]}
        _save_cache(cache)
        return _merge(pin, live)

    # An empty answer is a throttle, not an organisation with no repositories,
    # and it has to be distinguishable from one. Returning a bare list made a
    # degraded read look identical to a complete one, so a chain whose whole
    # stack went unread published at a seventh of its score and passed every
    # gate. The quota was also re-burned every pass because an empty answer
    # was never cached, so the reader could never climb out of the hole.
    cache[key] = {"at": _time.time(), "repos": [], "failed": True}
    _save_cache(cache)
    if pin:
        return pin
    raise LookupError("the organisation listing could not be read for %s and "
                      "no pinned listing names its repositories" % org)


PIN_GOOD_FOR_DAYS = 30


def _fresh_pin(org):
    """Whether the written down listing is recent enough to stand on its own."""
    when = PINNED.taken(org)
    if not when:
        return False
    try:
        y, m, d = (int(x) for x in str(when).split("-")[:3])
    except Exception:
        return False
    import datetime as _dt
    try:
        age = (_dt.date.today() - _dt.date(y, m, d)).days
    except Exception:
        return False
    return 0 <= age <= PIN_GOOD_FOR_DAYS


def _merge(pin, live):
    """The pinned listing and the asked one, with the asked one deciding.

    A repository in both takes its description and fork flag from the live
    answer, because a project can turn a repository into a fork or rename what
    it does and the pin would go on crediting the old state.
    """
    if not pin:
        return live
    out = {}
    for full, desc, fork in pin:
        out[full.lower()] = (full, desc, fork)
    for full, desc, fork in live:
        out[full.lower()] = (full, desc, fork)
    return sorted(out.values(), key=lambda x: x[0])
