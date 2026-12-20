import re

# The upstreams a fork would carry history from. Each is a node implementation
# enough chains are built on that sharing its commits is decisive.
UPSTREAMS = {
    "ethereum/go-ethereum": "Ethereum, go-ethereum",
    "bitcoin/bitcoin": "Bitcoin Core",
    "cosmos/cosmos-sdk": "Cosmos SDK",
    "paritytech/polkadot-sdk": "Polkadot SDK",
    "ethereum-optimism/optimism": "OP Stack",
}

BORROWED_VM = re.compile(r"solidity|evm|vyper", re.I)

ORIGINATOR = {
    "solidity": "ethereum", "evm": "ethereum", "vyper": "ethereum",
    "move": None,   # designed at Diem and carried on by more than one chain
    "wasm": None,
}


def originates(cid, lang):
    """Whether this chain is the one that designed the language it uses."""
    for key, owner in ORIGINATOR.items():
        if key in (lang or "").lower() and owner:
            return cid == owner
    return False


def shares_history(repo_refs, upstream_refs, need=2):
    """Whether two repositories carry the same commits under their tags."""
    a = set(sha for name, sha in repo_refs.items() if not name.endswith("^{}"))
    b = set(sha for name, sha in upstream_refs.items() if not name.endswith("^{}"))
    shared = a & b
    return (len(shared) >= need), sorted(shared)[:4]


def assess(cid, chain, repo_refs, upstream_refs_by_repo, kits):
    """The four axes, each with the evidence behind it."""
    out = {"chain": cid, "name": chain.get("name"), "axes": {}, "owns": 0,
           "derived_from": None, "shared_commits": []}

    own_node, parent, shared = True, None, []
    rn = (chain.get("repo") or "").lower().rsplit("/", 1)[-1]
    for frag, label in (("go-ethereum", "Ethereum, go-ethereum"),
                        ("geth", "Ethereum, go-ethereum"),
                        ("erigon", "Ethereum, erigon"),
                        ("besu", "Ethereum, besu"),
                        ("bor", "Ethereum, go-ethereum"),
                        ("bsc", "Ethereum, go-ethereum"),
                        ("core-geth", "Ethereum, go-ethereum")):
        if frag in rn and (chain.get("repo") or "").lower() != "ethereum/go-ethereum":
            own_node, parent = False, label
            break
    for up, label in (UPSTREAMS.items() if own_node else []):
        if up.lower() == (chain.get("repo") or "").lower():
            continue
        refs = upstream_refs_by_repo.get(up)
        if not refs:
            continue
        hit, sh = shares_history(repo_refs, refs)
        if hit:
            own_node, parent, shared = False, label, sh
            break
    out["axes"]["node"] = {
        "own": own_node,
        "why": ("the node is its own work, sharing no history with a known "
                "upstream") if own_node else
               ("the node shares tagged commits with %s" % parent)}
    out["derived_from"] = parent
    out["shared_commits"] = shared

    # two, the virtual machine and three, the contract language
    lang = chain.get("contract") or ""
    borrowed = bool(BORROWED_VM.search(lang)) and not originates(cid, lang)
    out["axes"]["vm"] = {
        "own": not borrowed,
        "why": ("its own execution environment" if not borrowed
                else "runs the Ethereum virtual machine, so its primitives are "
                     "whatever that project exposes")}
    out["axes"]["language"] = {
        "own": bool(lang) and not borrowed and lang.lower() != "none",
        "why": ("writes contracts in %s, its own" % lang if lang and not borrowed
                else "contracts are written in somebody else's language"
                if borrowed else "carries no contract language")}

    # four, the signing kit
    mine = [k for k in kits if cid in (k.get("chains") or [])]
    native = [k for k in mine if k.get("native")]
    out["axes"]["sdk"] = {
        "own": bool(native),
        "why": ("publishes its own signing kit, %s"
                % ", ".join(k["name"] for k in native[:2]) if native
                else "users reach it through kits maintained elsewhere"
                if mine else "no signing kit recorded")}

    out["owns"] = sum(1 for a in out["axes"].values() if a["own"])
    out["tier"] = ("sovereign" if out["owns"] >= 3 else
                   "partial" if out["owns"] == 2 else "derived")
    return out


def split(rows):
    """The board cut in two, sovereign stacks first."""
    sov = [r for r in rows if r.get("sovereignty", {}).get("tier") == "sovereign"]
    rest = [r for r in rows if r.get("sovereignty", {}).get("tier") != "sovereign"]
    return sov, rest
