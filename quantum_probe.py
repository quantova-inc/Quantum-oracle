import concurrent.futures as fut
import json, re, urllib.request

UA = {"User-Agent": "GLERX-quantum-oracle/1.0 (reference index, glerx.com)"}
T = 20


def _fetch(url, body=None):
    h = dict(UA)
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


def rpc(url, method, params=None):
    r = _fetch(url, {"jsonrpc": "2.0", "id": 1, "method": method,
                     "params": params if params is not None else []})
    if isinstance(r, dict) and r.get("error"):
        raise RuntimeError(str(r["error"])[:120])
    return r.get("result") if isinstance(r, dict) else r


def rest(url):
    return _fetch(url)


PROBES = {
    "ethereum": [
        ("publicnode", lambda: rpc("https://ethereum-rpc.publicnode.com", "web3_clientVersion")),
        ("llamarpc", lambda: rpc("https://eth.llamarpc.com", "web3_clientVersion")),
        ("drpc", lambda: rpc("https://eth.drpc.org", "web3_clientVersion")),
    ],
    "solana": [
        ("foundation", lambda: rpc("https://api.mainnet-beta.solana.com", "getVersion")),
        ("publicnode", lambda: rpc("https://solana-rpc.publicnode.com", "getVersion")),
    ],
    "polkadot": [
        ("parity", lambda: rpc("https://rpc.polkadot.io", "system_version")),
        ("publicnode", lambda: rpc("https://polkadot-rpc.publicnode.com", "system_version")),
    ],
    "aptos": [
        ("aptoslabs", lambda: rest("https://fullnode.mainnet.aptoslabs.com/v1")),
        ("nodereal", lambda: rest("https://aptos-mainnet-rpc.publicnode.com/v1")),
    ],
    "near": [
        ("pagoda", lambda: rpc("https://rpc.mainnet.near.org", "status", [None])),
        ("lava", lambda: rpc("https://near.lava.build", "status", [None])),
    ],
    "cosmos": [
        ("publicnode", lambda: rest("https://cosmos-rest.publicnode.com/cosmos/base/tendermint/v1beta1/node_info")),
        ("cosmos.directory", lambda: rest("https://rest.cosmos.directory/cosmoshub/cosmos/base/tendermint/v1beta1/node_info")),
    ],
    "xrpl": [
        ("ripple s1", lambda: _fetch("https://s1.ripple.com:51234/", {"method": "server_info", "params": [{}]})),
        ("ripple s2", lambda: _fetch("https://s2.ripple.com:51234/", {"method": "server_info", "params": [{}]})),
        ("xrplcluster", lambda: _fetch("https://xrplcluster.com/", {"method": "server_info", "params": [{}]})),
    ],
    "stellar": [
        ("sdf horizon", lambda: rest("https://horizon.stellar.org/")),
        ("publicnode", lambda: rest("https://stellar-horizon.publicnode.com/")),
    ],
    "algorand": [
        ("algonode", lambda: rest("https://mainnet-api.algonode.cloud/versions")),
        ("nodely", lambda: rest("https://mainnet-api.4160.nodely.io/versions")),
    ],
    "tron": [
        ("trongrid", lambda: rest("https://api.trongrid.io/wallet/getnodeinfo")),
        ("tronstack", lambda: rest("https://api.tronstack.io/wallet/getnodeinfo")),
    ],
    "sui": [
        ("mysten", lambda: rpc("https://fullnode.mainnet.sui.io:443", "suix_getLatestSuiSystemState")),
        ("blastapi", lambda: rpc("https://sui-mainnet.public.blastapi.io", "suix_getLatestSuiSystemState")),
    ],
    "bitcoin": [
        ("bitnodes survey", lambda: rest("https://bitnodes.io/api/v1/snapshots/latest/?field=total_nodes")),
    ],
}


