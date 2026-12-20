import json, re, urllib.request, urllib.error

UA = {"User-Agent": "GLERX-quantum-oracle/1.0 (reference index, glerx.com)"}
T = 25


def _get(url, body=None, hdr=None):
    h = dict(UA)
    if hdr:
        h.update(hdr)
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=T) as f:
        raw = f.read().decode("utf-8", "replace")
    try:
        return json.loads(raw)
    except Exception:
        return raw


def _rpc(url, method, params=None):
    r = _get(url, {"jsonrpc": "2.0", "id": 1, "method": method,
                   "params": params if params is not None else []})
    if isinstance(r, dict) and r.get("error"):
        raise RuntimeError(str(r["error"]))
    return r.get("result") if isinstance(r, dict) else r


HEX = re.compile(r"(?<![0-9a-zA-Z])([0-9a-f]{7,40})(?![0-9a-zA-Z])")
# only the numeric core of the version is taken, because the part after it is
# very often the commit and must stay free to be read as one
CORE = re.compile(r"\bv?(\d+\.\d+\.\d+(?:\.\d+)?)")


def _split(raw):
    """The version and the commit, out of whatever the node answered with."""
    s = str(raw or "")
    m = CORE.search(s)
    ver = m.group(1) if m else None
    commit = None
    for c in HEX.findall(s.lower()):
        if c.isdigit() or not re.search(r"[a-f]", c):
            continue
        commit = c
        break
    return ver, commit


CHAINS = {
    "ethereum": {
        "name": "Ethereum", "sym": "ETH", "layer": 1,
        "repo": "ethereum/go-ethereum",
        "ask": lambda: _rpc("https://ethereum-rpc.publicnode.com", "web3_clientVersion"),
    },
    "bitcoin": {
        "name": "Bitcoin", "sym": "BTC", "layer": 1,
        "repo": "bitcoin/bitcoin",
        "ask": lambda: (_get("https://mempool.space/api/v1/difficulty-adjustment") and "see node survey"),
    },
    "solana": {
        "name": "Solana", "sym": "SOL", "layer": 1,
        "repo": "anza-xyz/agave",
        "ask": lambda: _rpc("https://api.mainnet-beta.solana.com", "getVersion"),
    },
    "polkadot": {
        "name": "Polkadot", "sym": "DOT", "layer": 1,
        "repo": "paritytech/polkadot-sdk",
        "ask": lambda: _rpc("https://rpc.polkadot.io", "system_version"),
    },
    "aptos": {
        "name": "Aptos", "sym": "APT", "layer": 1,
        "repo": "aptos-labs/aptos-core",
        "ask": lambda: _get("https://fullnode.mainnet.aptoslabs.com/v1"),
    },
    "near": {
        "name": "NEAR", "sym": "NEAR", "layer": 1,
        "repo": "near/nearcore",
        "ask": lambda: _rpc("https://rpc.mainnet.near.org", "status", [None]),
    },
    "cosmos": {
        "name": "Cosmos Hub", "sym": "ATOM", "layer": 1,
        "repo": "cosmos/gaia",
        "ask": lambda: _get("https://cosmos-rest.publicnode.com/cosmos/base/tendermint/v1beta1/node_info"),
    },
    "xrpl": {
        "name": "XRP Ledger", "sym": "XRP", "layer": 1,
        "repo": "XRPLF/rippled",
        "ask": lambda: _get("https://s2.ripple.com:51234/", {"method": "server_info", "params": [{}]}),
    },
    "stellar": {
        "name": "Stellar", "sym": "XLM", "layer": 1,
        "repo": "stellar/stellar-core",
        "ask": lambda: _get("https://horizon.stellar.org/"),
    },
    "algorand": {
        "name": "Algorand", "sym": "ALGO", "layer": 1,
        "repo": "algorand/go-algorand",
        "ask": lambda: _get("https://mainnet-api.algonode.cloud/versions"),
    },
    "tron": {
        "name": "TRON", "sym": "TRX", "layer": 1,
        "repo": "tronprotocol/java-tron",
        "ask": lambda: _get("https://api.trongrid.io/wallet/getnodeinfo"),
    },
    "sui": {
        "name": "Sui", "sym": "SUI", "layer": 1,
        "repo": "MystenLabs/sui",
        "ask": lambda: _rpc("https://fullnode.mainnet.sui.io:443", "rpc.discover"),
    },
}

# Where the version sits in each answer, because every one of them puts it
# somewhere different.
def _pick(cid, ans):
    if ans is None:
        return None
    if isinstance(ans, str):
        return ans
    if not isinstance(ans, dict):
        return str(ans)
    for path in (("solana-core",), ("version", "build"), ("version",),
                 ("git_hash",), ("build_version",), ("core_version",),
                 ("application_version", "version"),
                 ("default_node_info", "version"),
                 ("info", "build_version"), ("result", "info", "build_version"),
                 ("genesis",), ("build",), ("configNodeInfo", "codeVersion"),
                 ("node_info", "version")):
        cur = ans
        ok = True
        for k in path:
            if isinstance(cur, dict) and k in cur:
                cur = cur[k]
            else:
                ok = False
                break
        if ok and isinstance(cur, (str, int, float)):
            return str(cur)
    return json.dumps(ans)[:300]


def running(cid):
    """Ask one network what it is running, and keep the whole answer."""
    c = CHAINS[cid]
    out = {"chain": cid, "name": c["name"], "sym": c["sym"], "repo": c["repo"],
           "raw": None, "version": None, "commit": None, "ok": False, "why": None}
    try:
        ans = c["ask"]()
    except Exception as e:
        out["why"] = "the network did not answer, %s" % type(e).__name__
        return out
    # aptos and a few others answer with the commit in a named field, which is
    # taken ahead of anything parsed out of a version string
    if isinstance(ans, dict) and isinstance(ans.get("git_hash"), str):
        out["commit"] = ans["git_hash"].lower()
    raw = _pick(cid, ans)
    out["raw"] = (raw or "")[:300]
    v, cm = _split(raw)
    out["version"] = v
    if cm and not out["commit"]:
        out["commit"] = cm
    out["ok"] = bool(out["version"] or out["commit"])
    if not out["ok"]:
        out["why"] = "the answer carried no version this reader could read"
    return out


if __name__ == "__main__":
    import sys
    want = sys.argv[1:] or sorted(CHAINS)
    print("%-12s %-9s %-22s %-42s %s" % ("chain", "symbol", "version", "commit", "answered with"))
    live = 0
    withc = 0
    for cid in want:
        if cid not in CHAINS:
            continue
        r = running(cid)
        if r["ok"]:
            live += 1
        if r["commit"]:
            withc += 1
        print("%-12s %-9s %-22s %-42s %s" % (
            cid, r["sym"], (r["version"] or "none")[:22],
            (r["commit"] or "none")[:42], (r["raw"] or r["why"] or "")[:60]))
    print("")
    print("%d of %d networks answered, %d handed over an exact commit"
          % (live, len(want), withc))