def ask_all(cid, pick):
    """Every operator for one network, asked at once and compared."""
    probes = PROBES.get(cid, [])
    out = {"asked": len(probes), "answered": 0, "readings": [],
           "agree": None, "version": None, "commit": None, "split": False}
    if not probes:
        return out

    def one(p):
        label, call = p
        try:
            return label, call(), None
        except Exception as e:
            return label, None, "%s %s" % (type(e).__name__, str(e)[:70])

    with fut.ThreadPoolExecutor(max_workers=len(probes)) as ex:
        results = list(ex.map(one, probes))

    seen = {}
    for label, ans, err in results:
        r = {"operator": label, "ok": err is None, "error": err,
             "version": None, "commit": None, "raw": None}
        if ans is not None:
            ver, commit, raw = pick(ans)
            r.update({"version": ver, "commit": commit,
                      "raw": (raw or "")[:200]})
            out["answered"] += 1
            key = (ver, commit)
            if ver or commit:
                seen[key] = seen.get(key, 0) + 1
        out["readings"].append(r)

    if seen:
        best = sorted(seen.items(), key=lambda kv: -kv[1])[0]
        out["version"], out["commit"] = best[0]
        out["agree"] = best[1]
        out["split"] = len(seen) > 1
    return out


def released(tags, ver):
    """Whether a version the operator claimed is one the project ever tagged."""
    if not ver or not tags:
        return None
    v = ver.lstrip("vV")
    if v in tags:
        return True
    # a node often reports three parts where the project tagged four, or the
    # reverse, so the leading three are compared as well
    core = ".".join(v.split(".")[:3])
    for t in tags:
        tc = ".".join(t.lstrip("vV").split(".")[:3])
        if tc == core:
            return True
    return False


def winnow(reading, tags):
    """Drop the operators whose version the project never released."""
    if not tags:
        reading["tag_check"] = "no tags read, nothing verified"
        return reading
    kept, thrown = [], []
    for r in reading.get("readings", []):
        if not r.get("ok") or not r.get("version"):
            kept.append(r)
            continue
        ok = released(tags, r["version"])
        r["version_released"] = ok
        if ok is False:
            r["discarded"] = "the project never released this version"
            thrown.append(r)
        else:
            kept.append(r)
    reading["discarded"] = [
        {"operator": r["operator"], "claimed": r["version"],
         "why": r["discarded"]} for r in thrown]
    seen = {}
    for r in kept:
        if r.get("ok") and (r.get("version") or r.get("commit")):
            k = (r.get("version"), r.get("commit"))
            seen[k] = seen.get(k, 0) + 1
    if seen:
        best = sorted(seen.items(), key=lambda kv: -kv[1])[0]
        reading["version"], reading["commit"] = best[0]
        reading["agree"] = best[1]
        reading["split"] = len(seen) > 1
        reading["spread"] = [{"version": k[0], "commit": k[1], "operators": n}
                             for k, n in sorted(seen.items(), key=lambda kv: -kv[1])]
    else:
        # every operator was discarded, so the network has no reading at all
        # rather than the reading it had before the check was applied
        reading["version"] = None
        reading["commit"] = None
        reading["agree"] = 0
        reading["spread"] = []
    reading["tag_check"] = "checked against %d released tags" % len(tags)
    return reading


CLIENTS = {
    "ethereum": {
        "geth": "ethereum/go-ethereum",
        "nethermind": "NethermindEth/nethermind",
        "erigon": "erigontech/erigon",
        "reth": "paradigmxyz/reth",
        "besu": "hyperledger/besu",
    },
    "cosmos": {"gaia": "cosmos/gaia"},
    "polkadot": {"polkadot": "paritytech/polkadot-sdk"},
}


def client_of(cid, raw):
    """Which implementation answered, out of the string it answered with."""
    table = CLIENTS.get(cid)
    if not table:
        return None, None
    low = str(raw or "").lower()
    for name, repo in table.items():
        if name in low:
            return name, repo
    return "unknown", None
